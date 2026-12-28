"""Goethe-style mock exams (German only)."""

from fastapi import APIRouter, Depends, HTTPException

from ... import crud
from ...data.exams import EXAMS, public_spec
from ...llm.pipeline import run_task
from ...schemas.common import ExamModule, Level
from ...schemas.exam import (
    ExamMarkIn,
    ExamMarkOut,
    ExamPartIn,
    ExamPartOut,
    ExamWritingOut,
    ScoreIn,
    ScoreRead,
)
from ...services import activity
from ..deps import CurrentUser, SessionDep, TimeZone, bind_ai_choice

router = APIRouter(prefix="/exams", tags=["exams"], dependencies=[Depends(bind_ai_choice)])


@router.get("/spec")
def spec():
    """Layout of every exam: minutes, parts, questions per part, plays allowed, pass mark."""
    return public_spec()


@router.post("/part", response_model=ExamPartOut | ExamWritingOut)
def part(data: ExamPartIn):
    """Generate one reading/listening part, or all the writing tasks of a Schreiben module."""
    _, parts = EXAMS[data.level][data.module]
    if data.module == "Schreiben":
        tasks = " ".join(f"{k + 1}. {t}" for k, t in enumerate(parts))
        return run_task("exam_writing_tasks", level=data.level, tasks=tasks)
    if data.index >= len(parts):
        raise HTTPException(404, "No such part")
    n, task = parts[data.index][0], parts[data.index][1]
    return run_task(
        "exam_part",
        level=data.level,
        module=data.module,
        index=data.index + 1,
        n=n,
        task=task,
        listening=data.module == "Hören",
    )


@router.post("/mark", response_model=ExamMarkOut)
def mark(data: ExamMarkIn):
    """Mark a Schreiben module."""
    pairs = [
        {"task": t, "answer": data.answers[k].strip() if k < len(data.answers) else ""}
        for k, t in enumerate(data.tasks)
    ]
    return run_task("exam_mark", level=data.level, pairs=pairs)


@router.get("/scores", response_model=list[ScoreRead])
def list_scores(session: SessionDep, user: CurrentUser):
    return crud.exam_score.list_for_user(session, user.id)


@router.put("/scores/{level}/{module}", response_model=ScoreRead)
def record_score(level: Level, module: ExamModule, data: ScoreIn, session: SessionDep, user: CurrentUser, tz: TimeZone):
    """Record a result; the best one is kept. The first result of a level's module counts for XP."""
    first = crud.exam_score.get(session, user.id, level, module) is None
    row = crud.exam_score.record(session, user.id, level, module, data.score)
    if first:
        activity.bump(session, user.id, tz, exams=1)
    return row


@router.delete("/scores/{level}/{module}", status_code=204)
def delete_score(level: Level, module: ExamModule, session: SessionDep, user: CurrentUser):
    row = crud.exam_score.get(session, user.id, level, module)
    if row is None:
        raise HTTPException(404, "No score for this exam")
    crud.exam_score.delete(session, row)
