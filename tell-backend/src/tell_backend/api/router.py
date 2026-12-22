from fastapi import APIRouter

from .routes import ai, auth, exams, levels, progress, settings, songs, system, words

api_router = APIRouter(prefix="/api")
for r in (
    system.router,
    auth.router,
    words.router,
    levels.router,
    ai.router,
    songs.router,
    exams.router,
    settings.router,
    progress.router,
):
    api_router.include_router(r)
