"""The big starter lists (about 1,000 entries a language, A1 to C1), written by hand, translations included.

One or more modules per language learned (`es.py`, `es_2.py`… hold Spanish), one entry a line:
level|kind|article|word|plural|English|French|German|Italian ("-" = empty: the French column of French words,
the German one of German words…). Kinds: n noun, v verb, a adjective, i idiom, p construction.
An optional 10th column holds an example sentence. Russian: the "article" is the noun's gender (m, f, n) and a
verb's "plural" its aspect partner ("pf. прочитать"), shown as the entry's note. Swahili: the "article" is the noun
class (ki-vi, m-wa…), an adjective that agrees is a stem (-zuri) and a verb's "plural" an optional note."""

from importlib import import_module


def text(lang: str) -> str:
    """The lines of one language ("" when it has no big list): `es.py`, then `es_2.py`, `es_3.py`…"""
    parts = []
    for name in [lang] + [f"{lang}_{i}" for i in range(2, 10)]:
        try:
            parts.append(str(import_module(f"{__name__}.{name}").TEXT))
        except ModuleNotFoundError:
            break
    return "\n".join(parts)
