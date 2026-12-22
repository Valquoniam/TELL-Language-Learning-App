"""Mock exam layouts modelled on the Goethe-Zertifikat.

EXAMS[level][module] = (minutes, parts)
- Lesen / Hören part: (number of questions, task description, plays allowed — Hören only)
- Schreiben part: task description
"""

EXAMS: dict[str, dict[str, tuple[int, list]]] = {
    "A1": {
        "Lesen": (
            25,
            [
                (5, "two short personal emails or notes of about 50 words each; richtig/falsch"),
                (
                    5,
                    "five everyday situations; for each choose between two short ads a or b (print all ads in the text)",
                ),
                (5, "five short signs or notices, one richtig/falsch statement each"),
            ],
        ),
        "Hören": (
            20,
            [
                (6, "six very short everyday dialogues, one a/b/c question each", 2),
                (4, "four short public announcements, richtig/falsch", 1),
                (5, "five short phone messages or radio items, a/b/c", 2),
            ],
        ),
        "Schreiben": (
            20,
            [
                "Form: short description of a person, then a form with 5 missing entries.",
                "Message of about 30 words covering 3 points.",
            ],
        ),
    },
    "A2": {
        "Lesen": (
            30,
            [
                (5, "newspaper article about a person, about 200 words, a/b/c"),
                (5, "information board such as a store directory; where to go in each situation, a/b/c"),
                (5, "personal email of about 180 words, a/b/c"),
                (5, "six ads a-f; match five people to an ad, options a-f or X (exactly one person has no match)"),
            ],
        ),
        "Hören": (
            30,
            [
                (5, "short radio items, announcements and answering machine messages, a/b/c", 2),
                (5, "one conversation; match five items such as days or people to options a-i", 1),
                (5, "five short dialogues, a/b/c", 1),
                (5, "radio interview, Ja/Nein statements", 2),
            ],
        ),
        "Schreiben": (
            30,
            [
                "Informal SMS to a friend, 20-30 words, 3 points.",
                "Semi-formal email, 30-40 words, 3 points.",
            ],
        ),
    },
    "B1": {
        "Lesen": (
            65,
            [
                (6, "personal blog post of about 350 words, richtig/falsch"),
                (6, "two press articles of about 250 words each, three a/b/c questions per article"),
                (7, "ten ads a-j; match seven people, options a-j or 0 (exactly one has no match)"),
                (7, "seven short reader opinions on one debate; is each person in favour, Ja/Nein"),
                (4, "house rules or instructions of about 300 words, a/b/c"),
            ],
        ),
        "Hören": (
            40,
            [
                (10, "five short monologues; for each one richtig/falsch and one a/b/c question", 2),
                (5, "long monologue such as a guided tour, a/b/c", 1),
                (7, "informal conversation between two people, richtig/falsch", 1),
                (8, "radio discussion, moderator and two guests; who says each statement", 2),
            ],
        ),
        "Schreiben": (
            60,
            [
                "Informal email of about 80 words, 3 points.",
                "Forum opinion of about 80 words reacting to a quoted post.",
                "Formal message of about 40 words.",
            ],
        ),
    },
    "B2": {
        "Lesen": (
            65,
            [
                (9, "four forum posts a-d of about 150 words; which person says each statement"),
                (6, "article of about 400 words with 6 gaps; choose missing sentences from a-h"),
                (6, "press article of about 500 words, a/b/c"),
                (6, "eight short opinions a-h; match six claims to them"),
                (3, "formal regulations with paragraphs; choose headings for three paragraphs from a-h"),
            ],
        ),
        "Hören": (
            40,
            [
                (10, "five conversations or statements; for each one richtig/falsch and one a/b/c question", 1),
                (6, "radio interview with a specialist, about 700 words, a/b/c", 2),
                (6, "radio discussion, moderator and two guests; who says each statement", 1),
                (8, "lecture of about 700 words, a/b/c", 2),
            ],
        ),
        "Schreiben": (
            75,
            [
                "Forum post of at least 150 words: opinion, reasons, alternatives, advantages.",
                "Formal message of at least 100 words to a superior or institution.",
            ],
        ),
    },
    "C1": {
        "Lesen": (
            65,
            [
                (
                    8,
                    "popular-science article of about 350 words with 8 numbered gaps; four options per gap testing precise vocabulary and grammar",
                ),
                (7, "magazine article of about 700 words, a/b/c"),
                (
                    8,
                    "press commentary of about 600 words with 8 numbered gaps; choose missing sentences from a-j (two unused)",
                ),
                (
                    7,
                    "three expert texts a-c of about 200 words; who says each statement, options a, b, c or 0 (two match nobody)",
                ),
            ],
        ),
        "Hören": (
            40,
            [
                (6, "podcast presenting three books; which book each statement fits", 1),
                (
                    9,
                    "radio interview with a researcher, about 800 words; options stimmt, stimmt nicht, dazu wird nichts gesagt",
                    2,
                ),
                (8, "discussion, moderator and two experts, in four sections, a/b/c", 1),
                (7, "lecture of about 800 words, a/b/c", 2),
            ],
        ),
        "Schreiben": (
            75,
            [
                "Forum contribution of about 230 words: explain, argue with an example, give counter-reasons, present an alternative.",
                "Semi-formal email of about 120 words with 4 points, e.g. a diplomatic complaint with a proposal.",
            ],
        ),
    },
}

# Speech rate of the read-aloud listening texts per level.
SPEECH_RATE = {"A1": 0.8, "A2": 0.85, "B1": 0.95, "B2": 1.0, "C1": 1.05}
PASS_MARK = 60


def public_spec() -> dict:
    """The exam layout in a JSON-friendly shape for the frontend."""
    out: dict = {}
    for level, modules in EXAMS.items():
        out[level] = {}
        for module, (minutes, parts) in modules.items():
            if module == "Schreiben":
                ps = [{"task": p} for p in parts]
            else:
                ps = [{"questions": p[0], "task": p[1], "plays": p[2] if len(p) > 2 else 0} for p in parts]
            out[level][module] = {"minutes": minutes, "parts": ps}
    return {"exams": out, "speechRate": SPEECH_RATE, "passMark": PASS_MARK}
