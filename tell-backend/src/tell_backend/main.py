import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .api.router import api_router
from .core.config import settings
from .llm.pipeline import LLMTaskError
from .services.vocab import DuplicateWordError

logging.basicConfig(level=logging.INFO)

# The schema is managed by Alembic: run `uv run alembic upgrade head` (the `tell-backend` command does it).
app = FastAPI(title="TELL – Wortschatz API", version="0.2.0")
# The deck (with conjugation tables) is ~0.5 MB of JSON: compressed it is about 5× smaller.
app.add_middleware(GZipMiddleware, minimum_size=1000, compresslevel=9)  # JSON compresses ~5×: worth the CPU
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def private_by_default(request: Request, call_next):
    """API answers are personal: no shared cache (e.g. Firebase Hosting's CDN in front) may keep them, unless the
    route says otherwise (the starter list is the same for everyone)."""
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers.setdefault("Cache-Control", "private, no-cache")
    return response


@app.exception_handler(LLMTaskError)
async def llm_error(_: Request, exc: LLMTaskError):
    if exc.unavailable:
        # The reason is the provider's own message ("Claude answered 401: …", "… isn’t set up …"): shown as a toast.
        return JSONResponse(
            status_code=503, content={"detail": f"AI isn’t available: {exc.reason}", "code": "llm_unavailable"}
        )
    return JSONResponse(
        status_code=502, content={"detail": "The AI gave an unusable answer, try again", "code": "llm_bad_output"}
    )


@app.exception_handler(DuplicateWordError)
async def duplicate_word(_: Request, exc: DuplicateWordError):
    w = exc.existing
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc), "code": "duplicate", "id": w.id, "word": w.word, "art": w.art},
    )


app.include_router(api_router)


def serve_frontend(app: FastAPI, dist: Path) -> None:
    """The built app: hashed files under /assets are cached for a year (their name changes with their content),
    every other path gets index.html, never cached, so a new deployment is picked up at the next visit."""
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")
    index = dist / "index.html"

    @app.middleware("http")
    async def cache_assets(request: Request, call_next):
        response = await call_next(request)
        if request.url.path.startswith("/assets/") and response.status_code == 200:
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        return response

    @app.get("/{path:path}", include_in_schema=False)
    async def spa(path: str):
        if path.startswith("api/"):
            return JSONResponse(status_code=404, content={"detail": "Not Found"})
        file = (dist / path).resolve()
        if path and file.is_file() and file.is_relative_to(dist):  # icon, manifest… from public/
            return FileResponse(file, headers={"Cache-Control": "public, max-age=86400"})
        return FileResponse(index, headers={"Cache-Control": "no-cache"})


if settings.static_dir:
    serve_frontend(app, Path(settings.static_dir).resolve())
