"""TELL backend: FastAPI + LangChain/LangGraph API for The Educative Language Learner."""


def main() -> None:
    """`uv run tell-backend`: apply database migrations, then start the dev server."""
    import uvicorn

    from .db.migrate import upgrade

    upgrade()
    uvicorn.run("tell_backend.main:app", host="0.0.0.0", port=8000, reload=True)


def serve() -> None:
    """`tell-serve` (production, e.g. in the Docker image): apply migrations, then serve on $PORT without reload.
    --proxy-headers: behind the host's HTTPS proxy, request URLs are https:// as the browser sees them."""
    import os
    import time

    import uvicorn

    from .core.config import settings
    from .db.migrate import upgrade_if_needed

    # Hosts that scale to zero restart often: without a fixed secret everyone would be signed out each time.
    if settings.google_client_id and not settings.session_secret:
        raise SystemExit("TELL_SESSION_SECRET is required in production (see the README, Deploying).")
    # Each step's time in the logs: a cold start is what the first visitor of the day waits for
    t0 = time.perf_counter()
    ran = upgrade_if_needed()
    t1 = time.perf_counter()
    from .main import app

    t2 = time.perf_counter()
    print(
        f"startup: database {t1 - t0:.2f} s ({'migrated' if ran else 'up to date'}), app {t2 - t1:.2f} s",
        flush=True,
    )
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8000")),
        proxy_headers=True,
        forwarded_allow_ips="*",
        workers=1,
    )
