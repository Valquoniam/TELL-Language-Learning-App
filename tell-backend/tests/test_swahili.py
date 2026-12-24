"""Swahili: no articles and no gender, so a noun carries its noun class (ki-vi, m-wa…); starters come with
translations and examples, adjectives that agree are stems (-zuri)."""

import pytest

from tell_backend.data import lessons
from tell_backend.data.languages import LANGS, clean_article, split_article
from tell_backend.data.seed import starters
from tell_backend.services.vocab import lang_vars


@pytest.mark.parametrize(
    ("given", "cls"),
    [("ki-vi", "ki-vi"), ("KI-VI", "ki-vi"), ("ki/vi", "ki-vi"), ("7/8", "ki-vi"), ("class 7", "ki-vi")]
    + [("ngeli ya m-wa", "m-wa"), ("1/2", "m-wa"), ("li-ya", "ji-ma"), ("i-zi", "n"), ("9/10", "n"), ("N", "n")]
    + [("u", "u"), ("11/10", "u"), ("16", "pa"), ("", ""), ("m", ""), ("der", "")],
)
def test_a_swahili_nouns_class_is_read_from_how_models_write_it(given, cls):
    assert clean_article("sw", given) == cls


def test_swahili_words_are_never_split_like_an_article():
    assert split_article("sw", "n nyumba") == ("", "n nyumba")


def test_prompts_ask_for_the_noun_class_not_an_article():
    hint = lang_vars("sw")["art_hint"]
    assert "noun class" in hint and "ki-vi" in hint


def test_every_swahili_starter_has_an_example_and_its_translations():
    items = starters("sw")
    assert len(items) >= 1000
    for e in items:
        assert e["sents"], e
        assert all(e[k] for k in ("en", "fr", "de", "it")), e
        if e["type"] == "word" and not e.get("conj"):  # (determiners have their forms, no gender)
            assert e["art"] in LANGS["sw"]["arts"], e


def test_swahili_starters_follow_the_language():
    by_word = {e["word"]: e for e in starters("sw")}
    assert (by_word["kitabu"]["art"], by_word["kitabu"]["plural"]) == ("ki-vi", "vitabu")
    assert (by_word["mtoto"]["art"], by_word["mtoto"]["plural"]) == ("m-wa", "watoto")
    assert by_word["-zuri"]["type"] == "adj"  # an adjective that agrees is a stem
    assert by_word["kula"]["note"].startswith("ku- stays")  # one-syllable verbs keep ku-


def test_swahili_lessons_start_with_greetings_and_teach_the_noun_classes():
    titles = [x["title"] for x in lessons.lessons("sw")]
    assert "Greetings" in titles[0]
    assert sum("Noun classes" in t for t in titles) == 3


def test_swahili_is_a_language(client):
    r = client.post("/api/ai/chat", json={"lang": "sw", "lvl": "A1", "messages": []})
    assert r.status_code == 200
    w = client.post(
        "/api/words", json={"lang": "sw", "word": "kitabu", "art": "ki-vi", "plural": "vitabu", "en": "book"}
    )
    assert w.status_code == 201 and w.json()["art"] == "ki-vi"
    client.delete(f"/api/words/{w.json()['id']}")
