"""Lessons, A1 to C2, written by hand: one module per language learned (`ru.py`, then `ru_2.py`, `ru_3.py`…).

Each lesson starts with a "# level | title" line, then one item a line, told apart by their first character:

    # A1 | Hello and goodbye          a new lesson: level (A1–C2) and title
    @ Greet people, say your name    what the lesson teaches, in one line (shown in the list)
    plain text                       a paragraph of the explanation ("**bold**" for words in focus)
    - item                           a bullet point
    | a | b | c                      a table row (the first row of a table is its header)
    = target sentence | English      an example and what it means
    > English | answer / other one   a sentence to translate, and the accepted answers
    ? question | right | wrong …     a quiz question: the right answer first (shuffled on screen), "~ why" at the end
    * question | right | wrong …     a question of the final test, written like a quiz question; with a single
    * question | answer / other one  answer, it is typed (accepted answers split by " / ")
    ! writing task                   something to write, corrected by the AI

The final test of a lesson is its own "*" questions followed by its quiz questions: TEST_SIZE in all, graded out
of 20 on screen.

Explanations and meanings are in English; the app has them put in the learner's language by the AI on request.
The titles and summaries, shown in the list, are translated by hand in `ru_titles.py` and the like.
"""

from functools import cache
from importlib import import_module

LEVELS = ("A1", "A2", "B1", "B2", "C1", "C2")
TEST_SIZE = 20


def _text(lang: str) -> str:
    parts = []
    for name in [lang] + [f"{lang}_{i}" for i in range(2, 10)]:
        try:
            parts.append(str(import_module(f"{__name__}.{name}").TEXT))
        except ModuleNotFoundError:
            break
    return "\n".join(parts)


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse(text: str) -> list[dict]:
    """The lessons of a text in the format above, numbered from 1."""
    lessons: list[dict] = []
    cur: dict | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# "):
            lvl, _, title = line[2:].partition("|")
            cur = {
                "id": len(lessons) + 1,
                "lvl": lvl.strip(),
                "title": title.strip(),
                "summary": "",
                "body": [],
                "examples": [],
                "translate": [],
                "quiz": [],
                "test": [],
                "write": [],
            }
            lessons.append(cur)
            continue
        if cur is None:
            raise ValueError(f"text before the first lesson: {line}")
        mark, rest = line[0], line[1:].strip()
        body = cur["body"]
        if mark == "@":
            cur["summary"] = rest
        elif mark == "-" and line.startswith("- "):
            if body and body[-1]["type"] == "list":
                body[-1]["items"].append(rest)
            else:
                body.append({"type": "list", "items": [rest]})
        elif mark == "|":
            if body and body[-1]["type"] == "table":
                rows, row = body[-1]["rows"], _cells(line)
                rows.append(row + [""] * (len(rows[0]) - len(row)))  # a short row gets empty cells
            else:
                body.append({"type": "table", "rows": [_cells(line)]})
        elif mark == "=":
            text_, _, meaning = rest.partition("|")
            cur["examples"].append({"text": text_.strip(), "en": meaning.strip()})
        elif mark == ">":
            src, _, answers = rest.partition("|")
            cur["translate"].append({"src": src.strip(), "answers": [a.strip() for a in answers.split(" / ")]})
        elif mark == "?":
            head, _, why = rest.partition(" ~ ")
            q, *options = _cells(head)
            cur["quiz"].append({"q": q, "options": options, "answer": 0, "why": why.strip()})
        elif mark == "*" and line.startswith("* "):
            head, _, why = rest.partition(" ~ ")
            q, *options = _cells(head)
            if len(options) == 1:  # typed: the accepted answers
                accepted = [a.strip() for a in options[0].split(" / ")]
                cur["test"].append({"q": q, "options": [], "answers": accepted, "answer": 0, "why": why.strip()})
            else:
                cur["test"].append({"q": q, "options": options, "answers": [], "answer": 0, "why": why.strip()})
        elif mark == "!":
            cur["write"].append(rest)
        else:
            body.append({"type": "p", "text": line})
    return lessons


def test_of(x: dict) -> list[dict]:
    """The final test of a lesson: its own test questions, then its quiz questions."""
    return x["test"] + [q | {"answers": []} for q in x["quiz"]]


@cache
def lessons(lang: str) -> list[dict]:
    """Every lesson of a language, A1 first. A lesson's id is its place in the files, which never changes (saved
    scores use it), so lessons added later at a lower level come in their level with a higher id."""
    items = parse(_text(lang))
    return sorted(items, key=lambda x: LEVELS.index(x["lvl"]))


def lesson(lang: str, n: int) -> dict | None:
    return next((x for x in lessons(lang) if x["id"] == n), None)


@cache
def titles(lang: str) -> dict[int, dict[str, tuple[str, str]]]:
    """The titles and summaries of a language's lessons in the other languages of the app, from `{lang}_titles.py`
    (one "id ui | title | summary" a line): {id: {ui: (title, summary)}}."""
    return read_titles(f"{__name__}.{lang}_titles")


def read_titles(module: str) -> dict[int, dict[str, tuple[str, str]]]:
    """The translated titles of a `…_titles.py` module (see titles); none when there is no such module."""
    try:
        text = str(import_module(module).TEXT)
    except ModuleNotFoundError:
        return {}
    out: dict[int, dict[str, tuple[str, str]]] = {}
    for line in text.splitlines():
        if line.strip():
            head, title, summary_ = _cells(line)
            n, ui = head.split()
            out.setdefault(int(n), {})[ui] = (title, summary_)
    return out


def in_ui(lang: str, x: dict, ui: str, by_id: dict[int, dict[str, tuple[str, str]]] | None = None) -> dict:
    """A lesson's (or a grammar sheet's, with by_id) title and summary in the learner's language (English when there
    is no translation)."""
    title, summary_ = (titles(lang) if by_id is None else by_id).get(x["id"], {}).get(ui, (x["title"], x["summary"]))
    return {"title": title, "summary": summary_}


def summary(x: dict) -> dict:
    return {k: x[k] for k in ("id", "lvl", "title", "summary")} | {
        "exercises": len(x["translate"]) + len(x["quiz"]) + len(x["write"]),
        "tested": len(test_of(x)),
    }
