from sqlmodel import Field, SQLModel

from .common import ExamModule, Level


class ExamPartIn(SQLModel):
    level: Level
    module: ExamModule
    index: int = Field(default=0, ge=0)


class ExamQuestion(SQLModel):
    q: str
    options: list[str]
    answer: int
    why: str


class ExamPartOut(SQLModel):
    """A reading or listening part."""

    instructions: str
    text: str
    questions: list[ExamQuestion]


class ExamWritingOut(SQLModel):
    """All the writing tasks of a Schreiben module."""

    tasks: list[str]


class ExamMarkIn(SQLModel):
    level: Level
    tasks: list[str]
    answers: list[str]


class MarkedTask(SQLModel):
    corrected: str
    en: str
    fr: str


class ExamMarkOut(SQLModel):
    score: int
    tasks: list[MarkedTask]


class ScoreIn(SQLModel):
    score: int = Field(ge=0, le=100)


class ScoreRead(SQLModel):
    level: Level
    module: ExamModule
    best: int
