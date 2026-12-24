"""Grammar tables: a reference sheet per topic (articles, possessives, pronouns, prepositions and their cases…), one
module per language learned. Written like the lessons (data/lessons), with only these lines:

    # A1 | Articles                  a new sheet: the level it starts at, and its title
    @ der, die, das in four cases    what it covers, in one line
    plain text                       a paragraph ("**bold**" for words in focus)
    - item                           a bullet point
    | a | b | c                      a table row (the first row of a table is its header)
    = target sentence | English      an example and what it means

Titles and summaries are translated by hand in `ru_titles.py` and the like. Explanations are in English; the app has them put in the learner's language by the AI on request (the tables' header
row and first column with them: the forms stay as they are).
"""

from functools import cache
from importlib import import_module

from ..lessons import in_ui, parse, read_titles


@cache
def sheets(lang: str) -> list[dict]:
    """The grammar sheets of a language, in order (empty when none are written)."""
    try:
        text = str(import_module(f"{__name__}.{lang}").TEXT)
    except ModuleNotFoundError:
        return []
    return [{k: x[k] for k in ("id", "lvl", "title", "summary", "body", "examples")} for x in parse(text)]


@cache
def titles(lang: str) -> dict[int, dict[str, tuple[str, str]]]:
    """The sheets' titles and summaries in the other languages of the app, from `{lang}_titles.py`."""
    return read_titles(f"{__name__}.{lang}_titles")


def sheets_in(lang: str, ui: str) -> list[dict]:
    """The sheets of a language with their titles and summaries in the learner's language."""
    return [x | in_ui(lang, x, ui, titles(lang)) for x in sheets(lang)]


def sheet(lang: str, n: int) -> dict | None:
    items = sheets(lang)
    return items[n - 1] if 1 <= n <= len(items) else None


def texts(x: dict) -> list[str]:
    """What a sheet says in English, in a fixed order (see put_back): titles, paragraphs, lists, each table's header
    row and first column, and what the examples mean."""
    out = [x["title"], x["summary"]]
    for b in x["body"]:
        if b["type"] == "p":
            out.append(b["text"])
        elif b["type"] == "list":
            out += b["items"]
        else:
            out += b["rows"][0] + [r[0] for r in b["rows"][1:]]
    return out + [e["en"] for e in x["examples"]]


def put_back(x: dict, done: list[str]) -> dict:
    it = iter(done)
    y = {**x, "title": next(it), "summary": next(it), "body": [], "examples": []}
    for b in x["body"]:
        if b["type"] == "p":
            y["body"].append({**b, "text": next(it)})
        elif b["type"] == "list":
            y["body"].append({**b, "items": [next(it) for _ in b["items"]]})
        else:
            head = [next(it) for _ in b["rows"][0]]
            rows = [[next(it), *r[1:]] for r in b["rows"][1:]]
            y["body"].append({**b, "rows": [head, *rows]})
    y["examples"] = [{**e, "en": next(it)} for e in x["examples"]]
    return y
