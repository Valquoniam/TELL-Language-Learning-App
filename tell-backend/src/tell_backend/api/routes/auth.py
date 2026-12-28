"""Google sign-in.

The frontend shows Google's button and receives a signed ID token. POST /auth/google sends it here;
we verify it with Google's public keys, create or update the user and set an httpOnly session cookie.
"""

import logging

from fastapi import APIRouter, HTTPException, Response
from google.auth.exceptions import GoogleAuthError, TransportError

from ... import crud
from ...core import security
from ...core.config import settings
from ...data.languages import UI_LANGS
from ...models import User
from ...schemas.auth import AuthConfig, GoogleLoginIn, LanguageIn, UserRead, WalkthroughIn
from ..deps import CurrentUser, SessionDep, is_admin

router = APIRouter(prefix="/auth", tags=["auth"])
log = logging.getLogger(__name__)


@router.get("/config", response_model=AuthConfig)
def config():
    return AuthConfig(googleClientId=settings.google_client_id, authRequired=security.auth_enabled())


def user_read(user: User) -> UserRead:
    return UserRead.model_validate(user).model_copy(update={"isAdmin": is_admin(user)})


@router.get("/me", response_model=UserRead)
def me(user: CurrentUser):
    return user_read(user)


@router.post("/google", response_model=UserRead)
def google_login(data: GoogleLoginIn, response: Response, session: SessionDep):
    if not security.auth_enabled():
        raise HTTPException(400, "Google sign-in is not configured")
    try:
        info = security.verify_google_token(data.credential)
    except TransportError as e:
        log.warning("could not reach Google to check a sign-in: %s", e)
        raise HTTPException(503, "Couldn’t reach Google, try again") from None
    except (ValueError, GoogleAuthError) as e:
        log.info("rejected Google token: %s", e)
        raise HTTPException(401, "Google sign-in failed") from None
    if not info.get("email_verified"):
        raise HTTPException(401, "Your Google email isn’t verified")
    if not security.email_allowed(str(info.get("email", ""))):
        raise HTTPException(403, "This Google account isn’t allowed to use this app")

    user, created = crud.user.upsert_google(session, info)
    if not user.ui_lang and (lang := ui_lang_from(str(info.get("locale", "")))):
        user = crud.user.set_ui_lang(session, user, lang)  # Google's account language, when it gives one
    if created:
        # First Google sign-in: take over what was made while sign-in was off.
        moved = crud.user.adopt_local_data(session, user)
        if moved:
            log.info("gave the local user's %s entries to %s", moved, user.email)
    response.set_cookie(
        security.SESSION_COOKIE,
        security.create_session_token(user.id),
        max_age=security.SESSION_DAYS * 86400,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
    )
    return user_read(user)


@router.put("/walkthrough", response_model=UserRead)
def set_walkthrough(data: WalkthroughIn, user: CurrentUser, session: SessionDep):
    """The walkthrough was finished or skipped (its version): it doesn't open by itself again, on any device."""
    user.walkthrough = data.version
    session.add(user)
    session.commit()
    session.refresh(user)
    return user_read(user)


@router.put("/language", response_model=UserRead)
def set_language(data: LanguageIn, user: CurrentUser, session: SessionDep):
    """The user's own language: the app's menus and the translation shown on cards."""
    return user_read(crud.user.set_ui_lang(session, user, data.uiLang))


def ui_lang_from(locale: str) -> str:
    """ "de-AT" → "de"; "" when the app doesn't speak it."""
    code = locale.replace("_", "-").split("-")[0].lower()
    return code if code in UI_LANGS else ""


@router.post("/logout", status_code=204)
def logout(response: Response):
    response.delete_cookie(security.SESSION_COOKIE)
