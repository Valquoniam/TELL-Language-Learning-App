from fastapi import APIRouter

from .routes import (
    admin,
    ai,
    auth,
    exams,
    feedback,
    grammar,
    leaderboard,
    lessons,
    levels,
    progress,
    settings,
    songs,
    system,
    words,
)

api_router = APIRouter(prefix="/api")
for r in (
    system.router,
    auth.router,
    words.router,
    levels.router,
    lessons.router,
    lessons.ai,
    grammar.router,
    grammar.ai,
    ai.router,
    songs.router,
    exams.router,
    settings.router,
    progress.router,
    leaderboard.router,
    feedback.router,
    admin.router,
):
    api_router.include_router(r)
