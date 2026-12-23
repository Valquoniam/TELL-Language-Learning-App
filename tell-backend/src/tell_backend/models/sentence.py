from sqlalchemy import BigInteger, Text
from sqlmodel import Field, SQLModel

from ._base import now_ms


class SentenceTranslation(SQLModel, table=True):
    """An example sentence translated into one of the app's languages, shown under it on the cards.

    Shared by every user: the starter sentences are the same for all, so each is translated once. Keyed by the
    sentence's text (a hash of it, spaces normalised), so an edited sentence simply gets a new translation."""

    __tablename__ = "sentence_translation"

    lang: str = Field(primary_key=True, max_length=5)  # the sentence's language
    target: str = Field(primary_key=True, max_length=5)  # en, fr, de or it
    key: str = Field(primary_key=True, max_length=64)  # sha256 of the normalised text
    text: str = Field(sa_type=Text)
    translation: str = Field(sa_type=Text)
    created_at: int = Field(default_factory=now_ms, sa_type=BigInteger)
