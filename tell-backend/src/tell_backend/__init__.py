"""TELL backend: FastAPI + LangChain/LangGraph API for the Wortschatz vocabulary trainer."""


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

    import uvicorn

    from .core.config import settings
    from .db.migrate import upgrade

    # Hosts that scale to zero restart often: without a fixed secret everyone would be signed out each time.
    if settings.google_client_id and not settings.session_secret:
        raise SystemExit("TELL_SESSION_SECRET is required in production (see the README, Deploying).")
    upgrade()
    uvicorn.run(
        "tell_backend.main:app",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8000")),
        proxy_headers=True,
        forwarded_allow_ips="*",
        workers=1,
    )
