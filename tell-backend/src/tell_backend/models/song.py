from sqlalchemy import JSON, BigInteger, Column
from sqlmodel import Field, SQLModel

from ._base import new_id, now_ms


class SongBase(SQLModel):
    lang: str = Field(default="de", max_length=5, index=True)
    title: str = Field(max_length=200)
    artist: str = Field(default="", max_length=200)
    text: str = Field(max_length=20_000)  # lyrics pasted by the learner from their own copy


class Song(SongBase, table=True):
    id: str = Field(default_factory=new_id, primary_key=True, max_length=32)
    user_id: str = Field(foreign_key="app_user.id", index=True, ondelete="CASCADE", max_length=32)
    created_at: int = Field(default_factory=now_ms, sa_type=BigInteger)
    # The lyrics translated line by line, by page language: {"en": ["line 1", "", ...]}. Reset when the text changes.
    translations: dict | None = Field(default=None, sa_column=Column(JSON))
