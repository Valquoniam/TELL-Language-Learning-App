"""German and Italian translations of the starter entries, written by hand, for learners who speak those languages
(English and French are in the starter lists themselves).

One module per language learned (`es.py` holds Spanish words), one entry a line: `word|German|Italian`
("-" = none: German words have no German translation, Italian ones no Italian one). Entries a user adds
themselves get theirs from the AI."""

from functools import cache
from importlib import import_module

LANGS = ("de", "es", "it", "pt", "sv", "nl", "fr", "ru", "sw")


@cache
def table(lang: str) -> dict[str, dict[str, str]]:
    """{word: {"de": …, "it": …}} for the starter list of one language (empty if not written yet)."""
    try:
        text: str = import_module(f"{__name__}.{lang}").TEXT
    except ModuleNotFoundError:
        return {}
    out = {}
    for line in filter(str.strip, text.splitlines()):
        word, de, it = (x.strip() for x in line.split("|"))
        out[word] = {"de": "" if de == "-" else de, "it": "" if it == "-" else it}
    return out


def add(lang: str, entries: list[dict]) -> list[dict]:
    """The entries with their German and Italian translations ("" where there is none)."""
    t = table(lang)
    out = []
    for e in entries:
        mine = t.get(e["word"], {})
        out.append(e | {k: mine.get(k) or e.get(k, "") for k in ("de", "it")})
    return out
