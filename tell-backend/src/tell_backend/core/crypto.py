"""Encryption at rest for the API keys users paste in Settings (Fernet: AES-128-CBC + HMAC-SHA256).

The key is derived from TELL_SECRET_KEY, which lives only in .env: someone with a copy of the database alone
can't read the keys. Changing TELL_SECRET_KEY makes the saved keys unreadable (they are then simply ignored).
"""

import base64
import hashlib
import json
import logging

from cryptography.fernet import Fernet, InvalidToken

from .config import settings

log = logging.getLogger(__name__)


class SecretKeyMissingError(RuntimeError):
    """TELL_SECRET_KEY isn't set, so nothing can be encrypted."""


def _fernet() -> Fernet:
    if not settings.secret_key:
        raise SecretKeyMissingError("Set TELL_SECRET_KEY in tell-backend/.env to save API keys from the app")
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(settings.secret_key.encode()).digest()))


def encrypt_json(data: dict[str, str]) -> str:
    return "" if not data else _fernet().encrypt(json.dumps(data).encode()).decode()


def decrypt_json(token: str) -> dict[str, str]:
    """The saved secrets, or {} when there are none or they can't be read (missing or changed TELL_SECRET_KEY)."""
    if not token:
        return {}
    try:
        return json.loads(_fernet().decrypt(token.encode()))
    except (InvalidToken, SecretKeyMissingError, ValueError):
        log.warning("saved API keys can't be decrypted (TELL_SECRET_KEY missing or changed): ignoring them")
        return {}


def mask(secret: str) -> str:
    """What the app may show of a key: its start and last 4 characters."""
    if len(secret) <= 12:
        return "…" + secret[-2:]
    return f"{secret[:6]}…{secret[-4:]}"
