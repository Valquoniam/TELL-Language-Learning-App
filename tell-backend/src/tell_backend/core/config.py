"""Application settings, read from environment variables (prefix TELL_) or a .env file."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="TELL_", extra="ignore")

    # SQLite locally; for Postgres (e.g. Neon): postgresql+psycopg://user:password@host/dbname?sslmode=require
    database_url: str = "sqlite:///./tell.db"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    # Production: the built frontend (tell-frontend/dist) served by this same server, so app and API share one
    # address (no CORS, the session cookie just works). Empty = API only (in development Vite serves the app).
    static_dir: str = ""

    # AI providers (llm/providers.py). Each user picks one in Settings; llm_mode is the default for users who
    # haven't chosen. "fake" returns canned answers so the whole app works offline.
    # A provider is offered as soon as it is configured: Claude and OpenAI need their API key, Ollama its URL.
    llm_mode: str = "fake"  # fake | claude | openai | ollama | vllm
    llm_timeout: float = 180.0
    llm_max_attempts: int = 2

    # Ollama (your GCP server). TELL_LLM_URL / TELL_LLM_MODEL / TELL_LLM_API_KEY kept for compatibility.
    llm_url: str = "http://localhost:11434"
    llm_model: str = "llama3.1"
    llm_api_key: str = ""  # sent as "Authorization: Bearer …" if your server sits behind a proxy that wants one

    # Claude, through the Anthropic API (https://console.anthropic.com → API keys)
    anthropic_api_key: str = ""
    anthropic_url: str = "https://api.anthropic.com"
    claude_model: str = "claude-sonnet-5-5"

    # OpenAI, or any OpenAI-compatible server (Mistral, Groq, OpenRouter…): change openai_url
    openai_api_key: str = ""
    openai_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-5-mini"
    # With a Gemini key and no model chosen, the cheapest model Google lists is used; this one when the list can't
    # be read (Google's alias for its latest Flash-Lite)
    gemini_model: str = "gemini-flash-lite-latest"

    # vLLM (your own GPU, OpenAI-compatible): `make vllm` serves a model on port 8001. Empty model = whichever one
    # the server is running (asked from its /models endpoint).
    vllm_url: str = "http://localhost:8001/v1"
    vllm_model: str = ""
    vllm_api_key: str = ""  # only if you started vLLM with --api-key

    # Encrypts the API keys users paste in Settings (stored in the database). Required for that feature; changing it
    # makes the saved keys unreadable (users paste them again). Generate: python3 -c "import secrets; print(secrets.token_urlsafe(48))"
    secret_key: str = ""

    # Google sign-in. Leave google_client_id empty to run without accounts (one local user).
    google_client_id: str = ""
    # Only these Google accounts may sign in (recommended: your LLM server costs you). Empty = anyone.
    allowed_emails: list[str] = []
    # These Google accounts are always admins (the admin page: usage, users, feedback). JSON list, like allowed_emails.
    admin_emails: list[str] = []
    # Signs the session cookie. Set a long random value in production, or sessions end at each restart.
    session_secret: str = ""
    # Send the cookie over HTTPS only. Turn on in production.
    cookie_secure: bool = False


settings = Settings()
