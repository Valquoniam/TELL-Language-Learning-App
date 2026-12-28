from sqlmodel import Field, SQLModel

from .common import UiLang


class AuthConfig(SQLModel):
    googleClientId: str
    authRequired: bool


class GoogleLoginIn(SQLModel):
    credential: str


class UserRead(SQLModel):
    id: str
    email: str
    name: str
    picture: str
    ui_lang: str = ""
    isAdmin: bool = False
    walkthrough: int = 0  # the walkthrough version finished (0: never)


class LanguageIn(SQLModel):
    uiLang: UiLang


class WalkthroughIn(SQLModel):
    version: int = Field(ge=0, le=1000)
