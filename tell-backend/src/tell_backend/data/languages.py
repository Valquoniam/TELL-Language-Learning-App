"""Languages the learner can study, CEFR levels and entry types."""

from typing import Literal

# The languages the app itself speaks (menus, messages) and translates cards into: the user's own language.
UiLang = Literal["en", "fr", "de", "it"]
UI_LANGS: tuple[str, ...] = ("en", "fr", "de", "it")

LangCode = Literal["de", "es", "it", "pt", "sv", "nl", "fr"]
Level = Literal["A1", "A2", "B1", "B2", "C1"]
EntryType = Literal["word", "verb", "adj", "idiom", "pattern"]

LEVELS: list[str] = ["A1", "A2", "B1", "B2", "C1"]
ENTRY_TYPES: list[str] = ["word", "verb", "adj", "idiom", "pattern"]

# arts maps each definite article to its gender: m, f, n, or "" when it doesn't tell.
LANGS: dict[str, dict] = {
    "de": {"label": "Deutsch", "name": "German", "tts": "de-DE", "arts": {"der": "m", "die": "f", "das": "n"}},
    "es": {"label": "Español", "name": "Spanish", "tts": "es-ES", "arts": {"el": "m", "la": "f"}},
    "it": {
        "label": "Italiano",
        "name": "Italian",
        "tts": "it-IT",
        "arts": {"il": "m", "lo": "m", "la": "f", "l’": ""},
    },
    "pt": {"label": "Português", "name": "Portuguese", "tts": "pt-PT", "arts": {"o": "m", "a": "f"}},
    # Swedish: en (common gender) / ett (neuter) are the indefinite articles; the definite one is a suffix (hunden)
    "sv": {"label": "Svenska", "name": "Swedish", "tts": "sv-SE", "arts": {"en": "", "ett": "n"}},
    "nl": {"label": "Nederlands", "name": "Dutch", "tts": "nl-NL", "arts": {"de": "", "het": "n"}},
    "fr": {"label": "Français", "name": "French", "tts": "fr-FR", "arts": {"le": "m", "la": "f", "l’": ""}},
}


# The tenses a learner's verb card shows, in order: the everyday ones, the future, the conditional and the imperative.
VERB_TENSES: dict[str, list[str]] = {
    "de": [
        "Präsens",
        "Präteritum",
        "Perfekt",
        "Plusquamperfekt",
        "Futur I",
        "Konjunktiv I",
        "Konjunktiv II",
        "Imperativ",
    ],
    "es": ["Presente", "Pretérito indefinido", "Pretérito perfecto", "Futuro", "Condicional", "Imperativo"],
    "it": ["Presente", "Passato prossimo", "Imperfetto", "Futuro semplice", "Condizionale", "Imperativo"],
    "pt": ["Presente", "Pretérito perfeito", "Pretérito imperfeito", "Futuro", "Condicional", "Imperativo"],
    "sv": ["Presens", "Preteritum", "Perfekt", "Pluskvamperfekt", "Futurum", "Imperativ"],
    "fr": ["Présent", "Passé composé", "Imparfait", "Futur simple", "Conditionnel", "Subjonctif présent", "Impératif"],
    "nl": [
        "Tegenwoordige tijd",
        "Verleden tijd",
        "Voltooide tijd",
        "Toekomende tijd",
        "Voorwaardelijke wijs",
        "Gebiedende wijs",
    ],
}


def lang_name(lang: str) -> str:
    return LANGS[lang]["name"]


def clean_article(lang: str, art: object) -> str:
    """Keep the article only if it is one of the language's definite articles."""
    a = str(art or "").strip().replace("'", "’")
    return a if a in LANGS[lang]["arts"] else ""


def split_article(lang: str, word: str) -> tuple[str, str]:
    """A noun given with its article ("der Horizont", "l'eau") → ("der", "Horizont"); else ("", word).

    Only a single noun after the article: "der Groschen fällt" is an idiom and stays whole."""
    w = word.strip().replace("'", "’")
    for a in LANGS[lang]["arts"]:
        if a.endswith("’") and w.lower().startswith(a) and " " not in w[len(a) :] and len(w) > len(a):
            return a, w[len(a) :]
        head, _, rest = w.partition(" ")
        if head.lower() == a and rest and " " not in rest:
            return a, rest
    return "", word.strip()
