"""ORM tables. Importing this package registers every table on SQLModel.metadata (used by Alembic)."""

from .activity import DailyActivity
from .exam_score import ExamScore
from .feedback import Feedback
from .sentence import SentenceTranslation
from .song import Song, SongBase
from .user import User
from .visit import UserVisit
from .word import Word, WordBase

__all__ = [
    "DailyActivity",
    "ExamScore",
    "Feedback",
    "SentenceTranslation",
    "Song",
    "SongBase",
    "User",
    "UserVisit",
    "Word",
    "WordBase",
]
