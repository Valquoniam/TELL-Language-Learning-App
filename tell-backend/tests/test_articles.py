"""An article given twice by the AI ("der der Horizont") is kept once."""

from tell_backend.data.languages import split_article
from tell_backend.llm.tasks import entry


def test_split_article():
    assert split_article("de", "der Horizont") == ("der", "Horizont")
    assert split_article("fr", "l'eau") == ("l’", "eau")
    assert split_article("de", "Horizont") == ("", "Horizont")
    assert split_article("de", "der Groschen fällt") == ("", "der Groschen fällt")  # an idiom stays whole


def test_entry_keeps_the_article_once():
    e = entry({"type": "word", "word": "der Horizont", "art": "der", "plural": "die Horizonte", "en": "horizon"}, "de")
    assert (e["art"], e["word"], e["plural"]) == ("der", "Horizont", "Horizonte")
    e = entry({"type": "word", "word": "der Luftballon", "art": "", "en": "balloon"}, "de")
    assert (e["art"], e["word"]) == ("der", "Luftballon")
    e = entry({"type": "idiom", "word": "der Groschen fällt", "en": "the penny drops"}, "de")
    assert e["word"] == "der Groschen fällt"
