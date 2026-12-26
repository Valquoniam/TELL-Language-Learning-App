"""Swedish grammar tables (format: see __init__.py)."""

TEXT = """
# A1 | Nouns: en, ett and the definite ending
@ The article comes before an indefinite noun and is added to the end of a definite one
| | Indefinite | Definite | Indefinite plural | Definite plural
| en-word in -a | en flicka | flickan | flickor | flickorna
| en-word | en bil | bilen | bilar | bilarna
| en-word in stressed vowel | en sko | skon | skor | skorna
| ett-word in a vowel | ett äpple | äpplet | äpplen | äpplena
| ett-word in a consonant | ett hus | huset | hus | husen
- About three nouns in four are **en**-words; learn each noun with its article.
- The plural endings: **-or** (most en-words in -a), **-ar** (many en-words), **-er** (many words, often with a vowel change: en hand, händer), **-n** (ett-words in a vowel), **no ending** (ett-words in a consonant).
= Flickan läser en bok i huset. | The girl is reading a book in the house.
= Bilarna står på gatan. | The cars are parked in the street.

# A1 | Adjectives: stor, stort, stora
@ An adjective agrees with en or ett, and takes -a after the definite article
| | en-word | ett-word | plural
| Indefinite | en stor bil | ett **stort** hus | stora bilar
| Definite | **den** stora bil**en** | **det** stora hus**et** | **de** stora bilar**na**
| After the verb | Bilen är stor. | Huset är **stort**. | Bilarna är **stora**.
- With an adjective, the definite form takes **den, det, de** before it as well as the ending: **den** nya bil**en** (double definiteness).
- After a possessive, the adjective takes -a and the noun stays indefinite: min nya bil.
- Irregular: **liten** (small): en liten, ett litet, lilla (definite), små (plural); **gammal** → gamla.
= Vi bor i ett gammalt hus med en stor trädgård. | We live in an old house with a big garden.

# A1 | Possessives: min, din, sin…
@ Whose: some agree with en, ett and the plural, some never change
| Owner | en-word | ett-word | plural
| jag | min | mitt | mina
| du | din | ditt | dina
| han | hans | hans | hans
| hon | hennes | hennes | hennes
| den, det | dess | dess | dess
| (his, her, their own) | sin | sitt | sina
| vi | vår | vårt | våra
| ni | er | ert | era
| de | deras | deras | deras
- The noun after a possessive stays indefinite: **min bil** (not bilen).
- **sin, sitt, sina** when the owner is the subject of the same clause: Han ringer **sin** mamma (his own); Han ringer **hans** mamma (another man’s).
= Hon cyklar med sin dotter till sitt jobb. | She cycles with her daughter to her job.
= Är det här era barn? | Are these your children?

# A1 | Demonstratives: den här, det där
@ This and that: with the definite noun
| | en-word | ett-word | plural
| this, these | den här bilen | det här huset | de här bilarna
| that, those | den där bilen | det där huset | de där bilarna
| this (written) | denna bil | detta hus | dessa bilar
- In speech **den här / den där** take the definite noun; in writing **denna, detta, dessa** take the indefinite one.
- **Det här är…**, **Det där är…**: This is… That is… (for anything).
= Den här tröjan är snyggare än den där. | This jumper is nicer than that one.

# A1 | Personal pronouns
@ jag, mig: subject, object and reflexive
| Subject | Object | Reflexive
| jag | mig (said mej) | mig
| du | dig (said dej) | dig
| han | honom | sig
| hon | henne | sig
| den, det | den, det | sig
| vi | oss | oss
| ni | er | er
| de (said dom) | dem (said dom) | sig
- **den** stands for an en-word, **det** for an ett-word: Var är bilen? — **Den** står där.
- **hen** is a gender-neutral “he or she”.
- Reflexive verbs: **jag tvättar mig**, **han satte sig**.
= Jag ser honom men han ser inte mig. | I see him but he doesn’t see me.

# A2 | Prepositions of place and time
@ i, på, till, från, om, för … sedan
| Preposition | Use | Example
| i | in (inside, cities, countries); in a month | Jag bor **i** Stockholm. **I** maj.
| på | on, at (a surface, a place, an island); on a day | **På** bordet. **På** jobbet. **På** måndag.
| till | to | Vi åker **till** Göteborg.
| från | from | Jag kommer **från** Frankrike.
| hos | at someone’s place | Jag är **hos** Anna.
| med | with; by (transport) | Kaffe **med** mjölk. **Med** tåg.
| om | in (future time) | **Om** en vecka.
| för … sedan | ago | **För** två år **sedan**.
| i (+ time) | for (a duration) | Jag bodde där **i** tre år.
= Vi ses på fredag hos mig. | See you on Friday at my place.

# A1 | Question words
@ Who, what, where, when, how, why
| Question word | Meaning | Example
| vem | who | **Vem** är det?
| vad | what | **Vad** gör du?
| var / vart / varifrån | where / where to / where from | **Var** bor du? **Vart** ska du?
| när | when | **När** kommer du?
| hur | how | **Hur** mår du?
| varför | why | **Varför** skrattar du?
| vilken, vilket, vilka | which | **Vilken** buss tar du?
| hur mycket / hur många | how much / how many | **Hur många** syskon har du?
- In a question with a question word, the verb comes second: **Var bor** du?
= Varifrån kommer du och hur länge stannar du? | Where do you come from and how long are you staying?
"""
