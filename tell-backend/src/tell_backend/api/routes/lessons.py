"""Lessons from A1 to C2: the hand-written ones of each language, a quiz the AI makes on any theme, the AI's
correction of a writing task, and a lesson put in the learner's own language."""

import json

from fastapi import APIRouter, Depends, HTTPException

from ...data import lessons as data
from ...llm.pipeline import run_task
from ...schemas.ai import CheckResult
from ...schemas.common import LangCode
from ...schemas.lesson import Lesson, LessonSummary, MyLanguageIn, ThemeQuiz, ThemeQuizIn, WritingIn
from ...services import activity
from ...services.vocab import lang_vars
from ..deps import CurrentUser, SessionDep, TimeZone, bind_ai_choice

router = APIRouter(prefix="/lessons", tags=["lessons"])
ai = APIRouter(prefix="/lessons", tags=["lessons"], dependencies=[Depends(bind_ai_choice)])

UI_NAME = {"en": "English", "fr": "French", "de": "German", "it": "Italian"}


def _ui(lang: str, ui: str) -> dict:
    """The learner's language for explanations: English when it is the one they learn (French learners)."""
    ui = "en" if ui == lang else ui
    return {"ui_name": UI_NAME[ui], "mine": ui in ("de", "it")}


@router.get("", response_model=list[LessonSummary])
def list_lessons(lang: LangCode = "de"):
    """The lessons of a language, in order: A1 first."""
    return [data.summary(x) for x in data.lessons(lang)]


@router.get("/{lang}/{n}", response_model=Lesson)
def get_lesson(lang: LangCode, n: int):
    if not (x := data.lesson(lang, n)):
        raise HTTPException(404, "No such lesson")
    return data.summary(x) | x


@ai.post("/quiz", response_model=ThemeQuiz)
def theme_quiz(data_: ThemeQuizIn, user: CurrentUser):
    """A short lesson on any theme the learner types: an intro, 8 questions and 4 sentences to translate."""
    return run_task(
        "theme_quiz", lvl=data_.lvl, theme=data_.theme.strip(), **_ui(data_.lang, data_.ui), **lang_vars(data_.lang)
    )


@ai.post("/check-writing", response_model=CheckResult)
def check_writing(data_: WritingIn, session: SessionDep, user: CurrentUser, tz: TimeZone):
    """Correct what the learner wrote for a lesson's writing task."""
    r = run_task(
        "check_writing",
        lvl=data_.lvl,
        task=data_.task.strip(),
        text=data_.text.strip(),
        **_ui(data_.lang, data_.ui),
        **lang_vars(data_.lang),
    )
    activity.bump(session, user.id, tz, written=1)
    return r


# A lesson put in a learner's language once is kept (the lessons only change with a new version of the app)
_translated: dict[tuple[str, int, str], dict] = {}


def _texts(x: dict) -> list[str]:
    """Every text of a lesson that can be in English, in a fixed order (see _put_back)."""
    out = [x["title"], x["summary"]]
    for b in x["body"]:
        out += (
            [b["text"]]
            if b["type"] == "p"
            else b["items"]
            if b["type"] == "list"
            else [c for r in b["rows"] for c in r]
        )
    out += [e["en"] for e in x["examples"]] + [t["src"] for t in x["translate"]]
    for q in x["quiz"]:
        out += [q["q"], *q["options"], q["why"]]
    return out + x["write"]


def _put_back(x: dict, texts: list[str]) -> dict:
    it = iter(texts)
    y = json.loads(json.dumps(x))  # a deep copy
    y["title"], y["summary"] = next(it), next(it)
    for b in y["body"]:
        if b["type"] == "p":
            b["text"] = next(it)
        elif b["type"] == "list":
            b["items"] = [next(it) for _ in b["items"]]
        else:
            b["rows"] = [[next(it) for _ in r] for r in b["rows"]]
    for e in y["examples"]:
        e["en"] = next(it)
    for t in y["translate"]:
        t["src"] = next(it)
    for q in y["quiz"]:
        q["q"], q["options"], q["why"] = next(it), [next(it) for _ in q["options"]], next(it)
    y["write"] = [next(it) for _ in y["write"]]
    return y


@ai.post("/in-my-language", response_model=Lesson)
def in_my_language(data_: MyLanguageIn, user: CurrentUser):
    """The lesson with its explanations, meanings and questions in the learner's language (the language learned
    stays as it is). English learners already have it."""
    if not (x := data.lesson(data_.lang, data_.id)):
        raise HTTPException(404, "No such lesson")
    key = (data_.lang, data_.id, data_.ui)
    if data_.ui == "en" or data_.ui == data_.lang:
        return data.summary(x) | x
    if key not in _translated:
        texts = _texts(x)
        out = run_task(
            "lesson_in_my_language",
            texts=json.dumps(texts, ensure_ascii=False),
            count=len(texts),
            **_ui(data_.lang, data_.ui),
            **lang_vars(data_.lang),
        )
        _translated[key] = data.summary(x) | _put_back(x, out)
    return _translated[key]
