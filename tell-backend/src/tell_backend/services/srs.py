"""Spaced repetition with Leitner boxes 0-5."""

import time

from ..models import Word

DAY_MS = 86_400_000
# Days until the next review for boxes 2-5 (box 1 uses the learner's own first interval).
INTERVAL_DAYS = [0, 0, 1, 3, 7, 30]


def review(w: Word, knew: bool, first_interval_minutes: int) -> None:
    """ "Again" sends the card back to box 0; "I knew it" moves it up one box and schedules it."""
    if not knew:
        w.box, w.due = 0, 0
        return
    w.box = min(5, w.box + 1)
    now = int(time.time() * 1000)
    w.due = now + (first_interval_minutes * 60_000 if w.box == 1 else INTERVAL_DAYS[w.box] * DAY_MS)
