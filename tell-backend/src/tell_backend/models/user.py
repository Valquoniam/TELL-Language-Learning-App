from sqlalchemy import BigInteger, Text
from sqlmodel import Field, SQLModel

from ._base import new_id, now_ms


class User(SQLModel, table=True):
    """Someone signed in with Google (or the single local user when sign-in is off)."""

    __tablename__ = "app_user"  # "user" is a reserved word in Postgres

    id: str = Field(default_factory=new_id, primary_key=True, max_length=32)
    google_sub: str | None = Field(default=None, unique=True, index=True, max_length=64)  # Google's account id
    email: str = Field(default="", max_length=320)
    name: str = Field(default="", max_length=200)
    picture: str = Field(default="", max_length=1000)
    created_at: int = Field(default_factory=now_ms, sa_type=BigInteger)
    # The user's own language (en, fr, de, it): the app's menus and the translation shown on cards. "" = not chosen
    # yet (the app takes the browser's language, or Google's, then saves it).
    ui_lang: str = Field(default="", max_length=5)
    # AI chosen in Settings: provider id from llm/providers.py and model name. "" = the server defaults.
    ai_provider: str = Field(default="", max_length=20)
    ai_model: str = Field(default="", max_length=100)
    # The model last chosen for each provider (and address), as JSON {"openai@api.openai.com": "gpt-5-mini", …}:
    # switching back to a provider brings its model back.
    ai_models: str = Field(default="", sa_type=Text)
    # API keys / URLs the user pasted in Settings, as encrypted JSON (core/crypto.py). Never sent back whole.
    ai_secrets: str = Field(default="", sa_type=Text)
    # Sees the admin page (usage, users, feedback) and can make others admin. Emails in TELL_ADMIN_EMAILS always are.
    is_admin: bool = False
    # Last request, in ms (updated at most every few minutes): "who was here, and when"
    last_seen_at: int = Field(default=0, sa_type=BigInteger)
    # Left off the leaderboard (Settings): their XP still counts, nobody else sees it
    leaderboard_hidden: bool = False
    # The version of the walkthrough (the first-visit road through the app) last finished or skipped: 0 = never.
    # A new version of the app can raise it in the frontend to show the walkthrough again once.
    walkthrough: int = 0
