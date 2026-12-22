from fastapi import APIRouter, Query

from ...schemas.progress import ProgressOut
from ...services import activity
from ..deps import CurrentUser, SessionDep, TimeZone

router = APIRouter(prefix="/progress", tags=["progress"])


@router.get("", response_model=ProgressOut)
def get_progress(session: SessionDep, user: CurrentUser, tz: TimeZone, days: int = Query(140, ge=0, le=400)):
    """Streak, today's numbers and the last `days` days (words added, cards reviewed, learned, written…).
    days=0: only the streak and today (the header badge)."""
    return activity.summary(session, user.id, tz, days)
