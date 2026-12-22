"""German adjective data for services/adjectives_de.py: opposites and the words that break the comparison rules.

OPPOSITES lists pairs "a ↔ b" (one per line, "a, b ↔ c" to give several): both directions are read, so leer gets
voll and voll gets leer. Words with no clear opposite are simply left out, and then their card doesn't ask for one.
"""


def _words(text: str) -> frozenset[str]:
    return frozenset(text.split())


# Comparative and superlative that don't follow the rule.
IRREGULAR: dict[str, tuple[str, str]] = {
    "gut": ("besser", "am besten"),
    "viel": ("mehr", "am meisten"),
    "gern": ("lieber", "am liebsten"),
    "hoch": ("höher", "am höchsten"),
    "nah": ("näher", "am nächsten"),
    "groß": ("größer", "am größten"),
}

# Short adjectives that take an umlaut: alt, älter, am ältesten.
UMLAUT = _words(
    "alt arm dumm gesund grob groß hart jung kalt klug krank kurz lang nah scharf schwach schwarz stark warm "
    "schmal fromm glatt"
)

# Adjectives that are not compared: a state is there or not (tot, kostenlos), or it is a colour, a nationality, …
NO_COMPARISON = _words(
    """tot ledig verheiratet geschieden schwanger kostenlos arbeitslos vorhanden erforderlich zuständig gleichzeitig
    vorläufig vorübergehend unverzichtbar rechtzeitig ungefähr privat öffentlich möglich unmöglich fertig kaputt
    freiwillig täglich wöchentlich monatlich jährlich halb ganz einzig perfekt ideal super prima lila rosa orange
    rot blau grün gelb schwarz weiß grau braun bunt deutsch englisch französisch international digital elektrisch
    tatsächlich gültig ungültig legal illegal allein besetzt geschlossen gratis nächst letzt
    gemeinsam ehemalig heutig gestrig morgig"""
)

# Adjectives that keep the same form before a noun: das lila Kleid, eine prima Idee.
INDECLINABLE = _words("lila rosa orange prima super gratis")

# Adjectives used only after a verb (er ist allein), never before a noun.
PREDICATIVE = _words("allein egal schuld pleite quitt")

OPPOSITES = """groß ↔ klein
gut ↔ schlecht
neu ↔ alt
jung ↔ alt
schön ↔ hässlich
teuer ↔ billig, günstig
warm ↔ kalt
heiß ↔ kalt
kühl ↔ warm
schnell ↔ langsam
müde ↔ wach
krank ↔ gesund
glücklich ↔ unglücklich
lang ↔ kurz
früh ↔ spät
leicht ↔ schwer, schwierig
einfach ↔ schwierig, kompliziert
richtig ↔ falsch
wichtig ↔ unwichtig
interessant ↔ langweilig
spannend ↔ langweilig
freundlich ↔ unfreundlich
höflich ↔ unhöflich, unverschämt
ruhig ↔ laut, unruhig
leise ↔ laut
voll ↔ leer
sauber ↔ schmutzig
bequem ↔ unbequem
gefährlich ↔ ungefährlich, sicher
sicher ↔ unsicher
pünktlich ↔ unpünktlich
fertig ↔ unfertig
zufrieden ↔ unzufrieden
traurig ↔ froh, fröhlich
lustig ↔ ernst
witzig ↔ ernst
nett ↔ gemein
lieb ↔ böse, gemein
hell ↔ dunkel
bekannt ↔ unbekannt
berühmt ↔ unbekannt
möglich ↔ unmöglich
ledig ↔ verheiratet
ehrlich ↔ unehrlich
zuverlässig ↔ unzuverlässig
selbstständig ↔ unselbstständig
neugierig ↔ desinteressiert
ängstlich ↔ mutig
geduldig ↔ ungeduldig
anstrengend ↔ erholsam
notwendig ↔ unnötig
wahrscheinlich ↔ unwahrscheinlich
ähnlich ↔ verschieden, anders
gleich ↔ verschieden, anders
öffentlich ↔ privat
kostenlos ↔ kostenpflichtig
vorsichtig ↔ leichtsinnig
enttäuscht ↔ begeistert
erfolgreich ↔ erfolglos
ordentlich ↔ unordentlich
gemütlich ↔ ungemütlich
deutlich ↔ undeutlich
klar ↔ unklar
freiwillig ↔ unfreiwillig
umweltfreundlich ↔ umweltschädlich
vorhanden ↔ fehlend
erforderlich ↔ überflüssig
vergleichbar ↔ unvergleichbar
unabhängig ↔ abhängig
offensichtlich ↔ verborgen
ausführlich ↔ knapp
überzeugend ↔ wenig überzeugend
wirksam ↔ unwirksam
sachlich ↔ unsachlich
vielfältig ↔ einseitig
gleichzeitig ↔ nacheinander
vorläufig ↔ endgültig
gewissenhaft ↔ nachlässig
sorgfältig ↔ nachlässig
zurückhaltend ↔ aufdringlich
selbstbewusst ↔ unsicher
anspruchsvoll ↔ anspruchslos
bedeutend ↔ unbedeutend
entscheidend ↔ nebensächlich
eindeutig ↔ zweideutig
zwiespältig ↔ eindeutig
vorübergehend ↔ dauerhaft
hungrig ↔ satt
süß ↔ bitter, sauer
salzig ↔ süß
scharf ↔ mild
stolz ↔ beschämt
fleißig ↔ faul
klug ↔ dumm
intelligent ↔ dumm
nass ↔ trocken
feucht ↔ trocken
weich ↔ hart
selten ↔ häufig, oft
hilfsbereit ↔ egoistisch
gründlich ↔ oberflächlich
vernünftig ↔ unvernünftig
merkwürdig ↔ normal
seltsam ↔ normal
ungefähr ↔ genau
arbeitslos ↔ berufstätig
umständlich ↔ einfach, unkompliziert
rücksichtsvoll ↔ rücksichtslos
nachdenklich ↔ gedankenlos
kurzfristig ↔ langfristig
geschickt ↔ ungeschickt
rechtzeitig ↔ zu spät
unverzichtbar ↔ verzichtbar
dick ↔ dünn, schlank
hoch ↔ niedrig, tief
tief ↔ flach, hoch
breit ↔ schmal, eng
weit ↔ eng, nah
nah ↔ fern, weit
gerade ↔ krumm
frisch ↔ alt, abgestanden
roh ↔ gekocht
lecker ↔ eklig
sonnig ↔ bewölkt
mutig ↔ feige
wütend ↔ ruhig, gelassen
nervös ↔ ruhig, gelassen
entspannt ↔ gestresst, angespannt
aufgeregt ↔ gelassen
lebendig ↔ tot
reich ↔ arm
stark ↔ schwach
sanft ↔ grob, heftig
frech ↔ brav
schüchtern ↔ offen, selbstbewusst
treu ↔ untreu
sympathisch ↔ unsympathisch
praktisch ↔ unpraktisch
modern ↔ altmodisch
echt ↔ falsch, unecht
natürlich ↔ künstlich
schwarz ↔ weiß
allein ↔ gemeinsam, zusammen
fremd ↔ vertraut, bekannt
offen ↔ geschlossen, zu
frei ↔ besetzt
eilig ↔ gemächlich
dringend ↔ unwichtig
beliebt ↔ unbeliebt
beschäftigt ↔ frei
verfügbar ↔ nicht verfügbar, vergriffen
gültig ↔ ungültig
legal ↔ illegal
fair ↔ unfair
toll ↔ schrecklich
wunderbar ↔ schrecklich, furchtbar
angenehm ↔ unangenehm
nützlich ↔ nutzlos
kompliziert ↔ einfach
persönlich ↔ unpersönlich
ganz ↔ kaputt, halb
aktiv ↔ passiv
gesund ↔ ungesund
billig ↔ teuer
sportlich ↔ unsportlich
pessimistisch ↔ optimistisch
positiv ↔ negativ
geöffnet ↔ geschlossen
erlaubt ↔ verboten
richtig ↔ verkehrt
wach ↔ müde, schläfrig
satt ↔ hungrig
glatt ↔ rau
genau ↔ ungenau
gerecht ↔ ungerecht
lustig ↔ traurig
froh ↔ traurig
verheiratet ↔ geschieden
breit ↔ schmal
locker ↔ fest, streng
streng ↔ locker, nachsichtig
gemischt ↔ getrennt
billig ↔ hochwertig
sinnvoll ↔ sinnlos
regelmäßig ↔ unregelmäßig
pünktlich ↔ verspätet
"""


def _read() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}

    def add(a: str, b: str) -> None:
        if b not in out.setdefault(a, []):
            out[a].append(b)

    for line in OPPOSITES.splitlines():
        if "↔" not in line:
            continue
        left, right = (side.split(",") for side in line.split("↔"))
        for a in (x.strip() for x in left):
            for b in (x.strip() for x in right):
                add(a, b)
                if " " not in b:  # "zu spät" has no opposite of its own
                    add(b, a)
    return out


ANTONYMS = _read()
