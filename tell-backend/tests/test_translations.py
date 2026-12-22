"""German and Italian translations of the starter lists (written by hand, data/translations)."""

import pytest

from tell_backend.data import translations
from tell_backend.data.seed import SEED, starters

DONE = ["fr", "es", "it", "pt", "sv", "nl"]  # languages whose starters are all translated so far


@pytest.mark.parametrize("lang", list(SEED))
def test_every_translation_matches_a_starter_word(lang):
    words = {e["word"] for e in SEED[lang]}
    assert not set(translations.table(lang)) - words  # a typo would never be shown


@pytest.mark.parametrize("lang", DONE)
def test_every_starter_has_german_and_italian(lang):
    for e in starters(lang):
        assert e["de"] or lang == "de", e["word"]
        assert e["it"] or lang == "it", e["word"]


def test_starters_reach_the_deck_with_their_translations(client):
    added = client.post("/api/levels/A1/starters", json={"lang": "fr"}).json()
    chien = next(w for w in added if w["word"] == "chien")
    assert (chien["en"], chien["de"], chien["it"], chien["fr"]) == ("dog", "Hund", "cane", "")
