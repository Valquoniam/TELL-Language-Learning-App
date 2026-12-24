"""Grammar tables: every language has its sheets, well formed, and they can be put in the learner's language."""

import pytest

from tell_backend.data import grammar
from tell_backend.data.grammar import put_back, sheets, texts
from tell_backend.data.languages import LANGS


@pytest.mark.parametrize("lang", LANGS)
def test_every_language_has_its_grammar_sheets(client, lang):
    items = client.get(f"/api/grammar?lang={lang}").json()
    assert len(items) >= 6
    for x in items:
        assert x["title"] and x["summary"], x["title"]
        tables = [b for b in x["body"] if b["type"] == "table"]
        assert tables, f"{lang}: {x['title']} has no table"
        for t in tables:
            head, *rows = t["rows"]
            assert rows, f"{lang}: {x['title']}: a table with only a header"
            for r in rows:
                assert len(r) == len(head), f"{lang}: {x['title']}: {r}"  # no cell too many
                assert r != head, f"{lang}: {x['title']}: two tables run together (no line between them)"


def test_the_main_topics_are_there():
    titles = {lang: " ".join(x["title"].lower() for x in sheets(lang)) for lang in LANGS}
    for lang in LANGS:
        assert "possessive" in titles[lang] and "pronoun" in titles[lang] and "question" in titles[lang], lang
    assert "prepositions and their cases" in titles["de"] and "prepositions and their cases" in titles["ru"]
    assert "articles" in titles["de"] and "adjective endings" in titles["de"]


def test_a_sheet_in_my_language_keeps_its_forms(client):
    x = sheets("de")[1]  # the articles
    done = put_back(x, ["[fr] " + s for s in texts(x)])
    table = next(b for b in done["body"] if b["type"] == "table")
    assert table["rows"][0][0] == "[fr] Case" and table["rows"][1][0] == "[fr] Nominativ"
    assert table["rows"][1][1:] == ["der", "die", "das", "die"]  # the forms are not sent to the AI
    r = client.post("/api/grammar/in-my-language", json={"lang": "de", "id": 2, "ui": "fr"}).json()
    assert r["title"].startswith("[fake] ") and r["body"][1]["rows"][1][1] == "der"
    assert client.post("/api/grammar/in-my-language", json={"lang": "de", "id": 99, "ui": "fr"}).status_code == 404


def test_a_determiner_added_to_the_deck_gets_its_forms(client):
    r = client.post("/api/words", json={"lang": "it", "type": "word", "word": "mio", "en": "my"})
    assert r.status_code == 201, r.text
    forms = [f for g in r.json()["conj"] for f in g["forms"]]
    assert "f. la mia" in forms and "m. i miei" in forms


@pytest.mark.parametrize("lang", sorted(LANGS))
def test_every_sheet_title_is_translated_by_hand_and_keeps_the_language_learned(lang):
    xs = {x["id"]: x for x in grammar.sheets(lang)}
    tr = grammar.titles(lang)
    assert set(tr) == set(xs)
    for n, by_ui in tr.items():
        assert set(by_ui) == {"fr", "de", "it"} - {lang}, (lang, n)
        en = (xs[n]["title"] + " " + xs[n]["summary"]).translate(str.maketrans("‘’“”«»—–…→", "''        "))
        kept = {w.strip(".,:;!?()") for w in en.split() if not w.isascii()}
        for ui, (title, summary) in by_ui.items():
            assert title and summary, (lang, n, ui)
            for w in kept:
                assert w in title + " " + summary, (lang, n, ui, w)


def test_the_sheets_come_in_the_learners_language(client):
    fr = client.get("/api/grammar?lang=de&ui=fr").json()
    assert fr[1]["title"] == "Les articles : der, ein, kein"
    en = client.get("/api/grammar?lang=de").json()
    assert en[1]["title"] == "Articles: der, ein, kein"  # English by default
    assert fr[1]["body"] == en[1]["body"]  # the rest stays as it is
