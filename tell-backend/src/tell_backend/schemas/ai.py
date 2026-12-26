"""Bodies and answers of the AI endpoints."""

from typing import Annotated, Literal

from sqlmodel import Field, SQLModel

from tell_backend.data.languages import UiLang

from .common import EntryType, LangCode, Level, OptLevel


class LangIn(SQLModel):
    lang: LangCode = "de"


# ---------------------------------------------------------------- requests


class AutofillIn(LangIn):
    text: str = Field(min_length=1, max_length=200)


class SuggestWordIn(LangIn):
    type: EntryType = "word"
    lvl: OptLevel = ""
    avoid: list[str] = []  # words already suggested this session


class SuggestSentenceIn(LangIn):
    type: EntryType = "word"
    word: str = Field(min_length=1, max_length=200)
    art: str = ""
    lvl: OptLevel = ""
    en: str = ""
    fr: str = ""
    existing: list[str] = []


class CheckSentenceIn(LangIn):
    type: EntryType = "word"
    word: str = Field(min_length=1, max_length=200)
    art: str = ""
    lvl: OptLevel = ""
    text: str = Field(min_length=1, max_length=2000)
    en: str = Field("", max_length=300)  # the word's meaning, so the AI translates the sentence with it
    fr: str = Field("", max_length=300)


class ExerciseIn(LangIn):
    source: UiLang = "fr"
    lvl: OptLevel = ""
    theme: str = Field(default="", max_length=100)
    history: list[str] = []


class ExerciseCheckIn(LangIn):
    source: UiLang = "fr"
    lvl: OptLevel = ""
    src: str = Field(min_length=1, max_length=2000)
    reference: str = ""
    text: str = Field(min_length=1, max_length=2000)


class TranslateIn(LangIn):
    text: str = Field(min_length=1, max_length=4000)
    ui: UiLang = "fr"  # the language the explanations are written in


class ChatMessage(SQLModel):
    role: Literal["me", "buddy"]
    text: str = Field(min_length=1, max_length=1000)


class ChatIn(LangIn):
    lvl: Level = "A2"
    topic: str = Field(default="", max_length=100)
    messages: list[ChatMessage] = Field(default_factory=list, max_length=60)


class LookupIn(LangIn):
    word: str = Field(min_length=1, max_length=100)
    line: str = Field(default="", max_length=500)


# ---------------------------------------------------------------- answers


class Entry(SQLModel):
    """A vocabulary entry proposed by the AI (not saved)."""

    type: EntryType
    word: str
    art: str
    plural: str
    lvl: OptLevel
    en: str
    fr: str
    de: str = ""
    it: str = ""
    note: str
    why: str = ""
    sentences: list[str]


class SentenceOut(SQLModel):
    sentence: str


class CheckResult(SQLModel):
    ok: bool
    corrected: str  # their text with its mistakes fixed (= their text when ok)
    better: str = ""  # a more natural sentence with the asked word, when theirs could be better
    en: str  # explanation of the mistakes, or praise
    fr: str
    meaningEn: str = ""  # what their text, exactly as written, means
    meaningFr: str = ""
    mine: str = ""  # the explanation and the meaning in the learner's language, when it is German or Italian
    meaningMine: str = ""


class ExerciseOut(SQLModel):
    src: str
    translation: str


class StyledText(SQLModel):
    text: str
    level: str


class ChatOut(SQLModel):
    reply: str
    en: str
    fix: str = ""
    """The learner's last message, corrected; empty when it was fine."""
    tip: str = ""


class Mistake(SQLModel):
    wrong: str  # the wrong part, as the learner wrote it
    right: str  # the same part, corrected
    why: str  # why, in the learner's language


class TranslateOut(SQLModel):
    target: bool
    corrected: str
    suggestion: str = ""
    """A more natural way to say it, when the corrected sentence is right but not what a native would say."""
    mistakes: list[Mistake] = []
    naturalness: int
    level: str
    fr: str
    meaningFr: str
    meaningEn: str
    written: StyledText | None
    spoken: StyledText | None


class SentenceTranslationsIn(LangIn):
    ui: UiLang = "en"  # the app's language; sentences in that very language are translated into English
    sentences: list[Annotated[str, Field(max_length=1000)]] = Field(default_factory=list, max_length=200)


class SentenceTranslationsOut(SQLModel):
    target: UiLang
    translations: dict[str, str]  # sentence (as sent) → its translation; missing when it couldn't be made
