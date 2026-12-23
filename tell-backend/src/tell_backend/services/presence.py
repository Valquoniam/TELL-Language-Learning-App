"""Who uses the app, and when: each user's last request and the days they came (the admin page)."""

from datetime import UTC, datetime

from sqlmodel import Session

from ..models import User, UserVisit
from ..models._base import now_ms

_EVERY_MS = 5 * 60 * 1000  # at most one write per user every 5 minutes


def _day(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000, UTC).strftime("%Y-%m-%d")


def seen(session: Session, user: User) -> None:
    """Note that the user is here now (and that they came today)."""
    now = now_ms()
    if now - user.last_seen_at < _EVERY_MS and _day(now) == _day(user.last_seen_at):
        return
    first_today = _day(now) != _day(user.last_seen_at) if user.last_seen_at else True
    user.last_seen_at = now
    session.add(user)
    if first_today and session.get(UserVisit, (user.id, _day(now))) is None:
        session.add(UserVisit(user_id=user.id, day=_day(now)))
    session.commit()
    session.refresh(user)
