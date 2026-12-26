"""Example sentences for the starters that came without one, written by hand.

One or more modules per language learned (`es.py`, `es_2.py`… hold Spanish), one line per word:
word|example sentence. The word is spelt as in the starter list; a starter that already has an example keeps it."""

from functools import cache
from importlib import import_module


@cache
def sentences(lang: str) -> dict[str, str]:
    """Word (lower case) → example sentence, for one language ({} when it has none)."""
    out: dict[str, str] = {}
    for name in [lang] + [f"{lang}_{i}" for i in range(2, 10)]:
        try:
            text = str(import_module(f"{__name__}.{name}").TEXT)
        except ModuleNotFoundError:
            break
        for line in filter(str.strip, text.splitlines()):
            word, _, sent = line.partition("|")
            out.setdefault(word.strip().lower(), sent.strip())
    return out
