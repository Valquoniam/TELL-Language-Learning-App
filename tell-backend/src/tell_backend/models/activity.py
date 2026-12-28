from sqlmodel import Field, SQLModel


class DailyActivity(SQLModel, table=True):
    """What a user did on one day (their local day), for the progress page and the streak.

    Words added aren't counted here: they come from each word's created_at, so the history goes back to the start."""

    __tablename__ = "daily_activity"

    user_id: str = Field(foreign_key="app_user.id", primary_key=True, ondelete="CASCADE", max_length=32)
    day: str = Field(primary_key=True, max_length=10)  # YYYY-MM-DD in the user's time zone
    reviews: int = 0  # flashcards answered
    correct: int = 0  # …of which "I knew it"
    learned: int = 0  # cards that reached box 4 ("known") that day
    written: int = 0  # own sentences checked (Write, Cards)
    talked: int = 0  # messages sent to the talking buddy
    practiced: int = 0  # translation exercises checked
    words: int = 0  # words added one by one (Words, a tapped word), not whole starter lists
    lessons: int = 0  # lessons validated for the first time (final test passed)
    exams: int = 0  # mock exam modules done for the first time (one per level and module)
