from sqlmodel import Field, SQLModel


class UserVisit(SQLModel, table=True):
    """A day (UTC) on which a user used the app: users per day on the admin page."""

    __tablename__ = "user_visit"

    user_id: str = Field(foreign_key="app_user.id", primary_key=True, ondelete="CASCADE", max_length=32)
    day: str = Field(primary_key=True, index=True, max_length=10)  # YYYY-MM-DD, UTC
