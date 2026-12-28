"""The leaderboard: everyone's XP, this week or since the start, visible to every user. Names are shortened to a
first name and an initial, and anyone can leave it from Settings (their XP still counts)."""

from collections import Counter
from typing import Literal

from fastapi import APIRouter
from sqlmodel import col, func, select

from ...core.security import auth_enabled
from ...crud.user import LOCAL_USER_ID
from ...models import DailyActivity, User, Word
from ...schemas.progress import LeaderboardOut, LeaderboardVisibility, LeaderRow
from ...services import activity, xp
from ..deps import CurrentUser, SessionDep, TimeZone

router = APIRouter(prefix="/leaderboard", tags=["progress"])

TOP = 50


def short_name(name: str) -> str:
    """ "Valentin Quoniam" → "Valentin Q."; a single name stays whole; no name → "Learner"."""
    parts = name.split()
    if not parts:
        return "Learner"
    return parts[0] if len(parts) == 1 else f"{parts[0]} {parts[-1][0]}."


@router.get("", response_model=LeaderboardOut)
def leaderboard(session: SessionDep, me: CurrentUser, tz: TimeZone, period: Literal["week", "all"] = "week"):
    """The ranking by XP. Everyone's days are counted in the caller's time zone: close enough for a ranking."""
    q = select(User)
    if auth_enabled():
        q = q.where(User.id != LOCAL_USER_ID)  # only what was done before sign-in was turned on
    users = list(session.exec(q).all())
    by_user: dict[str, dict[str, DailyActivity]] = {}
    for r in session.exec(select(DailyActivity)):
        by_user.setdefault(r.user_id, {})[r.day] = r
    added: dict[str, dict[str, int]] = {}
    for uid, ms in session.exec(select(Word.user_id, Word.created_at)):
        d = activity.day_of(ms, tz)
        added.setdefault(uid, Counter())[d] += 1
    langs: dict[str, str] = {}
    for uid, lang, _ in session.exec(
        select(Word.user_id, Word.lang, func.count())
        .group_by(Word.user_id, Word.lang)
        .order_by(col(Word.user_id), func.count().desc())
    ):
        langs.setdefault(uid, lang)  # the first one is the language with the most words

    now = activity.today(tz)
    since = xp.week_start(now) if period == "week" else None
    scored = []
    for u in users:
        rows, days = by_user.get(u.id, {}), added.get(u.id, {})
        active = activity.active_days(rows, days)
        points = xp.total(rows, active, since=since)
        streak = activity.streaks(active, now)[0]
        scored.append((u, points, streak))
    scored.sort(key=lambda x: (-x[1], short_name(x[0].name)))

    def row(rank: int, u: User, points: int, streak: int) -> LeaderRow:
        return LeaderRow(
            rank=rank,
            name=short_name(u.name),
            picture=u.picture,
            xp=points,
            streak=streak,
            lang=langs.get(u.id, ""),
            me=u.id == me.id,
        )

    shown = [x for x in scored if x[1] > 0 and not x[0].leaderboard_hidden]
    rows_out = [row(i + 1, *x) for i, x in enumerate(shown[:TOP])]
    mine = next((x for x in scored if x[0].id == me.id), None)
    rank = next((i + 1 for i, x in enumerate(shown) if x[0].id == me.id), 0)  # 0: not on it (hidden, or no XP)
    return LeaderboardOut(
        period=period,
        rows=rows_out,
        me=row(rank, *mine) if mine else None,
        hidden=me.leaderboard_hidden,
    )


@router.put("/visibility", response_model=LeaderboardVisibility)
def set_visibility(data: LeaderboardVisibility, session: SessionDep, me: CurrentUser):
    """Leave the leaderboard (hidden=true) or come back to it."""
    me.leaderboard_hidden = data.hidden
    session.add(me)
    session.commit()
    return LeaderboardVisibility(hidden=me.leaderboard_hidden)
