"""Daily progress: reviews, words learned, writing and talking are counted per local day, with a streak."""

from datetime import date, datetime, timedelta

from tell_backend.services.activity import _streaks, day_of, zone


def _today(client, tz="UTC"):
    return client.get("/api/progress?days=0", headers={"X-Timezone": tz}).json()


def test_reviews_and_learned_words_are_counted(client):
    before = _today(client)["today"]
    w = client.post("/api/words", json={"lang": "de", "word": "Fortschritt", "art": "der", "en": "progress"}).json()
    for _ in range(4):  # box 0 → 4: the fourth right answer makes it "known"
        client.post(f"/api/words/{w['id']}/review", json={"knew": True})
    client.post(f"/api/words/{w['id']}/review", json={"knew": False})
    after = _today(client)
    t = after["today"]
    assert t["reviews"] - before["reviews"] == 5
    assert t["correct"] - before["correct"] == 4
    assert t["learned"] - before["learned"] == 1
    assert t["added"] - before["added"] == 1
    assert after["streak"] >= 1 and after["best"] >= after["streak"] and after["days"] == []
    client.delete(f"/api/words/{w['id']}")


def test_writing_and_talking_are_counted(client):
    before = _today(client)["today"]
    client.post("/api/ai/check-sentence", json={"lang": "de", "word": "Hund", "text": "Der Hund schläft."})
    client.post("/api/ai/chat", json={"lang": "de", "messages": [{"role": "me", "text": "Hallo!"}]})
    t = _today(client)["today"]
    assert t["written"] - before["written"] == 1
    assert t["talked"] - before["talked"] == 1


def test_calendar_has_the_asked_days_oldest_first(client):
    p = client.get("/api/progress?days=30", headers={"X-Timezone": "Europe/Paris"}).json()
    days = [d["day"] for d in p["days"]]
    assert len(days) == 30 and days == sorted(days) and days[-1] == p["today"]["day"]
    assert client.get("/api/progress?days=999").status_code == 422


def test_unknown_time_zone_falls_back_to_utc(client):
    assert _today(client, "Not/AZone")["today"]["day"] == datetime.now(zone("UTC")).date().isoformat()


def test_days_follow_the_users_time_zone():
    ms = int(datetime(2026, 3, 1, 23, 30, tzinfo=zone("UTC")).timestamp() * 1000)
    assert day_of(ms, zone("UTC")) == "2026-03-01"
    assert day_of(ms, zone("Europe/Paris")) == "2026-03-02"  # 00:30 in Paris
    assert day_of(ms, zone("America/New_York")) == "2026-03-01"


def test_streaks():
    now = date(2026, 5, 10)
    days = lambda *ds: {(now - timedelta(days=d)).isoformat() for d in ds}
    assert _streaks(set(), now) == (0, 0)
    assert _streaks(days(0, 1, 2), now) == (3, 3)
    assert _streaks(days(1, 2), now) == (2, 2)  # not done today yet: still alive
    assert _streaks(days(2, 3), now) == (0, 2)  # missed yesterday: broken
    assert _streaks(days(0, 5, 6, 7, 8), now) == (1, 4)
