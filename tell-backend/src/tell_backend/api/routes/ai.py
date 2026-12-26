"""AI helpers: auto-fill, suggestions, corrections, translation exercises and the translator.

They don't store anything, but they need a signed-in user so strangers can't use your model.
"""

import random

from fastapi import APIRouter, Depends, HTTPException

from ... import crud
from ...data import determiners
from ...data.languages import split_article
from ...data.seed import starters
from ...llm.pipeline import run_task
from ...schemas.ai import (
    AutofillIn,
    ChatIn,
    ChatOut,
    CheckResult,
    CheckSentenceIn,
    Entry,
    ExerciseCheckIn,
    ExerciseIn,
    ExerciseOut,
    LookupIn,
    SentenceOut,
    SentenceTranslationsIn,
    SentenceTranslationsOut,
    SuggestSentenceIn,
    SuggestWordIn,
    TranslateIn,
    TranslateOut,
)
from ...services import activity, grammar_de, known_de, sentences
from ...services.explain_de import explain
from ...services.vocab import lang_vars, ui_vars
from ..deps import CurrentUser, SessionDep, TimeZone, bind_ai_choice

router = APIRouter(prefix="/ai", tags=["ai"], dependencies=[Depends(bind_ai_choice)])

KIND_LABEL = {"idiom": "idiom", "pattern": "construction", "adj": "adjective"}
SUGGEST_KIND = {
    "word": "word (a useful noun, verb or adjective)",
    "verb": "verb",
    "adj": "adjective",
    "idiom": "idiom",
    "pattern": "sentence construction (such as a correlative conjunction or connector)",
}
EXERCISE_GUIDE = {
    "A1": "8–12 words, present tense, everyday vocabulary, yet a full sentence with concrete details (who, when, where)",
    "A2": "10–16 words, may use the perfect tense, modal verbs, weil/dass-type clauses",
    "B1": "14–20 words with a subordinate clause, connectors and mixed tenses",
    "B2": "18–26 words with two clauses, e.g. passive, relative clause or conditional",
    "C1": "20–30 words, nuanced and sophisticated, with idiomatic phrasing and complex syntax",
}
SOURCE = {"fr": "French", "en": "English", "de": "German", "it": "Italian"}


def _label(art: str, word: str) -> str:
    return f"{art} {word}" if art else word


def _facts(lang: str, text: str) -> str:
    """Genders and Perfekt auxiliaries of the words in a German text, from the starter list: handed to the prompts
    that judge the learner's German (small models get them wrong otherwise: "ich habe … gefahren" accepted)."""
    return known_de.facts(text) if lang == "de" else ""


@router.post("/autofill", response_model=Entry)
def autofill(data: AutofillIn):
    """Turn a French, English or target-language word into a full entry. A German word of the starter list gets its
    checked entry at once (no AI: right article, type and meaning)."""
    if data.lang == "de" and (e := known_de.known(data.text)):
        return e
    return run_task("autofill", text=data.text.strip(), **lang_vars(data.lang))


def _taken(words: list[str], lang: str) -> set[str]:
    """The deck's words, lowercased and without an article saved in the word ("der Horizont")."""
    return {split_article(lang, w)[1].lower() for w in words}


def _fresh_starter(lang: str, type_: str, lvl: str, taken: set[str]) -> dict | None:
    """A starter entry of that level and type that isn't in the deck yet: checked by hand, and no AI call."""
    kinds = ("word", "verb", "adj") if type_ == "word" else (type_,)
    pool = [
        e
        for e in starters(lang)
        if e["type"] in kinds and (not lvl or e["lvl"] == lvl) and e["word"].lower() not in taken
    ]
    if not pool:
        return None
    e = random.choice(pool)
    why = explain(e["word"], e["type"], e["art"], e["en"]) if lang == "de" else ""
    return {k: e.get(k, "") for k in ("type", "word", "art", "plural", "lvl", "en", "fr", "de", "it", "note")} | {
        "why": why or "",
        "sentences": [x for x in e.get("sents", "").split("\n") if x.strip()],
    }


@router.post("/suggest-word", response_model=Entry)
def suggest_word(data: SuggestWordIn, session: SessionDep, user: CurrentUser):
    """Propose a useful entry that isn't in the deck yet: a starter word first, else one from the AI (checked
    against the whole deck, asked again if it is already there)."""
    deck = [w.word for w in crud.words.for_lang(session, user.id, data.lang)]
    taken = _taken(deck + data.avoid, data.lang)
    if r := _fresh_starter(data.lang, data.type, data.lvl, taken):
        return r
    avoid = deck[-200:] + data.avoid[-50:]
    for _ in range(3):
        r = run_task(
            "suggest_word",
            kind=SUGGEST_KIND[data.type],
            lvl=data.lvl,
            avoid=", ".join(avoid),
            **lang_vars(data.lang),
        )
        if r["word"].lower() not in taken:
            break
        avoid.append(r["word"])  # already in the deck: ask again, naming it
    else:
        raise HTTPException(409, "No new word found this time: try again, or another level or type")
    # The type is the one of what was suggested (a verb is a verb, whatever was picked in the form). Only a phrase
    # the model labelled a plain "word" while an idiom or construction was asked for keeps the requested type.
    if data.type in ("idiom", "pattern") and r["type"] == "word" and not r["art"]:
        r["type"] = data.type
    if data.lvl:
        r["lvl"] = data.lvl
    return r


@router.post("/suggest-sentence", response_model=SentenceOut)
def suggest_sentence(data: SuggestSentenceIn):
    meaning = " / ".join(x for x in (data.en.strip(), data.fr.strip()) if x)
    sentence = run_task(
        "suggest_sentence",
        kind={"pattern": "construction", "idiom": "idiom"}.get(data.type, "word"),
        label=_label(data.art, data.word),
        meaning=meaning,
        lvl=data.lvl,
        existing=" | ".join(x for x in data.existing if x.strip()),
        **lang_vars(data.lang),
    )
    return SentenceOut(sentence=sentence)


@router.post("/check-sentence", response_model=CheckResult)
def check_sentence(data: CheckSentenceIn, session: SessionDep, user: CurrentUser, tz: TimeZone):
    """Check a sentence the learner wrote with a given entry: right, or the sentence as it would be written (the app
    shows what that means). German: rule-sure mistakes (word missing, haben/sein) are added to the AI's verdict."""
    r = run_task(
        "check_sentence",
        kind=KIND_LABEL.get(data.type, "word"),
        label=_label(data.art, data.word),
        meaning=" / ".join(x for x in (data.en.strip(), data.fr.strip()) if x),
        lvl=data.lvl,
        text=data.text.strip(),
        facts=_facts(data.lang, data.text),
        **lang_vars(data.lang),
    )
    activity.bump(session, user.id, tz, written=1)
    return _with_rules(r, data.lang, data.text.strip(), data.word)


def _with_rules(r: dict, lang: str, text: str, word: str = "") -> dict:
    """The AI's verdict, overruled by the mistakes the rules are sure of (grammar_de)."""
    found = grammar_de.check(text, word) if lang == "de" else []
    if not word:
        found = [f for f in found if "corrected" in f]  # Practice: no word to use, only the haben/sein rule
    if not found:
        return r
    corrected = next((f["corrected"] for f in found if "corrected" in f), "")
    explain = [r["en"], r["fr"]] if not r["ok"] else ["", ""]  # "The sentence is correct…" would contradict
    return r | {
        "ok": False,
        "corrected": corrected or (r["corrected"] if not r["ok"] else text),
        "en": " ".join(x for x in [*(f["en"] for f in found), explain[0]] if x),
        "fr": " ".join(x for x in [*(f["fr"] for f in found), explain[1]] if x),
    }


def _source(lang: str, source: str) -> str:
    """Never from the language being learned (a French sentence into French makes no sense): English then."""
    return "en" if lang == source else source


@router.post("/exercise", response_model=ExerciseOut)
def exercise(data: ExerciseIn, session: SessionDep, user: CurrentUser):
    """A French or English sentence to translate, using some of the learner's own words."""
    pool = [w.word for w in crud.words.for_lang(session, user.id, data.lang) if not data.lvl or w.lvl == data.lvl]
    return run_task(
        "exercise_generate",
        source=SOURCE[_source(data.lang, data.source)],
        lvl=data.lvl,
        theme=data.theme.strip(),
        guide=EXERCISE_GUIDE.get(data.lvl, EXERCISE_GUIDE["B1"]),
        vocab=", ".join(random.sample(pool, min(4, len(pool)))),
        history=" | ".join(data.history[-10:]),
        **lang_vars(data.lang),
    )


@router.post("/exercise/check", response_model=CheckResult)
def exercise_check(data: ExerciseCheckIn, session: SessionDep, user: CurrentUser, tz: TimeZone):
    r = run_task(
        "exercise_check",
        source=SOURCE[_source(data.lang, data.source)],
        lvl=data.lvl,
        src=data.src,
        reference=data.reference,
        text=data.text.strip(),
        facts=_facts(data.lang, data.text),
        **lang_vars(data.lang),
    )
    activity.bump(session, user.id, tz, practiced=1)
    return _with_rules(r, data.lang, data.text.strip())


@router.post("/translate", response_model=TranslateOut)
def translate(data: TranslateIn):
    """Translate French/English, or correct and score a sentence in the language being learned."""
    return run_task("translate", text=data.text.strip(), **lang_vars(data.lang), **ui_vars(data.lang, data.ui))


# How the buddy talks at each level
TALK_GUIDE = {
    "A1": "very simple, common words, the present tense, short main clauses, speak slowly and clearly",
    "A2": "simple everyday words, present and perfect tense, short sentences joined with simple connectors (and, but, because)",
    "B1": "everyday language with some subordinate clauses, past tenses and the odd common idiom",
    "B2": "natural, fluent speech with varied vocabulary, idioms and complex sentences",
    "C1": "rich, idiomatic, native-like speech, as you would talk with a friend",
}
BUDDY_NAME = {
    "de": "Lena", "es": "Lucía", "it": "Giulia", "pt": "Inês", "sv": "Astrid", "nl": "Sanne", "fr": "Camille",
    "ru": "Катя", "sw": "Neema",
}  # fmt: skip


@router.post("/chat", response_model=ChatOut)
def chat(data: ChatIn, session: SessionDep, user: CurrentUser, tz: TimeZone):
    """The talking buddy's next message. With no messages, the buddy opens the conversation. The conversation is
    kept by the app and sent each time (the last 20 messages); nothing is stored here."""
    msgs = data.messages[-20:]
    name = BUDDY_NAME.get(data.lang, "Alex")
    history = "\n".join(f"{'Learner' if m.role == 'me' else name}: {m.text.strip()}" for m in msgs)
    last = msgs[-1].text.strip() if msgs and msgs[-1].role == "me" else ""
    r = run_task(
        "buddy_chat",
        name=name,
        lvl=data.lvl,
        guide=TALK_GUIDE[data.lvl],
        topic=data.topic.strip(),
        history=history,
        last=last,
        facts=_facts(data.lang, last),
        **lang_vars(data.lang),
    )
    if last:
        activity.bump(session, user.id, tz, talked=1)
    return r


@router.post("/lookup", response_model=Entry)
def lookup(data: LookupIn):
    """Explain one word the learner tapped in a song or a conversation, in base form. German forms of starter words
    are found without the AI (ging → gehen, Freunden → der Freund)."""
    if d := _determiner(data.lang, data.word, data.line):
        return determiners.as_entry(d)
    if data.lang == "de" and (e := known_de.base_form(data.word)):
        return e
    r = run_task("lookup", word=data.word, line=data.line, **lang_vars(data.lang))
    # The AI found a possessive or demonstrative: the starter entry, which has all its forms (zijn → zijn (bezittelijk))
    if r["type"] == "word" and not r["art"] and (d := determiners.find(data.lang, r["word"])):
        return determiners.as_entry(d, (r.get("sentences") or [""])[0])
    return r


def _determiner(lang: str, word: str, line: str) -> dict | None:
    """A tapped form of a determiner, when it surely is one: meinen → mein before a noun (not in "Was meinen Sie?"),
    mie → mio. A word spelled like another starter (Dutch zijn, to be) is left to the AI, which sees the context."""
    d = determiners.find(lang, word)
    if not d:
        return None
    if lang == "de":
        return d if determiners.before_noun(word, line) else None
    if " (" in d["word"] or any(e["word"].lower() == word.lower() and e["word"] != d["word"] for e in starters(lang)):
        return None
    return d


@router.post("/sentence-translations", response_model=SentenceTranslationsOut)
def sentence_translations(data: SentenceTranslationsIn, session: SessionDep):
    """Example sentences translated into the app's language, to show under them on the cards: kept for everyone once
    made (services/sentences.py), so most come back at once."""
    target = sentences.target_for(data.lang, data.ui)
    done = sentences.translate(session, data.lang, target, data.sentences)
    out = {s: tr for s in data.sentences if (tr := done.get(sentences.norm(s))) and tr != sentences.norm(s)}
    return SentenceTranslationsOut(target=target, translations=out)
