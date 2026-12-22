from sqlmodel import Field, SQLModel


class ExamScore(SQLModel, table=True):
    """A user's best mock exam score for one level and module."""

    __tablename__ = "exam_score"

    user_id: str = Field(foreign_key="app_user.id", primary_key=True, ondelete="CASCADE", max_length=32)
    level: str = Field(primary_key=True, max_length=2)
    module: str = Field(primary_key=True, max_length=10)  # Lesen | Hören | Schreiben
    best: int = 0
