"""Grammar tables: a reference sheet per topic for each language (articles, possessives, pronouns, prepositions…),
and a sheet put in the learner's language."""

import json

from fastapi import APIRouter, Depends, HTTPException

from ...data import grammar as data
from ...llm.pipeline import run_task
from ...schemas.common import LangCode, UiLang
from ...schemas.lesson import GrammarSheet, MyLanguageIn
from ...services.vocab import lang_vars, ui_vars
from ..deps import CurrentUser, bind_ai_choice

router = APIRouter(prefix="/grammar", tags=["grammar"])
ai = APIRouter(prefix="/grammar", tags=["grammar"], dependencies=[Depends(bind_ai_choice)])

# A sheet put in a learner's language once is kept (the sheets only change with a new version of the app)
_translated: dict[tuple[str, int, str], dict] = {}


@router.get("", response_model=list[GrammarSheet])
def list_sheets(lang: LangCode = "de", ui: UiLang = "en"):
    """Every grammar sheet of a language, whole (they are short), with its title and summary in the learner's
    language."""
    return data.sheets_in(lang, ui)


@ai.post("/in-my-language", response_model=GrammarSheet)
def in_my_language(data_: MyLanguageIn, user: CurrentUser):
    """A sheet with its explanations, table headings and meanings in the learner's language (the forms stay)."""
    if not (x := data.sheet(data_.lang, data_.id)):
        raise HTTPException(404, "No such sheet")
    if data_.ui in ("en", data_.lang):
        return x
    key = (data_.lang, data_.id, data_.ui)
    if key not in _translated:
        texts = data.texts(x)
        out = run_task(
            "lesson_in_my_language",
            texts=json.dumps(texts, ensure_ascii=False),
            count=len(texts),
            **ui_vars(data_.lang, data_.ui),
            **lang_vars(data_.lang),
        )
        _translated[key] = data.put_back(x, out)
    return _translated[key]
