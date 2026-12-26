"""Every AI task: its prompt and a validator that checks and cleans the model's JSON.

A validator receives (parsed_json, inputs) and returns the cleaned result,
or raises ValueError, which makes the pipeline ask the model again.
"""

import logging
import re
from collections.abc import Callable
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Any

from langchain_core.prompts import PromptTemplate

from ..data.languages import ENTRY_TYPES, LEVELS, clean_article, split_article
from ..services import known_de
from ..services.nouns_de import guess_noun
from . import prompts as P

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Task:
    name: str
    prompt: PromptTemplate
    validate: Callable[[Any, dict], Any]


# ---------------------------------------------------------------- helpers


def s(x: Any) -> str:
    return x.strip() if isinstance(x, str) else ""


def _need(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def _obj(r: Any) -> dict:
    _need(isinstance(r, dict), "expected a JSON object")
    return r


def _list(r: Any) -> list:
    # Some models wrap arrays: {"items": [...]}
    if isinstance(r, dict):
        r = next((v for v in r.values() if isinstance(v, list)), r)
    _need(isinstance(r, list), "expected a JSON array")
    return r


# Lower-case German words ending in -en that aren't infinitives (adverbs, prepositions, adjectives)
_NOT_VERBS = frozenset(
    [
        "oben",
        "unten",
        "neben",
        "gegen",
        "wegen",
        "morgen",
        "zusammen",
        "eben",
        "offen",
        "trocken",
        "selten",
        "innen",
        "außen",
        "hinten",
        "drinnen",
        "entgegen",
        "eigen",
        "verschieden",
        "zufrieden",
        "golden",
        "gelegen",
        "verlegen",
        "bescheiden",
        "vollkommen",
        "ungefähr",
        "seltsamen",
    ]
)


def looks_like_de_verb(word: str, art: str) -> bool:
    """German: no article, lower case, one word ending in -en/-ern/-eln (or "sich …"): an infinitive, not a noun."""
    w = word.strip().removeprefix("sich ").strip()
    if art or " " in w or not w[:1].islower() or w in _NOT_VERBS:
        return False
    return w.endswith(("en", "ern", "eln", "tun", "sein"))


_QUOTES = "\"'„“”«»‚‘’ "


def example(sentence: str) -> str:
    """An example sentence alone: models wrap it in quotes and glue its translation on
    ("'Die Übersetzung ist gut.' 'The translation is good.'" → Die Übersetzung ist gut.)."""
    t = sentence.strip()
    for sep in ("' '", '" "', "” “", "' (", '" (', " (", " – ", " - "):
        if sep in t and t[0] in _QUOTES[:-1] + "(":
            t = t.split(sep)[0]
    t = re.split(r"(?<=[.!?])\s+[('\"“„]", t)[0]  # "Ich gehe. (I go.)" → "Ich gehe."
    return t.strip(_QUOTES) if t[:1] in _QUOTES else t  # quotes only when they wrap it all (not: Er sagt: "Hallo!")


def entry(r: Any, lang: str) -> dict:
    """Normalise a vocabulary entry."""
    r = _obj(r)
    _need(bool(s(r.get("word"))), "missing word")
    sents = r.get("sentences")
    if isinstance(sents, list):
        sents = [example(s(x)) for x in sents if example(s(x))][:2]
    else:
        sents = [example(s(r.get("sentence")))] if example(s(r.get("sentence"))) else []
    type_ = r.get("type") if r.get("type") in ENTRY_TYPES else "word"
    art = clean_article(lang, r.get("art"))
    word = s(r["word"])
    # Models sometimes put the article in the word too ("der Horizont" with art "der"): keep it once.
    if type_ == "word" and (split := split_article(lang, word))[0] and art in ("", split[0]):
        art, word = split
    r = {**r, "word": word}
    # Models sometimes call any word "word": an infinitive is a verb, whatever the reply said.
    if lang == "de" and type_ == "word" and looks_like_de_verb(s(r["word"]), art):
        type_ = "verb"
    # …and a set phrase of several words without an article ("Frohe Weihnachten", "à bientôt") is an idiom. Not in
    # the languages with no articles, where a noun of several words has none either (Swahili chumba cha kulala).
    if type_ == "word" and not art and len(word.split()) > 1 and lang not in ("ru", "sw"):
        type_ = "idiom"
    plural = s(r.get("plural")) if type_ == "word" else ""
    if plural and (p_art := split_article(lang, plural))[0]:
        plural = p_art[1]  # "die Horizonte" → "Horizonte"
    if lang == "de":
        word = s(r["word"])
        if checked := known_de.known(word, any_case=False):  # a starter word: its checked type and article win
            type_, art, plural = checked["type"], checked["art"], checked["plural"] or plural
        # …and forget a noun's article: known nouns, their compounds and telling suffixes give it.
        elif type_ == "word" and not art and (guess := guess_noun(word)):
            art, plural = guess[0], plural or guess[1]
        if not art:
            plural = ""  # only nouns have a plural (models give one to adjectives: "leer" → "leere")
    return {
        "type": type_,
        "word": s(r["word"]),
        "art": art,
        "plural": plural,
        "lvl": r.get("lvl") if r.get("lvl") in LEVELS else "",
        "en": s(r.get("en")),
        "fr": s(r.get("fr")),
        "de": s(r.get("de")) if lang != "de" else "",
        "it": s(r.get("it")) if lang != "it" else "",
        "note": s(r.get("note")),
        "why": s(r.get("why"))[:1000],
        "sentences": sents,
    }


def _entries(r: Any, lang: str, limit: int | None = None) -> list[dict]:
    out = []
    for x in _list(r):
        try:
            out.append(entry(x, lang))
        except ValueError:
            continue
    _need(bool(out), "no usable entries")
    return out[:limit] if limit else out


_NOT_WORD = re.compile(r"[^\w\s]+")


def only_details(text: str, corrected: str) -> bool:
    """True when two sentences differ only in capital letters, punctuation or spacing (the same words)."""

    def bare(x: str) -> str:
        return " ".join(_NOT_WORD.sub(" ", x).lower().split())

    return bool(text.strip()) and bare(text) == bare(corrected)


def _check(r: Any, i: dict) -> dict:
    r = _obj(r)
    _need("ok" in r, "missing ok")
    ok = r["ok"] is True or str(r["ok"]).lower() == "true"  # not bool("false")
    corrected = s(r.get("corrected"))
    _need(ok or bool(corrected), 'a mistake without "corrected": give the correct way to say it')
    if not ok and only_details(s(i.get("text")), corrected):
        ok = True  # a forgotten capital or full stop: right, with the details underlined by the app
    out = {"ok": ok, "corrected": corrected, "en": s(r.get("en")), "fr": s(r.get("fr"))}
    better = s(r.get("better"))
    better = "" if better in (out["corrected"], "") else better
    return out | {"meaningEn": s(r.get("meaningEn")), "meaningFr": s(r.get("meaningFr")), "better": better}


# Prefixes after which a Partizip II takes no ge- (besucht, verstanden; wieder-/um- when inseparable: wiederholt)
_INSEPARABLE = (
    "be",
    "emp",
    "ent",
    "er",
    "ge",
    "miss",
    "ver",
    "zer",
    "hinter",
    "über",
    "unter",
    "wider",
    "wieder",
    "um",
)
_SEPARABLE = (
    "ab",
    "an",
    "auf",
    "aus",
    "bei",
    "ein",
    "mit",
    "nach",
    "vor",
    "weg",
    "zu",
    "zurück",
    "her",
    "hin",
    "fest",
    "los",
)


def plausible_de_participle(verb: str, pp: str) -> bool:
    """A German Partizip II adds a ge- (gemacht, abgeholt, gegangen, kennengelernt), unless the verb starts with an
    inseparable prefix (besucht, vorbereitet) or ends in -ieren (studiert). Catches "googelt" for googeln: the ge's
    are counted against the verb's stem, which may have its own (googel- → gegoogelt; frag- → gefragt)."""
    v = verb.removeprefix("sich ").strip().lower().split(" ")[0]  # "sich interessieren für" → interessieren
    p = pp.split()[-1].lower() if pp.split() else ""
    if not p:
        return False
    if v.endswith("ieren") and p.endswith("iert"):
        return True
    rest = next((v[len(x) :] for x in _SEPARABLE if v.startswith(x) and len(v) > len(x) + 3), v)
    if v.startswith(_INSEPARABLE) or rest.startswith(_INSEPARABLE):
        return True
    stem = v[:-2] if v.endswith("en") else v[:-1]  # the ending goes: fragen → frag-t
    return p.count("ge") > stem.count("ge")


def _forms(r: Any, inputs: dict) -> dict:
    r = _obj(r)
    tenses = r.get("tenses")
    _need(isinstance(tenses, list) and bool(tenses), "missing tenses")
    pp, aux = s(r.get("pp")), s(r.get("aux"))
    if inputs.get("lang") == "de" and pp and not plausible_de_participle(str(inputs.get("word", "")), pp):
        # "googelt" for googeln: dropped, the rules then give the regular one (gegoogelt) when the tables are rebuilt
        log.info("conjugate_verb: implausible Partizip II %r for %r dropped", pp, inputs.get("word"))
        pp = ""
    if inputs.get("lang") == "de" and aux not in ("haben", "sein"):
        aux = ""
    clean = [
        {
            "name": str(t.get("name") or ""),
            "forms": [str(f) for f in t.get("forms", []) if f] if isinstance(t.get("forms"), list) else [],
        }
        for t in tenses
        if isinstance(t, dict)
    ]
    sents = r.get("sentences") if isinstance(r.get("sentences"), list) else []
    return {
        "tenses": clean,
        "en": s(r.get("en")),
        "fr": s(r.get("fr")),
        "pp": pp,
        "aux": aux,
        "sentences": [s(x) for x in sents if s(x)][:2],
    }


def _sentence(r: Any, _: dict) -> str:
    r = _obj(r)
    _need(bool(s(r.get("sentence"))), "missing sentence")
    return s(r["sentence"])


def _exercise(r: Any, _: dict) -> dict:
    r = _obj(r)
    _need(bool(s(r.get("src"))), "missing src")
    return {"src": s(r["src"]), "translation": s(r.get("translation") or r.get("de"))}


def _words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def _chat(r: Any, inputs: dict) -> dict:
    r = _obj(r)
    _need(bool(s(r.get("reply"))), "missing reply")
    # Small models (Qwen 4B) tend to send back the learner's message, corrected, as their own reply.
    last = _words(inputs.get("last", ""))
    if len(last) >= 4:
        same = SequenceMatcher(None, last, _words(s(r["reply"]))).ratio()
        _need(
            same < 0.7, '"reply" repeats the learner\'s message: write your own answer to it (corrections go in "fix")'
        )
    fix = s(r.get("fix"))
    return {"reply": s(r["reply"]), "en": s(r.get("en")), "fix": fix, "tip": s(r.get("tip")) if fix else ""}


def _translate(r: Any, _: dict) -> dict:
    r = _obj(r)

    def card(v: Any) -> dict | None:
        return (
            {"text": s(v.get("text")), "level": s(v.get("level"))} if isinstance(v, dict) and s(v.get("text")) else None
        )

    try:
        nat = round(float(r.get("naturalness") or 0))
    except (TypeError, ValueError):
        nat = 0
    written, spoken = card(r.get("written")), card(r.get("spoken"))
    target = bool(r.get("target"))
    _need(target or bool(written or spoken), "no translation")
    corrected = s(r.get("corrected"))
    mistakes = [
        {"wrong": s(m.get("wrong")), "right": s(m.get("right")), "why": s(m.get("why"))}
        for m in r.get("mistakes") or []
        if isinstance(m, dict) and s(m.get("wrong")) != s(m.get("right"))
    ]
    suggestion = s(r.get("suggestion"))
    return {
        "target": target,
        "corrected": corrected,
        "suggestion": suggestion if target and suggestion != corrected else "",
        "mistakes": mistakes if target else [],
        "naturalness": max(0, min(100, nat)),
        "level": s(r.get("level")),
        "fr": s(r.get("fr")),
        "meaningFr": s(r.get("meaningFr")),
        "meaningEn": s(r.get("meaningEn")),
        "written": written,
        "spoken": spoken,
    }


def _meanings(r: Any, _: dict) -> dict[str, dict[str, str]]:
    """{id: {language: meaning}} for the items the model translated."""
    out = {
        s(x.get("id")): {k: s(x.get(k)) for k in ("en", "fr", "de", "it") if s(x.get(k))}
        for x in _list(r)
        if isinstance(x, dict)
    }
    out = {k: v for k, v in out.items() if k and v}
    _need(bool(out), "no meanings")
    return out


def _level_words(r: Any, inp: dict) -> list[dict]:
    out = []
    for x in _entries(r, inp["lang"]):
        x["type"] = x["type"] if x["type"] in ("verb", "adj") else "word"
        out.append(x)
    return out


def _level_idioms(r: Any, inp: dict) -> list[dict]:
    items = []
    for x in _list(r):
        if isinstance(x, dict) and s(x.get("text")):
            e = entry({**x, "word": x["text"], "art": "", "plural": ""}, inp["lang"])
            e["type"] = "pattern" if x.get("type") == "pattern" else "idiom"
            items.append(e)
    _need(bool(items), "no usable entries")
    return items


def _exam_part(r: Any, _: dict) -> dict:
    r = _obj(r)
    qs = r.get("questions")
    _need(isinstance(qs, list) and bool(qs), "missing questions")
    clean = []
    for q in qs:
        _need(isinstance(q, dict) and isinstance(q.get("options"), list) and bool(q["options"]), "bad question")
        try:
            ans = int(q.get("answer"))
        except (TypeError, ValueError):
            raise ValueError("bad answer index") from None
        _need(0 <= ans < len(q["options"]), "answer index out of range")
        clean.append(
            {"q": s(q.get("q")), "options": [str(o) for o in q["options"]], "answer": ans, "why": s(q.get("why"))}
        )
    return {"instructions": s(r.get("instructions")), "text": str(r.get("text") or ""), "questions": clean}


def _exam_writing(r: Any, _: dict) -> dict:
    r = _obj(r)
    tasks = [s(t) for t in r.get("tasks", []) if s(t)] if isinstance(r.get("tasks"), list) else []
    _need(bool(tasks), "missing tasks")
    return {"tasks": tasks}


def _exam_mark(r: Any, _: dict) -> dict:
    r = _obj(r)
    try:
        score = round(float(r.get("score")))
    except (TypeError, ValueError):
        raise ValueError("missing score") from None
    tasks = [
        {"corrected": s(t.get("corrected")), "en": s(t.get("en")), "fr": s(t.get("fr"))}
        for t in (r.get("tasks") or [])
        if isinstance(t, dict)
    ]
    return {"score": max(0, min(100, score)), "tasks": tasks}


def _quiz_items(qs: Any) -> list[dict]:
    clean = []
    for q in qs if isinstance(qs, list) else []:
        if not (isinstance(q, dict) and s(q.get("q")) and isinstance(q.get("options"), list)):
            continue
        options = [s(o) for o in q["options"] if s(o)]
        raw = q.get("answer")
        try:
            ans = int(raw) if isinstance(raw, (int, float, str)) else -1
        except ValueError:
            continue
        if 2 <= len(options) and 0 <= ans < len(options) and len(set(options)) == len(options):
            clean.append({"q": s(q["q"]), "options": options, "answer": ans, "why": s(q.get("why"))})
    return clean


def _theme_quiz(r: Any, _: dict) -> dict:
    r = _obj(r)
    quiz = _quiz_items(r.get("quiz"))
    _need(len(quiz) >= 3, "fewer than 3 usable questions (each needs a q, distinct options and a valid answer index)")
    translate = [
        {"src": s(x.get("src")), "answers": [s(a) for a in x.get("answers", []) if s(a)]}
        for x in r.get("translate") or []
        if isinstance(x, dict) and isinstance(x.get("answers"), list)
    ]
    return {
        "title": s(r.get("title")),
        "intro": s(r.get("intro")),
        "quiz": quiz,
        "translate": [x for x in translate if x["src"] and x["answers"]],
    }


def _check_writing(r: Any, i: dict) -> dict:
    out = _check(r, i)
    return out | {"mine": s(r.get("mine")), "meaningMine": s(r.get("meaningMine"))} if i.get("mine") else out


def _numbered_lines(r: Any, i: dict) -> list[str]:
    """Song lines, by their number: a model that merges or skips one cannot shift every line after it."""
    r = _obj(r)
    got = r.get("lines", r)
    if isinstance(got, list):  # a plain list is only trusted when it has every line
        _need(len(got) == i["count"], f"expected {i['count']} lines, got {len(got)}")
        return [s(x) for x in got]
    _need(isinstance(got, dict), "expected the lines by number")
    out = [s(got.get(str(n + 1))) for n in range(i["count"])]
    _need(sum(1 for x in out if x) * 2 >= i["count"], "most lines are missing")
    return out


def _same_count_texts(r: Any, i: dict) -> list[str]:
    texts = _list(r)
    _need(len(texts) == i["count"], f"expected {i['count']} texts, got {len(texts)}")
    return [str(x) for x in texts]


# ---------------------------------------------------------------- registry

TASKS: dict[str, Task] = {
    t.name: t
    for t in [
        Task("autofill", P.AUTOFILL, lambda r, i: entry(r, i["lang"])),
        Task("suggest_word", P.SUGGEST_WORD, lambda r, i: entry(r, i["lang"])),
        Task("suggest_sentence", P.SUGGEST_SENTENCE, _sentence),
        Task("explain_word", P.EXPLAIN_WORD, lambda r, i: s(_obj(r).get("why"))[:1000]),
        Task("check_sentence", P.CHECK_SENTENCE, _check),
        Task("conjugate_verb", P.CONJUGATE_VERB, _forms),
        Task("adjective_forms", P.ADJECTIVE_FORMS, _forms),
        Task("exercise_generate", P.EXERCISE_GENERATE, _exercise),
        Task("exercise_check", P.EXERCISE_CHECK, _check),
        Task("translate", P.TRANSLATE, _translate),
        Task("level_words", P.LEVEL_WORDS, _level_words),
        Task("level_idioms", P.LEVEL_IDIOMS, _level_idioms),
        Task("buddy_chat", P.BUDDY_CHAT, _chat),
        Task("lookup", P.LOOKUP, lambda r, i: entry(r, i["lang"])),
        Task("key_vocab", P.KEY_VOCAB, lambda r, i: _entries(r, i["lang"], 10)),
        Task("exam_part", P.EXAM_PART, _exam_part),
        Task("exam_writing_tasks", P.EXAM_WRITING_TASKS, _exam_writing),
        Task("exam_mark", P.EXAM_MARK, _exam_mark),
        Task("theme_quiz", P.THEME_QUIZ, _theme_quiz),
        Task("check_writing", P.CHECK_WRITING, _check_writing),
        Task("lesson_in_my_language", P.LESSON_IN_MY_LANGUAGE, _same_count_texts),
        Task("song_translation", P.SONG_TRANSLATION, _numbered_lines),
        Task("translate_sentences", P.TRANSLATE_SENTENCES, _numbered_lines),
        Task("translate_meanings", P.TRANSLATE_MEANINGS, _meanings),
    ]
}
