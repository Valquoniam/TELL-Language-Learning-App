"""Why a German word means what it means, from its parts: "ab (off, away) + holen (to fetch) → to pick up".

Works offline, by rule:
- prefixed verbs: separable (ab+holen) and inseparable (ver+stehen) prefixes,
- derived words: Ausbildung = aus + bilden + -ung, kostenlos = Kosten + -los, entscheidend = entscheiden + -d,
- compounds: Kühlschrank = kühl + Schrank, Arbeitsmarkt = Arbeit + -s- + Markt, Umfrage = um + Frage.

Hand-written notes (idioms, false friends, surprising histories) in data/why_de.py come first. A part is only used when
its meaning is known (the starter list plus the glossary of building blocks), so the rules never guess: a word they can't
take apart gets no explanation, and the model can be asked instead.
"""

from functools import cache

from ..data.why_de import INSEPARABLE, PARTS, PREFIXES, SUFFIXES, WHY

_UMLAUT = str.maketrans({"ä": "a", "ö": "o", "ü": "u", "Ä": "A", "Ö": "O", "Ü": "U"})
_LINKS = ("s", "es", "n", "en", "e", "er")  # Fugenelemente: Arbeit-s-markt, Woche-n-ende
_NOUN_SUFFIXES = ("ung", "heit", "keit", "schaft", "nis", "tum")
_ADJ_SUFFIXES = ("los", "bar", "lich", "ig", "isch", "voll", "haft", "sam", "reich")
_KINDS = {"word": "noun", "verb": "verb", "adj": "adj"}


def _short(en: str) -> str:
    """The first meaning: "to cancel; to quit" → "to cancel", "to change (trains, buses)" stays whole."""
    depth = 0
    for i, c in enumerate(en):
        depth += (c == "(") - (c == ")")
        if c in ",;" and depth == 0:
            return en[:i].strip()
    return en.strip()


def _base(word: str) -> str:
    """ "sich freuen auf" → "freuen"."""
    tokens = word.strip().split()
    if len(tokens) > 1 and tokens[0] == "sich":
        tokens = tokens[1:]
    return tokens[0] if tokens else ""


@cache
def _lexicon() -> dict[str, tuple[str, str]]:
    """Known words: {"Schrank": ("noun", "cupboard"), "holen": ("verb", "to fetch"), "kühl": ("adj", "cool")}."""
    from ..data.seed import starters  # late import: the seed module uses services

    lex: dict[str, tuple[str, str]] = {}
    for e in starters("de"):
        if e["type"] in _KINDS:
            lex.setdefault(_base(e["word"]), (_KINDS[e["type"]], _short(e["en"])))
    lex.update(PARTS)
    return lex


def _known(word: str, kind: str) -> str | None:
    """ "Schrank (cupboard)" when the word is known as that kind (noun, verb or adj)."""
    lex = _lexicon()
    form = word.capitalize() if kind == "noun" else word.lower()
    hit = lex.get(form)
    return f"{form} ({hit[1]})" if hit and hit[0] == kind else None


def _prefix(p: str) -> str | None:
    """ "ab (off, away)"; a first part that isn't a prefix (kennen+lernen, fest+stellen) is explained as a word."""
    if p in PREFIXES:
        return f"{p}{'-' if p in INSEPARABLE else ''} ({PREFIXES[p]})"
    return _known(p, "verb") or _known(p, "adj") or _known(p, "noun")


def _verb(verb: str) -> str | None:
    """A verb with its meaning, taking a prefix apart if needed: "aus (out) + bilden (to form)"."""
    known = _known(verb, "verb")
    if known:
        return known
    return _prefixed_verb(verb)


def _prefixed_verb(verb: str, prefix: str = "") -> str | None:
    verb = verb.lower()
    for p in [prefix] if prefix else sorted(PREFIXES, key=len, reverse=True):
        rest = verb[len(p) :]
        if verb.startswith(p) and len(rest) >= 3:
            base = _known(rest, "verb")
            first = _prefix(p)
            if base and first:
                return f"{first} + {base}"
    return None


def _verb_stem(stem: str) -> str | None:
    """The verb a stem comes from: "Ausbild" → aus + bilden, "Entwickl" → entwickeln, "verbesser" → verbessern."""
    s = stem.lower()
    candidates = [s + "en", s + "n"]
    if s.endswith(("l", "r")):
        candidates.append(s[:-1] + "e" + s[-1] + "n")
    for c in candidates:
        hit = _verb(c)
        if hit:
            return hit
    return None


def _noun(text: str) -> str | None:
    return _known(text, "noun") or (_known(text.translate(_UMLAUT), "noun") if len(text) >= 3 else None)


def _any(text: str) -> str | None:
    """A first part: a noun, an adjective, a verb stem (fahr- → fahren) or a derived noun (Vorstellung)."""
    hit = _noun(text) or _known(text, "adj")
    if hit:
        return hit
    if len(text) >= 3:
        hit = _verb_stem(text)
        if hit:
            return hit
    for suffix in _NOUN_SUFFIXES:
        if text.lower().endswith(suffix) and len(text) > len(suffix) + 2:
            hit = _derived_noun(text, suffix)
            if hit:
                return f"{hit} + -{suffix}"
    return None


def _derived_noun(word: str, suffix: str) -> str | None:
    """The part before a noun suffix, with its meaning: Entwicklung → "entwickeln (to develop)"."""
    stem = word[: -len(suffix)]
    if suffix == "ung":
        return _verb_stem(stem)
    if suffix in ("heit", "keit"):
        return _known(stem, "adj")
    if suffix == "schaft":
        return _noun(stem) or _noun(stem + "e")
    if suffix == "nis":
        return _verb_stem(stem) or _known(stem, "adj")
    return _noun(stem) or _known(stem, "adj")


def _explain_verb(word: str, en: str) -> str:
    from ..data.seed import DE_VERBS

    verb = _base(word)
    parts = DE_VERBS.get(verb)
    hit = _prefixed_verb(verb, parts.prefix if parts and parts.prefix else "")
    return f"{hit} → {_short(en)}" if hit else ""


def _explain_noun(word: str, art: str, result: str) -> str:
    for suffix in _NOUN_SUFFIXES:
        if word.lower().endswith(suffix) and len(word) > len(suffix) + 2:
            hit = _derived_noun(word, suffix)
            if hit:
                return f"{hit} + -{suffix} ({SUFFIXES[suffix]}) → {result}"
    if art == "die" and word.endswith("in") and len(word) > 4:  # Freundin, Kollegin
        hit = _noun(word[:-2])
        if hit:
            return f"{hit} + -in ({SUFFIXES['in']}) → {result}"
    if art == "der" and word.endswith("er") and len(word) > 4:  # Lehrer: one who teaches
        hit = _verb_stem(word[:-2])
        if hit:
            return f"{hit} + -er ({SUFFIXES['er']}) → {result}"
    return _compound(word, result, "noun")


def _compound(word: str, result: str, kind: str) -> str:
    """The longest known last part, and a first part that is a known word (with a linking letter) or a prefix."""
    for i in range(2, len(word) - 2):
        right = _known(word[i:], kind)
        if not right:
            continue
        left = word[:i]
        if left.lower() in PREFIXES:
            return f"{_prefix(left.lower())} + {right} → {result}"
        if len(left) < 3:
            continue
        hit = _any(left)
        if hit:
            return f"{hit} + {right} → {result}"
        for link in _LINKS:
            if left.endswith(link) and len(left) > len(link) + 2:
                hit = _any(left[: -len(link)])
                if hit:
                    return f"{hit} + -{link}- + {right} → {result}"
    return ""


def _explain_adjective(word: str, result: str) -> str:
    if word.startswith("un") and len(word) > 5:
        hit = _known(word[2:], "adj")
        if hit:
            return f"un- (not) + {hit} → {result}"
    if word.endswith("end") and len(word) > 6:  # present participle: entscheidend, zurückhaltend
        hit = _verb(word[:-1])
        if hit:
            return f"{hit} + -d (…-ing) → {result}"
    for suffix in _ADJ_SUFFIXES:
        if word.endswith(suffix) and len(word) > len(suffix) + 2:
            stem = word[: -len(suffix)]
            for s in dict.fromkeys((stem, stem + "e", stem.rstrip("s"), stem.removesuffix("en"))):
                hit = _any(s)
                if hit:
                    return f"{hit} + -{suffix} ({SUFFIXES[suffix]}) → {result}"
    return _compound(word, result, "adj")


def explain(word: str, type_: str, art: str = "", en: str = "") -> str:
    """The breakdown of a German entry, or "" when it has no meaningful parts (or they aren't known)."""
    word = word.strip()
    if word in WHY:
        return WHY[word]
    if not en or (type_ != "verb" and " " in word):
        return ""
    if type_ == "verb":
        return _explain_verb(word, en)
    if type_ == "word":
        return _explain_noun(word, art, _short(en))
    if type_ == "adj":
        return _explain_adjective(word, _short(en))
    return ""
