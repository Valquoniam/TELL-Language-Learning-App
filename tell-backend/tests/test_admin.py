"""The admin page: only admins see it, it counts visits, and feedback reaches it."""

from fastapi.testclient import TestClient
from test_auth import google, login  # noqa: F401  (the google fixture)

from tell_backend.core.config import settings
from tell_backend.main import app


def test_feedback_reaches_the_admin_page(client):
    # Sign-in off: the single local user is the admin
    assert client.get("/api/auth/me").json()["isAdmin"] is True
    r = client.post("/api/feedback", json={"text": "  The song page is great  ", "page": "songs", "lang": "de"})
    assert r.status_code == 201
    assert client.post("/api/feedback", json={"text": ""}).status_code == 422
    items = client.get("/api/admin/feedback").json()
    f = next(x for x in items if x["text"] == "The song page is great")
    assert f["page"] == "songs" and not f["done"]
    open_before = client.get("/api/admin/stats").json()["openFeedback"]
    assert client.patch(f"/api/admin/feedback/{f['id']}", json={"done": True}).status_code == 204
    assert client.get("/api/admin/stats").json()["openFeedback"] == open_before - 1
    assert client.delete(f"/api/admin/feedback/{f['id']}").status_code == 204
    assert all(x["id"] != f["id"] for x in client.get("/api/admin/feedback").json())


def test_stats_count_today_and_the_learned_language(client):
    client.post("/api/words", json={"lang": "sv", "word": "hej", "en": "hi"})
    s = client.get("/api/admin/stats").json()
    assert s["users"] >= 1 and s["activeToday"] >= 1 and s["active7"] >= s["activeToday"]
    assert len(s["days"]) == 30 and s["days"][-1]["users"] >= 1  # today, last
    me = next(u for u in client.get("/api/admin/users").json() if u["id"] == "local")
    assert me["words"].get("sv", 0) >= 1 and me["mainLang"] and me["daysActive"] >= 1 and me["lastSeenAt"] > 0


def test_only_admins_see_the_admin_page_and_can_make_admins(google, monkeypatch):  # noqa: F811
    monkeypatch.setattr(settings, "admin_emails", ["alice@example.com"])
    alice, bob = login("tok-alice"), login("tok-bob")
    assert alice.get("/api/auth/me").json()["isAdmin"] is True
    assert bob.get("/api/auth/me").json()["isAdmin"] is False
    for path in ("/api/admin/stats", "/api/admin/users", "/api/admin/feedback"):
        assert bob.get(path).status_code == 403
    assert TestClient(app).get("/api/admin/stats").status_code == 401

    # Bob's feedback reaches Alice, with his name
    bob.post("/api/feedback", json={"text": "Add Japanese please", "page": "words"})
    assert any(f["userEmail"] == "bob@example.com" for f in alice.get("/api/admin/feedback").json())

    listed = alice.get("/api/admin/users").json()
    assert all(u["id"] != "local" for u in listed)  # sign-in on: the local user (made by the tests above) is hidden
    users = {u["email"]: u for u in listed}
    assert users["alice@example.com"]["adminByConfig"] and not users["bob@example.com"]["admin"]
    bob_id, alice_id = users["bob@example.com"]["id"], users["alice@example.com"]["id"]
    assert alice.put(f"/api/admin/users/{bob_id}/admin", json={"admin": True}).status_code == 204
    assert bob.get("/api/admin/stats").status_code == 200
    # No one removes an admin from TELL_ADMIN_EMAILS, nor their own rights
    assert bob.put(f"/api/admin/users/{alice_id}/admin", json={"admin": False}).status_code == 400
    assert bob.put(f"/api/admin/users/{bob_id}/admin", json={"admin": False}).status_code == 400
    assert alice.put(f"/api/admin/users/{bob_id}/admin", json={"admin": False}).status_code == 204
    assert bob.get("/api/admin/stats").status_code == 403
    assert alice.put("/api/admin/users/nobody/admin", json={"admin": True}).status_code == 404
