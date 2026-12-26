"""Rules for vocabulary entries: cleaning input and filling in verb conjugations / adjective forms."""

import logging
from typing import Any

from sqlmodel import Session, or_, select

from .. import crud
from ..data import determiners
from ..data.languages import LANGS, VERB_TENSES, clean_article, lang_name
from ..data.seed import starters
from ..llm.pipeline import LLMTaskError, run_task
from ..models import Word
from ..schemas.word import WordCreate, WordUpdate
from .adjectives_de import adjective_forms
from .conjugate_de import conjugate_from_parts, conjugate_known, with_participle
from .explain_de import explain

log = logging.getLogger(__name__)
HAS_FORMS = ("verb", "adj")
MANUAL_FORMS = ("conj", "pp", "aux")


class DuplicateWordError(Exception):
    """The deck already has this word (same spelling and article): the client can open that entry instead."""

    def __init__(self, existing: Word):
        super().__init__(f"“{existing.word}” is already in your deck")
        self.existing = existing


UI_NAME = {"en": "English", "fr": "French", "de": "German", "it": "Italian"}


def ui_vars(lang: str, ui: str) -> dict[str, Any]:
    """The learner's language for explanations: English when it is the one they learn (French learners)."""
    ui = "en" if ui == lang else ui
    return {"ui_name": UI_NAME[ui], "mine": ui in ("de", "it")}


def lang_vars(lang: str) -> dict[str, Any]:
    """Variables every prompt can use."""
    # The learner writes in French or English; someone learning French writes in English
    tags = LANGS[lang].get("tags")
    return {
        "lang": lang,
        "N": lang_name(lang),
        "is_de": lang == "de",
        "is_fr": lang == "fr",
        "is_ru": lang == "ru",
        "is_sw": lang == "sw",
        # What goes in "art": Russian has no articles, its nouns get their gender; Swahili ones their noun class
        "art_hint": _SW_CLASS
        if lang == "sw"
        else "the gender of a noun: m, f or n (pl for a plural-only noun; no article); empty otherwise"
        if tags
        else "definite article if it is a noun, otherwise empty",
    }


_SW_CLASS = (
    "the noun class of a noun, by its singular-plural prefixes: m-wa (mtu, watu), m-mi (mti, miti), ji-ma (jicho, macho;"
    " also gari, magari), ki-vi (kitabu, vitabu), n (nyumba, nyumba), u (ukuta, kuta; uhuru), ku (kusoma as a noun) or"
    " pa (mahali); no article; empty otherwise"
)


def _clean(values: dict[str, Any], lang: str, type_: str) -> dict[str, Any]:
    values = {k: v.strip() if isinstance(v, str) else v for k, v in values.items()}
    if type_ != "word":  # only nouns have an article and a plural
        values["art"] = values["plural"] = ""
    elif "art" in values:
        values["art"] = clean_article(lang, values["art"])
    return values


def rule_forms(w: Word) -> dict[str, Any] | None:
    """The forms the German rules give without a model: a known verb's tenses, any adjective's comparison,
    endings and (when listed) opposite. None when the rules can't help."""
    if w.lang != "de":
        return None
    if w.type == "verb":
        k = conjugate_known(w.word)
        return {"conj": k["tenses"], "pp": k["pp"], "aux": k["aux"]} if k else None
    if w.type == "adj":
        groups = adjective_forms(w.word)
        return {"conj": groups, "pp": "", "aux": ""} if groups else None
    return None


def _has_opposite(groups: list[dict] | None) -> bool:
    return any(g.get("name", "").lower() == "gegenteil" and g.get("forms") for g in groups or [])


def apply_forms(w: Word) -> None:
    """Fill in a verb's conjugation or an adjective's forms (and any missing meaning or example).

    German starter verbs and German adjectives get their forms by rule (exact, instant); the model is only asked for
    the others, for an adjective's opposite the rules don't know, or for a meaning or example that is still missing.
    """
    known = rule_forms(w)
    if known:
        w.conj, w.pp, w.aux = known["conj"], known["pp"], known["aux"]
        complete = w.type == "verb" or _has_opposite(w.conj)
        if complete and w.en and w.fr and w.sents.strip():
            return
    task = "adjective_forms" if w.type == "adj" else "conjugate_verb"
    try:
        r = run_task(task, word=w.word, tenses=VERB_TENSES[w.lang], **lang_vars(w.lang))
    except LLMTaskError:
        if known:  # the forms are there; the rest can be added later
            return
        raise
    if not known:
        w.conj = r["tenses"]
        w.pp, w.aux = r["pp"], r["aux"]
        # German verb the rules don't know: keep only the model's principal parts, the rules write the tables
        if w.lang == "de" and w.type == "verb" and (built := conjugate_from_parts(w.word, w.conj, w.pp, w.aux)):
            w.conj, w.pp, w.aux = built["tenses"], built["pp"], built["aux"]
    elif w.type == "adj" and not _has_opposite(w.conj):
        w.conj = [*(w.conj or []), *(g for g in r["tenses"] if _has_opposite([g]))]
    w.en = w.en or r["en"]
    w.fr = w.fr or r["fr"]
    if not w.sents.strip() and r["sentences"]:
        w.sents = "\n".join(r["sentences"])


def _manual(values: dict[str, Any]) -> dict[str, Any]:
    """The forms the learner typed in themselves."""
    return {k: values[k] for k in MANUAL_FORMS if values.get(k) not in (None, "")}


def _forms_if_needed(w: Word, changed: bool, manual: dict[str, Any]) -> None:
    if w.type not in HAS_FORMS:
        w.conj, w.pp, w.aux = None, "", ""
        return
    if "conj" not in manual and (changed or not w.conj):
        try:
            apply_forms(w)
        except LLMTaskError as e:  # save the entry anyway; forms can be added later
            log.warning("could not add forms for %s: %s", w.word, e)
    # What the learner typed wins over what was generated
    for k, v in manual.items():
        setattr(w, k, v.strip() if isinstance(v, str) else v)
    if w.lang == "de" and w.type == "verb" and w.conj and "conj" not in manual and {"pp", "aux"} & manual.keys():
        w.conj = with_participle(w.word, w.conj, w.pp, w.aux)


def rule_why(w: Word) -> str:
    """The breakdown the rules can give (German only), without a model."""
    return explain(w.word, w.type, w.art, w.en) if w.lang == "de" else ""


def _same_word(session: Session, w: Word) -> None:
    same = crud.words.find_same(session, w.user_id, w.lang, w.word, w.art)
    if same and same.id != w.id:
        raise DuplicateWordError(same)


def determiner_forms(w: Word) -> list | None:
    """The forms of a possessive or demonstrative that has none (mein, dieser, mio…), from the starter list."""
    if w.type != "word" or w.art or w.conj:
        return None
    e = determiners.by_word(w.lang, w.word)
    return e["conj"] if e else None


def create_word(session: Session, user_id: str, data: WordCreate) -> Word:
    values = _clean(data.model_dump(), data.lang, data.type)
    w = crud.words.build(user_id, values)
    _same_word(session, w)  # before the (slow) forms
    w.why = w.why or rule_why(w)
    _forms_if_needed(w, changed=True, manual=_manual(values))
    if forms := determiner_forms(w):
        w.conj = forms
    return crud.words.save(session, w)


def update_word(session: Session, w: Word, data: WordUpdate) -> Word:
    patch = data.model_dump(exclude_unset=True)
    new_type = patch.get("type", w.type)
    changed = patch.get("word", w.word).strip() != w.word or new_type != w.type
    values = _clean(patch, w.lang, new_type)
    w.sqlmodel_update(values)
    if new_type != "word":
        w.art = w.plural = ""
    if changed or "art" in values:
        _same_word(session, w)
    if changed and "why" not in values:  # a new word: its old breakdown no longer applies
        w.why = rule_why(w)
    _forms_if_needed(w, changed, manual=_manual(values))
    return crud.words.save(session, w)


def needs_forms(w: Word) -> bool:
    """A verb without its conjugation, or an adjective without its forms."""
    return (w.type == "verb" and not (w.conj and w.pp)) or (w.type == "adj" and not w.conj)


def enrich_word(session: Session, w: Word, force: bool = False) -> Word:
    """Add the forms of a verb or adjective that has none yet (done when its card is first flipped).

    force=True regenerates the forms of any verb or adjective (e.g. to get the full set of tenses on an old entry).
    """
    if (force and w.type in HAS_FORMS) or needs_forms(w):
        apply_forms(w)
        w = crud.words.save(session, w)
    return w


def explain_word(session: Session, w: Word) -> Word:
    """Fill in why an entry means what it means: by rule when its parts are known, otherwise from the model."""
    why = rule_why(w)
    if not why:
        why = run_task(
            "explain_word",
            word=w.word,
            kind=w.type if w.type != "word" else "noun" if w.art else "word",
            meaning=w.en,
            **lang_vars(w.lang),
        )
    w.why = why
    return crud.words.save(session, w)


def complete_missing(session: Session, user_id: str, lang: str) -> int:
    """Fill in, by rule only (no model calls), what entries lack: a verb's conjugation, an adjective's forms, a
    breakdown. Returns how many entries changed."""
    changed = 0
    for w in crud.words.for_lang(session, user_id, lang):
        before = (w.conj, w.why)
        if needs_forms(w) and (known := rule_forms(w)):
            w.conj, w.pp, w.aux = known["conj"], known["pp"] or w.pp, known["aux"] or w.aux
        if forms := determiner_forms(w):
            w.conj = forms
        w.why = w.why or rule_why(w)
        if (w.conj, w.why) != before:
            session.add(w)
            changed += 1
    session.commit()
    return changed


MEANINGS = ("en", "fr", "de", "it")


def fill_meanings(session: Session, user_id: str, lang: str) -> int:
    """Give entries the translations the starter list has and they lack (entries added before the list had German
    and Italian, or made by the AI with fewer languages). Instant, no AI; run on each deck load, so it only finds
    work once. Returns how many entries changed (their updated_at moves, so the app's next sync picks them up)."""
    cols = [k for k in MEANINGS if k != lang]  # a German entry has no German meaning
    empty = or_(*(getattr(Word, k) == "" for k in cols))
    missing = session.exec(select(Word).where(Word.user_id == user_id, Word.lang == lang, empty)).all()
    if not missing:
        return 0
    known = {x["word"].lower(): x for x in starters(lang)}
    changed = 0
    for w in missing:
        ref = known.get(w.word.lower())
        fill = {k: ref[k] for k in cols if ref and not getattr(w, k) and ref.get(k)}
        if fill:
            for k, v in fill.items():
                setattr(w, k, v)
            session.add(w)
            changed += 1
    if changed:
        session.commit()
    return changed


def missing_meanings(w: Word, lang: str) -> list[str]:
    """The app languages an entry has no meaning in yet (never its own language)."""
    return [k for k in MEANINGS if k != lang and not getattr(w, k).strip()]


def translate_meanings(session: Session, user_id: str, lang: str, limit: int = 120) -> list[Word]:
    """Have the AI give the entries no list covers (the learner's own, older AI ones) their missing meanings in the
    four app languages. Batches of 40, at most `limit` entries per call (the app calls again while some are left).
    Returns the entries that changed."""
    todo = [w for w in crud.words.for_lang(session, user_id, lang) if missing_meanings(w, lang) and (w.en or w.fr)]
    done: list[Word] = []
    for i in range(0, min(len(todo), limit), 40):
        batch = todo[i : i + 40]
        items = " ".join(
            f"{n}|{w.word}|{(w.en or w.fr).replace('|', '/')}|{','.join(missing_meanings(w, lang))}"
            for n, w in enumerate(batch)
        )
        got = run_task("translate_meanings", items=items, **lang_vars(lang))
        for n, w in enumerate(batch):
            row = got.get(str(n)) or {}
            fill = {k: row[k][:200] for k in missing_meanings(w, lang) if row.get(k)}
            if fill:
                for k, v in fill.items():
                    setattr(w, k, v)
                session.add(w)
                done.append(w)
        session.commit()
    for w in done:
        session.refresh(w)
    return done
