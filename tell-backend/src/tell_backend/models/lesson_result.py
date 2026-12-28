from sqlalchemy import BigInteger
from sqlmodel import Field, SQLModel


class LessonResult(SQLModel, table=True):
    """A user's best grade on a lesson's final test (out of 20), and when they first passed it: a lesson gives its
    XP once, however often the test is taken again."""

    __tablename__ = "lesson_result"

    user_id: str = Field(foreign_key="app_user.id", primary_key=True, ondelete="CASCADE", max_length=32)
    lang: str = Field(primary_key=True, max_length=5)
    lesson_id: int = Field(primary_key=True)
    best: float = 0
    passed_at: int = Field(default=0, sa_type=BigInteger)  # ms; 0 = not passed yet
