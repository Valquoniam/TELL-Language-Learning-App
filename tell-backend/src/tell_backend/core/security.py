"""Session tokens and Google ID token verification."""

import logging
import secrets
import time

import jwt
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from .config import settings

log = logging.getLogger(__name__)

SESSION_COOKIE = "__session"  # the only cookie Firebase Hosting passes on to Cloud Run
SESSION_DAYS = 30
_ALGORITHM = "HS256"

_secret = settings.session_secret or secrets.token_urlsafe(32)
if settings.google_client_id and not settings.session_secret:
    log.warning("TELL_SESSION_SECRET is not set: sessions will end whenever the server restarts.")


def auth_enabled() -> bool:
    """Google sign-in is on when a client id is configured; otherwise everyone is the local user."""
    return bool(settings.google_client_id)


def create_session_token(user_id: str) -> str:
    return jwt.encode({"sub": user_id, "exp": int(time.time()) + SESSION_DAYS * 86400}, _secret, algorithm=_ALGORITHM)


def read_session_token(token: str) -> str | None:
    """The user id in a valid, unexpired token; None otherwise."""
    try:
        return jwt.decode(token, _secret, algorithms=[_ALGORITHM])["sub"]
    except jwt.PyJWTError:
        return None


def verify_google_token(credential: str) -> dict:
    """Check a Google ID token's signature, audience and expiry. Raises ValueError or GoogleAuthError."""
    return id_token.verify_oauth2_token(credential, google_requests.Request(), settings.google_client_id)


def email_is_admin(email: str) -> bool:
    return bool(email) and email.lower() in {e.lower() for e in settings.admin_emails}


def email_allowed(email: str) -> bool:
    allowed = {e.lower() for e in settings.allowed_emails}
    return not allowed or email.lower() in allowed
