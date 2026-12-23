import os
import tempfile

# Must be set before the app (and its settings) are imported.
os.environ["TELL_DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["TELL_LLM_MODE"] = "fake"
os.environ["TELL_GOOGLE_CLIENT_ID"] = ""
os.environ["TELL_SECRET_KEY"] = "test-secret-key"
os.environ["TELL_ADMIN_EMAILS"] = "[]"
for _k in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "LLM_URL", "LLM_API_KEY"):
    os.environ["TELL_" + _k] = ""  # the developer's own keys in .env must not leak into the tests

import pytest
from fastapi.testclient import TestClient

from tell_backend.db.migrate import upgrade
from tell_backend.main import app


@pytest.fixture(scope="session", autouse=True)
def migrated_db():
    """Build the schema with the real Alembic migrations (so they are tested too)."""
    upgrade(os.environ["TELL_DATABASE_URL"])


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c
