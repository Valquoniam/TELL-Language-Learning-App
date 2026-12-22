from sqlalchemy import JSON, BigInteger, Column
from sqlmodel import Field, SQLModel

from ._base import new_id, now_ms


class WordBase(SQLModel):
    """Fields the learner edits. Shared by the table and the create/read schemas."""

    lang: str = Field(default="de", max_length=5, index=True)
    type: str = Field(default="word", max_length=10)  # word | verb | adj | idiom | pattern
    art: str = Field(default="", max_length=10)  # definite article of a noun
    lvl: str = Field(default="", max_length=2)  # CEFR level or ""
    word: str = Field(max_length=200)
    plural: str = Field(default="", max_length=200)
    en: str = Field(default="", max_length=500)
    fr: str = Field(default="", max_length=500)
    de: str = Field(default="", max_length=500)  # German and Italian translations, for learners who speak those
    it: str = Field(default="", max_length=500)
    note: str = Field(default="", max_length=1000)
    # How the parts build the meaning: "ab (off, away) + holen (to fetch) → to pick up"
    why: str = Field(default="", max_length=1000)
    sents: str = Field(default="", max_length=4000)  # example sentences, one per line


class Word(WordBase, table=True):
    """A flashcard entry: a word, verb, adjective, idiom or sentence construction."""

    id: str = Field(default_factory=new_id, primary_key=True, max_length=32)
    user_id: str = Field(foreign_key="app_user.id", index=True, ondelete="CASCADE", max_length=32)
    # Verb conjugation tables or adjective forms: [{"name": "Präsens", "forms": ["ich gehe", ...]}]
    conj: list[dict] | None = Field(default=None, sa_column=Column(JSON))
    pp: str = Field(default="", max_length=100)  # past participle
    aux: str = Field(default="", max_length=20)  # perfect-tense auxiliary
    # Spaced repetition: Leitner box 0-5 and when the card is due again (epoch ms)
    box: int = 0
    due: int = Field(default=0, sa_type=BigInteger)  # epoch ms don't fit a 32-bit INTEGER
    created_at: int = Field(default_factory=now_ms, sa_type=BigInteger)
    # Last change (epoch ms), set on every insert and update: the app downloads only what changed since its last sync
    updated_at: int = Field(
        default_factory=now_ms, sa_type=BigInteger, index=True, sa_column_kwargs={"onupdate": now_ms}
    )
