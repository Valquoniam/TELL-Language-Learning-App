from sqlmodel import Field, SQLModel

from ..models.song import SongBase
from .common import LangCode, UiLang


class SongCreate(SongBase):
    lang: LangCode = "de"
    title: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=1, max_length=20_000)


class SongUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    artist: str | None = Field(default=None, max_length=200)
    text: str | None = Field(default=None, min_length=1, max_length=20_000)


class SongRead(SongBase):
    id: str
    created_at: int


class SongTranslateIn(SQLModel):
    ui: UiLang = "en"  # the page language; a song in that very language is translated into English


class SongTranslation(SQLModel):
    target: UiLang
    lines: list[str]  # one per line of the lyrics, "" for an empty line
