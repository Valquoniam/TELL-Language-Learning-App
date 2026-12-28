import pytest
from fastapi.testclient import TestClient

from tell_backend.core import security
from tell_backend.core.config import settings
from tell_backend.main import app

ACCOUNTS = {
    "tok-alice": {"sub": "g-alice", "email": "alice@example.com", "email_verified": True, "name": "Alice"},
    "tok-bob": {"sub": "g-bob", "email": "bob@example.com", "email_verified": True, "name": "Bob"},
    "tok-eve": {"sub": "g-eve", "email": "eve@example.com", "email_verified": False},
}


def fake_verify(credential: str) -> dict:
    if credential not in ACCOUNTS:
        raise ValueError("bad token")
    return ACCOUNTS[credential]


@pytest.fixture
def google(monkeypatch):
    monkeypatch.setattr(settings, "google_client_id", "test-client.apps.googleusercontent.com")
    monkeypatch.setattr(security, "verify_google_token", fake_verify)


def login(token: str) -> TestClient:
    c = TestClient(app)
    r = c.post("/api/auth/google", json={"credential": token})
    assert r.status_code == 200, r.text
    return c


def test_config_without_google(client):
    assert client.get("/api/auth/config").json() == {"googleClientId": "", "authRequired": False}
    assert client.get("/api/auth/me").json()["id"] == "local"


def test_requires_sign_in(google):
    c = TestClient(app)
    assert c.get("/api/auth/config").json()["authRequired"] is True
    assert c.get("/api/words?lang=de").status_code == 401
    assert c.post("/api/ai/translate", json={"lang": "de", "text": "Hallo"}).status_code == 401
    assert c.get("/api/exams/spec").status_code == 401
    c.cookies.set(security.SESSION_COOKIE, "forged")
    assert c.get("/api/words?lang=de").status_code == 401


def test_rejected_logins(google, monkeypatch):
    c = TestClient(app)
    assert c.post("/api/auth/google", json={"credential": "garbage"}).status_code == 401
    assert c.post("/api/auth/google", json={"credential": "tok-eve"}).status_code == 401  # unverified email
    monkeypatch.setattr(settings, "allowed_emails", ["alice@example.com"])
    assert c.post("/api/auth/google", json={"credential": "tok-bob"}).status_code == 403
    assert c.post("/api/auth/google", json={"credential": "tok-alice"}).status_code == 200


def test_users_only_see_their_own_data(google):
    alice, bob = login("tok-alice"), login("tok-bob")
    assert alice.get("/api/auth/me").json()["email"] == "alice@example.com"

    w = alice.post("/api/words", json={"lang": "de", "word": "Geheimnis"}).json()
    s = alice.post("/api/songs", json={"lang": "de", "title": "Mein Lied", "text": "la la"}).json()
    alice.put("/api/exams/scores/A1/Lesen", json={"score": 90})

    assert all(x["word"] != "Geheimnis" for x in bob.get("/api/words?lang=de").json())
    assert bob.get("/api/songs?lang=de").json() == []
    assert bob.get("/api/exams/scores").json() == []
    assert bob.patch(f"/api/words/{w['id']}", json={"word": "hacked"}).status_code == 404
    assert bob.get(f"/api/words/{w['id']}").status_code == 404
    assert bob.delete(f"/api/words/{w['id']}").status_code == 404
    assert bob.delete(f"/api/songs/{s['id']}").status_code == 404
    assert bob.post(f"/api/words/{w['id']}/review", json={"knew": True}).status_code == 404

    # Signing in again returns the same account
    assert login("tok-alice").get("/api/auth/me").json()["id"] == alice.get("/api/auth/me").json()["id"]

    alice.post("/api/auth/logout")
    assert alice.get("/api/words?lang=de").status_code == 401


def test_first_google_account_takes_over_local_data(client, google):
    # Made while sign-in was off (the local user)…
    monkeypatch_off = settings.google_client_id
    settings.google_client_id = ""
    try:
        w = client.post("/api/words", json={"word": "Brücke", "art": "die", "lang": "de"}).json()
    finally:
        settings.google_client_id = monkeypatch_off
    # …belongs to the first account that signs in, not to the next ones.
    carol = {"sub": "g-carol", "email": "carol@example.com", "email_verified": True, "name": "Carol"}
    ACCOUNTS["tok-carol"] = carol
    try:
        c = login("tok-carol")
        assert w["id"] in [x["id"] for x in c.get("/api/words?lang=de").json()]
        assert w["id"] not in [x["id"] for x in login("tok-bob").get("/api/words?lang=de").json()]
        c.delete(f"/api/words/{w['id']}")
    finally:
        del ACCOUNTS["tok-carol"]


def test_the_user_chooses_their_language(client):
    from tell_backend.api.routes.auth import ui_lang_from

    assert client.put("/api/auth/language", json={"uiLang": "de"}).json()["ui_lang"] == "de"
    assert client.get("/api/auth/me").json()["ui_lang"] == "de"
    assert client.put("/api/auth/language", json={"uiLang": "es"}).status_code == 422  # not an app language yet
    client.put("/api/auth/language", json={"uiLang": "en"})
    assert ui_lang_from("de-AT") == "de" and ui_lang_from("it") == "it" and ui_lang_from("pt-BR") == ""


def test_cards_keep_german_and_italian_translations(client):
    w = client.post("/api/words", json={"lang": "es", "word": "perro", "en": "dog", "de": "Hund", "it": "cane"}).json()
    assert (w["de"], w["it"]) == ("Hund", "cane")
    assert client.patch(f"/api/words/{w['id']}", json={"it": "cane, cagnolino"}).json()["it"] == "cane, cagnolino"
    client.delete(f"/api/words/{w['id']}")


def test_the_walkthrough_is_marked_done_on_the_account(client):
    assert client.get("/api/auth/me").json()["walkthrough"] == 0  # never done: it opens once
    me = client.put("/api/auth/walkthrough", json={"version": 1}).json()
    assert me["walkthrough"] == 1
    assert client.get("/api/auth/me").json()["walkthrough"] == 1
    assert client.put("/api/auth/walkthrough", json={"version": -1}).status_code == 422
    client.put("/api/auth/walkthrough", json={"version": 0})
