"""Lessons from A1 to C2: the hand-written ones of each language, a quiz the AI makes on any theme, the AI's
correction of a writing task, and a lesson put in the learner's own language."""

import json

from fastapi import APIRouter, Depends, HTTPException

from ...data import lessons as data
from ...llm.pipeline import run_task
from ...models import LessonResult
from ...models._base import now_ms
from ...schemas.ai import CheckResult
from ...schemas.common import LangCode, UiLang
from ...schemas.lesson import Lesson, LessonSummary, MyLanguageIn, ThemeQuiz, ThemeQuizIn, WritingIn
from ...schemas.progress import LessonResultIn, LessonResultOut
from ...services import activity, xp
from ...services.vocab import lang_vars, ui_vars
from ..deps import CurrentUser, SessionDep, TimeZone, bind_ai_choice

router = APIRouter(prefix="/lessons", tags=["lessons"])
ai = APIRouter(prefix="/lessons", tags=["lessons"], dependencies=[Depends(bind_ai_choice)])

_ui = ui_vars


@router.get("", response_model=list[LessonSummary])
def list_lessons(lang: LangCode = "de", ui: UiLang = "en"):
    """The lessons of a language, in order: A1 first, with their titles and summaries in the learner's language."""
    return [data.summary(x) | data.in_ui(lang, x, ui) for x in data.lessons(lang)]


@router.get("/{lang}/{n}", response_model=Lesson)
def get_lesson(lang: LangCode, n: int):
    if not (x := data.lesson(lang, n)):
        raise HTTPException(404, "No such lesson")
    return _full(x)


@router.post("/{lang}/{n}/result", response_model=LessonResultOut)
def lesson_result(lang: LangCode, n: int, data_: LessonResultIn, session: SessionDep, user: CurrentUser, tz: TimeZone):
    """A final test taken: the best grade is kept, and the first pass validates the lesson (its XP, once)."""
    if not data.lesson(lang, n):
        raise HTTPException(404, "No such lesson")
    row = session.get(LessonResult, (user.id, lang, n)) or LessonResult(user_id=user.id, lang=lang, lesson_id=n)
    row.best = max(row.best, data_.grade)
    first_pass = not row.passed_at and data_.grade >= xp.LESSON_PASS
    if first_pass:
        row.passed_at = now_ms()
    session.add(row)
    session.commit()
    if first_pass:
        activity.bump(session, user.id, tz, lessons=1)
    return LessonResultOut(best=row.best, passed=bool(row.passed_at), xp=xp.WEIGHTS["lessons"] if first_pass else 0)


def _full(x: dict) -> dict:
    return data.summary(x) | x | {"test": data.test_of(x)}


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
    for q in x["quiz"] + x["test"]:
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
    for q in y["quiz"] + y["test"]:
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
        return _full(x)
    if key not in _translated:
        texts = _texts(x)
        out = run_task(
            "lesson_in_my_language",
            texts=json.dumps(texts, ensure_ascii=False),
            count=len(texts),
            **_ui(data_.lang, data_.ui),
            **lang_vars(data_.lang),
        )
        _translated[key] = _full(_put_back(x, out))
    return _translated[key]
