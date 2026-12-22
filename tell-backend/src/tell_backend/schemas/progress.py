from sqlmodel import SQLModel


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
