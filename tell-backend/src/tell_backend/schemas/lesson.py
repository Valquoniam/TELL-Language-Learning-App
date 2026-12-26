"""Lessons: the hand-written ones (data/lessons) and the quizzes the AI makes on a theme."""

from typing import Literal

from pydantic import Field
from sqlmodel import SQLModel

from .common import LangCode, UiLang

LessonLevel = Literal["A1", "A2", "B1", "B2", "C1", "C2"]


class LessonSummary(SQLModel):
    id: int
    lvl: LessonLevel
    title: str
    summary: str
    exercises: int
    tested: int = 0  # questions in its final test


class Block(SQLModel):
    """A paragraph (text), a bullet list (items) or a table (rows, the first one its header)."""

    type: Literal["p", "list", "table"]
    text: str = ""
    items: list[str] = []
    rows: list[list[str]] = []


class Example(SQLModel):
    text: str  # in the language learned
    en: str  # what it means


class TranslateItem(SQLModel):
    src: str  # the sentence to translate (English, or the learner's language)
    answers: list[str]  # accepted translations, the first one shown as the answer


class QuizItem(SQLModel):
    q: str
    options: list[str]  # empty for a typed answer (test questions only)
    answer: int  # index of the right option
    why: str = ""
    answers: list[str] = []  # the accepted typed answers, when there are no options


class Lesson(LessonSummary):
    body: list[Block]
    examples: list[Example]
    translate: list[TranslateItem]
    quiz: list[QuizItem]
    write: list[str]
    test: list[QuizItem] = []  # the final test: graded out of 20


class ThemeQuizIn(SQLModel):
    lang: LangCode
    lvl: LessonLevel = "A2"
    theme: str = Field(min_length=2, max_length=200)
    ui: UiLang = "en"


class ThemeQuiz(SQLModel):
    title: str
    intro: str
    quiz: list[QuizItem]
    translate: list[TranslateItem]


class WritingIn(SQLModel):
    lang: LangCode
    lvl: LessonLevel = "A2"
    task: str = Field(max_length=1000)
    text: str = Field(min_length=1, max_length=4000)
    ui: UiLang = "en"


class MyLanguageIn(SQLModel):
    lang: LangCode
    id: int
    ui: UiLang


class GrammarSheet(SQLModel):
    """A grammar reference sheet (data/grammar): tables and short explanations, no exercises."""

    id: int
    lvl: LessonLevel
    title: str
    summary: str
    body: list[Block]
    examples: list[Example]
