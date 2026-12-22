"""German conjugation by rule, from a verb's principal parts: no model needed, and no invented forms.

    conjugate("aufstehen", VerbParts(pres3="", prat="stand", pp="aufgestanden", aux="sein", prefix="auf"))

gives the eight tenses in `TENSES` (all six persons each), handling separable prefixes (ich stehe auf),
reflexive verbs (ich freue mich), vowel changes (du fährst, nimm!), e-insertion (du arbeitest, öffne!),
-eln/-ern verbs (ich sammle), s-endings (du heißt), modal verbs, and sein / haben / werden / wissen.

`conjugate_known(word)` looks the verb up in the starter list (data/seed.py) and returns None for verbs it
doesn't know, so the caller can ask the model instead.
"""

from dataclasses import dataclass

TENSES = [
    "Präsens",
    "Präteritum",
    "Perfekt",
    "Plusquamperfekt",
    "Futur I",
    "Konjunktiv I",
    "Konjunktiv II",
    "Imperativ",
]
PRONOUNS = ["ich", "du", "er/sie/es", "wir", "ihr", "sie/Sie"]
REFLEXIVE = ["mich", "dich", "sich", "uns", "euch", "sich"]
INSEPARABLE = ("be", "emp", "ent", "er", "ge", "miss", "ver", "zer", "über", "unter", "wider", "hinter")

# Present tense that no rule gives.
IRREGULAR_PRESENT = {
    "sein": ["bin", "bist", "ist", "sind", "seid", "sind"],
    "haben": ["habe", "hast", "hat", "haben", "habt", "haben"],
    "werden": ["werde", "wirst", "wird", "werden", "werdet", "werden"],
    "wissen": ["weiß", "weißt", "weiß", "wissen", "wisst", "wissen"],
    "können": ["kann", "kannst", "kann", "können", "könnt", "können"],
    "müssen": ["muss", "musst", "muss", "müssen", "müsst", "müssen"],
    "dürfen": ["darf", "darfst", "darf", "dürfen", "dürft", "dürfen"],
    "sollen": ["soll", "sollst", "soll", "sollen", "sollt", "sollen"],
    "wollen": ["will", "willst", "will", "wollen", "wollt", "wollen"],
    "mögen": ["mag", "magst", "mag", "mögen", "mögt", "mögen"],
}
# Verbs whose Konjunktiv II is its own form rather than "würde + infinitive".
KONJUNKTIV_II_STEM = {
    "sein": "wär",
    "haben": "hätt",
    "werden": "würd",
    "können": "könnt",
    "müssen": "müsst",
    "dürfen": "dürft",
    "sollen": "sollt",
    "wollen": "wollt",
    "mögen": "möcht",
    "wissen": "wüsst",
    "kommen": "käm",
    "geben": "gäb",
}
NO_IMPERATIVE = {"können", "müssen", "dürfen", "sollen", "wollen", "mögen", "wissen"}
IMPERATIVE = {
    "sein": ["sei", "seid", "seien Sie"],
    "haben": ["hab", "habt", "haben Sie"],
    "werden": ["werde", "werdet", "werden Sie"],
}


@dataclass(frozen=True)
class VerbParts:
    """Principal parts of the base verb (without separable prefix). Empty = regular (weak)."""

    pres3: str = ""  # er-form when the stem changes: "fährt", "nimmt", "hält"
    prat: str = ""  # Präteritum, er-form: "fuhr", "machte", "brachte"
    pp: str = ""  # Partizip II with any prefix: "gefahren", "aufgestanden"
    aux: str = "haben"  # haben | sein
    prefix: str = ""  # separable prefix: "auf", "an", "ein"


def _stem(base: str) -> str:
    return base[:-2] if base.endswith("en") and not base.endswith(("eln", "ern")) else base[:-1]


def _needs_e(stem: str) -> bool:
    """arbeit-e-st, öffn-e-t, rechn-e-t: a d/t stem, or m/n after a consonant other than l, r, h, m, n."""
    if stem.endswith(("d", "t")):
        return True
    if stem.endswith(("chn", "ckn", "gn", "dn", "tm", "dm", "ffn", "fn", "pn", "tn")):
        return True
    return len(stem) > 2 and stem[-1] in "mn" and stem[-2] not in "aeiouäöülrhmn"


def _s_end(stem: str) -> bool:
    return stem.endswith(("s", "ß", "z", "x"))


def _changed_stem(stem: str, pres3: str) -> str:
    """The present stem after a vowel change: fährt → fähr, liest → lies, but hält / tritt stay whole."""
    return pres3 if stem.endswith("t") and pres3.endswith("t") else pres3[:-1]


def _present(base: str, pres3: str) -> list[str]:
    if base in IRREGULAR_PRESENT:
        return IRREGULAR_PRESENT[base]
    stem = _stem(base)
    e = "e" if _needs_e(stem) else ""
    ich = stem[:-2] + "le" if base.endswith("eln") else stem + "e"
    du = stem + e + ("t" if _s_end(stem) else "st")
    er = stem + e + "t"
    if pres3:  # a stem vowel change: du fährst, er fährt (and no e-insertion: du hältst, er hält)
        changed = _changed_stem(stem, pres3)
        du = changed + ("t" if _s_end(changed) else "st")
        er = pres3
    return [ich, du, er, base, stem + e + "t", base]


def _past(base: str, prat: str) -> list[str]:
    if not prat:  # weak: mach-te, arbeit-e-te
        stem = _stem(base)
        prat = stem + ("e" if _needs_e(stem) else "") + "te"
    if prat.endswith("e"):  # machte, brachte, wurde
        return [prat, prat + "st", prat, prat + "n", prat + "t", prat + "n"]
    dt = prat.endswith(("d", "t"))
    s = _s_end(prat)
    return [
        prat,
        prat + ("est" if dt or s else "st"),
        prat,
        prat + "en",
        prat + ("et" if dt else "t"),
        prat + "en",
    ]


def _participle(base: str, prefix: str) -> str:
    """Partizip II of a weak verb: ge-mach-t, (no ge-) bezahlt, studiert; separable: ein-ge-kauft."""
    stem = _stem(base)
    ending = ("e" if _needs_e(stem) else "") + "t"
    ge = "" if base.startswith(INSEPARABLE) or base.endswith("ieren") else "ge"
    return prefix + ge + stem + ending


def _subjunctive_1(base: str, ich_present: str) -> list[str]:
    if base == "sein":
        return ["sei", "seiest", "sei", "seien", "seiet", "seien"]
    stem = _stem(base)
    if base.endswith(("eln", "ern")):
        return [ich_present, stem + "st", ich_present, base, stem + "t", base]
    return [stem + "e", stem + "est", stem + "e", stem + "en", stem + "et", stem + "en"]


def _join(*parts: str) -> str:
    return " ".join(p for p in parts if p)


def conjugate(word: str, parts: VerbParts) -> dict:
    """{"tenses": [{"name", "forms"}], "pp", "aux"} for a German verb, e.g. "aufstehen" or "sich freuen auf"."""
    tokens = word.split()
    reflexive = tokens[0] == "sich" and len(tokens) > 1
    infinitive = tokens[1] if reflexive else tokens[0]  # anything after (a preposition…) isn't conjugated
    prefix = parts.prefix
    base = infinitive[len(prefix) :] if prefix and infinitive.startswith(prefix) else infinitive
    refl = REFLEXIVE if reflexive else [""] * 6
    pp = parts.pp or _participle(base, prefix)
    aux = parts.aux or "haben"

    def simple(finite: list[str]) -> list[str]:
        return [_join(PRONOUNS[i], finite[i], refl[i], prefix) for i in range(6)]

    def compound(finite: list[str], last: str) -> list[str]:
        return [_join(PRONOUNS[i], finite[i], refl[i], last) for i in range(6)]

    present = _present(base, parts.pres3)
    aux_present = IRREGULAR_PRESENT[aux]
    aux_past = _past(aux, "war" if aux == "sein" else "hatte")
    werden = IRREGULAR_PRESENT["werden"]
    wurde = _past("werden", "würde")

    if base in KONJUNKTIV_II_STEM:
        k2 = KONJUNKTIV_II_STEM[base]
        endings = ["e", "st", "e", "en", "t", "en"] if base == "sein" else ["e", "est", "e", "en", "et", "en"]
        konj2 = simple([k2 + x for x in endings])
    else:
        konj2 = compound(wurde, infinitive)

    tenses = [
        {"name": "Präsens", "forms": simple(present)},
        {"name": "Präteritum", "forms": simple(_past(base, parts.prat))},
        {"name": "Perfekt", "forms": compound(aux_present, pp)},
        {"name": "Plusquamperfekt", "forms": compound(aux_past, pp)},
        {"name": "Futur I", "forms": compound(werden, infinitive)},
        {"name": "Konjunktiv I", "forms": simple(_subjunctive_1(base, present[0]))},
        {"name": "Konjunktiv II", "forms": konj2},
    ]
    if base not in NO_IMPERATIVE:
        tenses.append({"name": "Imperativ", "forms": _imperative(base, parts, present, reflexive, prefix)})
    return {"tenses": tenses, "pp": pp, "aux": aux}


def _imperative(base: str, parts: VerbParts, present: list[str], reflexive: bool, prefix: str) -> list[str]:
    if base in IMPERATIVE:
        du, ihr, sie = IMPERATIVE[base]
    else:
        stem = _stem(base)
        du = stem + ("e" if _needs_e(stem) else "")
        if base.endswith("eln"):
            du = stem[:-2] + "le"
        elif base.endswith("ern"):
            du = stem + "e"
        if parts.pres3:
            changed = _changed_stem(stem, parts.pres3)
            if "e" in stem and "i" in changed:  # e → i(e) verbs keep the change: nimm! gib! lies! (a → ä don't: fahr!)
                du = changed
        ihr, sie = present[4], f"{base} Sie"
    if reflexive:
        du, ihr, sie = f"{du} dich", f"{ihr} euch", f"{sie} sich"
    return [_join(du, prefix) + "!", _join(ihr, prefix) + "!", _join(sie, prefix) + "!"]


def conjugate_known(word: str) -> dict | None:
    """Conjugation of a verb from the starter list, or None when it isn't one (ask the model then)."""
    from ..data.seed import DE_VERBS  # late import: seed is data, this is logic

    tokens = word.strip().split()
    if not tokens:
        return None
    infinitive = tokens[1] if tokens[0] == "sich" and len(tokens) > 1 else tokens[0]
    parts = DE_VERBS.get(infinitive)
    return conjugate(word.strip(), parts) if parts else None


def with_participle(word: str, tenses: list[dict], pp: str, aux: str) -> list[dict]:
    """The same tables with Perfekt and Plusquamperfekt rebuilt from a (hand-edited) participle and auxiliary."""
    aux = aux if aux in ("haben", "sein") else "haben"
    tokens = word.strip().split()
    refl = REFLEXIVE if len(tokens) > 1 and tokens[0] == "sich" else [""] * 6
    aux_past = _past(aux, "war" if aux == "sein" else "hatte")
    rebuilt = {
        "Perfekt": [_join(PRONOUNS[i], IRREGULAR_PRESENT[aux][i], refl[i], pp) for i in range(6)],
        "Plusquamperfekt": [_join(PRONOUNS[i], aux_past[i], refl[i], pp) for i in range(6)],
    }
    return [{**t, "forms": rebuilt[t["name"]]} if t.get("name") in rebuilt else t for t in tenses]


def conjugate_from_parts(word: str, tenses: list[dict], pp: str, aux: str) -> dict | None:
    """Rebuild a model's conjugation of a German verb from its principal parts only (er-form of Präsens and
    Präteritum, Partizip II, auxiliary): models know those well but slip when writing out 40 forms (Qwen 4B:
    "ich googel", "ich habe googelt"). None if the parts can't be read: keep the model's tables then."""

    def er_form(name: str) -> list[str]:
        t = next((t for t in tenses if t.get("name") == name), None)
        f = next((f for f in (t or {}).get("forms", []) if f.startswith("er")), "")
        return [x for x in f.split()[1:] if x != "sich"]  # "er/sie/es steht auf" → ["steht", "auf"]

    pres, prat = er_form("Präsens"), er_form("Präteritum")
    tokens = word.strip().split()
    infinitive = tokens[1] if tokens[0] == "sich" and len(tokens) > 1 else tokens[0]
    if not (pres and prat):
        return None
    aux = aux if aux in ("haben", "sein") else "haben"  # pp may be empty: the rules then give the regular one
    # The separable prefix is the word the er-form puts at the end: "er lädt herunter" → herunter(laden)
    prefix = next((x for x in reversed(pres[1:]) if infinitive.startswith(x) and len(infinitive) > len(x) + 2), "")
    try:
        # Only the irregular parts are passed: the rules build regular ones themselves (er arbeitet, er feierte)
        regular = conjugate(word.strip(), VerbParts(pp=pp, aux=aux, prefix=prefix))["tenses"]
        reg_pres, reg_prat = (
            [x for x in next(f for f in regular[i]["forms"] if f.startswith("er")).split()[1:] if x != "sich"]
            for i in (0, 1)
        )
        parts = VerbParts(
            pres3=pres[0] if pres[0] != reg_pres[0] else "",
            prat=prat[0] if prat[0] != reg_prat[0] else "",
            pp=pp,
            aux=aux,
            prefix=prefix,
        )
        return conjugate(word.strip(), parts)
    except (IndexError, KeyError, ValueError, StopIteration):
        return None
