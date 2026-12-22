import secrets
import time


def new_id() -> str:
    return secrets.token_hex(8)


def now_ms() -> int:
    """Current time in epoch milliseconds (what the frontend uses for dates)."""
    return int(time.time() * 1000)
