"""Example sentences translated into the app's language, made once and kept for everyone."""

from tell_backend.llm import providers
from tell_backend.services import sentences


def test_sentences_come_back_translated_into_the_app_language(client):
    r = client.post(
        "/api/ai/sentence-translations",
        json={
            "lang": "de",
            "ui": "fr",
            "sentences": ["Der Hund schläft.", "  Ich  bin müde. ", "", "Der Hund schläft."],
        },
    ).json()
    assert r["target"] == "fr"
    assert r["translations"] == {
        "Der Hund schläft.": "[fake] Der Hund schläft.",
        "  Ich  bin müde. ": "[fake] Ich bin müde.",  # spaces don't make another sentence
    }
    # A German sentence on a German page: into English
    r = client.post("/api/ai/sentence-translations", json={"lang": "de", "ui": "de", "sentences": ["Hallo!"]}).json()
    assert r["target"] == "en"
    big = client.post("/api/ai/sentence-translations", json={"lang": "de", "ui": "en", "sentences": ["x"] * 201})
    assert big.status_code == 422


def test_a_translation_is_made_once_then_kept_for_everyone(client, monkeypatch):
    calls = []
    real = providers.fake_response
    monkeypatch.setattr(providers, "fake_response", lambda t, p: calls.append(t) or real(t, p))
    monkeypatch.setattr(sentences, "cacheable", lambda: True)  # as with a real AI
    body = {"lang": "sv", "ui": "it", "sentences": ["Jag är trött.", "Hunden sover."]}
    first = client.post("/api/ai/sentence-translations", json=body).json()["translations"]
    assert calls.count("translate_sentences") == 1
    again = client.post("/api/ai/sentence-translations", json=body).json()["translations"]
    assert again == first and calls.count("translate_sentences") == 1  # from the cache
    # One new sentence: only it goes to the AI
    body["sentences"].append("Det regnar.")
    client.post("/api/ai/sentence-translations", json=body)
    assert calls.count("translate_sentences") == 2


def test_the_demo_ai_is_never_kept(client, monkeypatch):
    calls = []
    real = providers.fake_response
    monkeypatch.setattr(providers, "fake_response", lambda t, p: calls.append(t) or real(t, p))
    body = {"lang": "nl", "ui": "fr", "sentences": ["Ik ben moe."]}
    client.post("/api/ai/sentence-translations", json=body)
    client.post("/api/ai/sentence-translations", json=body)
    assert calls.count("translate_sentences") == 2


def test_many_sentences_go_in_batches(client, monkeypatch):
    calls = []
    real = providers.fake_response
    monkeypatch.setattr(providers, "fake_response", lambda t, p: calls.append(t) or real(t, p))
    texts = [f"Satz Nummer {i}." for i in range(sentences.BATCH + 5)]
    r = client.post("/api/ai/sentence-translations", json={"lang": "de", "ui": "it", "sentences": texts}).json()
    assert len(r["translations"]) == len(texts) and calls.count("translate_sentences") == 2
    assert r["translations"]["Satz Nummer 3."] == "[fake] Satz Nummer 3."  # each under its own sentence
