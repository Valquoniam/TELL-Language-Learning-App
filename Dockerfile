# TELL in one image: the React app is built, then served by the FastAPI backend with the API (one address).
# Build:  docker build -t tell .        Run:  docker run -p 8000:8000 --env-file tell-backend/.env tell
# The host sets $PORT (Cloud Run, Render, Fly, Koyeb…); migrations run at start.

# ── 1. Frontend → static files ───────────────────────────────────────
FROM node:22-alpine AS front
WORKDIR /app
COPY tell-frontend/package.json tell-frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY tell-frontend/ ./
RUN npx vite build

# ── 2. Backend + the built app ───────────────────────────────────────
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never PYTHONUNBUFFERED=1
WORKDIR /app
# Dependencies first (cached layer while only the code changes)
COPY tell-backend/pyproject.toml tell-backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY tell-backend/ ./
RUN uv sync --frozen --no-dev
COPY --from=front /app/dist ./static

ENV TELL_STATIC_DIR=/app/static TELL_COOKIE_SECURE=true PORT=8000
RUN useradd --uid 10001 tell && chown -R tell /app
USER tell
EXPOSE 8000
CMD ["/app/.venv/bin/tell-serve"]
