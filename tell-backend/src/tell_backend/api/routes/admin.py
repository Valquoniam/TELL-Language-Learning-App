"""The admin page: who uses the app and how, their feedback, and who else is admin."""

from collections import Counter
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, HTTPException
from sqlmodel import col, func, select

from ...core.security import auth_enabled, email_is_admin
from ...crud.user import LOCAL_USER_ID
from ...models import Feedback, User, UserVisit, Word
from ...schemas.admin import AdminSet, AdminStats, AdminUserRead, DayCount, FeedbackRead, FeedbackUpdate, LangCount
from ..deps import AdminUser, SessionDep, is_admin

router = APIRouter(prefix="/admin", tags=["admin"])

_DAYS = 30


def _since(days: int) -> str:
    """The UTC day `days - 1` days ago: the first of a period of `days` days ending today."""
    return (datetime.now(UTC) - timedelta(days=days - 1)).strftime("%Y-%m-%d")


def _words_by_user(session: SessionDep) -> dict[str, Counter]:
    rows = session.exec(select(Word.user_id, Word.lang, func.count()).group_by(Word.user_id, Word.lang)).all()
    out: dict[str, Counter] = {}
    for uid, lang, n in rows:
        out.setdefault(uid, Counter())[lang] = n
    return out


def _people(session: SessionDep, order: bool = False) -> list[User]:
    """The users, without the local one when sign-in is on: it only holds what was done before signing in."""
    q = select(User).order_by(col(User.last_seen_at).desc()) if order else select(User)
    if auth_enabled():
        q = q.where(User.id != LOCAL_USER_ID)
    return list(session.exec(q).all())


def _counts(values: list[str]) -> list[LangCount]:
    return [LangCount(lang=k, users=n) for k, n in Counter(v for v in values if v).most_common()]


@router.get("/stats", response_model=AdminStats)
def stats(_: AdminUser, session: SessionDep):
    users = _people(session)
    ids = {u.id for u in users}
    visits = [
        v for v in session.exec(select(UserVisit).where(UserVisit.day >= _since(_DAYS))).all() if v.user_id in ids
    ]
    per_day: dict[str, set[str]] = {}
    for v in visits:
        per_day.setdefault(v.day, set()).add(v.user_id)

    def active(days: int) -> int:
        first = _since(days)
        return len({v.user_id for v in visits if v.day >= first})

    week_ago = int((datetime.now(UTC) - timedelta(days=7)).timestamp() * 1000)
    words = _words_by_user(session)
    open_feedback = session.exec(select(func.count()).select_from(Feedback).where(col(Feedback.done).is_(False))).one()
    first = datetime.now(UTC) - timedelta(days=_DAYS - 1)
    days = [(first + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(_DAYS)]
    return AdminStats(
        users=len(users),
        activeToday=active(1),
        active7=active(7),
        active30=active(_DAYS),
        newUsers7=sum(1 for u in users if u.created_at >= week_ago),
        openFeedback=open_feedback,
        days=[DayCount(day=d, users=len(per_day.get(d, ()))) for d in days],
        learning=_counts([words[u.id].most_common(1)[0][0] if words.get(u.id) else "" for u in users]),
        appLangs=_counts([u.ui_lang for u in users]),
    )


@router.get("/users", response_model=list[AdminUserRead])
def users(_: AdminUser, session: SessionDep):
    words = _words_by_user(session)
    days = Counter(uid for uid in session.exec(select(UserVisit.user_id).where(UserVisit.day >= _since(_DAYS))).all())
    rows = _people(session, order=True)
    return [
        AdminUserRead(
            id=u.id,
            name=u.name,
            email=u.email,
            picture=u.picture,
            createdAt=u.created_at,
            lastSeenAt=u.last_seen_at,
            uiLang=u.ui_lang,
            mainLang=words[u.id].most_common(1)[0][0] if words.get(u.id) else "",
            words=dict(words.get(u.id, {})),
            daysActive=days[u.id],
            aiProvider=u.ai_provider,
            admin=is_admin(u),
            adminByConfig=email_is_admin(u.email),
        )
        for u in rows
    ]


@router.put("/users/{user_id}/admin", status_code=204)
def set_admin(user_id: str, data: AdminSet, me: AdminUser, session: SessionDep) -> None:
    """Make someone admin, or not. Your own rights and those from TELL_ADMIN_EMAILS stay: no one locks the door."""
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(404, "User not found")
    if not data.admin and (user.id == me.id or email_is_admin(user.email)):
        raise HTTPException(400, "This admin can’t be removed here")
    user.is_admin = data.admin
    session.add(user)
    session.commit()


@router.get("/feedback", response_model=list[FeedbackRead])
def feedback(_: AdminUser, session: SessionDep):
    rows = session.exec(
        select(Feedback, User).join(User, col(User.id) == Feedback.user_id).order_by(col(Feedback.created_at).desc())
    ).all()
    return [
        FeedbackRead(
            id=f.id,
            text=f.text,
            page=f.page,
            lang=f.lang,
            createdAt=f.created_at,
            done=f.done,
            userName=u.name,
            userEmail=u.email,
        )
        for f, u in rows
    ]


@router.patch("/feedback/{feedback_id}", status_code=204)
def update_feedback(feedback_id: str, data: FeedbackUpdate, _: AdminUser, session: SessionDep) -> None:
    f = session.get(Feedback, feedback_id)
    if f is None:
        raise HTTPException(404, "Feedback not found")
    f.done = data.done
    session.add(f)
    session.commit()


@router.delete("/feedback/{feedback_id}", status_code=204)
def delete_feedback(feedback_id: str, _: AdminUser, session: SessionDep) -> None:
    f = session.get(Feedback, feedback_id)
    if f is not None:
        session.delete(f)
        session.commit()
