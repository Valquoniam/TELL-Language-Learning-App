"""Live AI checks: the app's AI features against a REAL model, looking for bad behaviour.

The normal tests (../tests) use a fake model with canned answers: they prove the plumbing, never how a real model
behaves. These send real requests through the API to the model you choose and check the answers make sense, e.g. the
talking buddy echoing the learner instead of answering (a real bug Qwen 4B had). Slow-ish (~1–3 s per call) and a
model is never 100 % consistent, so they are not part of `make check`: run `make test-ai` after changing a prompt,
a validator or the model.

    make test-ai                          # the model in .env / Settings default: TELL_LIVE_PROVIDER=vllm
    make test-ai PROVIDER=claude          # any provider configured in tell-backend/.env
"""

import os
import tempfile

# Before the app is imported: a throw-away database, no Google sign-in, the chosen provider.
os.environ["TELL_DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "live.db")
os.environ["TELL_GOOGLE_CLIENT_ID"] = ""
os.environ["TELL_LLM_MODE"] = os.environ.get("TELL_LIVE_PROVIDER", "vllm")
os.environ.setdefault("TELL_SECRET_KEY", "live-test")

import pytest
from fastapi.testclient import TestClient

from tell_backend.db.migrate import upgrade
from tell_backend.llm.client import resolve
from tell_backend.llm.providers import PROVIDERS, Creds
from tell_backend.main import app


@pytest.fixture(scope="session")
def client():
    upgrade(os.environ["TELL_DATABASE_URL"])
    provider, model = resolve()
    p = PROVIDERS.get(provider)
    if provider == "fake" or not p or not p.configured(Creds.for_user()):
        pytest.skip(f"no real AI to test: TELL_LIVE_PROVIDER={provider} isn't configured")
    with TestClient(app) as c:
        r = c.post("/api/settings/ai/test", json={})
        if r.status_code != 200 or not r.json().get("ok", True):
            pytest.skip(f"{provider} isn't answering: {r.text[:200]}")
        print(f"\nLive AI checks against {provider} · {model or 'served model'}")
        yield c


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: long generations (levels, exams)")
