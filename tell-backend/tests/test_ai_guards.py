"""The guards around the AI: rules that catch or fix what models get wrong (found by `make test-ai` with Qwen 4B).
No model needed: these run in `make check`. Many are checked against all ~1,600 starter entries at once."""

import pytest

from tell_backend.data.seed import starters
from tell_backend.llm.prompts import AUTOFILL  # noqa: F401  (the module must import)
from tell_backend.llm.tasks import TASKS, entry, only_details, plausible_de_participle
from tell_backend.services.conjugate_de import conjugate_from_parts, conjugate_known
from tell_backend.services.grammar_de import check, uses_word, wrong_article, wrong_aux
from tell_backend.services.known_de import base_form, facts, known

VERBS = [e for e in starters("de") if e["type"] == "verb"]


# ---------------------------------------------------------------- JSON mode


def test_no_prompt_asks_for_a_bare_json_array():
    """JSON mode (vLLM, OpenAI) only allows an object: a prompt asking for an array made level words fail."""
    for name, task in TASKS.items():
        assert "JSON array" not in task.prompt.template, f'{name} asks for a bare array: use {{"items":[…]}}'


# ---------------------------------------------------------------- known words


@pytest.mark.parametrize(
    ("form", "base", "type_"),
    [
        ("ging", "gehen", "verb"),
        ("gegangen", "gehen", "verb"),
        ("Gehen", "gehen", "verb"),  # sentence start
        ("fährt", "fahren", "verb"),
        ("Freunden", "Freund", "word"),
        ("Häusern", "Haus", "word"),
        ("Herrn", "Herr", "word"),
        ("schönen", "schön", "adj"),
        ("besser", "gut", "adj"),
        ("schönsten", "schön", "adj"),
    ],
)
def test_a_tapped_form_leads_to_its_base_form(form, base, type_):
    e = base_form(form)
    assert e and (e["word"], e["type"]) == (base, type_)


def test_function_words_are_left_to_the_ai():
    assert base_form("die") is None and base_form("im") is None


def test_every_starter_word_is_found_as_itself():
    for e in starters("de"):
        k = known(e["word"], any_case=False)
        assert k and k["word"] == e["word"], e["word"]


def test_the_case_tells_noun_from_verb():
    assert entry({"word": "Essen", "art": "das", "type": "word"}, "de")["type"] == "word"


def test_a_known_word_keeps_its_checked_type_and_article():
    e = entry({"word": "leer", "type": "word", "plural": "leere", "en": "empty"}, "de")
    assert (e["type"], e["plural"]) == ("adj", "")


@pytest.mark.parametrize(
    ("word", "art", "plural"),
    [("Regenschirm", "der", "Regenschirme"), ("Übersetzung", "die", "Übersetzungen"), ("Mädchen", "das", "Mädchen")],
)
def test_a_noun_without_article_gets_one(word, art, plural):
    e = entry({"word": word, "type": "word"}, "de")
    assert (e["art"], e["plural"]) == (art, plural)


# ---------------------------------------------------------------- verbs


def test_every_real_participle_is_accepted():
    for e in VERBS:
        c = conjugate_known(e["word"])
        assert c and plausible_de_participle(e["word"], c["pp"]), (e["word"], c and c["pp"])


@pytest.mark.parametrize(("verb", "pp"), [("googeln", "googelt"), ("machen", "macht"), ("abholen", "abholt")])
def test_impossible_participles_are_rejected(verb, pp):
    assert not plausible_de_participle(verb, pp)


def test_tables_rebuilt_from_principal_parts_match_for_every_starter_verb():
    """New verbs: the model gives the parts, the rules write the tables. Round trip on all known verbs."""
    for e in VERBS:
        c = conjugate_known(e["word"])
        assert c
        r = conjugate_from_parts(e["word"], c["tenses"], c["pp"], c["aux"])
        assert r and r["tenses"] == c["tenses"], e["word"]


def test_a_new_verb_is_conjugated_by_rule_from_the_models_parts():
    sloppy = [  # what Qwen 4B wrote out for googeln
        {"name": "Präsens", "forms": ["ich googel", "du googelst", "er/sie/es googelt"]},
        {"name": "Präteritum", "forms": ["ich googelte", "du googeltest", "er/sie/es googelte"]},
    ]
    r = conjugate_from_parts("googeln", sloppy, "gegoogelt", "haben")
    assert r
    first = [t["forms"][0] for t in r["tenses"]]
    assert first[:3] == ["ich google", "ich googelte", "ich habe gegoogelt"]


# ---------------------------------------------------------------- the learner's sentences


@pytest.mark.parametrize(
    ("text", "word"),
    [
        ("Ich hole dich um acht ab.", "abholen"),
        ("Er ging nach Hause.", "gehen"),
        ("Ich freue mich auf dich.", "sich freuen auf"),
        ("Die Kinder spielen draußen.", "Kind"),
        ("Der Kühlschrank ist leer.", "leer"),
    ],
)
def test_the_word_is_found_in_any_form(text, word):
    assert uses_word(text, word)


def test_a_sentence_without_the_word_is_flagged():
    assert check("Ich habe gestern Pizza gegessen.", "sogar")[0]["en"].startswith("Your sentence doesn't use")


@pytest.mark.parametrize(
    ("text", "fixed"),
    [
        ("Ich habe gestern ins Kino gegangen.", "Ich bin gestern ins Kino gegangen."),
        ("Wir hatten lange geblieben.", "Wir waren lange geblieben."),
    ],
)
def test_haben_with_a_sein_verb_is_corrected(text, fixed):
    assert wrong_aux(text) == (fixed, wrong_aux(text)[1])  # type: ignore[index]


@pytest.mark.parametrize(
    "text", ["Ich habe das Auto gefahren.", "Sie ist früh aufgestanden.", "Das hat sie gut gemacht.", "Er hat Hunger."]
)
def test_correct_auxiliaries_are_left_alone(text):
    assert wrong_aux(text) is None


def test_grammar_facts_for_the_prompts():
    assert facts("Ich habe ein Hund.") == "Hund: der Hund (masculine)"
    assert "Perfekt with sein" in facts("Ich habe gestern nach Berlin gefahren.")
    assert facts("Hallo!") == ""
    # Not in the list: a compound takes its last part's gender (the model said "das Taxifahrt" was right)
    assert facts("Das Taxifahrt ist lang und teuer !") == "Taxifahrt: die Taxifahrt (feminine)"


def test_the_check_route_overrules_a_wrong_correct(client):
    """The fake model says "correct" for any sentence ending with a full stop: the rules overrule it."""
    r = client.post(
        "/api/ai/check-sentence", json={"lang": "de", "word": "gehen", "text": "Ich habe gestern ins Kino gegangen."}
    ).json()
    assert not r["ok"] and r["corrected"] == "Ich bin gestern ins Kino gegangen."
    assert "sein, not haben" in r["en"] and r["meaningEn"]
    r = client.post("/api/ai/check-sentence", json={"lang": "de", "word": "sogar", "text": "Ich esse Pizza."}).json()
    assert not r["ok"] and "doesn't use" in r["en"]


@pytest.mark.parametrize(
    ("raw", "clean"),
    [
        ("'Die Übersetzung ist gut.' 'The translation is good.'", "Die Übersetzung ist gut."),
        ("Ich gehe nach Hause. (I go home.)", "Ich gehe nach Hause."),
        ("„Wir fahren morgen.“", "Wir fahren morgen."),
        ('Er sagt: "Hallo!"', 'Er sagt: "Hallo!"'),
        ("Das ist gut - sehr gut.", "Das ist gut - sehr gut."),
    ],
)
def test_example_sentences_come_alone(raw, clean):
    """Models wrap examples in quotes and glue a translation on: the card must show the sentence only."""
    from tell_backend.llm.tasks import example

    assert example(raw) == clean


def test_an_impossible_participle_is_dropped_not_kept():
    """Qwen insisted on "googelt" twice: rejecting it made the card fail. It's dropped; the rules give gegoogelt."""
    tables = [
        {"name": "Präsens", "forms": ["er/sie/es googelt"]},
        {"name": "Präteritum", "forms": ["er/sie/es googelte"]},
    ]
    r = TASKS["conjugate_verb"].validate(
        {"tenses": tables, "pp": "googelt", "aux": "haben"}, {"lang": "de", "word": "googeln"}
    )
    assert r["pp"] == ""
    built = conjugate_from_parts("googeln", r["tenses"], r["pp"], r["aux"])
    assert built and built["pp"] == "gegoogelt"


def test_song_lines_stay_on_their_number():
    task = TASKS["song_translation"]
    # Line 2 left out: line 3 stays line 3 instead of moving up
    r = task.validate({"lines": {"1": "one", "3": "three", "4": "four"}}, {"count": 4})
    assert r == ["one", "", "three", "four"]
    assert task.validate({"lines": ["a", "b"]}, {"count": 2}) == ["a", "b"]
    with pytest.raises(ValueError, match="expected 2 lines"):
        task.validate({"lines": ["a"]}, {"count": 2})  # a list one short would shift
    with pytest.raises(ValueError, match="most lines"):
        task.validate({"lines": {"1": "a"}}, {"count": 4})


# ---------------------------------------------------------------- gentle corrections


@pytest.mark.parametrize(
    ("text", "corrected", "details"),
    [
        ("ich habe einen hund", "Ich habe einen Hund.", True),  # capitals and the full stop: details
        ("Wie geht's", "Wie geht's?", True),
        ("Ich  bin müde .", "Ich bin müde.", True),
        ("меня зовут анна", "Меня зовут Анна.", True),
        ("Ich habe ein hund", "Ich habe einen Hund.", False),  # a real mistake as well
        ("Ich bin mude", "Ich bin müde.", False),  # a missing umlaut changes the word
        ("", "Hallo.", False),
    ],
)
def test_only_details(text, corrected, details):
    assert only_details(text, corrected) is details


@pytest.mark.parametrize("task", ["check_sentence", "exercise_check", "check_writing"])
def test_a_forgotten_capital_is_not_a_mistake(task):
    """A noun without its capital or a missing full stop is underlined by the app, not called a mistake."""
    said = {
        "ok": False,
        "corrected": "Ich habe einen Hund.",
        "en": "Hund takes a capital.",
        "fr": "Hund prend une majuscule.",
    }
    r = TASKS[task].validate(said, {"text": "ich habe einen hund"})
    assert r["ok"] is True and r["corrected"] == "Ich habe einen Hund." and r["en"]
    r = TASKS[task].validate(said, {"text": "Ich habe ein Hund"})
    assert r["ok"] is False


# ---------------------------------------------------------------- determiners


@pytest.mark.parametrize(
    ("lang", "form", "word"),
    [
        ("de", "meinen", "mein"),
        ("de", "eurem", "euer"),
        ("de", "diesem", "dieser"),
        ("de", "seinen", "sein (Possessiv)"),
        ("it", "mie", "mio"),
        ("it", "quegli", "quello"),
        ("fr", "cette", "ce"),
        ("es", "nuestras", "nuestro"),
        ("pt", "minha", "meu"),
        ("sv", "mitt", "min"),
        ("nl", "onze", "ons"),
        ("ru", "нашей", "наш"),
        ("ru", "моего", "мой"),
        ("sw", "vyangu", "-angu"),
        ("sw", "hiki", "huyu"),
    ],
)
def test_a_declined_determiner_leads_to_its_entry(lang, form, word):
    from tell_backend.data import determiners

    e = determiners.find(lang, form)
    assert e and e["word"] == word and e["conj"]
    assert any(e["word"] == word and e.get("conj") for e in starters(lang))  # a starter, with its forms


@pytest.mark.parametrize(
    ("word", "line", "det"),
    [
        ("meinen", "Ich treffe heute meinen Freund.", True),
        ("meinen", "Ich treffe meinen alten Freund.", True),
        ("meinen", "Was meinen Sie dazu?", False),
        ("meinen", "Wir meinen es ernst.", False),
    ],
)
def test_meinen_is_mein_only_before_a_noun(client, word, line, det):
    r = client.post("/api/ai/lookup", json={"lang": "de", "word": word, "line": line}).json()
    assert (r["word"] == "mein") is det


@pytest.mark.parametrize(
    ("lang", "word", "art", "want"),
    [
        ("de", "Frohe Weihnachten", "", "idiom"),  # a wish of two words, called a "word" by the model
        ("fr", "à bientôt", "", "idiom"),
        ("es", "fin de semana", "el", "word"),  # a noun of several words keeps its article and type
        ("de", "Weihnachten", "", "word"),
        ("de", "sich freuen", "", "verb"),
        ("sw", "chumba cha kulala", "", "word"),  # no articles in Swahili: nouns of several words have none
    ],
)
def test_a_set_phrase_of_several_words_is_an_idiom(lang, word, art, want):
    r = entry({"type": "word", "word": word, "art": art, "en": "x"}, lang)
    assert r["type"] == want


@pytest.mark.parametrize(
    ("text", "fixed"),
    [
        ("Ich habe ein Hund.", "Ich habe einen Hund."),
        ("Hast du kein Bruder?", "Hast du keinen Bruder?"),
        ("Wir hatten ein Tisch im Garten", "Wir hatten einen Tisch im Garten"),
        ("Gestern habe ich ein Apfel gegessen.", "Gestern habe ich einen Apfel gegessen."),
    ],
)
def test_ein_after_haben_with_a_masculine_noun_is_fixed(text, fixed):
    assert wrong_article(text) == (fixed, wrong_article(text)[1])  # type: ignore[index]


@pytest.mark.parametrize(
    "text",
    [
        "Ich habe einen Hund.",
        "Ich habe eine Katze.",  # feminine
        "Ich habe ein Buch.",  # neuter
        "Hat ein Hund hier gebellt?",  # the dog is the subject
        "Ich habe ein Junge gesehen.",  # der Junge, einen Jungen: left to the model
        "Ich habe ein großer Hund.",  # an adjective in between: left to the model
    ],
)
def test_ein_is_left_alone_when_not_sure(text):
    assert wrong_article(text) is None


def test_the_check_finds_ein_after_haben():
    found = check("Ich habe ein Hund.", "Hund")
    assert [f["corrected"] for f in found] == ["Ich habe einen Hund."] and "einen" in found[0]["en"]
