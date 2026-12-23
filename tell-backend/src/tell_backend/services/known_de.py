"""German words the app already knows: the ~1,600 checked starter entries, found from any of their forms.

Used before asking the AI (Words → fill in, Talk/Songs → tap a word): a known word gets its verified entry at once
(right article, type and meaning, no AI call), and a tapped form leads to its base form (ging → gehen,
Freunden → Freund, schönen → schön), which small local models often get wrong."""

from functools import cache

from .adjectives_de import compare, stem
from .conjugate_de import conjugate_known
from .nouns_de import guess_noun

_PRONOUNS = ("ich ", "du ", "er/sie/es ", "wir ", "ihr ", "sie/Sie ")
_SIMPLE = ("Präsens", "Präteritum", "Konjunktiv I")  # one-word forms (the compound tenses repeat haben/sein/werden)


def _verb_forms(word: str) -> set[str]:
    c = conjugate_known(word)
    if not c:
        return set()
    out = {c["pp"]} if c.get("pp") else set()
    for t in c["tenses"]:
        if t["name"] in _SIMPLE:
            for f in t["forms"]:
                rest = f.removeprefix(next((p for p in _PRONOUNS if f.startswith(p)), ""))
                if " " not in rest:  # "ich stehe auf": "stehe" belongs to stehen, not to aufstehen
                    out.add(rest)
        elif t["name"] == "Imperativ":
            out |= {f.rstrip("!") for f in t["forms"] if " " not in f.rstrip("!")}
    return out


def _noun_forms(word: str, plural: str) -> set[str]:
    out = {word + "s", word + "es", word + "n", word + "en"}  # genitive, weak nouns (des Herrn, dem Menschen)
    if plural and plural != "-":
        out |= {plural, plural if plural.endswith(("n", "s")) else plural + "n"}  # dative plural: den Freunden
    return out


def _adj_forms(word: str) -> set[str]:
    bases = [stem(word)]
    if c := compare(word):
        bases += [c[0], c[1].removeprefix("am ").removesuffix("en")]  # schöner, schönst
    return {b + e for b in bases for e in ("", "e", "en", "em", "er", "es")}


@cache
def _index() -> tuple[dict[str, dict], dict[str, dict]]:
    from ..data.seed import starters  # late import: the seed module uses services

    entries = starters("de")
    exact: dict[str, dict] = {}
    for e in entries:
        exact.setdefault(e["word"], e)
    forms: dict[str, dict] = {}
    # Shorter words first: "stehe" goes to stehen, not to verstehen/aufstehen
    for e in sorted(entries, key=lambda e: len(e["word"])):
        if e["type"] == "verb":
            new = _verb_forms(e["word"])
        elif e["type"] == "adj":
            new = _adj_forms(e["word"])
        elif e["type"] == "word" and e["art"]:
            new = _noun_forms(e["word"], e["plural"])
        else:
            continue
        for f in new - exact.keys():
            forms.setdefault(f, e)
    return exact, forms


def _as_entry(e: dict) -> dict:
    return {
        "type": e["type"],
        "word": e["word"],
        "art": e["art"],
        "plural": e["plural"] if e["plural"] != "-" else "",
        "lvl": e["lvl"],
        "en": e["en"],
        "fr": e["fr"],
        "note": e["note"],
        "why": "",  # filled by the rules when the card is saved
        "sentences": [s for s in e["sents"].split("\n") if s][:2],
    }


def known(text: str, *, any_case: bool = True) -> dict | None:
    """The starter entry for exactly this word or phrase; with any_case, also "fahren" for "Fahren" (typed in the
    Words tab) – but not when the case tells two words apart (das Essen, the noun ≠ essen, the verb)."""
    exact, _ = _index()
    t = text.strip()
    e = exact.get(t)
    if not e and any_case:
        e = exact.get(t[:1].lower() + t[1:]) or exact.get(t[:1].upper() + t[1:])
    return _as_entry(e) if e else None


def base_form(form: str) -> dict | None:
    """The starter entry a form belongs to: the word itself, or ging → gehen, Freunden → Freund, schönen → schön.
    A capitalised form is tried as is first (Essen, the noun), then lower-cased (sentence start: "Gehen wir?")."""
    exact, forms = _index()
    f = form.strip(" .,!?;:\"'“”„«»()")
    for x in dict.fromkeys((f, f[:1].lower() + f[1:])):
        if e := exact.get(x) or forms.get(x):
            return _as_entry(e)
    return None


_GENDER = {"der": "masculine", "die": "feminine", "das": "neuter"}


def facts(text: str, limit: int = 8) -> str:
    """Grammar facts about the words of a German text, for prompts that judge it: small models know them less
    reliably than the starter list does. "Hund: der Hund (masculine) · gefahren: Partizip II of fahren, Perfekt
    with sein". Empty when nothing is known."""
    out: list[str] = []
    for tok in dict.fromkeys(t.strip(" .,!?;:\"'“”„«»()") for t in text.split()):
        e = base_form(tok) if tok else None
        if not e:
            # Not in the list: a compound takes its last part's gender (Taxifahrt ← die Fahrt), and some endings
            # give it (-ung, -heit, -chen…)
            if tok and (g := guess_noun(tok)) and g[0] in _GENDER:
                out.append(f"{tok}: {g[0]} {tok} ({_GENDER[g[0]]})")
            if len(out) >= limit:
                break
            continue
        if e["type"] == "word" and e["art"] in _GENDER:
            out.append(f"{tok}: {e['art']} {e['word']} ({_GENDER[e['art']]})")
        elif e["type"] == "verb" and (c := conjugate_known(e["word"])) and tok.lower() == c.get("pp", "").lower():
            out.append(f"{tok}: Partizip II of {e['word']}, Perfekt with {c['aux'] or 'haben'}")
        if len(out) >= limit:
            break
    return " · ".join(out)
