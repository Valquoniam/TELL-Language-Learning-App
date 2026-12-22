"""Sure-fire checks of a learner's German sentence, applied on top of the AI's verdict (small models miss them).

Only mistakes a rule can be certain about: the practised word missing, and haben instead of sein with a verb that
always takes sein (ich habe gegangen). Everything subtler stays with the model."""

import re

from .conjugate_de import conjugate_known
from .known_de import base_form

# Verbs whose Perfekt takes haben too when they have a direct object (ich habe das Auto gefahren): never flagged
_BOTH_AUX = frozenset(
    ["fahren", "fliegen", "reiten", "schwimmen", "ziehen", "laufen", "treten", "brechen", "stoßen", "rennen", "segeln"]
)
_HABEN_TO_SEIN = {
    "habe": "bin", "hast": "bist", "hat": "ist", "haben": "sind", "habt": "seid",
    "hatte": "war", "hattest": "warst", "hatten": "waren", "hattet": "wart",
}  # fmt: skip
_SEIN = frozenset(["bin", "bist", "ist", "sind", "seid", "war", "warst", "waren", "wart", "sei", "wäre"])


def _tokens(text: str) -> list[str]:
    return re.findall(r"[\wäöüÄÖÜß]+", text)


def uses_word(text: str, word: str) -> bool:
    """Is the practised word in the sentence, in any form? (ging for gehen; "hole … ab" for abholen)"""
    target = word.strip().removeprefix("sich ").split()[0].lower() if word.strip() else ""
    if not target:
        return True
    toks = [t.lower() for t in _tokens(text)]
    if any(t == target or t.startswith(target[: max(4, len(target) - 2)]) for t in toks):
        return True
    for t in _tokens(text):
        e = base_form(t)
        if e and e["word"].lower().removeprefix("sich ").split()[0] == target:
            return True
        # Separable verb split in two ("hole … ab"): stem form + its prefix later in the sentence
        if e and e["type"] == "verb" and target.endswith(e["word"]) and target[: -len(e["word"])] in toks:
            return True
    return False


def wrong_aux(text: str) -> tuple[str, str] | None:
    """(corrected sentence, verb) when haben is used with a participle that always takes sein."""
    toks = _tokens(text)
    lower = [t.lower() for t in toks]
    if any(t in _SEIN for t in lower):
        return None
    habe = next((t for t in toks if t.lower() in _HABEN_TO_SEIN), None)
    if not habe:
        return None
    for t in toks:
        e = base_form(t)
        if not e or e["type"] != "verb" or e["word"] in _BOTH_AUX:
            continue
        c = conjugate_known(e["word"])
        if c and c["aux"] == "sein" and t.lower() == c["pp"].lower():
            sein = _HABEN_TO_SEIN[habe.lower()]
            fixed = re.sub(rf"\b{habe}\b", sein.capitalize() if habe[0].isupper() else sein, text, count=1)
            return fixed, e["word"]
    return None


def check(text: str, word: str) -> list[dict]:
    """The rule-found mistakes: [{"en", "fr", "corrected"?}]."""
    found: list[dict] = []
    if not uses_word(text, word):
        found.append(
            {
                "en": f"Your sentence doesn't use “{word}”: write one with it.",
                "fr": f"Ta phrase n’utilise pas « {word} » : écris-en une avec ce mot.",
            }
        )
    if aux := wrong_aux(text):
        fixed, verb = aux
        found.append(
            {
                "en": f"“{verb}” forms its Perfekt with sein, not haben.",
                "fr": f"« {verb} » forme son Perfekt avec sein, pas haben.",
                "corrected": fixed,
            }
        )
    return found
