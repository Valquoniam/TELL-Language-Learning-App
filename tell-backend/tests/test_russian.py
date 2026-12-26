"""Russian: no articles, so a noun carries its gender; starters come with translations, examples and aspect pairs."""

import pytest

from tell_backend.data.languages import clean_article, split_article
from tell_backend.data.seed import starters
from tell_backend.services.vocab import lang_vars


@pytest.mark.parametrize(
    ("given", "gender"),
    [("m", "m"), ("masculine", "m"), ("f.", "f"), ("feminine", "f"), ("neuter", "n"), ("ж", "f"), ("ср", "n")]
    + [("мужской", "m"), ("plural", "pl"), ("", ""), ("der", "")],
)
def test_a_russian_nouns_gender_is_read_from_how_models_write_it(given, gender):
    assert clean_article("ru", given) == gender


def test_russian_words_are_never_split_like_an_article():
    assert split_article("ru", "m дом") == ("", "m дом")


def test_prompts_ask_for_the_gender_not_an_article():
    assert "gender" in lang_vars("ru")["art_hint"]
    assert "article" in lang_vars("de")["art_hint"]


def test_every_russian_starter_has_an_example_and_its_translations():
    items = starters("ru")
    assert len(items) >= 1000
    for e in items:
        assert e["sents"], e
        assert all(e[k] for k in ("en", "fr", "de", "it")), e
        if e["type"] == "word" and not e.get("conj"):  # (determiners have their forms, no gender)
            assert e["art"] in ("m", "f", "n", "pl"), e


def test_russian_verbs_note_their_aspect_partner():
    read = next(e for e in starters("ru") if e["word"] == "читать")
    assert read["note"] == "pf. прочитать" and read["plural"] == ""
