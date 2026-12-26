"""Canned model replies, used when TELL_LLM_MODE=fake (the default).

They let you click through every feature without a model. Each reply is a JSON string,
exactly like a real model would return, so the parsing and validation pipeline still runs.
"""

import json
import random
import re

from ..services.conjugate_de import VerbParts, conjugate


def _grab(pattern: str, prompt: str, default: str = "") -> str:
    m = re.search(pattern, prompt, re.DOTALL)
    return m.group(1).strip() if m else default


def _entry(word: str, **kw) -> dict:
    base = {
        "type": "word",
        "word": word,
        "art": "",
        "plural": "",
        "lvl": "A2",
        "en": f"[fake] meaning of {word}",
        "fr": f"[fake] sens de {word}",
        "note": "",
        "why": "",
        "sentences": [f"Das ist ein Beispielsatz mit „{word}“.", f"Ich lerne heute „{word}“."],
    }
    return {**base, **kw}


_WORDS = [
    ("der", "Tisch", "Tische", "table", "table"),
    ("die", "Lampe", "Lampen", "lamp", "lampe"),
    ("das", "Fenster", "Fenster", "window", "fenêtre"),
    ("der", "Bahnhof", "Bahnhöfe", "train station", "gare"),
    ("die", "Rechnung", "Rechnungen", "bill", "addition"),
    ("das", "Fahrrad", "Fahrräder", "bicycle", "vélo"),
    ("", "schnell", "", "fast", "rapide"),
    ("", "kaufen", "", "to buy", "acheter"),
    ("der", "Schlüssel", "Schlüssel", "key", "clé"),
    ("die", "Reise", "Reisen", "trip", "voyage"),
    ("das", "Wetter", "", "weather", "temps"),
    ("", "freundlich", "", "friendly", "aimable"),
    ("der", "Kühlschrank", "Kühlschränke", "fridge", "frigo"),
    ("die", "Antwort", "Antworten", "answer", "réponse"),
    ("das", "Geschenk", "Geschenke", "gift", "cadeau"),
]


def fake_response(task: str, prompt: str) -> str:
    return json.dumps(_FAKES.get(task, lambda p: {"error": "no fake for this task"})(prompt), ensure_ascii=False)


def _autofill(p: str) -> dict:
    t = _grab(r'typed "(.*?)"', p, "Hund")
    return _entry(t[:1].upper() + t[1:], art="der", plural=t + "e")


_VERBS = [("einkaufen", "to go shopping", "faire les courses"), ("sich beeilen", "to hurry", "se dépêcher")]
_PHRASES = {
    "idiom": [("Daumen drücken", "to keep one's fingers crossed", "croiser les doigts")],
    "pattern": [("je … desto …", "the more … the more …", "plus … plus …")],
}


def _suggest_word(p: str) -> dict:
    """An entry of the kind asked for ("verb", "adjective", "idiom", …), typed like a real model would."""
    kind = _grab(r"Suggest one new \S+ (\w+)", p, "word")
    if kind == "verb":
        word, en, fr = random.choice(_VERBS)
        return _entry(word, type="verb", en=en, fr=fr)
    if kind in ("idiom", "sentence"):
        word, en, fr = random.choice(_PHRASES["idiom" if kind == "idiom" else "pattern"])
        return _entry(word, type="idiom" if kind == "idiom" else "pattern", en=en, fr=fr)
    pool = [x for x in _WORDS if kind != "adjective" or not x[0] and not x[1].endswith("en")]
    art, word, plural, en, fr = random.choice(pool)
    return _entry(
        word, art=art, plural=plural, en=en, fr=fr, type="word" if art else "verb" if word.endswith("en") else "adj"
    )


def _forms(p: str) -> dict:
    w = _grab(r'(?:verb|adjective) "(.*?)"', p, "machen")
    if "adjective" in p:
        return {
            "tenses": [
                {"name": "Steigerung", "forms": [w, w + "er", f"am {w}sten"]},
                {"name": "Mit Nomen", "forms": [f"der {w}e Tag", f"ein {w}er Tag", f"{w}er Tag"]},
                {"name": "Gegenteil", "forms": ["[fake] Gegenteil"]},
            ],
            "en": f"[fake] {w}",
            "fr": f"[fake] {w}",
        }
    forms = conjugate(w, VerbParts())  # every made-up verb is regular here
    stem = w.removesuffix("en")
    return {
        **forms,
        "en": f"[fake] to {w}",
        "fr": f"[fake] {w}",
        "sentences": [f"Ich {stem}e jeden Tag.", f"Gestern habe ich {forms['pp']}."],
    }


def _check(p: str) -> dict:
    text = _grab(r'(?:Their sentence|Their translation|Their text): """(.*?)"""', p)
    ok = text.endswith(".")
    return {
        "ok": ok,
        "corrected": text if ok else text + ".",
        "better": "" if ok else "[fake] Ein besserer Satz.",
        "en": "[fake] Well done!" if ok else "[fake] A German sentence ends with a full stop.",
        "fr": "[fake] Bravo !" if ok else "[fake] Une phrase se termine par un point.",
        "meaningEn": f"[fake] what “{text}” means",
        "meaningFr": f"[fake] ce que « {text} » veut dire",
    }


def _exercise(p: str) -> dict:
    src, de = random.choice(
        [
            (
                "Hier soir, Marie a oublié ses clés chez sa sœur à Lyon.",
                "Gestern Abend hat Marie ihre Schlüssel bei ihrer Schwester in Lyon vergessen.",
            ),
            (
                "Last Tuesday, Tom missed the 8 o'clock train because his alarm didn't ring.",
                "Letzten Dienstag hat Tom den Zug um acht verpasst, weil sein Wecker nicht geklingelt hat.",
            ),
            (
                "Nous voulons réserver une table pour quatre personnes samedi soir.",
                "Wir möchten für Samstagabend einen Tisch für vier Personen reservieren.",
            ),
        ]
    )
    return {"src": src, "translation": de}


def _translate(p: str) -> dict:
    text = _grab(r'Text: """(.*?)"""', p)
    target = bool(re.search(r"\b(ich|und|der|die|das|ist|nicht)\b", text, re.IGNORECASE))
    if target:
        fixed = re.sub(r"\b(meine|die|der|das|eine) ([a-zäöü])", lambda m: f"{m[1]} {m[2].upper()}", text)
        wrong = [w for w, f in zip(text.split(), fixed.split(), strict=False) if w != f]
        right = [f for w, f in zip(text.split(), fixed.split(), strict=False) if w != f]
        return {
            "target": True,
            "corrected": fixed,
            "suggestion": "[fake] Ich habe meine Bewerbung abgeschickt." if wrong else "",
            "mistakes": [
                {"wrong": w, "right": r, "why": "[fake] Les noms prennent une majuscule en allemand."}
                for w, r in zip(wrong, right, strict=False)
            ],
            "naturalness": 78,
            "level": "B1",
            "fr": "[fake] Ta phrase est correcte et assez naturelle.",
            "meaningFr": "[fake] sens en français",
            "meaningEn": "[fake] meaning in English",
            "written": {"text": text, "level": "B1"},
            "spoken": {"text": text, "level": "A2"},
        }
    return {
        "target": False,
        "corrected": "",
        "naturalness": 0,
        "level": "",
        "fr": "[fake] La version écrite est plus soutenue que la version orale.",
        "meaningFr": "",
        "meaningEn": "",
        "written": {"text": "[fake] Schriftliche Übersetzung.", "level": "B1"},
        "spoken": {"text": "[fake] Gesprochene Version.", "level": "A2"},
    }


def _level_words(p: str) -> list:
    lvl = _grab(r"CEFR level (\w\d)", p, "A1")
    return [
        {
            "art": a,
            "word": w,
            "plural": pl,
            "type": "adj" if w in ("schnell", "freundlich") else "verb" if not a else "",
            "en": en,
            "fr": fr,
            "sentence": f"Beispielsatz mit {w}.",
            "lvl": lvl,
        }
        for a, w, pl, en, fr in _WORDS
    ]


def _level_idioms(p: str) -> list:
    return [
        {
            "type": "idiom",
            "text": "Tomaten auf den Augen haben",
            "en": "to be blind to sth",
            "fr": "avoir de la merde dans les yeux",
            "note": "lit. “to have tomatoes on the eyes”",
            "sentence": "Hast du Tomaten auf den Augen?",
        },
        {
            "type": "idiom",
            "text": "die Nase voll haben",
            "en": "to be fed up",
            "fr": "en avoir ras le bol",
            "note": "lit. “to have the nose full”",
            "sentence": "Ich habe die Nase voll vom Regen.",
        },
        {
            "type": "pattern",
            "text": "um … zu …",
            "en": "in order to …",
            "fr": "pour …",
            "note": "infinitive with zu at the end",
            "sentence": "Ich lerne Deutsch, um in Berlin zu arbeiten.",
        },
        {
            "type": "pattern",
            "text": "nicht nur …, sondern auch …",
            "en": "not only … but also …",
            "fr": "non seulement … mais aussi …",
            "note": "links two elements",
            "sentence": "Sie ist nicht nur klug, sondern auch witzig.",
        },
    ]


_BUDDY = [
    (
        "Ach, wirklich? Das klingt toll! Und was machst du am Wochenende?",
        "Oh, really? That sounds great! And what are you doing at the weekend?",
    ),
    (
        "Ich verstehe. Ich gehe heute Abend mit Freunden ins Kino. Magst du Filme?",
        "I see. I’m going to the cinema with friends tonight. Do you like films?",
    ),
    (
        "Interessant! Ich koche gern, besonders italienisch. Was isst du am liebsten?",
        "Interesting! I like cooking, especially Italian. What do you like eating most?",
    ),
    ("Super! Wohnst du schon lange in deiner Stadt?", "Great! Have you lived in your town for long?"),
]


def _buddy_chat(p: str) -> dict:
    last = _grab(r'learner\'s last message: """(.*?)"""', p)
    if "Conversation so far" not in p:
        return {
            "reply": "Hallo! Ich bin Lena. Wie geht es dir heute?",
            "en": "[fake] Hello! I’m Lena. How are you today?",
            "fix": "",
            "tip": "",
        }
    reply, en = _BUDDY[p.count("Learner:") % len(_BUDDY)]
    fix = "" if not last or last.rstrip()[-1:] in ".!?" else last.rstrip() + "."
    tip = "[fake] A sentence ends with a full stop." if fix else ""
    return {"reply": reply, "en": "[fake] " + en, "fix": fix, "tip": tip}


def _lookup(p: str) -> dict:
    w = _grab(r'tapped the word "(.*?)"', p, "Wort")
    return {**_entry(w), "sentence": f"[fake] Ein eigener Satz mit {w}."}


def _key_vocab(p: str) -> list:
    words = re.findall(r"\b[A-ZÄÖÜ][a-zäöüß]{4,}\b", _grab(r'Song text: """(.*?)"""', p))
    uniq = list(dict.fromkeys(words))[:10] or ["Liebe", "Herz", "Nacht"]
    return [
        {"type": "word", "word": w, "art": "die", "plural": "", "lvl": "A2", "en": f"[fake] {w}", "fr": f"[fake] {w}"}
        for w in uniq
    ]


def _exam_part(p: str) -> dict:
    n = int(_grab(r"Exactly (\d+) questions", p, "5"))
    module = _grab(r"of the (\S+) module", p, "Lesen")
    if module == "Hören":
        text = (
            "Sie hören jetzt ein Gespräch.\nAnna: Hallo Ben, kommst du am Samstag mit ins Kino?\n"
            "Ben: Am Samstag kann ich leider nicht, ich muss arbeiten. Aber am Sonntag habe ich Zeit.\n"
            "Anna: Gut, dann gehen wir am Sonntag um acht Uhr."
        )
    else:
        text = (
            "Liebe Sara, ich bin jetzt in Hamburg. Die Wohnung ist klein, aber hell. Am Montag fange ich "
            "mit meinem neuen Job an. Am Wochenende besuche ich meine Tante. Viele Grüße, Tom"
        )
    qs = [
        {
            "q": f"[fake] Frage {i + 1}: Wann gehen sie ins Kino?"
            if module == "Hören"
            else f"[fake] Frage {i + 1}: Tom wohnt in Hamburg.",
            "options": ["am Sonntag", "am Samstag", "am Montag"] if module == "Hören" else ["Richtig", "Falsch"],
            "answer": 0,
            "why": "[fake] The text says so.",
        }
        for i in range(n)
    ]
    return {"instructions": "[fake] Lesen Sie den Text und lösen Sie die Aufgaben.", "text": text, "questions": qs}


def _exam_writing(p: str) -> dict:
    n = len(re.findall(r"\d\. ", _grab(r"Tasks: (.*?) Invent", p))) or 2
    return {
        "tasks": [
            f"[fake] Aufgabe {i + 1}: Schreiben Sie Ihrer Freundin Julia eine Nachricht. "
            "Entschuldigen Sie sich, dass Sie nicht kommen können, nennen Sie einen Grund und "
            "machen Sie einen neuen Vorschlag."
            for i in range(n)
        ]
    }


def _exam_mark(p: str) -> dict:
    answers = re.findall(r'ANSWER \d+: """(.*?)"""', p, re.DOTALL)
    filled = [a for a in answers if a.strip()]
    score = round(70 * len(filled) / max(1, len(answers)))
    return {
        "score": score,
        "tasks": [
            {
                "corrected": a.strip() or "—",
                "en": "[fake] Good structure; check your word order.",
                "fr": "[fake] Bonne structure ; vérifie l’ordre des mots.",
            }
            for a in answers
        ],
    }


def _theme_quiz(p: str) -> dict:
    theme = _grab(r'on the theme "(.*?)"', p, "theme")
    return {
        "title": f"[fake] {theme}",
        "intro": f"[fake] The words you need to talk about {theme}.",
        "quiz": [
            {"q": f"[fake] Question {n} about {theme}", "options": ["right", "wrong", "also wrong", "no"], "answer": 0}
            for n in range(1, 9)
        ],
        "translate": [{"src": "[fake] I like it.", "answers": ["[fake] translation"]}],
    }


def _lesson_in_my_language(p: str) -> dict:
    texts = json.loads(_grab(r"as JSON\): (\[.*\])\s*Reply", p, "[]"))
    return {"texts": ["[fake] " + t for t in texts]}


def _numbered(p: str) -> dict:
    """Numbered lines ({"1": "…"}) given back under the same numbers, marked [fake]."""
    return {"lines": {n: "[fake] " + t for n, t in json.loads(_grab(r"as JSON\): (\{.*\})\s*Reply", p, "{}")).items()}}


def _meanings(p: str) -> dict:
    rows = re.findall(r"(\d+)\|[^|]+\|([^|]+)\|([a-z,]+)", p)
    return {"items": [{"id": i, **{k: f"[fake {k}] {en.strip()}" for k in ks.split(",")}} for i, en, ks in rows]}


_FAKES = {
    "ping": lambda p: {"ok": True, "reply": "[demo] Hallo! Ich bin die Demo, kein echtes Modell."},
    "autofill": _autofill,
    "suggest_word": _suggest_word,
    "explain_word": lambda p: {"why": "[fake] " + _grab(r'"(.*?)"', p, "Wort") + " = part + part → meaning"},
    "suggest_sentence": lambda p: {"sentence": f"[fake] Ich benutze „{_grab(r'\"(.*?)\"', p, 'Wort')}“ in einem Satz."},
    "check_sentence": _check,
    "conjugate_verb": _forms,
    "adjective_forms": _forms,
    "exercise_generate": _exercise,
    "exercise_check": _check,
    "translate": _translate,
    "level_words": _level_words,
    "level_idioms": _level_idioms,
    "buddy_chat": _buddy_chat,
    "lookup": _lookup,
    "key_vocab": _key_vocab,
    "exam_part": _exam_part,
    "exam_writing_tasks": _exam_writing,
    "exam_mark": _exam_mark,
    "theme_quiz": _theme_quiz,
    "check_writing": _check,
    "lesson_in_my_language": _lesson_in_my_language,
    "song_translation": lambda p: _numbered(p),
    "translate_sentences": lambda p: _numbered(p),
    "translate_meanings": _meanings,
}
