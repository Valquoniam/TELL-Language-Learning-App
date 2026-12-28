"""Daily progress: what was done each day, the streak, and the words added per day.

Days are the user's local days: the app sends its time zone (X-Timezone header, e.g. Europe/Paris), so a review at
23:30 counts for that evening, not for the next UTC day."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlmodel import Session, select

from ..models import DailyActivity, Word
from . import xp

KNOWN_BOX = 4  # a card in box 4 or 5 is "known" (the Settings count uses the same line)
COUNTS = ("reviews", "correct", "learned", "written", "talked", "practiced")  # shown on the progress page
# Everything that makes a day active (for the streak): the counts above and the milestones only XP shows
ACTIVE = (*COUNTS, "words", "lessons", "exams")


def zone(name: str | None) -> ZoneInfo:
    try:
        return ZoneInfo(name or "UTC")
    except (ZoneInfoNotFoundError, ValueError):
        return ZoneInfo("UTC")


def today(tz: ZoneInfo) -> date:
    return datetime.now(tz).date()


def day_of(ms: int, tz: ZoneInfo) -> str:
    return datetime.fromtimestamp(ms / 1000, tz).date().isoformat()


def bump(session: Session, user_id: str, tz: ZoneInfo, **counts: int) -> None:
    """Add to today's counts (reviews=1, correct=1…) and save."""
    key = (user_id, today(tz).isoformat())
    row = session.get(DailyActivity, key) or DailyActivity(user_id=key[0], day=key[1])
    for k, v in counts.items():
        setattr(row, k, getattr(row, k) + v)
    session.add(row)
    session.commit()


def streaks(active: set[str], now: date) -> tuple[int, int]:
    """(current, best). The current streak is still alive today until the day is over."""
    current, d = 0, now if now.isoformat() in active else now - timedelta(days=1)
    while d.isoformat() in active:
        current, d = current + 1, d - timedelta(days=1)
    best = run = 0
    prev: date | None = None
    for day in sorted(date.fromisoformat(x) for x in active):
        run = run + 1 if prev and day - prev == timedelta(days=1) else 1
        best, prev = max(best, run), day
    return current, max(best, current)


def rows_of(session: Session, user_id: str) -> dict[str, DailyActivity]:
    return {r.day: r for r in session.exec(select(DailyActivity).where(DailyActivity.user_id == user_id))}


def added_per_day(session: Session, user_id: str, tz: ZoneInfo) -> dict[str, int]:
    added: dict[str, int] = {}
    for ms in session.exec(select(Word.created_at).where(Word.user_id == user_id)):
        d = day_of(ms, tz)
        added[d] = added.get(d, 0) + 1
    return added


def active_days(rows: dict[str, DailyActivity], added: dict[str, int]) -> set[str]:
    """Days with something done: words added (a starter list counts, it is a start) or any activity."""
    return set(added) | {d for d, r in rows.items() if any(getattr(r, k) for k in ACTIVE)}


def summary(session: Session, user_id: str, tz: ZoneInfo, days: int) -> dict:
    """Streaks, today's numbers and the last `days` days (oldest first), all languages together."""
    rows = rows_of(session, user_id)
    added = added_per_day(session, user_id, tz)

    def day(d: str) -> dict:
        r = rows.get(d)
        return {"day": d, "added": added.get(d, 0)} | {k: getattr(r, k) if r else 0 for k in COUNTS}

    active = active_days(rows, added)
    now = today(tz)
    current, best = streaks(active, now)
    return {
        "today": day(now.isoformat()),
        "streak": current,
        "best": best,
        "activeDays": len(active),
        "since": min(active) if active else now.isoformat(),
        "days": [day((now - timedelta(days=i)).isoformat()) for i in range(days - 1, -1, -1)],
        "xp": xp.total(rows, active),
        "weekXp": xp.total(rows, active, since=xp.week_start(now)),
    }
