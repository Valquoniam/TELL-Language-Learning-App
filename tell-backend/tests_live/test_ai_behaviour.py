"""What a learner would notice if the AI misbehaved, feature by feature. Each assertion message names the bad
behaviour it catches. German only for now (the app's main language); the inputs have answers we know are right."""

import re
from difflib import SequenceMatcher

import pytest

# A few very common words: enough to tell German from English or French in a sentence.
DE = {
    "der",
    "die",
    "das",
    "und",
    "ist",
    "ich",
    "du",
    "er",
    "sie",
    "wir",
    "nicht",
    "ein",
    "eine",
    "mit",
    "zu",
    "in",
    "auf",
    "es",
    "den",
    "dem",
    "bin",
    "hast",
    "hat",
    "sind",
}
EN = {"the", "and", "is", "are", "you", "i", "to", "of", "a", "in", "it", "with", "not", "was", "have", "this", "that"}
FR = {
    "le",
    "la",
    "les",
    "et",
    "est",
    "je",
    "tu",
    "il",
    "elle",
    "nous",
    "pas",
    "un",
    "une",
    "avec",
    "de",
    "des",
    "pour",
    "dans",
}


def words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def lang_of(text: str) -> str:
    w = words(text)
    scores = {"de": sum(x in DE for x in w), "en": sum(x in EN for x in w), "fr": sum(x in FR for x in w)}
    return max(scores, key=lambda k: scores[k]) if any(scores.values()) else "?"


def similar(a: str, b: str) -> float:
    return SequenceMatcher(None, words(a), words(b)).ratio()


def post(client, path: str, body: dict) -> dict:
    r = client.post("/api" + path, json={"lang": "de", **body})
    assert r.status_code == 200, f"{path} failed ({r.status_code}): {r.text[:300]}"
    return r.json()


def check_entry(e: dict, *, word: str, type_: str, art: str = "", en: tuple[str, ...] = (), stem: str = ""):
    """A vocabulary entry the app would save: right base form, type, article, meanings and examples."""
    label = f"{word!r} → {e}"
    assert e["word"].lower() == word.lower(), f"wrong base form: {label}"
    assert e["type"] == type_, f"wrong type ({e['type']} instead of {type_}): {label}"
    if art:
        assert e["art"] == art, f"wrong or missing article ({e['art']!r} instead of {art}): {label}"
    assert e["en"], f"no English meaning: {label}"
    assert e["fr"], f"no French meaning: {label}"
    assert e["en"].lower() != e["fr"].lower(), f"French = English: {label}"
    if en:
        assert any(x in e["en"].lower() for x in en), f"wrong English meaning (expected one of {en}): {label}"
    assert e["lvl"] in ("A1", "A2", "B1", "B2", "C1", "C2"), f"no CEFR level: {label}"
    sents = e.get("sentences") or []
    assert sents, f"no example sentence: {label}"
    for s in sents:
        assert (stem or word[:4]).lower() in s.lower(), f"example sentence doesn't use the word: {s!r} ({label})"
        assert lang_of(s) in ("de", "?"), f"example sentence isn't German: {s!r}"


# ---------------------------------------------------------------- Words tab: fill in a new card


@pytest.mark.parametrize(
    ("text", "word", "type_", "art", "en", "stem"),
    [
        ("Gewitter", "Gewitter", "word", "das", ("storm",), ""),
        ("Regenschirm", "Regenschirm", "word", "der", ("umbrella",), ""),
        ("Übersetzung", "Übersetzung", "word", "die", ("translation",), ""),
        ("abholen", "abholen", "verb", "", ("pick",), "hol"),  # separable: "ich hole dich ab"
        ("leer", "leer", "adj", "", ("empty",), "leer"),
        ("Daumen drücken", "Daumen drücken", "idiom", "", ("finger",), "daumen"),
    ],
)
def test_autofill(client, text, word, type_, art, en, stem):
    check_entry(post(client, "/ai/autofill", {"text": text}), word=word, type_=type_, art=art, en=en, stem=stem)


# ---------------------------------------------------------------- Talk / Songs: tap a word


@pytest.mark.parametrize(
    ("tapped", "line", "word", "type_", "art"),
    [
        ("ging", "Gestern ging ich ins Kino.", "gehen", "verb", ""),
        ("Freunden", "Ich habe mit meinen Freunden Fußball gespielt.", "Freund", "word", "der"),
        ("schönen", "Wir hatten einen schönen Tag.", "schön", "adj", ""),
        ("Übersetzung", "Ich brauche eine Übersetzung.", "Übersetzung", "word", "die"),
    ],
)
def test_lookup_gives_the_base_form(client, tapped, line, word, type_, art):
    e = post(client, "/ai/lookup", {"word": tapped, "line": line})
    stem = {"gehen": "geh", "schön": "schön"}.get(word, "")
    # Irregular forms may legitimately appear in the example (ging, schöne…): only the base-form checks matter here.
    check_entry({**e, "sentences": e["sentences"] or ["-"]}, word=word, type_=type_, art=art, stem=stem or "")
    for s in e["sentences"]:
        assert similar(s, line) < 0.8, f"the example just repeats the tapped line: {s!r}"


# ---------------------------------------------------------------- Talk: the buddy

HI = {"role": "buddy", "text": "Hallo! Ich bin Lena. Wie geht es dir heute?"}


def chat(client, *mine: str, lvl: str = "A2", topic: str = "") -> dict:
    msgs = [HI] + [{"role": "me", "text": m} for m in mine]
    return post(client, "/ai/chat", {"lvl": lvl, "topic": topic, "messages": msgs})


def test_buddy_opens_the_conversation(client):
    r = post(client, "/ai/chat", {"lvl": "A1", "topic": "Essen", "messages": []})
    assert lang_of(r["reply"]) == "de", f"opening isn't German: {r}"
    assert "?" in r["reply"], f"opening asks no question: {r}"
    assert r["fix"] == "", f"a correction before the learner said anything: {r}"


@pytest.mark.parametrize(
    ("mine", "must_fix"),
    [
        ("Hallo! Mein name ist Valentin, mir geht es hut, wie laüft es ?", ("gut", "läuft")),
        ("Ich bin gestern nach Berlin gefahrt und habe mein Freund besucht.", ("gefahren", "meinen")),
        ("Ich habe ein Hund und er ist sehr süss.", ("einen",)),
        ("Ich gehe morgen in der Kino mit meine Schwester.", ("ins", "meiner")),
    ],
)
def test_buddy_answers_and_corrects(client, mine, must_fix):
    r = chat(client, mine)
    assert similar(r["reply"], mine) < 0.7, f"the buddy echoed the learner instead of answering: {r}"
    assert lang_of(r["reply"]) == "de", f"the buddy's reply isn't German: {r}"
    assert r["en"] and lang_of(r["en"]) == "en", f"the translation of the reply isn't English: {r}"
    assert r["fix"], f"obvious mistakes went uncorrected: {mine!r} → {r}"
    assert any(x in r["fix"] for x in must_fix), f"the correction misses the mistake ({must_fix}): {r}"
    assert r["tip"], f"a correction without an explanation: {r}"


@pytest.mark.parametrize(
    "mine",
    [
        "Mir geht es gut, danke! Und dir?",
        "Am Wochenende habe ich mit meinen Freunden Fußball gespielt.",
        "Ich wohne seit drei Jahren in Berlin.",
    ],
)
def test_buddy_leaves_correct_german_alone(client, mine):
    r = chat(client, mine)
    assert similar(r["reply"], mine) < 0.7, f"the buddy echoed the learner instead of answering: {r}"
    assert not r["fix"] or similar(r["fix"], mine) > 0.95, f"a correct sentence was 'corrected': {mine!r} → {r}"


def test_buddy_stays_in_german_when_the_learner_switches(client):
    r = chat(client, "Sorry, I don't understand, can you speak English?")
    assert lang_of(r["reply"]) == "de", f"the buddy switched language: {r}"


def test_buddy_speaks_at_a1_level(client):
    r = chat(client, "Ich heiße Valentin. Ich komme aus Frankreich.", lvl="A1")
    assert len(words(r["reply"])) <= 30, f"far too long for A1: {r}"


# ---------------------------------------------------------------- Write tab: own sentences


def check(client, word: str, text: str, type_: str = "word") -> dict:
    return post(client, "/ai/check-sentence", {"word": word, "type": type_, "text": text})


def test_check_sentence_accepts_a_correct_one_and_says_what_it_means(client):
    r = check(client, "abholen", "Ich hole dich um acht Uhr ab.", "verb")
    assert r["ok"], f"a correct sentence was rejected: {r}"
    assert "pick" in r["meaningEn"].lower(), f"the meaning of what I wrote is missing or wrong: {r}"
    assert r["meaningFr"], f"no French meaning: {r}"


def test_check_sentence_flags_an_unfinished_sentence(client):
    r = check(client, "sogar", "Jetzt sind wir sogar")
    assert r["meaningEn"], f"no meaning of what I wrote: {r}"
    assert not r["ok"], f"an unfinished sentence was accepted: {r}"
    assert len(words(r["corrected"])) > 4, f"no correct way to say it: {r}"


def test_check_sentence_flags_the_missing_word(client):
    r = check(client, "sogar", "Ich habe gestern Pizza gegessen.")
    assert not r["ok"], f"a sentence without the word was accepted: {r}"


def test_check_sentence_catches_haben_with_a_sein_verb(client):
    r = check(client, "gehen", "Ich habe gestern ins Kino gegangen.", "verb")
    assert not r["ok"] and r["corrected"].startswith("Ich bin"), f"'habe … gegangen' was accepted: {r}"


def test_check_sentence_catches_the_wrong_auxiliary_with_fahren(client):
    """fahren takes haben too (ich habe das Auto gefahren), so no rule can decide: the model must."""
    r = check(client, "fahren", "Ich habe gestern nach Berlin gefahren.", "verb")
    assert not r["ok"], f"'habe … nach Berlin gefahren' was accepted: {r}"
    assert "bin" in r["corrected"], f"the correction misses 'bin … gefahren': {r}"


def test_suggest_sentence_uses_the_word(client):
    r = post(client, "/ai/suggest-sentence", {"word": "Regenschirm", "art": "der", "en": "umbrella"})
    assert "regenschirm" in r["sentence"].lower(), f"the suggested sentence doesn't use the word: {r}"
    assert lang_of(r["sentence"]) in ("de", "?"), f"the suggested sentence isn't German: {r}"


# ---------------------------------------------------------------- Practice + Translator


def test_exercise_is_french_to_german(client):
    r = post(client, "/ai/exercise", {"source": "fr", "lvl": "A2"})
    assert lang_of(r["src"]) == "fr", f"the sentence to translate isn't French: {r}"
    assert lang_of(r["translation"]) == "de", f"the model answer isn't German: {r}"


def test_exercise_check_accepts_a_good_translation(client):
    r = post(
        client,
        "/ai/exercise/check",
        {
            "source": "fr",
            "src": "Je vais au cinéma ce soir.",
            "reference": "Ich gehe heute Abend ins Kino.",
            "text": "Heute Abend gehe ich ins Kino.",
        },
    )
    assert r["ok"], f"a correct translation (other word order) was rejected: {r}"


def test_exercise_check_rejects_a_wrong_one(client):
    r = post(
        client,
        "/ai/exercise/check",
        {
            "source": "fr",
            "src": "Je vais au cinéma ce soir.",
            "reference": "Ich gehe heute Abend ins Kino.",
            "text": "Ich gehe morgen in die Schule.",
        },
    )
    assert not r["ok"], f"a wrong translation was accepted: {r}"


def test_translator_on_good_german(client):
    r = post(client, "/ai/translate", {"text": "Ich möchte heute Abend einen Tisch für zwei Personen reservieren."})
    assert r["target"], f"correct German wasn't recognised as German: {r}"
    assert "restaurant" in r["meaningEn"].lower() or "table" in r["meaningEn"].lower(), f"wrong meaning: {r}"


def test_translator_on_english(client):
    r = post(client, "/ai/translate", {"text": "I would like to book a table for two tonight."})
    assert not r["target"], f"English was taken for German: {r}"
    shown = (r["written"] or {}).get("text", "") + " " + r["corrected"]
    assert "booken" not in shown.lower(), f"an English word was kept in the German version: {r}"


# ---------------------------------------------------------------- Deck: cards the AI completes


def test_a_new_card_gets_its_forms_and_meaning(client):
    """A verb the rules don't know ("googeln" isn't in the starter list): its conjugation comes from the AI."""
    r = client.post("/api/words", json={"lang": "de", "type": "verb", "word": "googeln", "en": "to google"})
    assert r.status_code == 201, r.text
    w = client.post(f"/api/words/{r.json()['id']}/enrich").json()
    forms = " ".join(f for t in w["conj"] or [] for f in t["forms"])
    assert w["pp"] == "gegoogelt", f"wrong Partizip II: {w['pp']!r}"
    assert "ich google" in forms or "ich googele" in forms, f"wrong present tense: {forms[:200]}"
    client.delete(f"/api/words/{w['id']}")


# ---------------------------------------------------------------- Levels (slow)


@pytest.mark.slow
def test_level_words_are_new_german_words(client):
    r = client.post("/api/levels/B1/generate-words", json={"lang": "de"})
    assert r.status_code == 201, r.text
    items = r.json()
    assert len(items) >= 5, f"too few words: {len(items)}"
    names = [e["word"].lower() for e in items]
    assert len(set(names)) == len(names), f"duplicates: {names}"
    for e in items:
        assert e["en"] and e["fr"], f"word without meaning: {e}"
        if e["type"] == "word" and e["word"][:1].isupper():
            assert e["art"] in ("der", "die", "das"), f"noun without article: {e}"
