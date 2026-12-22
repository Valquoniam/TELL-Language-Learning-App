from sqlmodel import SQLModel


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
