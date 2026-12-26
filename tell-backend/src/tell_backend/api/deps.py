"""FastAPI dependencies shared by the routes."""

from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import Cookie, Depends, Header, HTTPException
from sqlmodel import Session

from .. import crud
from ..core.crypto import decrypt_json
from ..core.security import SESSION_COOKIE, auth_enabled, email_is_admin, read_session_token
from ..db import get_session
from ..llm.client import AIChoice, Creds, ai_choice
from ..models import Song, User, Word
from ..services import presence
from ..services.activity import zone

SessionDep = Annotated[Session, Depends(get_session)]


def get_time_zone(x_timezone: Annotated[str | None, Header()] = None) -> ZoneInfo:
    """The user's time zone, sent by the app (X-Timezone: Europe/Paris), so "today" is their today. UTC if absent."""
    return zone(x_timezone)


TimeZone = Annotated[ZoneInfo, Depends(get_time_zone)]


def get_current_user(
    session: SessionDep,
    token: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None,
) -> User:
    """The signed-in user (401 otherwise). With sign-in off, everyone is the local user."""
    user: User | None
    if not auth_enabled():
        user = crud.user.get_or_create_local(session)
    else:
        user_id = read_session_token(token) if token else None
        user = crud.user.get(session, user_id) if user_id else None
    if user is None:
        raise HTTPException(401, "Please sign in")
    presence.seen(session, user)
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def is_admin(user: User) -> bool:
    """Admins: those made admin on the admin page, the emails in TELL_ADMIN_EMAILS, and the local user when sign-in is
    off (a single-user install)."""
    return user.is_admin or email_is_admin(user.email) or not auth_enabled()


def get_admin(user: CurrentUser) -> User:
    if not is_admin(user):
        raise HTTPException(403, "Admins only")
    return user


AdminUser = Annotated[User, Depends(get_admin)]


def user_ai_choice(user: User) -> AIChoice:
    """The user's provider, model and keys (their own saved ones, else the server's)."""
    return AIChoice(user.ai_provider, user.ai_model, Creds.for_user(decrypt_json(user.ai_secrets)))


async def bind_ai_choice(user: CurrentUser) -> User:
    """Requires a signed-in user and makes their AI choice (Settings) the one `call_llm` uses for this request.

    Async on purpose: it runs in the request's own context, which FastAPI then copies into the worker thread
    of the (sync) route, so the ContextVar is visible there. A sync dependency would set it in a throwaway copy.
    """
    ai_choice.set(user_ai_choice(user))
    return user


# Add to the routers that call the model: `dependencies=[Depends(bind_ai_choice)]`.
AIUser = Annotated[User, Depends(bind_ai_choice)]


def get_owned_word(word_id: str, session: SessionDep, user: CurrentUser) -> Word:
    w = crud.words.get(session, user.id, word_id)
    if w is None:
        raise HTTPException(404, "Word not found")
    return w


def get_owned_song(song_id: str, session: SessionDep, user: CurrentUser) -> Song:
    s = crud.songs.get(session, user.id, song_id)
    if s is None:
        raise HTTPException(404, "Song not found")
    return s


OwnedWord = Annotated[Word, Depends(get_owned_word)]
OwnedSong = Annotated[Song, Depends(get_owned_song)]
