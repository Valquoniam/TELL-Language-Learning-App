"""Rule-based forms of German adjectives: comparison, endings before a noun and the opposite.

The groups are the ones the model is asked for (llm/prompts.py ADJECTIVE_FORMS), so a card looks the same whether its
forms came from the rules or from the model:

    Steigerung   leer · leerer · am leersten
    Mit Nomen    der/die/das leere, ein leerer / eine leere / ein leeres, leerer / leere / leeres
    Gegenteil    voll
"""

import re

from ..data.adjectives_de import ANTONYMS, INDECLINABLE, IRREGULAR, NO_COMPARISON, PREDICATIVE, UMLAUT

_UMLAUT = {"a": "ä", "o": "ö", "u": "ü"}
# A superlative takes -esten after these endings (am kältesten, am süßesten, am neuesten), -sten otherwise.
_ESTEN = re.compile(r"(?:[dtsßxz]|sch|[aeiouäöüyh])$")


def _umlaut(word: str) -> str:
    """Put an umlaut on the last vowel: alt → ält, kurz → kürz, laut → läut (au → äu)."""
    m = re.search(r"(au|[aou])[^aeiouäöü]*$", word)
    if not m:
        return word
    v = m.group(1)
    return word[: m.start(1)] + ("äu" if v == "au" else _UMLAUT[v]) + word[m.end(1) :]


def stem(word: str) -> str:
    """The stem that takes the endings: dunkel → dunkl, teuer → teur, hoch → hoh, müde → müd."""
    if word == "hoch":
        return "hoh"
    if word.endswith("el"):
        return word[:-2] + "l"
    if re.search(r"(au|eu)er$", word):
        return word[:-2] + "r"
    return word.removesuffix("e")


def compare(word: str) -> tuple[str, str] | None:
    """Comparative and superlative (with am), or None when the adjective isn't compared."""
    if word in IRREGULAR:
        return IRREGULAR[word]
    if word in NO_COMPARISON or word in INDECLINABLE or " " in word:
        return None
    base = _umlaut(word) if word in UMLAUT else word
    comp = stem(base) + "er"
    if word.endswith(("e", "end")) or (word.endswith("isch") and len(word) > 6):
        sup = base.removesuffix("e") + ("e" if word.endswith("e") else "") + "sten"
    else:
        sup = base + ("esten" if _ESTEN.search(base) and not re.search(r"[^aeiouäöü](el|er)$", base) else "sten")
    return comp, "am " + sup


def endings(word: str) -> list[str]:
    """The adjective before a noun: after der/die/das, after ein/eine/ein, without an article."""
    if word in PREDICATIVE or " " in word:
        return []
    if word in INDECLINABLE:
        return [f"der/die/das {word} … (no endings)", f"ein/eine/ein {word} …"]
    s = stem(word)
    return [
        f"der {s}e · die {s}e · das {s}e · die {s}en",
        f"ein {s}er · eine {s}e · ein {s}es",
        f"{s}er · {s}e · {s}es (no article)",
    ]


def adjective_forms(word: str) -> list[dict]:
    """The groups for the card's back, leaving out what doesn't exist for this adjective."""
    w = word.strip()
    out: list[dict] = []
    if c := compare(w):
        out.append({"name": "Steigerung", "forms": [w, *c]})
    if e := endings(w):
        out.append({"name": "Mit Nomen", "forms": e})
    if opp := ANTONYMS.get(w):
        out.append({"name": "Gegenteil", "forms": opp})
    return out
