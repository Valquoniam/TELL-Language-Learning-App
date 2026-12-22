from sqlmodel import Field, SQLModel

from ..models.word import WordBase
from .common import EntryType, LangCode, OptLevel


class Tense(SQLModel):
    name: str = Field(max_length=60)
    forms: list[str] = Field(max_length=12)


# Hand-edited forms: a verb's participle, auxiliary and conjugation tables. They win over generated ones.
Conj = list[Tense] | None


class WordCreate(WordBase):
    lang: LangCode = "de"
    type: EntryType = "word"
    lvl: OptLevel = ""
    word: str = Field(min_length=1, max_length=200)
    conj: Conj = Field(default=None, max_length=12)
    pp: str = Field(default="", max_length=100)
    aux: str = Field(default="", max_length=20)


class WordUpdate(SQLModel):
    """PATCH body: only the fields sent are changed. The language of an entry can't change."""

    type: EntryType | None = None
    art: str | None = Field(default=None, max_length=10)
    lvl: OptLevel | None = None
    word: str | None = Field(default=None, min_length=1, max_length=200)
    plural: str | None = Field(default=None, max_length=200)
    en: str | None = Field(default=None, max_length=500)
    fr: str | None = Field(default=None, max_length=500)
    de: str | None = Field(default=None, max_length=500)
    it: str | None = Field(default=None, max_length=500)
    note: str | None = Field(default=None, max_length=1000)
    why: str | None = Field(default=None, max_length=1000)
    sents: str | None = Field(default=None, max_length=4000)
    conj: Conj = Field(default=None, max_length=12)
    pp: str | None = Field(default=None, max_length=100)
    aux: str | None = Field(default=None, max_length=20)


class WordRead(WordBase):
    id: str
    conj: list[Tense] | None = None
    pp: str = ""
    aux: str = ""
    box: int = 0
    due: int = 0
    created_at: int


class ReviewIn(SQLModel):
    knew: bool
    first_interval_minutes: int = Field(default=10, ge=1, le=60 * 24 * 7)
