"""Production: the backend also serves the built frontend (one address for app and API)."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from tell_backend.main import serve_frontend


def test_serves_the_built_app(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<div id=root></div>")
    (tmp_path / "assets" / "index-abc123.js").write_text("console.log(1)")
    (tmp_path / "icon.svg").write_text("<svg/>")
    app = FastAPI()

    @app.get("/api/health")
    def health():
        return {"ok": True}

    serve_frontend(app, tmp_path)
    c = TestClient(app)

    assert c.get("/api/health").json() == {"ok": True}
    assert c.get("/api/nope").status_code == 404  # unknown API paths stay errors, not the page
    page = c.get("/")
    assert "root" in page.text and page.headers["cache-control"] == "no-cache"
    assert "root" in c.get("/some/deep/link").text  # any app path gets the page
    js = c.get("/assets/index-abc123.js")
    assert js.status_code == 200 and "immutable" in js.headers["cache-control"]
    assert c.get("/icon.svg").text == "<svg/>"
    assert "root" in c.get("/../../etc/passwd").text  # nothing outside the build folder


def _deploy_script():
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parent.parent / "scripts" / "deploy.py"
    spec = importlib.util.spec_from_file_location("deploy_script", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_deploy_puts_secrets_in_secret_manager_and_the_rest_in_plain_settings(tmp_path):
    d = _deploy_script()
    env = {
        "DATABASE_URL": "postgresql://u:p@h/db", "GOOGLE_CLIENT_ID": "id", "SESSION_SECRET": "sess-9f2e", "SECRET_KEY": "key-41ab",
        "ALLOWED_EMAILS": "a@b.c,d@e.f", "ADMIN_EMAILS": "a@b.c", "LLM_MODE": "vllm", "OPENAI_API_KEY": "sk-x", "VLLM_URL": "http://localhost",
    }  # fmt: skip
    plain, secrets = d.plan(env)
    assert plain == {
        "TELL_GOOGLE_CLIENT_ID": "id",
        "TELL_ALLOWED_EMAILS": "a@b.c,d@e.f",
        "TELL_ADMIN_EMAILS": "a@b.c",
        "TELL_LLM_MODE": "fake",
    }
    assert set(secrets) == {"TELL_DATABASE_URL", "TELL_SESSION_SECRET", "TELL_SECRET_KEY", "TELL_OPENAI_API_KEY"}

    cmd = d.deploy_command("europe-west1", tmp_path / "f.yaml", list(secrets))
    joined = " ".join(cmd)
    assert (
        "TELL_DATABASE_URL=tell-database-url:latest" in joined
        and "TELL_OPENAI_API_KEY=tell-openai-api-key:latest" in joined
    )
    assert not any(v in joined for v in secrets.values())  # no secret value on the command line


def test_deploy_refuses_without_sign_in():
    import pytest

    with pytest.raises(SystemExit, match="TELL_GOOGLE_CLIENT_ID"):
        _deploy_script().plan({"DATABASE_URL": "x", "SESSION_SECRET": "s", "SECRET_KEY": "k", "ALLOWED_EMAILS": "a"})


def test_api_answers_are_never_kept_by_a_shared_cache(client):
    assert client.get("/api/words?lang=de").headers["cache-control"] == "private, no-cache"
    assert client.get("/api/levels/starters?lang=de").headers["cache-control"] == "public, max-age=86400"


def test_session_cookie_survives_firebase_hosting():
    from tell_backend.core.security import SESSION_COOKIE

    assert SESSION_COOKIE == "__session"  # Firebase Hosting drops every other cookie


def test_deploy_keeps_only_the_newest_images(monkeypatch):
    d = _deploy_script()
    listed = "\n".join(
        f"sha256:{i}" for i in range(8)
    )  # newest first, as gcloud lists them with --sort-by=~CREATE_TIME
    assert d.old_images(listed) == ["sha256:5", "sha256:6", "sha256:7"]
    assert d.old_images("sha256:a\nsha256:b") == []

    calls = []

    def fake_gcloud(*args, **_):
        calls.append(args)
        out = listed if args[:4] == ("artifacts", "docker", "images", "list") else ""
        return type("R", (), {"returncode": 0, "stdout": out, "stderr": ""})()

    monkeypatch.setattr(d, "gcloud", fake_gcloud)
    assert d.prune_images("proj", "europe-west1") == 3
    deleted = [a[4] for a in calls if a[:4] == ("artifacts", "docker", "images", "delete")]
    assert deleted == [f"europe-west1-docker.pkg.dev/proj/cloud-run-source-deploy/tell@sha256:{i}" for i in (5, 6, 7)]
