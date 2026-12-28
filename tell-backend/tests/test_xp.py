"""XP and the leaderboard: what each action is worth, what pays only once, and who shows on the ranking."""

from datetime import date

from tell_backend.api.routes.leaderboard import short_name
from tell_backend.models import DailyActivity
from tell_backend.services import xp


def _xp(client):
    p = client.get("/api/progress?days=0").json()
    return p["xp"], p["weekXp"]


def test_actions_earn_xp(client):
    before, week_before = _xp(client)
    w = client.post("/api/words", json={"lang": "de", "word": "Erfahrung", "art": "die", "en": "experience"}).json()
    client.post(f"/api/words/{w['id']}/review", json={"knew": True})  # 1 + 1 for knowing it
    client.post("/api/ai/check-sentence", json={"lang": "de", "word": "Hund", "text": "Der Hund schläft."})
    after, week_after = _xp(client)
    # a word added (2), a card known (2), a sentence (5); the streak bonus may come on top on a first active day
    assert after - before >= 9 and week_after - week_before == after - before
    client.delete(f"/api/words/{w['id']}")


def test_a_lesson_pays_once_and_only_when_passed(client):
    failed = client.post("/api/lessons/de/1/result", json={"grade": 9}).json()
    assert failed == {"best": 9, "passed": False, "xp": 0}
    before, _ = _xp(client)
    passed = client.post("/api/lessons/de/1/result", json={"grade": 16.5}).json()
    assert passed == {"best": 16.5, "passed": True, "xp": 70}
    again = client.post("/api/lessons/de/1/result", json={"grade": 20}).json()
    assert again == {"best": 20, "passed": True, "xp": 0}  # taking it again pays nothing
    assert _xp(client)[0] - before == 70
    assert client.post("/api/lessons/de/999/result", json={"grade": 20}).status_code == 404


def test_a_mock_exam_module_pays_once(client):
    before, _ = _xp(client)
    client.put("/api/exams/scores/B2/Lesen", json={"score": 50})
    client.put("/api/exams/scores/B2/Lesen", json={"score": 90})
    assert _xp(client)[0] - before == 30
    client.delete("/api/exams/scores/B2/Lesen")


def test_a_starter_list_pays_nothing(client):
    before, _ = _xp(client)
    added = client.post("/api/levels/C1/starters", json={"lang": "nl"}).json()
    assert len(added) > 50
    assert _xp(client)[0] - before <= xp.STREAK_MAX  # at most the day's streak bonus, never the words
    for w in added:
        client.delete(f"/api/words/{w['id']}")


def test_streak_bonus_grows_with_the_streak_and_is_capped():
    days = {date(2026, 1, d).isoformat() for d in [1, 2, 3, *range(10, 25)]}
    bonus = xp.streak_bonus(days)
    assert [bonus["2026-01-01"], bonus["2026-01-02"], bonus["2026-01-03"]] == [10, 20, 30]
    assert bonus["2026-01-10"] == 10  # a new streak starts over
    assert bonus["2026-01-24"] == 100  # 15 days in a row: capped


def test_weekly_xp_starts_on_monday():
    assert xp.week_start(date(2026, 12, 31)) == date(2026, 12, 28)  # a Thursday → its Monday
    rows = {
        "2026-12-27": DailyActivity(user_id="u", day="2026-12-27", reviews=10),  # Sunday: last week
        "2026-12-28": DailyActivity(user_id="u", day="2026-12-28", written=1),
    }
    active = set(rows)
    assert xp.total(rows, active, since=date(2026, 12, 28)) == 5 + 20  # the sentence and Monday's bonus (day 2)
    assert xp.total(rows, active) == 10 + 10 + 5 + 20


def test_names_are_shortened():
    assert short_name("Valentin Quoniam") == "Valentin Q."
    assert short_name("Ana Maria da Silva") == "Ana S."
    assert short_name("Cher") == "Cher"
    assert short_name("") == "Learner"


def test_the_leaderboard_shows_me_and_lets_me_leave_it(client):
    client.post("/api/ai/check-sentence", json={"lang": "de", "word": "Hund", "text": "Der Hund schläft."})
    board = client.get("/api/leaderboard?period=all").json()
    assert board["period"] == "all" and board["me"]["me"] and board["me"]["rank"] >= 1
    assert any(r["me"] for r in board["rows"])
    assert "email" not in board["rows"][0]

    assert client.put("/api/leaderboard/visibility", json={"hidden": True}).json() == {"hidden": True}
    hidden = client.get("/api/leaderboard?period=all").json()
    assert hidden["hidden"] and not any(r["me"] for r in hidden["rows"])
    assert hidden["me"]["rank"] == 0 and hidden["me"]["xp"] == board["me"]["xp"]  # still earning XP
    client.put("/api/leaderboard/visibility", json={"hidden": False})
    assert client.get("/api/leaderboard?period=week").json()["period"] == "week"
