"""German noun gender from the starter list, for AI replies that forget it (small local models often do).

A compound takes the gender of its last part: der Schirm → der Regenschirm, Regenschirme."""

from functools import cache

# Suffixes that fix the gender (and plural) of any noun: die Übersetzung → Übersetzungen, das Mädchen → Mädchen
_SUFFIXES = (
    ("ung", "die", "en"), ("heit", "die", "en"), ("keit", "die", "en"), ("schaft", "die", "en"),
    ("ion", "die", "en"), ("tät", "die", "en"), ("ei", "die", "en"), ("ur", "die", "en"), ("ik", "die", "en"),
    ("chen", "das", ""), ("lein", "das", ""), ("ment", "das", "e"), ("ling", "der", "e"), ("ismus", "der", ""),
)  # fmt: skip


@cache
def _nouns() -> dict[str, tuple[str, str]]:
    """{"Schirm": ("der", "Schirme"), …} from the ~1,600 starter entries."""
    from ..data.seed import starters  # late import: the seed module uses services

    return {e["word"]: (e["art"], e.get("plural") or "") for e in starters("de") if e["type"] == "word" and e["art"]}


def guess_noun(word: str) -> tuple[str, str] | None:
    """(article, plural) of a German noun the starter list knows, itself or as the last part of a compound, or
    whose suffix gives its gender (-ung, -heit, -chen…)."""
    w = word.strip()
    if not w[:1].isupper() or " " in w:
        return None
    nouns = _nouns()
    if w in nouns:
        return nouns[w]
    for i in range(3, len(w) - 2):  # longest known last part first; both parts at least 3 letters
        last = w[i].upper() + w[i + 1 :]
        if last in nouns:
            art, plural = nouns[last]
            return art, (w[:i] + plural[0].lower() + plural[1:]) if plural else ""
    for end, art, plural_end in _SUFFIXES:
        if w.endswith(end) and len(w) > len(end) + 2:
            return art, w + plural_end if end not in ("ismus",) else ""
    return None
