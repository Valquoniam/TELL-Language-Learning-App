from sqlmodel import Field, SQLModel


class DayOut(SQLModel):
    day: str  # YYYY-MM-DD, the user's local day
    added: int  # words added to the deck
    reviews: int  # flashcards answered
    correct: int
    learned: int  # cards that became "known" (box 4)
    written: int
    talked: int
    practiced: int


class ProgressOut(SQLModel):
    today: DayOut
    streak: int  # consecutive active days up to today (today still counts until it's over)
    best: int
    activeDays: int
    since: str  # first active day
    days: list[DayOut]  # the last N days, oldest first
    xp: int = 0  # all the XP earned (services/xp.py)
    weekXp: int = 0  # …since Monday


class LessonResultIn(SQLModel):
    grade: float = Field(ge=0, le=20)  # the final test's grade out of 20


class LessonResultOut(SQLModel):
    best: float
    passed: bool
    xp: int  # earned by this result (only the first time the lesson is passed)


class LeaderRow(SQLModel):
    rank: int
    name: str  # first name and initial: "Valentin Q."
    picture: str
    xp: int
    streak: int
    lang: str  # the language they learn most (most words)
    me: bool = False


class LeaderboardOut(SQLModel):
    period: str  # week | all
    rows: list[LeaderRow]
    me: LeaderRow | None = None  # the caller, also when hidden or below the list
    hidden: bool = False  # the caller left the leaderboard


class LeaderboardVisibility(SQLModel):
    hidden: bool
