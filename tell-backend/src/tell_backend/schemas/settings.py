"""Settings page: profile, a few numbers, and the AI the user picked."""

from pydantic import Field
from sqlmodel import SQLModel


class ProviderOut(SQLModel):
    id: str
    label: str
    description: str
    available: bool  # configured on the server
    setupHint: str  # what to add to .env when it isn't
    defaultModel: str
    savedModel: str = ""  # the model last chosen for it (at its current address), "" = the default
    models: list[str]  # suggestions; any model name can be typed
    hasKeyField: bool  # Settings shows an API key input
    hasUrlField: bool  # … and a server URL input
    key: "SecretInfo | None" = None  # the key in use, masked
    url: str = ""  # the URL in use
    urlIsOwn: bool = False


class SecretInfo(SQLModel):
    masked: str  # "sk-ant…a1b2"
    own: bool  # the user's (True) or the server's (False)


class AISettings(SQLModel):
    provider: str  # "" = server default
    model: str  # "" = the provider's default model
    activeProvider: str  # what is really used once the defaults are applied
    activeModel: str
    serverDefault: str  # TELL_LLM_MODE
    providers: list[ProviderOut]


class Profile(SQLModel):
    id: str
    email: str
    name: str
    picture: str
    createdAt: int
    signInEnabled: bool


class Stats(SQLModel):
    words: int
    known: int  # Leitner box 4 or 5
    byLang: dict[str, int]
    songs: int


class SettingsOut(SQLModel):
    profile: Profile
    stats: Stats
    ai: AISettings


class AIChoiceIn(SQLModel):
    provider: str = Field(default="", max_length=20)
    model: str = Field(default="", max_length=100)


class AIKeysIn(SQLModel):
    """null = leave as is, "" = remove (fall back to the server's), anything else = save."""

    provider: str = Field(max_length=20)
    apiKey: str | None = Field(default=None, max_length=500)
    url: str | None = Field(default=None, max_length=300)


class AITestOut(SQLModel):
    ok: bool
    provider: str
    model: str
    ms: int
    reply: str = ""
    error: str = ""
