"""Feedback left from the app, read by the admins."""

from fastapi import APIRouter

from ...models import Feedback
from ...schemas.admin import FeedbackIn
from ..deps import CurrentUser, SessionDep

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("", status_code=201)
def leave_feedback(data: FeedbackIn, session: SessionDep, user: CurrentUser) -> dict:
    session.add(Feedback(user_id=user.id, text=data.text.strip(), page=data.page, lang=data.lang))
    session.commit()
    return {"ok": True}
