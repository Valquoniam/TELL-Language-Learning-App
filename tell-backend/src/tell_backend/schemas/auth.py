from sqlmodel import SQLModel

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


class LanguageIn(SQLModel):
    uiLang: UiLang
