"""The rule-based German conjugator used for the starter verbs, and the verb rules around it."""

import pytest

from tell_backend.data.adjectives_de import ANTONYMS
from tell_backend.data.seed import DE_VERBS, starters
from tell_backend.llm.tasks import entry, looks_like_de_verb
from tell_backend.services.adjectives_de import adjective_forms, compare
from tell_backend.services.conjugate_de import TENSES, VerbParts, conjugate, conjugate_known, with_participle


def forms(word: str) -> dict[str, list[str]]:
    r = conjugate_known(word)
    assert r, word
    return {t["name"]: t["forms"] for t in r["tenses"]}


@pytest.mark.parametrize(
    ("word", "tense", "expected"),
    [
        (
            "fahren",
            "Präsens",
            ["ich fahre", "du fährst", "er/sie/es fährt", "wir fahren", "ihr fahrt", "sie/Sie fahren"],
        ),
        ("fahren", "Perfekt", ["ich bin gefahren", "du bist gefahren", "er/sie/es ist gefahren"]),
        ("fahren", "Imperativ", ["fahr!", "fahrt!", "fahren Sie!"]),
        ("arbeiten", "Präteritum", ["ich arbeitete", "du arbeitetest"]),
        ("öffnen", "Präsens", ["ich öffne", "du öffnest", "er/sie/es öffnet"]),
        ("lesen", "Imperativ", ["lies!", "lest!", "lesen Sie!"]),
        ("vergessen", "Präsens", ["ich vergesse", "du vergisst", "er/sie/es vergisst"]),
        ("aufstehen", "Präsens", ["ich stehe auf", "du stehst auf"]),
        ("aufstehen", "Perfekt", ["ich bin aufgestanden"]),
        ("einladen", "Präsens", ["ich lade ein", "du lädst ein", "er/sie/es lädt ein"]),
        ("sich freuen auf", "Perfekt", ["ich habe mich gefreut", "du hast dich gefreut"]),
        ("sich freuen auf", "Imperativ", ["freu dich!", "freut euch!", "freuen Sie sich!"]),
        ("sich anmelden", "Präsens", ["ich melde mich an", "du meldest dich an"]),
        ("entwickeln", "Präsens", ["ich entwickle", "du entwickelst"]),
        ("sein", "Konjunktiv I", ["ich sei", "du seiest", "er/sie/es sei"]),
        ("sein", "Konjunktiv II", ["ich wäre", "du wärst"]),
        ("haben", "Plusquamperfekt", ["ich hatte gehabt"]),
        ("können", "Präsens", ["ich kann", "du kannst", "er/sie/es kann"]),
        ("können", "Konjunktiv II", ["ich könnte"]),
        ("wissen", "Konjunktiv II", ["ich wüsste"]),
        ("fahren", "Konjunktiv II", ["ich würde fahren"]),
        ("vertreten", "Präsens", ["ich vertrete", "du vertrittst", "er/sie/es vertritt"]),
        ("unterhalten", "Präsens", ["ich unterhalte", "du unterhältst", "er/sie/es unterhält"]),
    ],
)
def test_forms(word, tense, expected):
    got = forms(word)[tense]
    assert got[: len(expected)] == expected


def test_participles_and_auxiliaries():
    assert conjugate_known("fahren")["pp"] == "gefahren" and conjugate_known("fahren")["aux"] == "sein"
    assert conjugate_known("bezahlen")["pp"] == "bezahlt"
    assert conjugate_known("sich anmelden")["pp"] == "angemeldet"


def test_all_eight_tenses_except_imperative_of_modals():
    assert [t["name"] for t in conjugate_known("machen")["tenses"]] == TENSES
    assert "Imperativ" not in forms("müssen")


def test_regular_verbs_need_no_parts():
    r = conjugate("tanzen", VerbParts())
    assert r["pp"] == "getanzt"
    assert {t["name"]: t["forms"] for t in r["tenses"]}["Präsens"][1] == "du tanzt"
    assert conjugate("studieren", VerbParts())["pp"] == "studiert"


def test_unknown_verb_is_left_to_the_model():
    assert conjugate_known("googeln") is None


def test_every_starter_verb_conjugates():
    verbs = [s for s in starters("de") if s["type"] == "verb"]
    assert len(verbs) >= 150 and len(DE_VERBS) >= 150
    for v in verbs:
        r = conjugate_known(v["word"])
        assert r and len(r["tenses"]) >= 7 and r["pp"], v["word"]


def test_starter_list_covers_a1_to_b2():
    s = starters("de")
    assert sum(x["lvl"] in ("A1", "A2", "B1", "B2") for x in s) >= 500
    assert len({(x["word"].lower(), x["art"]) for x in s}) == len(s)  # no duplicates
    # nouns have their article; small words (heute, mit, warum) have none
    assert all(x["art"] for x in s if x["type"] == "word" and x["word"][0].isupper())
    assert all(not x["art"] for x in s if x["word"][0].islower())


def test_with_participle_rebuilds_compound_tenses():
    r = conjugate_known("sich freuen auf")
    tenses = with_participle("sich freuen auf", r["tenses"], "gefreut", "sein")
    by = {t["name"]: t["forms"] for t in tenses}
    assert by["Perfekt"][0] == "ich bin mich gefreut"
    assert by["Plusquamperfekt"][1] == "du warst dich gefreut"
    assert by["Präsens"] == {t["name"]: t["forms"] for t in r["tenses"]}["Präsens"]


def test_suggested_infinitive_becomes_a_verb():
    assert entry({"type": "word", "word": "fahren"}, "de")["type"] == "verb"
    assert entry({"type": "word", "word": "sich beeilen"}, "de")["type"] == "verb"
    assert entry({"type": "word", "word": "Essen", "art": "das"}, "de")["type"] == "word"
    assert entry({"type": "word", "word": "oben"}, "de")["type"] == "word"
    assert entry({"type": "adj", "word": "offen"}, "de")["type"] == "adj"
    assert not looks_like_de_verb("gegen", "")


def test_breakdowns():
    from tell_backend.services.explain_de import explain

    assert explain("aufstehen", "verb", en="to get up") == "auf (up, open) + stehen (to stand) → to get up"
    assert explain("Arbeitsmarkt", "word", "der", "job market") == "Arbeit (work) + -s- + Markt (market) → job market"
    assert explain("Entwicklung", "word", "die", "development").startswith("entwickeln (to develop) + -ung")
    assert explain("unabhängig", "adj", en="independent").startswith("un- (not) + abhängig")
    assert explain("versuchen", "verb", en="to try").startswith("ver- (")  # inseparable prefixes get a hyphen
    assert "Venetian glass" in explain("Alles in Butter", "idiom")
    # No guessing: a simple word, or one whose parts aren't known, gets nothing
    assert explain("Hund", "word", "der", "dog") == ""
    assert explain("Quatschkopf", "word", "der", "silly person") == ""


def test_most_starters_have_a_breakdown():
    from tell_backend.services.explain_de import explain

    entries = [e for e in starters("de") if e["type"] != "pattern"]
    explained = [e for e in entries if explain(e["word"], e["type"], e["art"], e["en"])]
    # Simple words (Hund, heute, rot) have nothing to take apart; the rest should be explained
    assert len(explained) / len(entries) > 0.42
    idioms = [e for e in entries if e["type"] == "idiom"]
    assert all(explain(e["word"], "idiom") for e in idioms)


@pytest.mark.parametrize(
    "word,comp,sup",
    [
        ("leer", "leerer", "am leersten"),
        ("alt", "älter", "am ältesten"),
        ("gut", "besser", "am besten"),
        ("hoch", "höher", "am höchsten"),
        ("teuer", "teurer", "am teuersten"),
        ("dunkel", "dunkler", "am dunkelsten"),
        ("müde", "müder", "am müdesten"),
        ("spannend", "spannender", "am spannendsten"),
        ("süß", "süßer", "am süßesten"),
        ("neu", "neuer", "am neuesten"),
        ("gesund", "gesünder", "am gesündesten"),
        ("wichtig", "wichtiger", "am wichtigsten"),
    ],
)
def test_comparison(word, comp, sup):
    assert compare(word) == (comp, sup)


def test_adjectives_that_are_not_compared():
    assert compare("kostenlos") is None and compare("tot") is None
    assert [g["name"] for g in adjective_forms("lila")] == ["Mit Nomen"]
    assert adjective_forms("hoch")[1]["forms"][0].startswith("der hohe")


def test_most_starter_adjectives_have_an_opposite():
    adjs = [e["word"] for e in starters("de") if e["type"] == "adj"]
    assert all(adjective_forms(a) for a in adjs)
    assert sum(a in ANTONYMS for a in adjs) / len(adjs) > 0.9
