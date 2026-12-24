"""Possessives, demonstratives and other determiners of each language, as starter entries WITH all their forms (the
"conj" groups a card shows), so a declined form in a sentence leads to its entry: meinen → mein, mia → mio.

Each entry is a header line, then its forms, one group a line:

    lvl | word | English | French | German | Italian | note | example sentence
      Group name: form · form · form

German entries get their forms from the endings tables below (they all follow ein or der). Where a possessive is
spelled like a more common word that is already a starter (German "sein", to be), the entry says which it is in
brackets: "sein (Possessiv)", and the deck keeps both.
"""

from functools import cache

# ---------------------------------------------------------------- German, by rule

_CASES = ("Nominativ", "Akkusativ", "Dativ", "Genitiv")
_GENDERS = ("m.", "f.", "n.", "pl.")
# Endings by case, then gender: ein, kein and the possessives (no ending in three places), and der-words (dieser)
_EIN = (("", "e", "", "e"), ("en", "e", "", "e"), ("em", "er", "em", "en"), ("es", "er", "es", "er"))
_DER = (("er", "e", "es", "e"), ("en", "e", "es", "e"), ("em", "er", "em", "en"), ("es", "er", "es", "er"))


def _de_forms(stem: str, endings: tuple, plural: bool = True) -> list[dict]:
    def form(ending: str) -> str:
        if stem == "euer" and ending:
            return "eur" + ending  # euer drops its e before an ending: eure, euren
        return stem + ending

    groups = []
    for case, row in zip(_CASES, endings, strict=True):
        forms = [f"{g} {form(e)}" for g, e in zip(_GENDERS, row, strict=True) if plural or g != "pl."]
        groups.append({"name": case, "forms": forms})
    return groups


# lvl | word | stem | endings | English | French | Italian | note | example
_DE = """A1|mein|mein|ein|my|mon, ma, mes|mio|possessive of ich; endings like ein|Ich treffe heute meinen Bruder.
A1|dein|dein|ein|your (du)|ton, ta, tes|tuo|possessive of du; endings like ein|Ist das dein Fahrrad?
A1|sein (Possessiv)|sein|ein|his, its|son, sa, ses (à lui)|suo (di lui)|possessive of er and es; endings like ein|Er wohnt bei seinen Eltern.
A1|ihr (Possessiv)|ihr|ein|her, their; Ihr: your (polite)|son, sa, ses (à elle); leur; votre|suo (di lei); loro; Suo|possessive of sie (she, they); with a capital, Ihr, of Sie|Sie ruft ihre Mutter an.
A1|unser|unser|ein|our|notre, nos|nostro|possessive of wir; endings like ein|Unser Haus hat einen Garten.
A2|euer|euer|ein|your (ihr, plural)|votre, vos|vostro|possessive of ihr; drops its e before an ending: eure, euren|Wo ist euer Auto?
A1|kein|kein|ein|no, not a|pas de, aucun|nessuno, non… un|the negative of ein, with a plural: keine Kinder|Ich habe keine Zeit.
A2|dieser|dies|der|this, these|ce, cette, ces|questo|endings like der: dieses Buch, diese Woche|Dieser Film ist wirklich gut.
A2|jeder|jed|der-sg|every, each|chaque|ogni|endings like der, no plural (use alle)|Ich gehe jeden Tag spazieren.
A1|welcher|welch|der|which|quel, quelle|quale|endings like der: welche Farbe, welches Buch|Welchen Zug nimmst du?"""


def _german() -> list[dict]:
    out = []
    for line in _DE.splitlines():
        lvl, word, stem, kind, en, fr, it, note, sent = line.split("|")
        conj = _de_forms(stem, _EIN if kind == "ein" else _DER, plural=kind != "der-sg")
        out.append(_entry(lvl, word, en, fr, "", it, note, sent, conj))
    return out


# ---------------------------------------------------------------- the other languages, written out

TEXT = {
    "es": """
A1|mi|my|mon, ma, mes|mein|mio|before the noun; after it or alone: mío, mía|Mi hermana vive en Sevilla.
  Singular: mi
  Plural: mis
A1|tu|your (tú)|ton, ta, tes|dein|tuo|no accent (tú with an accent is “you”)|¿Dónde está tu móvil?
  Singular: tu
  Plural: tus
A1|su|his, her, its, their, your (usted)|son, sa, ses; leur; votre|sein, ihr, Ihr|suo, loro|the context tells whose: su casa (de él, de ella, de usted…)|Ana vive con sus padres.
  Singular: su
  Plural: sus
A1|nuestro|our|notre, nos|unser|nostro|agrees with the thing owned|Nuestra casa es pequeña.
  Singular: m. nuestro · f. nuestra
  Plural: m. nuestros · f. nuestras
A2|vuestro|your (vosotros)|votre, vos|euer|vostro|Spain only; in Latin America: su|¿Cuándo llegan vuestros amigos?
  Singular: m. vuestro · f. vuestra
  Plural: m. vuestros · f. vuestras
A1|este|this, these|ce…-ci|dieser|questo|near me; neuter esto for an idea or an unknown thing|Este libro es muy interesante.
  Singular: m. este · f. esta · neutro esto
  Plural: m. estos · f. estas
A1|ese|that, those (near you)|ce…-là|der da, dieser|codesto, quello|near the listener|¿Me pasas esa botella?
  Singular: m. ese · f. esa · neutro eso
  Plural: m. esos · f. esas
A2|aquel|that, those (over there)|ce…-là (là-bas)|jener|quello|far from both|Aquella casa es de mi abuelo.
  Singular: m. aquel · f. aquella · neutro aquello
  Plural: m. aquellos · f. aquellas
""",
    "it": """
A1|mio|my|mon, ma, mes|mein|-|with the article (il mio libro), but not before one family member: mia madre|Il mio appartamento è al terzo piano.
  Singolare: m. il mio · f. la mia
  Plurale: m. i miei · f. le mie
A1|tuo|your (tu)|ton, ta, tes|dein|-|with the article, but tua sorella|Questa è la tua giacca?
  Singolare: m. il tuo · f. la tua
  Plurale: m. i tuoi · f. le tue
A1|suo|his, her, its; Suo: your (Lei)|son, sa, ses; votre|sein, ihr, Ihr|-|agrees with the thing owned, not the owner: la sua macchina (his or her car)|Marco è uscito con i suoi amici.
  Singolare: m. il suo · f. la sua
  Plurale: m. i suoi · f. le sue
A1|nostro|our|notre, nos|unser|-|with the article|La nostra casa è vicino al mare.
  Singolare: m. il nostro · f. la nostra
  Plurale: m. i nostri · f. le nostre
A1|vostro|your (voi)|votre, vos|euer|-|with the article|Dove sono i vostri bagagli?
  Singolare: m. il vostro · f. la vostra
  Plurale: m. i vostri · f. le vostre
A2|loro|their|leur, leurs|ihr|-|never changes, and keeps its article even with family: il loro figlio|Il loro figlio studia a Bologna.
  Singolare: m. il loro · f. la loro
  Plurale: m. i loro · f. le loro
A1|questo|this, these|ce…-ci|dieser|-|quest’ before a vowel: quest’anno|Questo libro è molto bello.
  Singolare: m. questo · f. questa
  Plurale: m. questi · f. queste
A1|quello|that, those|ce…-là|jener, der da|-|before a noun it changes like the article: quel ragazzo, quello studente, quell’albero, quei libri, quegli amici|Quel ristorante è troppo caro.
  Singolare: m. quel · m. quello · quell’ · f. quella
  Plurale: m. quei · m. quegli · f. quelle
""",
    "pt": """
A1|meu|my|mon, ma, mes|mein|mio|usually with the article in Portugal: o meu carro|A minha irmã mora no Porto.
  Singular: m. o meu · f. a minha
  Plural: m. os meus · f. as minhas
A1|teu|your (tu)|ton, ta, tes|dein|tuo|with the article: o teu livro|Onde está o teu telemóvel?
  Singular: m. o teu · f. a tua
  Plural: m. os teus · f. as tuas
A1|seu|his, her, their, your (você)|son, sa, ses; leur; votre|sein, ihr, Ihr|suo, loro|for “his/her” Portuguese often says dele, dela: o carro dele|O senhor esqueceu-se do seu guarda-chuva.
  Singular: m. o seu · f. a sua
  Plural: m. os seus · f. as suas
A1|nosso|our|notre, nos|unser|nostro|with the article|A nossa casa tem um jardim.
  Singular: m. o nosso · f. a nossa
  Plural: m. os nossos · f. as nossas
A2|vosso|your (vós, vocês)|votre, vos|euer|vostro|in Portugal, for vocês as well|Os vossos amigos já chegaram.
  Singular: m. o vosso · f. a vossa
  Plural: m. os vossos · f. as vossas
A1|este|this, these|ce…-ci|dieser|questo|near me; joins de and em: deste, neste; isto for a thing not named|Este livro é muito bom.
  Singular: m. este · f. esta · neutro isto
  Plural: m. estes · f. estas
A1|esse|that, those (near you)|ce…-là|der da|codesto, quello|near the listener; desse, nesse; isso|Esse casaco fica-te bem.
  Singular: m. esse · f. essa · neutro isso
  Plural: m. esses · f. essas
A2|aquele|that, those (over there)|ce…-là (là-bas)|jener|quello|far from both; daquele, naquele, àquele; aquilo|Aquela casa é do meu avô.
  Singular: m. aquele · f. aquela · neutro aquilo
  Plural: m. aqueles · f. aquelas
""",
    "fr": """
A1|mon|my|-|mein|mio|mon before a feminine noun starting with a vowel: mon amie|Mon frère habite à Lyon.
  Singulier: m. mon · f. ma
  Pluriel: mes
A1|ton|your (tu)|-|dein|tuo|ton before a vowel: ton école|Tu as oublié ton parapluie.
  Singulier: m. ton · f. ta
  Pluriel: tes
A1|son|his, her, its|-|sein, ihr|suo|agrees with the thing owned: sa voiture (his or her car)|Elle a perdu son portefeuille.
  Singulier: m. son · f. sa
  Pluriel: ses
A1|notre|our|-|unser|nostro|the same for both genders|Notre appartement est au cinquième étage.
  Singulier: notre
  Pluriel: nos
A1|votre|your (vous)|-|euer, Ihr|vostro, Suo|for several people, or one you say vous to|Votre table est prête.
  Singulier: votre
  Pluriel: vos
A1|leur|their|-|ihr|loro|leurs only in the plural (leur as a pronoun never takes s)|Ils ont vendu leur maison.
  Singulier: leur
  Pluriel: leurs
A1|ce|this, that, these, those|-|dieser|questo, quello|cet before a vowel or mute h; add -ci / -là to point|Ce film est vraiment génial.
  Singulier: m. ce · m. cet · f. cette
  Pluriel: ces
""",
    "nl": """
A1|mijn|my|mon, ma, mes|mein|mio|never changes; spoken often m’n|Mijn broer woont in Utrecht.
  Vorm: mijn
A1|jouw|your (jij)|ton, ta, tes|dein|tuo|unstressed: je (je fiets), spelled like je (you)|Is dit jouw jas?
  Vorm: jouw
A1|zijn (bezittelijk)|his, its|son, sa, ses (à lui)|sein|suo|spelled like zijn (to be); spoken often z’n|Hij fietst met zijn zoon naar school.
  Vorm: zijn · z’n
A1|haar (bezittelijk)|her|son, sa, ses (à elle)|ihr|suo (di lei)|spelled like het haar (hair); spoken often d’r|Zij belt haar moeder.
  Vorm: haar · d’r
A1|ons|our|notre, nos|unser|nostro|ons with a het-word in the singular, onze with every other noun|Ons huis is oud, maar onze tuin is groot.
  Het-woord (enkelvoud): ons
  De-woord en meervoud: onze
A1|jullie|your (plural)|votre, vos|euer|vostro|also the pronoun “you” (plural)|Is dit jullie auto?
  Vorm: jullie
A1|hun|their|leur, leurs|ihr|loro|also an object pronoun: ik geef hun een cadeau|Ze verkopen hun huis.
  Vorm: hun
A1|deze|this, these|ce…-ci|dieser|questo|deze with de-words and every plural, dit with het-words|Deze fiets is nieuw.
  De-woord en meervoud: deze
  Het-woord: dit
A1|die|that, those|ce…-là|der da, jener|quello|die with de-words and every plural, dat with het-words|Die film was saai.
  De-woord en meervoud: die
  Het-woord: dat
""",
    "sv": """
A1|min|my|mon, ma, mes|mein|mio|agrees with the noun: min bil, mitt hus, mina barn|Min syster bor i Göteborg.
  En-ord: min
  Ett-ord: mitt
  Plural: mina
A1|din|your (du)|ton, ta, tes|dein|tuo|agrees like min|Är det din jacka?
  En-ord: din
  Ett-ord: ditt
  Plural: dina
A2|sin|his, her, its, their (own)|son, sa, ses (propre)|sein, ihr (eigen)|suo (proprio)|only for the subject of the same clause: Han ringer sin mamma (his own); hans mamma is someone else’s|Hon cyklar till jobbet med sin dotter.
  En-ord: sin
  Ett-ord: sitt
  Plural: sina
A1|vår (possessiv)|our|notre, nos|unser|nostro|spelled like en vår (spring); agrees like min|Vårt hus ligger nära sjön.
  En-ord: vår
  Ett-ord: vårt
  Plural: våra
A2|er (possessiv)|your (ni)|votre, vos|euer, Ihr|vostro|spelled like the pronoun er (you); agrees like min|Er lägenhet är jättefin.
  En-ord: er
  Ett-ord: ert
  Plural: era
A2|denna|this, these|ce…-ci|dieser|questo|written style, the noun stays indefinite: denna bok; spoken: den här boken|Denna regel gäller alla.
  En-ord: denna
  Ett-ord: detta
  Plural: dessa
""",
    "ru": """
A1|мой|my|mon, ma, mes|mein|mio|declined like an adjective, in gender, number and case|Мой брат живёт в Москве.
  Именительный: м. мой · ж. моя · ср. моё · мн. мои
  Родительный: м. моего · ж. моей · ср. моего · мн. моих
  Дательный: м. моему · ж. моей · ср. моему · мн. моим
  Винительный: м. мой / моего · ж. мою · ср. моё · мн. мои / моих
  Творительный: м. моим · ж. моей · ср. моим · мн. моими
  Предложный: м. моём · ж. моей · ср. моём · мн. моих
A1|твой|your (ты)|ton, ta, tes|dein|tuo|declined like мой|Это твоя сумка?
  Именительный: м. твой · ж. твоя · ср. твоё · мн. твои
  Родительный: м. твоего · ж. твоей · ср. твоего · мн. твоих
  Дательный: м. твоему · ж. твоей · ср. твоему · мн. твоим
  Винительный: м. твой / твоего · ж. твою · ср. твоё · мн. твои / твоих
  Творительный: м. твоим · ж. твоей · ср. твоим · мн. твоими
  Предложный: м. твоём · ж. твоей · ср. твоём · мн. твоих
A2|свой|one’s own (my, his, her… own)|son propre, sa propre|sein eigener|proprio|for the subject of the same clause: Он любит свою работу; его, её, их never change|Она живёт со своими родителями.
  Именительный: м. свой · ж. своя · ср. своё · мн. свои
  Родительный: м. своего · ж. своей · ср. своего · мн. своих
  Дательный: м. своему · ж. своей · ср. своему · мн. своим
  Винительный: м. свой / своего · ж. свою · ср. своё · мн. свои / своих
  Творительный: м. своим · ж. своей · ср. своим · мн. своими
  Предложный: м. своём · ж. своей · ср. своём · мн. своих
A1|наш|our|notre, nos|unser|nostro|declined like an adjective|Наш дом стоит у реки.
  Именительный: м. наш · ж. наша · ср. наше · мн. наши
  Родительный: м. нашего · ж. нашей · ср. нашего · мн. наших
  Дательный: м. нашему · ж. нашей · ср. нашему · мн. нашим
  Винительный: м. наш / нашего · ж. нашу · ср. наше · мн. наши / наших
  Творительный: м. нашим · ж. нашей · ср. нашим · мн. нашими
  Предложный: м. нашем · ж. нашей · ср. нашем · мн. наших
A1|ваш|your (вы)|votre, vos|euer, Ihr|vostro, Suo|declined like наш; Ваш with a capital in a polite letter|Ваш заказ готов.
  Именительный: м. ваш · ж. ваша · ср. ваше · мн. ваши
  Родительный: м. вашего · ж. вашей · ср. вашего · мн. ваших
  Дательный: м. вашему · ж. вашей · ср. вашему · мн. вашим
  Винительный: м. ваш / вашего · ж. вашу · ср. ваше · мн. ваши / ваших
  Творительный: м. вашим · ж. вашей · ср. вашим · мн. вашими
  Предложный: м. вашем · ж. вашей · ср. вашем · мн. ваших
A1|этот|this, these|ce…-ci|dieser|questo|это alone means “this is / it is”: Это мой брат|Этот фильм очень интересный.
  Именительный: м. этот · ж. эта · ср. это · мн. эти
  Родительный: м. этого · ж. этой · ср. этого · мн. этих
  Дательный: м. этому · ж. этой · ср. этому · мн. этим
  Винительный: м. этот / этого · ж. эту · ср. это · мн. эти / этих
  Творительный: м. этим · ж. этой · ср. этим · мн. этими
  Предложный: м. этом · ж. этой · ср. этом · мн. этих
A2|тот|that, those|ce…-là|jener|quello|for the farther one, or “the one (that)”: тот, кто…|Тот дом за рекой очень старый.
  Именительный: м. тот · ж. та · ср. то · мн. те
  Родительный: м. того · ж. той · ср. того · мн. тех
  Дательный: м. тому · ж. той · ср. тому · мн. тем
  Винительный: м. тот / того · ж. ту · ср. то · мн. те / тех
  Творительный: м. тем · ж. той · ср. тем · мн. теми
  Предложный: м. том · ж. той · ср. том · мн. тех
""",
}

# Swahili: a possessive or demonstrative takes the prefix of the noun's class (by rule, like the German ones)
_SW_CLASSES = (
    ("m-wa (1/2)", "w", "w"),
    ("m-mi (3/4)", "w", "y"),
    ("ji-ma (5/6)", "l", "y"),
    ("ki-vi (7/8)", "ch", "vy"),
    ("n (9/10)", "y", "z"),
    ("u (11)", "w", ""),
    ("ku (15)", "kw", ""),
    ("pa (16)", "p", ""),
)
# lvl | stem | English | French | German | Italian | note | example
_SW_POSSESSIVES = """A1|-angu|my|mon, ma, mes|mein|mio|after the noun, with its class prefix: kitabu changu, vitabu vyangu|Hiki ni kitabu changu.
A1|-ako|your (wewe)|ton, ta, tes|dein|tuo|after the noun, with its class prefix: rafiki yako|Jina lako ni nani?
A1|-ake|his, her, its|son, sa, ses|sein, ihr|suo|after the noun, with its class prefix: nyumba yake|Mama yake ni mwalimu.
A1|-etu|our|notre, nos|unser|nostro|after the noun, with its class prefix: nchi yetu|Shule yetu ni kubwa.
A2|-enu|your (ninyi)|votre, vos|euer|vostro|after the noun, with its class prefix: walimu wenu|Gari lenu ni jipya.
A1|-ao|their|leur, leurs|ihr|loro|after the noun, with its class prefix: watoto wao|Nyumba yao iko karibu na bahari."""
# lvl | word | English | French | German | Italian | note | example, then the forms by class, singular / plural
_SW_DEMONSTRATIVES = (
    (
        "A1|huyu|this, these|ce…-ci|dieser|questo|takes the noun’s class: mtu huyu, kitabu hiki, vitabu hivi|Mtoto huyu anapenda kusoma.",
        (
            ("huyu", "hawa"),
            ("huu", "hii"),
            ("hili", "haya"),
            ("hiki", "hivi"),
            ("hii", "hizi"),
            ("huu",),
            ("huku",),
            ("hapa",),
        ),
    ),
    (
        "A1|yule|that, those|ce…-là|jener|quello|takes the noun’s class: mtu yule, kitabu kile, vitabu vile|Yule mwanamke ni daktari.",
        (
            ("yule", "wale"),
            ("ule", "ile"),
            ("lile", "yale"),
            ("kile", "vile"),
            ("ile", "zile"),
            ("ule",),
            ("kule",),
            ("pale",),
        ),
    ),
)


def _swahili() -> list[dict]:
    out = []
    for line in _SW_POSSESSIVES.splitlines():
        lvl, stem, en, fr, de, it, note, sent = line.split("|")
        conj = [{"name": name, "forms": [p + stem[1:] for p in (one, many) if p]} for name, one, many in _SW_CLASSES]
        out.append(_entry(lvl, stem, en, fr, de, it, note, sent, conj))
    for head, forms in _SW_DEMONSTRATIVES:
        lvl, word, en, fr, de, it, note, sent = head.split("|")
        conj = [{"name": c[0], "forms": list(f)} for c, f in zip(_SW_CLASSES, forms, strict=True)]
        out.append(_entry(lvl, word, en, fr, de, it, note, sent, conj))
    return out


# ---------------------------------------------------------------- all together


def _entry(lvl: str, word: str, en: str, fr: str, de: str, it: str, note: str, sent: str, conj: list) -> dict:
    return {
        "lvl": lvl,
        "type": "word",
        "art": "",
        "word": word,
        "plural": "",
        "en": en,
        "fr": "" if fr == "-" else fr,
        "de": "" if de == "-" else de,
        "it": "" if it == "-" else it,
        "note": note,
        "sents": sent,
        "conj": conj,
    }


def _parse(text: str) -> list[dict]:
    out: list[dict] = []
    for raw in text.strip("\n").splitlines():
        if raw.startswith("  "):
            name, _, forms = raw.strip().partition(": ")
            out[-1]["conj"].append({"name": name, "forms": [f.strip() for f in forms.split(" · ")]})
        else:
            lvl, word, en, fr, de, it, note, sent = raw.split("|")
            out.append(_entry(lvl, word, en, fr, de, it, note, sent, []))
    return out


@cache
def entries(lang: str) -> list[dict]:
    """The determiners of a language, with their forms (empty for a language without any here)."""
    if lang == "de":
        return _german()
    if lang == "sw":
        return _swahili()
    return _parse(TEXT.get(lang, ""))


def forms_of(e: dict) -> set[str]:
    """Every form an entry's groups list, without the labels: "m. il mio" → mio, "m. мой / моего" → мой, моего."""
    out = set()
    for g in e.get("conj") or []:
        for f in g["forms"]:
            for part in f.split(" / "):
                if word := part.split()[-1].strip(" ,"):
                    out.add(word.lower())
    return out


def find(lang: str, word: str) -> dict | None:
    """The determiner a form belongs to: meinen → mein, mie → mio, нашей → наш."""
    w = word.strip(" .,!?;:\"'“”„«»()¿¡").lower()
    for e in entries(lang):
        if w == e["word"].split(" (")[0].lower() or w in forms_of(e):
            return e
    return None


def as_entry(e: dict, sentence: str = "") -> dict:
    """A determiner as a looked-up entry (the AI's own example sentence first, when there is one)."""
    keys = ("type", "word", "art", "plural", "lvl", "en", "fr", "de", "it", "note")
    return {k: e[k] for k in keys} | {"why": "", "sentences": [x for x in (sentence, e["sents"]) if x]}


def by_word(lang: str, word: str) -> dict | None:
    """The determiner entry with exactly this word: "mein", or "sein (Possessiv)"."""
    w = word.strip().lower()
    return next((e for e in entries(lang) if e["word"].lower() == w), None)


# A capitalised word after a German determiner is its noun, except these pronouns (Was meinen Sie?)
_NOT_NOUNS = {"Sie", "Ihnen", "Ich", "Du", "Er", "Es", "Wir", "Ihr"}


def before_noun(word: str, line: str) -> bool:
    """German: whether a word of a line comes before a noun, directly or after an adjective (meinen alten Freund),
    as a determiner does (meinen Freund), unlike the verb (Was meinen Sie?)."""
    toks = [t.strip(" .,!?;:\"'“”„«»()") for t in line.split()]
    low = [t.lower() for t in toks]
    if word.lower() not in low:
        return False
    nxt = toks[low.index(word.lower()) + 1 :][:2]

    def noun(t: str) -> bool:
        return t[:1].isupper() and t not in _NOT_NOUNS

    return bool(nxt) and (noun(nxt[0]) or (len(nxt) == 2 and nxt[0][:1].islower() and noun(nxt[1])))
