from sqlmodel import Field, SQLModel


class FeedbackIn(SQLModel):
    text: str = Field(min_length=1, max_length=4000)
    page: str = Field(default="", max_length=30)
    lang: str = Field(default="", max_length=5)


class FeedbackRead(SQLModel):
    id: str
    text: str
    page: str
    lang: str
    createdAt: int
    done: bool
    userName: str
    userEmail: str


class FeedbackUpdate(SQLModel):
    done: bool


class DayCount(SQLModel):
    day: str  # YYYY-MM-DD, UTC
    users: int


class LangCount(SQLModel):
    lang: str
    users: int


class AdminStats(SQLModel):
    users: int
    activeToday: int
    active7: int  # different users in the last 7 days
    active30: int
    newUsers7: int
    openFeedback: int
    days: list[DayCount]  # users per day, oldest first, every day of the period
    learning: list[LangCount]  # main language learned (the one with the most words)
    appLangs: list[LangCount]  # the app's language


class AdminUserRead(SQLModel):
    id: str
    name: str
    email: str
    picture: str
    createdAt: int
    lastSeenAt: int
    uiLang: str
    mainLang: str  # "" before their first word
    words: dict[str, int]  # words per language learned
    daysActive: int  # days they came, in the last 30
    aiProvider: str
    admin: bool
    adminByConfig: bool  # from TELL_ADMIN_EMAILS: can't be removed here


class AdminSet(SQLModel):
    admin: bool
