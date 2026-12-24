"""Lessons: the hand-written ones are complete and well formed, and the AI helpers answer."""

import pytest

from tell_backend.data import lessons
from tell_backend.data.languages import LANGS

# The languages whose lessons are written (every one, once done)
DONE = list(LANGS)  # every language to learn has its lessons


def test_the_format_is_read_into_lessons():
    text = """
# A1 | Hello
@ Say hello
Greet **people**.
- Hi
- Hello
| a | b
| c | d
= Hallo! | Hello!
> Hello! | Hallo! / Hi!
? Which is a greeting? | Hallo | Tisch ~ Hallo means hello.
! Greet a friend.
"""
    [x] = lessons.parse(text)
    assert (x["id"], x["lvl"], x["title"], x["summary"]) == (1, "A1", "Hello", "Say hello")
    assert x["body"] == [
        {"type": "p", "text": "Greet **people**."},
        {"type": "list", "items": ["Hi", "Hello"]},
        {"type": "table", "rows": [["a", "b"], ["c", "d"]]},
    ]
    assert x["examples"] == [{"text": "Hallo!", "en": "Hello!"}]
    assert x["translate"] == [{"src": "Hello!", "answers": ["Hallo!", "Hi!"]}]
    assert x["quiz"] == [
        {"q": "Which is a greeting?", "options": ["Hallo", "Tisch"], "answer": 0, "why": "Hallo means hello."}
    ]
    assert x["write"] == ["Greet a friend."]


def test_the_final_test_has_choices_and_typed_answers():
    text = """
# A1 | Hello
? Which is a greeting? | Hallo | Tisch
* Pick the greeting. | Hallo | Tisch | Stuhl ~ Hallo means hello.
* Type the greeting: … ! | Hallo / Hi
"""
    [x] = lessons.parse(text)
    choice, typed = x["test"]
    assert choice == {
        "q": "Pick the greeting.",
        "options": ["Hallo", "Tisch", "Stuhl"],
        "answers": [],
        "answer": 0,
        "why": "Hallo means hello.",
    }
    assert typed == {"q": "Type the greeting: … !", "options": [], "answers": ["Hallo", "Hi"], "answer": 0, "why": ""}
    # the test is its own questions, then the quiz's
    assert [q["q"] for q in lessons.test_of(x)] == [
        "Pick the greeting.",
        "Type the greeting: … !",
        "Which is a greeting?",
    ]


@pytest.mark.parametrize("lang", DONE)
def test_every_lesson_is_complete(lang):
    items = lessons.lessons(lang)
    assert len(items) >= 20
    assert {x["lvl"] for x in items} == set(lessons.LEVELS)  # A1 to C2
    assert [x["lvl"] for x in items] == sorted((x["lvl"] for x in items), key=lessons.LEVELS.index)  # in order
    titles = [x["title"] for x in items]
    assert len(set(titles)) == len(titles)
    for x in items:
        where = f"{lang} {x['id']} {x['title']}"
        assert x["summary"] and x["body"], where
        assert len(x["examples"]) >= 3 and all(e["text"] and e["en"] for e in x["examples"]), where
        assert len(x["translate"]) >= 3 and all(t["src"] and all(t["answers"]) for t in x["translate"]), where
        assert len(x["quiz"]) >= 4 and x["write"], where
        for q in x["quiz"]:
            assert len(q["options"]) >= 2 and len(set(q["options"])) == len(q["options"]), (where, q["q"])
        test = lessons.test_of(x)
        assert len(test) == lessons.TEST_SIZE, (where, len(test))
        assert len({q["q"] for q in test}) == len(test), where  # no question twice
        typed = [q for q in test if not q["options"]]
        assert 3 <= len(typed) <= 10, (where, len(typed))  # some typed answers, mostly choices
        for q in test:
            assert q["q"], where
            if q["options"]:
                assert len(q["options"]) >= 3 and len(set(q["options"])) == len(q["options"]), (where, q["q"])
            else:
                assert q["answers"] and all(q["answers"]), (where, q["q"])
        for b in x["body"]:
            if b["type"] == "table":
                assert len({len(r) for r in b["rows"]}) == 1, (where, b["rows"])  # every row the same width


def test_russian_starts_with_the_cyrillic_alphabet():
    first = [x["title"] for x in lessons.lessons("ru")[:3]]
    assert all("Cyrillic" in t for t in first)


def test_lessons_are_listed_and_opened(client):
    items = client.get("/api/lessons?lang=ru").json()
    assert items[0]["id"] == 1 and items[0]["lvl"] == "A1" and items[0]["exercises"] > 0
    x = client.get("/api/lessons/ru/1").json()
    assert x["title"] == items[0]["title"] and x["quiz"] and x["body"]
    assert client.get("/api/lessons/ru/999").status_code == 404
    assert client.get("/api/lessons?lang=xx").status_code == 422
    assert set(LANGS) >= {"ru"}


def test_the_ai_makes_a_quiz_on_a_theme(client):
    r = client.post("/api/lessons/quiz", json={"lang": "ru", "lvl": "B1", "theme": "cooking", "ui": "fr"}).json()
    assert "cooking" in r["title"] and len(r["quiz"]) == 8 and r["translate"]
    assert all(0 <= q["answer"] < len(q["options"]) for q in r["quiz"])


def test_the_ai_corrects_a_writing_task(client):
    body = {"lang": "ru", "lvl": "A1", "task": "Introduce yourself.", "text": "Меня зовут Анна."}
    r = client.post("/api/lessons/check-writing", json=body).json()
    assert r["ok"] is True and r["corrected"] == "Меня зовут Анна."


def test_a_lesson_is_put_in_the_learners_language_and_kept(client):
    x = client.post("/api/lessons/in-my-language", json={"lang": "ru", "id": 4, "ui": "fr"}).json()
    original = client.get("/api/lessons/ru/4").json()
    assert x["title"] == "[fake] " + original["title"]
    assert x["examples"][0]["text"] == original["examples"][0]["text"]  # the Russian stays as it is
    assert x["examples"][0]["en"].startswith("[fake] ")
    assert x["translate"][0]["answers"] == original["translate"][0]["answers"]
    assert len(x["test"]) == len(original["test"]) == lessons.TEST_SIZE
    assert x["test"][0]["q"].startswith("[fake] ")
    typed = next(i for i, q in enumerate(original["test"]) if not q["options"])
    assert x["test"][typed]["answers"] == original["test"][typed]["answers"]  # answers stay in Russian
    assert client.post("/api/lessons/in-my-language", json={"lang": "ru", "id": 4, "ui": "fr"}).json() == x
    en = client.post("/api/lessons/in-my-language", json={"lang": "ru", "id": 4, "ui": "en"}).json()
    assert en["title"] == original["title"]  # English: no AI needed


@pytest.mark.parametrize("lang", sorted(LANGS))
def test_every_title_is_translated_by_hand_and_keeps_the_language_learned(lang):
    xs = {x["id"]: x for x in lessons.lessons(lang)}
    tr = lessons.titles(lang)
    assert set(tr) == set(xs)  # every lesson, and no other
    for n, by_ui in tr.items():
        assert set(by_ui) == {"fr", "de", "it"} - {lang}, (lang, n)
        en = xs[n]["title"] + " " + xs[n]["summary"]
        # the words of the language learned (those with letters English doesn't have) stay as they are
        plain = en.translate(str.maketrans("‘’“”«»—–…→", "''        "))
        kept = {w.strip(".,:;!?()") for w in plain.split() if not w.isascii()}
        for ui, (title, summary) in by_ui.items():
            assert title and summary, (lang, n, ui)
            for w in kept:
                assert w in title + " " + summary, (lang, n, ui, w)


def test_the_list_comes_in_the_learners_language(client):
    fr = client.get("/api/lessons?lang=de&ui=fr").json()
    assert fr[1]["title"] == "sein et haben"
    assert fr[0]["summary"].startswith("Dire bonjour et au revoir")
    assert client.get("/api/lessons?lang=de").json()[1]["title"] == "sein and haben"  # English by default
    assert client.get("/api/lessons?lang=fr&ui=fr").json()[0]["title"] == "Greetings and the sounds of French"
