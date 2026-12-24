import hashlib
import json
from functools import cache

from fastapi import APIRouter, Depends, Request, Response

from ... import crud
from ...data.languages import LANGS
from ...data.seed import starters
from ...llm.pipeline import run_task
from ...schemas.ai import LangIn
from ...schemas.common import LangCode, Level
from ...schemas.word import WordRead
from ...services.adjectives_de import adjective_forms
from ...services.conjugate_de import conjugate_known
from ...services.explain_de import explain
from ...services.vocab import lang_vars
from ..deps import CurrentUser, SessionDep, bind_ai_choice

router = APIRouter(prefix="/levels", tags=["levels"], dependencies=[Depends(bind_ai_choice)])


def _as_entries(items: list[dict], lvl: str, lang: str) -> list[dict]:
    out = []
    for e in items:
        entry = {
            "type": e["type"],
            "lvl": lvl,
            "art": e["art"],
            "word": e["word"],
            "plural": e["plural"],
            "en": e["en"],
            "fr": e["fr"],
            "de": e.get("de", ""),
            "it": e.get("it", ""),
            "note": e["note"],
            "why": e.get("why") or (explain(e["word"], e["type"], e["art"], e["en"]) if lang == "de" else ""),
            "sents": e.get("sents") or "\n".join(e.get("sentences", [])),
        }
        # German verbs the conjugator knows, and German adjectives, come with their forms right away (no model call),
        # and so do the determiners (mein, dieser, mio…: their forms are in the starter list)
        known = conjugate_known(e["word"]) if lang == "de" and e["type"] == "verb" else None
        if e.get("conj"):
            entry["conj"] = e["conj"]
        elif known:
            entry |= {"conj": known["tenses"], "pp": known["pp"], "aux": known["aux"]}
        elif lang == "de" and e["type"] == "adj" and (groups := adjective_forms(e["word"])):
            entry["conj"] = groups
        out.append(entry)
    return out


@cache
def _starters_json(lang: str) -> tuple[bytes, str]:
    body = json.dumps(starters(lang), ensure_ascii=False, separators=(",", ":")).encode()
    return body, '"' + hashlib.sha1(body).hexdigest()[:16] + '"'


@router.get("/starters")
def list_starters(request: Request, lang: LangCode = "de"):
    """The built-in starter list of a language (from A1 to C1). It only changes with a new version of the app, so the browser
    keeps it a day and then just checks it is still the same (ETag → 304, no body)."""
    body, etag = _starters_json(lang)
    headers = {"ETag": etag, "Cache-Control": "public, max-age=86400"}
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers=headers)
    return Response(body, media_type="application/json", headers=headers)


@router.post("/{lvl}/starters", response_model=list[WordRead], status_code=201)
def add_starters(lvl: Level, data: LangIn, session: SessionDep, user: CurrentUser):
    """Add this level's starters to the deck. Returns the entries actually added."""
    items = [s for s in starters(data.lang) if s["lvl"] == lvl]
    return crud.words.add_new(session, user.id, data.lang, _as_entries(items, lvl, data.lang))


@router.post("/{lvl}/generate-words", response_model=list[WordRead], status_code=201)
def generate_words(lvl: Level, data: LangIn, session: SessionDep, user: CurrentUser):
    deck = crud.words.for_lang(session, user.id, data.lang)
    have = [w.word for w in deck if w.lvl == lvl][-150:]
    items = run_task(
        "level_words", lvl=lvl, have=", ".join(have), arts=", ".join(LANGS[data.lang]["arts"]), **lang_vars(data.lang)
    )
    return crud.words.add_new(session, user.id, data.lang, _as_entries(items, lvl, data.lang))


@router.post("/{lvl}/generate-idioms", response_model=list[WordRead], status_code=201)
def generate_idioms(lvl: Level, data: LangIn, session: SessionDep, user: CurrentUser):
    deck = crud.words.for_lang(session, user.id, data.lang)
    have = [w.word for w in deck if w.lvl == lvl and w.type in ("idiom", "pattern")][-100:]
    items = run_task("level_idioms", lvl=lvl, have="; ".join(have), **lang_vars(data.lang))
    return crud.words.add_new(session, user.id, data.lang, _as_entries(items, lvl, data.lang))
