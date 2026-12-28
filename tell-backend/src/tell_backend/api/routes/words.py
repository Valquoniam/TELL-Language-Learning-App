import time

from fastapi import APIRouter, Depends, Query
from sqlmodel import SQLModel

from ... import crud
from ...schemas.common import LangCode
from ...schemas.word import ReviewIn, WordCreate, WordRead, WordUpdate
from ...services import activity, srs, vocab
from ...services.activity import KNOWN_BOX
from ..deps import CurrentUser, OwnedWord, SessionDep, TimeZone, bind_ai_choice

router = APIRouter(prefix="/words", tags=["words"], dependencies=[Depends(bind_ai_choice)])


@router.get("", response_model=list[WordRead])
def list_words(session: SessionDep, user: CurrentUser, lang: LangCode = "de"):
    vocab.fill_meanings(session, user.id, lang)
    return crud.words.for_lang(session, user.id, lang)


class ChangesOut(SQLModel):
    words: list[WordRead]
    """Entries added or changed since `since`."""
    count: int
    """How many entries the deck has now: fewer locally after merging means some were deleted elsewhere."""
    now: int
    """Pass this as `since` next time."""


@router.get("/changes", response_model=ChangesOut)
def word_changes(session: SessionDep, user: CurrentUser, since: int = Query(ge=0), lang: LangCode = "de"):
    """What changed in the deck since the last sync, so the app doesn't download the whole deck at each start.
    (Entries deleted elsewhere aren't listed: the count tells the app to reload in full.)"""
    vocab.fill_meanings(session, user.id, lang)
    now = int(time.time() * 1000) - 2000  # a little overlap: a write landing during this query is sent again
    changed, count = crud.words.changes(session, user.id, lang, since)
    return ChangesOut(words=[WordRead.model_validate(w) for w in changed], count=count, now=now)


class ExplainedOut(SQLModel):
    updated: int


@router.post("", response_model=WordRead, status_code=201)
def create_word(data: WordCreate, session: SessionDep, user: CurrentUser, tz: TimeZone):
    """Verbs are conjugated and adjectives get their forms automatically. 409 (code "duplicate", with the existing
    entry's id) when the deck already has the word."""
    w = vocab.create_word(session, user.id, data)
    activity.bump(session, user.id, tz, words=1)
    return w


@router.post("/complete-missing", response_model=ExplainedOut)
def complete_missing(session: SessionDep, user: CurrentUser, lang: LangCode = "de"):
    """Fill in what the rules know for every entry that lacks it: verb conjugations, adjective forms (comparison,
    endings, opposite) and breakdowns ("ab + holen → to pick up"). No AI, instant."""
    return ExplainedOut(updated=vocab.complete_missing(session, user.id, lang))


class TranslateMissingIn(SQLModel):
    lang: LangCode = "de"


class TranslatedOut(SQLModel):
    words: list[WordRead]
    left: int  # entries still missing a meaning: the app calls again while it goes down


@router.post("/translate-missing", response_model=TranslatedOut)
def translate_missing(data: TranslateMissingIn, session: SessionDep, user: CurrentUser):
    """Give the entries no list covers their missing meanings (English, French, German, Italian) with the AI, up
    to 120 entries a call. The app calls it by itself after loading a deck that has some."""
    done = vocab.translate_meanings(session, user.id, data.lang)
    left = sum(1 for w in crud.words.for_lang(session, user.id, data.lang) if vocab.missing_meanings(w, data.lang))
    return TranslatedOut(words=[WordRead.model_validate(w) for w in done], left=left)


@router.get("/{word_id}", response_model=WordRead)
def get_word(word: OwnedWord):
    return word


@router.patch("/{word_id}", response_model=WordRead)
def update_word(word: OwnedWord, data: WordUpdate, session: SessionDep):
    return vocab.update_word(session, word, data)


@router.delete("/{word_id}", status_code=204)
def delete_word(word: OwnedWord, session: SessionDep):
    crud.words.delete(session, word)


@router.post("/{word_id}/review", response_model=WordRead)
def review_word(word: OwnedWord, data: ReviewIn, session: SessionDep, user: CurrentUser, tz: TimeZone):
    """Record a flashcard answer, schedule the next review, and count it for today's progress."""
    before = word.box
    srs.review(word, data.knew, data.first_interval_minutes)
    saved = crud.words.save(session, word)
    learned = before < KNOWN_BOX <= saved.box  # just became "known"
    activity.bump(session, user.id, tz, reviews=1, correct=int(data.knew), learned=int(learned))
    return saved


@router.post("/{word_id}/enrich", response_model=WordRead)
def enrich_word(word: OwnedWord, session: SessionDep, force: bool = False):
    """Conjugate a verb that has no conjugation yet; with ?force=true, regenerate a verb's or adjective's forms."""
    return vocab.enrich_word(session, word, force)


@router.post("/{word_id}/explain", response_model=WordRead)
def explain_word(word: OwnedWord, session: SessionDep):
    """Explain why the entry means what it means: by rule if possible, otherwise asks the AI."""
    return vocab.explain_word(session, word)
