"""Dutch grammar tables (format: see __init__.py)."""

TEXT = """
# A1 | Articles: de, het, een
@ The two definite articles, and which nouns take which
| | Singular | Plural
| de-words (masculine and feminine) | **de** man, **de** vrouw | **de** mannen, **de** vrouwen
| het-words (neuter) | **het** huis | **de** huizen
| a, an | **een** man, **een** huis | – (huizen)
| no, not a | **geen** man, **geen** huis | **geen** huizen
- Every plural takes **de**.
- Always **het**: diminutives (**het** huisje, **het** meisje), infinitives used as nouns (**het** eten), most words in -ment, -um, -isme (**het** museum).
- Mostly **de**: people (de man, de vrouw), words in -ing, -heid, -tie, -teit (**de** woning, **de** vrijheid).
- Learn each noun with its article: there is no reliable rule for the rest.
= Het meisje leest een boek in de tuin. | The girl is reading a book in the garden.

# A1 | Demonstratives: deze, die, dit, dat
@ This and that, chosen by de or het
| | Near (this, these) | Far (that, those)
| de-word | **deze** fiets | **die** fiets
| het-word | **dit** huis | **dat** huis
| plural | **deze** fietsen | **die** fietsen
- **dit** and **dat** alone point at anything, with zijn: **Dit** is mijn broer. **Dat** zijn mijn ouders.
= Deze trui is mooier dan die jas. | This jumper is nicer than that coat.
= Is dat jouw huis? | Is that your house?

# A1 | Possessives: mijn, jouw, zijn…
@ Whose, with the short forms of speech
| Owner | Possessive | Spoken (unstressed)
| ik | mijn | m’n
| jij, je | jouw | je
| u | uw | –
| hij, het | zijn | z’n
| zij, ze | haar | d’r
| wij, we | ons (het-word) / onze | –
| jullie | jullie | je
| zij, ze (plural) | hun | –
- Only **ons** changes: **ons** huis (a het-word in the singular), **onze** tuin, **onze** kinderen.
- Alone (mine, yours): **de / het mijne**, **de / het jouwe**, **de / het zijne**: Is dit jouw fiets? — Nee, **de mijne** is rood.
- In speech, **van** + pronoun: Die fiets is **van mij**.
= Onze kinderen spelen met hun vriendjes. | Our children are playing with their friends.

# A1 | Personal pronouns
@ ik, mij, me: stressed and unstressed forms
| Subject (stressed / unstressed) | Object (stressed / unstressed) | Reflexive
| ik | mij / me | me
| jij / je | jou / je | je
| u | u | u, zich
| hij | hem | zich
| zij / ze | haar / ’r | zich
| het | het | zich
| wij / we | ons | ons
| jullie | jullie | je
| zij / ze | hen, hun / ze | zich
- The unstressed forms (je, ze, we, me) are normal in speech and writing; the stressed ones are for emphasis or contrast: **Jij** gaat, niet **ik**.
- **hen** after a preposition and for a direct object, **hun** for an indirect one (in writing): Ik geef **hun** een boek. In speech, **ze** for both.
- Things after a preposition: **er** + preposition: Ik denk **erover** na. Hij zit **erop**.
= Ik zie je morgen. — Ja, ik bel jou nog. | See you tomorrow. — Yes, I’ll call you.

# A2 | Adjective endings
@ When an adjective takes -e
| | de-word | het-word | plural
| after de, het, deze, mijn… | de grote man | het grote huis | de grote huizen
| after een, geen, or no article | een grote man | een **groot** huis | grote huizen
- The only form without **-e** before a noun: a **het-word in the singular** after een, geen, elk, veel or no article: een **groot** huis, **koud** water.
- After the verb, no ending: Het huis is **groot**.
- Adjectives in -en, and materials, never change: een **open** deur, een **gouden** ring.
= Ik woon in een klein huis met een grote tuin. | I live in a small house with a big garden.

# A1 | Question words
@ Who, what, where, when, how, why
| Question word | Meaning | Example
| wie | who | **Wie** is dat?
| wat | what | **Wat** doe je?
| waar / waarheen / waarvandaan | where / where to / where from | **Waar** woon je?
| wanneer | when | **Wanneer** kom je?
| hoe | how | **Hoe** gaat het?
| waarom | why | **Waarom** lach je?
| welk (het-word), welke | which | **Welke** trein neem je?
| hoeveel | how much, how many | **Hoeveel** kost het?
- With a preposition: **waar** + preposition: **Waarmee** schrijf je? **Waaraan** denk je? For people: **Met wie**?
= Waar kom je vandaan en hoe lang blijf je? | Where do you come from and how long are you staying?

# A2 | Word order
@ The verb second in a main clause, at the end after dat, omdat, als…
| Clause | Rule | Example
| main clause | the conjugated verb is second | Morgen **ga** ik naar Amsterdam.
| with another verb | the infinitive or participle at the end | Ik **wil** morgen naar Amsterdam **gaan**.
| after en, maar, of, want | main clause order | Ik blijf thuis, **want** ik **ben** ziek.
| after dat, omdat, als, toen, of (if), terwijl | every verb at the end | …, **omdat** ik ziek **ben**.
- A question: the verb first (**Kom** je?) or right after the question word (**Waar woon** je?).
= Ik weet niet of hij vandaag komt. | I don’t know whether he is coming today.
"""
