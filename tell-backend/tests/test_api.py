import pytest
from sqlmodel import Session

from tell_backend.db import engine
from tell_backend.models import Word


def test_health(client):
    assert client.get("/api/health").json()["llm_mode"] == "fake"
    assert "de" in client.get("/api/meta").json()["languages"]


def test_word_lifecycle(client):
    r = client.post("/api/words", json={"lang": "de", "word": " Hund ", "art": "der", "plural": "Hunde", "en": "dog"})
    assert r.status_code == 201
    w = r.json()
    assert w["word"] == "Hund" and w["art"] == "der" and w["box"] == 0 and "user_id" not in w
    assert client.get(f"/api/words/{w['id']}").json()["en"] == "dog"
    assert any(x["id"] == w["id"] for x in client.get("/api/words?lang=de").json())

    # PATCH only changes what is sent; an invalid article is dropped
    u = client.patch(f"/api/words/{w['id']}", json={"en": "hound", "art": "xx"}).json()
    assert u["en"] == "hound" and u["art"] == "" and u["plural"] == "Hunde"

    r = client.post(f"/api/words/{w['id']}/review", json={"knew": True, "first_interval_minutes": 10}).json()
    assert r["box"] == 1 and r["due"] > 1_700_000_000_000
    r = client.post(f"/api/words/{w['id']}/review", json={"knew": False}).json()
    assert r["box"] == 0 and r["due"] == 0

    assert client.delete(f"/api/words/{w['id']}").status_code == 204
    assert client.get(f"/api/words/{w['id']}").status_code == 404
    assert client.delete(f"/api/words/{w['id']}").status_code == 404


def test_verb_forms(client):
    w = client.post("/api/words", json={"lang": "de", "type": "verb", "word": "machen", "art": "der"}).json()
    assert w["conj"] and w["pp"] == "gemacht" and w["art"] == "" and w["sents"]
    names = [t["name"] for t in w["conj"]]
    assert names == [
        "Präsens",
        "Präteritum",
        "Perfekt",
        "Plusquamperfekt",
        "Futur I",
        "Konjunktiv I",
        "Konjunktiv II",
        "Imperativ",
    ]

    # An old entry with fewer tenses gets the full set back with ?force=true; without it, enrich is a no-op
    with Session(engine) as s:
        row = s.get(Word, w["id"])
        row.conj = [{"name": "Präsens", "forms": ["ich mache"]}]
        s.add(row)
        s.commit()
    assert len(client.post(f"/api/words/{w['id']}/enrich").json()["conj"]) == 1
    assert len(client.post(f"/api/words/{w['id']}/enrich?force=true").json()["conj"]) == 8

    # Turning it into a plain word removes the forms
    u = client.patch(f"/api/words/{w['id']}", json={"type": "word"}).json()
    assert u["conj"] is None and u["pp"] == ""
    client.delete(f"/api/words/{w['id']}")


def test_levels(client):
    assert any(s["word"] == "Hund" for s in client.get("/api/levels/starters?lang=de").json())
    added = client.post("/api/levels/A1/starters", json={"lang": "de"}).json()
    assert added and all(w["lvl"] == "A1" for w in added)
    assert client.post("/api/levels/A1/starters", json={"lang": "de"}).json() == []

    gehen = next(w for w in added if w["word"] == "gehen")
    # Starter verbs come conjugated (by rule), so enriching them is a no-op
    assert gehen["type"] == "verb" and gehen["pp"] == "gegangen" and gehen["aux"] == "sein" and len(gehen["conj"]) == 8
    assert client.post(f"/api/words/{gehen['id']}/enrich").json()["conj"] == gehen["conj"]
    assert len([w for w in added if w["type"] == "verb"]) >= 30 and all(w["conj"] for w in added if w["type"] == "verb")
    # …and adjectives with their comparison, endings and opposite (what the card asks for)
    gross = next(w for w in added if w["word"] == "groß")
    assert {g["name"]: g["forms"] for g in gross["conj"]}["Steigerung"] == ["groß", "größer", "am größten"]
    assert {g["name"]: g["forms"] for g in gross["conj"]}["Gegenteil"] == ["klein"]
    assert all(w["conj"] for w in added if w["type"] == "adj")

    assert client.post("/api/levels/B1/generate-words", json={"lang": "de"}).json()
    assert client.post("/api/levels/B1/generate-idioms", json={"lang": "de"}).json()


def test_ai_endpoints(client):
    r = client.post("/api/ai/autofill", json={"lang": "de", "text": "chien"}).json()
    assert r["word"] and r["art"] == "der"
    assert (
        client.post("/api/ai/suggest-word", json={"lang": "de", "type": "idiom", "lvl": "B2"}).json()["type"] == "idiom"
    )
    assert client.post("/api/ai/suggest-sentence", json={"lang": "de", "word": "Hund"}).json()["sentence"]
    c = client.post("/api/ai/check-sentence", json={"lang": "de", "word": "Hund", "text": "Der Hund bellt."}).json()
    assert c["ok"] is True
    x = client.post("/api/ai/exercise", json={"lang": "de", "source": "en", "lvl": "A2"}).json()
    assert x["src"] and x["translation"]
    body = {"lang": "de", "src": x["src"], "reference": x["translation"], "text": "Hallo"}
    assert "ok" in client.post("/api/ai/exercise/check", json=body).json()
    t = client.post("/api/ai/translate", json={"lang": "de", "text": "Ich bin müde"}).json()
    assert t["target"] and 0 <= t["naturalness"] <= 100
    t = client.post("/api/ai/translate", json={"lang": "de", "text": "ich habe meine bewerbung gesendet", "ui": "en"})
    t = t.json()
    assert t["corrected"] == "ich habe meine Bewerbung gesendet"
    assert t["mistakes"] == [{"wrong": "bewerbung", "right": "Bewerbung", "why": t["mistakes"][0]["why"]}]
    assert t["suggestion"]
    assert (
        client.post("/api/ai/lookup", json={"lang": "de", "word": "Herz", "line": "Mein Herz"}).json()["word"] == "Herz"
    )


def test_validation(client):
    assert client.post("/api/ai/autofill", json={"lang": "xx", "text": "a"}).status_code == 422
    assert client.post("/api/words", json={"word": ""}).status_code == 422
    assert client.put("/api/exams/scores/A1/Lesen", json={"score": 101}).status_code == 422


def test_song_lifecycle(client):
    r = client.post("/api/songs", json={"lang": "de", "title": "Lied", "text": "Deine Liebe brennt in meinem Herzen"})
    assert r.status_code == 201
    s = r.json()
    assert [x["id"] for x in client.get("/api/songs?lang=de").json()] == [s["id"]]
    assert client.patch(f"/api/songs/{s['id']}", json={"artist": "Band"}).json()["artist"] == "Band"
    kv = client.post(f"/api/songs/{s['id']}/key-vocab").json()
    assert 0 < len(kv) <= 10
    assert client.delete(f"/api/songs/{s['id']}").status_code == 204
    assert client.get(f"/api/songs/{s['id']}").status_code == 404


def test_a_song_is_translated_line_by_line_into_the_page_language(client, monkeypatch):
    from tell_backend.llm import providers

    text = "Hast du etwas Zeit für mich\n\nDann singe ich ein Lied für dich"
    s = client.post("/api/songs", json={"lang": "de", "title": "99 Luftballons", "text": text}).json()
    r = client.post(f"/api/songs/{s['id']}/translate", json={"ui": "it"}).json()
    assert r["target"] == "it"
    assert r["lines"] == ["[fake] Hast du etwas Zeit für mich", "", "[fake] Dann singe ich ein Lied für dich"]
    # A German page translates a German song into English
    assert client.post(f"/api/songs/{s['id']}/translate", json={"ui": "de"}).json()["target"] == "en"

    calls = []
    real = providers.fake_response
    monkeypatch.setattr(providers, "fake_response", lambda t, p: calls.append(t) or real(t, p))
    client.post(f"/api/songs/{s['id']}/translate", json={"ui": "it"})
    assert "song_translation" not in calls  # kept with the song: made once
    client.patch(f"/api/songs/{s['id']}", json={"text": "Neunundneunzig Luftballons"})
    r = client.post(f"/api/songs/{s['id']}/translate", json={"ui": "it"}).json()
    assert r["lines"] == ["[fake] Neunundneunzig Luftballons"]  # new lyrics, new translation
    assert "song_translation" in calls


def test_exams(client):
    spec = client.get("/api/exams/spec").json()
    assert spec["exams"]["B1"]["Hören"]["parts"][0]["plays"] == 2
    p = client.post("/api/exams/part", json={"level": "A1", "module": "Lesen", "index": 1}).json()
    assert len(p["questions"]) == 5
    assert client.post("/api/exams/part", json={"level": "A1", "module": "Lesen", "index": 9}).status_code == 404
    w = client.post("/api/exams/part", json={"level": "B1", "module": "Schreiben"}).json()
    assert len(w["tasks"]) == 3
    m = client.post("/api/exams/mark", json={"level": "B1", "tasks": w["tasks"], "answers": ["Hallo Julia", "", ""]})
    assert 0 <= m.json()["score"] <= 100 and len(m.json()["tasks"]) == 3

    assert client.put("/api/exams/scores/A1/Lesen", json={"score": 80}).json()["best"] == 80
    assert client.put("/api/exams/scores/A1/Lesen", json={"score": 40}).json()["best"] == 80  # best is kept
    assert {"level": "A1", "module": "Lesen", "best": 80} in client.get("/api/exams/scores").json()
    assert client.delete("/api/exams/scores/A1/Lesen").status_code == 204
    assert client.delete("/api/exams/scores/A1/Lesen").status_code == 404


def test_hand_edited_verb_forms(client):
    w = client.post("/api/words", json={"lang": "de", "type": "verb", "word": "zurücktreten"}).json()
    by = {t["name"]: t["forms"] for t in w["conj"]}
    assert w["pp"] == "zurückgetreten" and w["aux"] == "sein" and len(w["conj"]) == 8
    assert by["Konjunktiv I"][2] == "er/sie/es trete zurück"

    # Changing the participle or auxiliary rewrites Perfekt and Plusquamperfekt
    u = client.patch(f"/api/words/{w['id']}", json={"aux": "haben"}).json()
    by = {t["name"]: t["forms"] for t in u["conj"]}
    assert u["aux"] == "haben" and by["Perfekt"][0] == "ich habe zurückgetreten"

    # A hand-edited table is kept as it is, also when other fields change
    mine = [{"name": "Präsens", "forms": ["ich stehe früh auf"]}]
    u = client.patch(f"/api/words/{w['id']}", json={"conj": mine, "pp": "zurückgetreten", "aux": "sein"}).json()
    assert u["conj"] == mine and u["aux"] == "sein"
    assert client.patch(f"/api/words/{w['id']}", json={"note": "early"}).json()["conj"] == mine
    client.delete(f"/api/words/{w['id']}")

    # Given on creation, they win over the generated ones
    w = client.post("/api/words", json={"lang": "de", "type": "verb", "word": "googeln", "pp": "gegoogelt"}).json()
    assert w["pp"] == "gegoogelt" and len(w["conj"]) == 8
    client.delete(f"/api/words/{w['id']}")


def test_suggested_entry_keeps_its_real_type(client, monkeypatch):
    from tell_backend.api.routes import ai
    from tell_backend.llm import pipeline

    monkeypatch.setattr(ai, "_fresh_starter", lambda *a: None)  # the AI's suggestions, not the starter lists

    def reply(text):
        monkeypatch.setattr(pipeline.GatewayLLM, "_call", lambda self, prompt, *a, **k: text)

    def suggest(type_):
        return client.post("/api/ai/suggest-word", json={"lang": "de", "type": type_}).json()

    # Asked for a word, the model proposes a verb (and even calls it a "word"): it is a verb
    reply('{"type": "word", "word": "wegzaubern", "en": "to magic away", "fr": "faire disparaître"}')
    assert suggest("word")["type"] == "verb"
    # Asked for a verb, it proposes a noun: it is a word, with its article
    reply('{"type": "word", "word": "Zaubertisch", "art": "der", "plural": "Zaubertische"}')
    r = suggest("verb")
    assert r["type"] == "word" and r["art"] == "der"
    # An idiom labelled "word" stays an idiom
    reply('{"type": "word", "word": "Daumen drücken"}')
    assert suggest("idiom")["type"] == "idiom"


def test_suggestions_are_never_already_in_the_deck(client, monkeypatch):
    from tell_backend.api.routes import ai
    from tell_backend.llm import pipeline

    # A starter word not in the deck yet comes first: with its translations, no AI needed
    deck = {w["word"].lower() for w in client.get("/api/words", params={"lang": "es"}).json()}
    for _ in range(5):
        r = client.post("/api/ai/suggest-word", json={"lang": "es", "type": "verb", "lvl": "A1"}).json()
        assert r["type"] == "verb" and r["lvl"] == "A1" and r["word"].lower() not in deck
        assert r["en"] and r["fr"] and r["de"] and r["it"]

    # No starter left: the AI's answer is checked against the whole deck, and asked again when it is there
    monkeypatch.setattr(ai, "_fresh_starter", lambda *a: None)
    client.post("/api/words", json={"lang": "de", "type": "verb", "word": "anfangen", "en": "to begin"})
    replies = iter(['{"type": "verb", "word": "anfangen"}', '{"type": "verb", "word": "aufhören", "en": "to stop"}'])
    monkeypatch.setattr(pipeline.GatewayLLM, "_call", lambda self, prompt, *a, **k: next(replies))
    assert client.post("/api/ai/suggest-word", json={"lang": "de", "type": "verb"}).json()["word"] == "aufhören"

    monkeypatch.setattr(pipeline.GatewayLLM, "_call", lambda self, p, *a, **k: '{"type": "verb", "word": "anfangen"}')
    assert client.post("/api/ai/suggest-word", json={"lang": "de", "type": "verb"}).status_code == 409


def test_duplicate_word_points_to_the_existing_entry(client):
    first = client.post("/api/words", json={"lang": "de", "word": "Ozean", "art": "der"}).json()
    r = client.post("/api/words", json={"lang": "de", "word": " ozean ", "art": "der"})
    assert r.status_code == 409
    body = r.json()
    assert body["code"] == "duplicate" and body["id"] == first["id"] and "already in your deck" in body["detail"]

    # Same spelling, different article or type: different words
    other = client.post("/api/words", json={"lang": "de", "word": "Ozean", "art": "das"})
    assert other.status_code == 201
    # Renaming an entry into an existing one is refused too
    clash = client.patch(f"/api/words/{other.json()['id']}", json={"art": "der"})
    assert clash.status_code == 409
    for w in (first, other.json()):
        client.delete(f"/api/words/{w['id']}")


def test_why_a_word_means_what_it_means(client):
    w = client.post("/api/words", json={"lang": "de", "type": "verb", "word": "abholen", "en": "to pick up"}).json()
    assert w["why"].startswith("ab (off, away) + holen (to fetch)")
    # Words the rules can't take apart can be explained by the AI on demand
    simple = client.post("/api/words", json={"lang": "de", "word": "Quatsch", "art": "der", "en": "nonsense"}).json()
    assert simple["why"] == ""
    assert client.post(f"/api/words/{simple['id']}/explain").json()["why"].startswith("[fake]")
    # Renaming recomputes it; a hand-written one is kept
    u = client.patch(f"/api/words/{w['id']}", json={"word": "nachholen", "en": "to catch up on"}).json()
    assert u["why"].startswith("nach (after) + holen")
    u = client.patch(f"/api/words/{w['id']}", json={"why": "my own note"}).json()
    assert u["why"] == "my own note"
    # Backfill for entries saved before explanations existed
    with Session(engine) as s:
        row = s.get(Word, w["id"])
        row.why = ""
        s.add(row)
        s.commit()
    assert client.post("/api/words/complete-missing?lang=de").json()["updated"] >= 1
    assert client.get(f"/api/words/{w['id']}").json()["why"].startswith("nach (after)")
    for x in (w, simple):
        client.delete(f"/api/words/{x['id']}")


def test_adjective_forms_by_rule(client):
    w = client.post("/api/words", json={"lang": "de", "type": "adj", "word": "dunkel", "en": "dark"}).json()
    groups = {g["name"]: g["forms"] for g in w["conj"]}
    assert groups["Steigerung"] == ["dunkel", "dunkler", "am dunkelsten"]
    assert groups["Mit Nomen"][0].startswith("der dunkle")
    assert groups["Gegenteil"] == ["hell"]
    # An adjective missing its forms gets them from the backfill (no AI)
    with Session(engine) as s:
        row = s.get(Word, w["id"])
        row.conj = None
        s.add(row)
        s.commit()
    assert client.post("/api/words/complete-missing?lang=de").json()["updated"] >= 1
    assert client.get(f"/api/words/{w['id']}").json()["conj"] == w["conj"]
    client.delete(f"/api/words/{w['id']}")


def test_talking_buddy(client):
    # With no messages the buddy opens the conversation
    first = client.post("/api/ai/chat", json={"lang": "de", "lvl": "A1"}).json()
    assert first["reply"] and first["fix"] == ""
    msgs = [{"role": "buddy", "text": first["reply"]}, {"role": "me", "text": "Mir geht es gut"}]
    r = client.post("/api/ai/chat", json={"lang": "de", "lvl": "B1", "topic": "Reisen", "messages": msgs}).json()
    assert r["reply"] and r["en"]
    assert r["fix"] == "Mir geht es gut." and r["tip"]  # the fake model corrects a missing full stop
    msgs[-1]["text"] = "Mir geht es gut, danke!"
    assert client.post("/api/ai/chat", json={"lang": "de", "messages": msgs}).json()["fix"] == ""
    bad = client.post("/api/ai/chat", json={"lang": "de", "lvl": "Z9"})
    assert bad.status_code == 422


def test_buddy_prompt_mentions_level_topic_and_last_message():
    from tell_backend.llm import prompts as P

    text = P.BUDDY_CHAT.format(
        name="Lena", N="German", lvl="A2", guide="simple words", topic="Café", history="Learner: Hallo", last="Hallo"
    )
    assert "CEFR A2" in text and "Topic of the chat: Café" in text and 'last message: """Hallo"""' in text
    opening = P.BUDDY_CHAT.format(name="Lena", N="German", lvl="A1", guide="", topic="", history="", last="")
    assert "Start the conversation" in opening


def test_deck_sync_sends_only_what_changed(client):
    full = client.get("/api/words?lang=de").json()
    first = client.get("/api/words/changes?lang=de&since=0").json()
    assert first["count"] == len(full) and len(first["words"]) == len(full)
    since = first["now"] + 2000  # as if a while had passed since that sync
    import time

    time.sleep(0.01)
    w = client.post("/api/words", json={"lang": "de", "word": "Nachzügler", "art": "der", "en": "latecomer"}).json()
    nothing_else = client.get(f"/api/words/changes?lang=de&since={since}").json()
    assert [x["word"] for x in nothing_else["words"]] == ["Nachzügler"] and nothing_else["count"] == len(full) + 1
    # A review is a change too
    client.post(f"/api/words/{w['id']}/review", json={"knew": True})
    again = client.get(f"/api/words/changes?lang=de&since={nothing_else['now'] + 1999}").json()
    assert [x["box"] for x in again["words"]] == [1]
    client.delete(f"/api/words/{w['id']}")
    assert client.get(f"/api/words/changes?lang=de&since={since}").json()["count"] == len(full)


def test_starters_are_cached_by_the_browser(client):
    r = client.get("/api/levels/starters?lang=de")
    assert r.headers["cache-control"].startswith("public") and r.headers["etag"]
    assert client.get("/api/levels/starters?lang=de", headers={"If-None-Match": r.headers["etag"]}).status_code == 304


@pytest.mark.parametrize("lang", ["es", "it", "pt", "sv", "nl", "fr", "ru", "sw"])
def test_every_language_has_its_starter_list(client, lang):
    """Every language has over 1,000 starters from A1 to C1, with valid articles, served like German's."""
    from tell_backend.data.languages import LANGS

    items = client.get(f"/api/levels/starters?lang={lang}").json()
    assert len(items) >= 1000
    assert {e["type"] for e in items} == {"word", "verb", "adj", "idiom", "pattern"}
    assert {e["lvl"] for e in items} == {"A1", "A2", "B1", "B2", "C1"}
    for e in items:
        assert e["en"] and (e["fr"] or lang == "fr"), e
        if e["type"] == "word" and not e.get("conj"):  # (determiners, with their forms, have no article)
            assert e["art"] in LANGS[lang]["arts"], e  # every noun has its article (Italian l’ included)
        else:
            assert not e["art"], e
    words = [e["word"].lower() for e in items]
    assert len(words) == len(set(words))  # the deck would skip a second one with the same spelling


def test_swedish_is_a_language(client):
    r = client.post("/api/ai/chat", json={"lang": "sv", "lvl": "A1", "messages": []})
    assert r.status_code == 200
    w = client.post("/api/words", json={"lang": "sv", "word": "hund", "art": "en", "plural": "hundar", "en": "dog"})
    assert w.status_code == 201 and w.json()["art"] == "en"
    client.delete(f"/api/words/{w.json()['id']}")


def test_missing_meanings_are_filled(client):
    """An entry with only its English meaning gets the starter list's German and Italian ones on the next load; an
    entry no list has gets one from the AI, in the user's language."""
    w = client.post("/api/words", json={"lang": "es", "word": "casa", "art": "la", "en": "house"}).json()
    assert not w["it"]
    mine = client.post("/api/words", json={"lang": "es", "word": "zzpalabra", "en": "made-up word"}).json()
    words = {x["word"]: x for x in client.get("/api/words", params={"lang": "es"}).json()}
    assert words["casa"]["it"] and words["casa"]["de"] and words["casa"]["fr"]
    assert not words["zzpalabra"]["it"]  # in no list

    r = client.post("/api/words/translate-missing", json={"lang": "es"}).json()
    assert [w["word"] for w in r["words"]] == ["zzpalabra"] and r["left"] == 0
    got = client.get(f"/api/words/{mine['id']}").json()
    assert (got["fr"], got["de"], got["it"]) == (
        "[fake fr] made-up word",
        "[fake de] made-up word",
        "[fake it] made-up word",
    )
    for x in (w, mine):
        client.delete(f"/api/words/{x['id']}")
