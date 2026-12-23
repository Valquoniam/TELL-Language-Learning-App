from sqlalchemy import BigInteger, Text
from sqlmodel import Field, SQLModel

from ._base import new_id, now_ms


class Feedback(SQLModel, table=True):
    """A message a user left from the app ("Leave feedback"), read on the admin page."""

    id: str = Field(default_factory=new_id, primary_key=True, max_length=32)
    user_id: str = Field(foreign_key="app_user.id", index=True, ondelete="CASCADE", max_length=32)
    text: str = Field(sa_type=Text)
    page: str = Field(default="", max_length=30)  # the tab they were on
    lang: str = Field(default="", max_length=5)  # the language they were learning
    created_at: int = Field(default_factory=now_ms, sa_type=BigInteger)
    done: bool = False  # dealt with, by an admin
