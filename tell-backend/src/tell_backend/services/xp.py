"""XP: points for what a learner does, for the leaderboard.

Computed from the daily counts (services/activity.py), so nothing extra is stored and the history counts from the
start. What can be repeated at will pays little (a flashcard), what is done once pays more (a lesson validated, a mock
exam module). Adding a whole starter list pays nothing: one click would be worth thousands of points."""

from datetime import date, timedelta

from ..models import DailyActivity

WEIGHTS = {
    "reviews": 1,  # a flashcard answered
    "correct": 1,  # …and known: +1
    "learned": 10,  # a card reaching "known"
    "words": 2,  # a word added one by one
    "written": 5,  # a sentence written and checked
    "practiced": 5,  # a translation exercise
    "talked": 2,  # a message to the talking buddy
    "lessons": 70,  # a lesson validated, the first time
    "exams": 30,  # a mock exam module done, the first time for its level
}
LESSON_PASS = 14  # out of 20: validates a lesson (the app's PASS)
STREAK_STEP, STREAK_MAX = 10, 100  # each active day: 10 × the streak so far, at most 100


def week_start(d: date) -> date:
    """The Monday of d's week: the weekly ranking starts over then."""
    return d - timedelta(days=d.weekday())


def day_xp(r: DailyActivity | None) -> int:
    return sum(getattr(r, k) * w for k, w in WEIGHTS.items()) if r else 0


def streak_bonus(active: set[str]) -> dict[str, int]:
    """Each active day's bonus, growing with the streak it is part of: day 1 → 10, day 2 → 20 … capped at 100."""
    out: dict[str, int] = {}
    run, prev = 0, None
    for d in sorted(date.fromisoformat(x) for x in active):
        run = run + 1 if prev and d - prev == timedelta(days=1) else 1
        out[d.isoformat()] = min(STREAK_STEP * run, STREAK_MAX)
        prev = d
    return out


def total(rows: dict[str, DailyActivity], active: set[str], since: date | None = None) -> int:
    """XP earned on every day, or from `since` on (the weekly ranking)."""
    start = since.isoformat() if since else ""
    bonus = streak_bonus(active)
    days = {d for d in [*rows, *active] if d >= start}
    return sum(day_xp(rows.get(d)) + bonus.get(d, 0) for d in days)
