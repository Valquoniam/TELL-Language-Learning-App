"""German grammar tables (format: see __init__.py)."""

TEXT = """
# A1 | The cases: what each one is for
@ Nominativ, Akkusativ, Dativ, Genitiv: the question each one answers
German shows a noun’s role in the sentence with the case of its article (and adjective). Ask the question to find the case.
| Case | Question | Role | Example
| Nominativ | Wer? Was? | the subject | **Der Mann** schläft.
| Akkusativ | Wen? Was? | the direct object; after für, ohne, durch… | Ich sehe **den Mann**.
| Dativ | Wem? | the indirect object (to whom); after mit, bei, von… | Ich helfe **dem Mann**.
| Genitiv | Wessen? | the owner (of); after wegen, trotz… | Das Auto **des Mannes**.
- Only the masculine changes from Nominativ to Akkusativ: der → **den**, ein → **einen**.
- In the Dativ plural the noun itself takes **-n**: mit den Kinder**n** (except nouns in -s: mit den Autos).
- In the Genitiv singular, masculine and neuter nouns take **-s** or **-es**: des Vater**s**, des Kind**es**.
- Some verbs take the Dativ: **helfen, danken, gefallen, gehören, antworten, glauben, folgen**: Ich danke **dir**.
= Der Lehrer gibt dem Schüler das Buch. | The teacher gives the pupil the book.
= Wem gehört die Tasche? — Sie gehört meiner Schwester. | Whose bag is it? — It belongs to my sister.

# A1 | Articles: der, ein, kein
@ The definite, indefinite and negative articles in all four cases
The definite article (the):
| Case | m. | f. | n. | pl.
| Nominativ | der | die | das | die
| Akkusativ | den | die | das | die
| Dativ | dem | der | dem | den
| Genitiv | des | der | des | der
The indefinite article (a, an):
| Case | m. | f. | n. | pl.
| Nominativ | ein | eine | ein | –
| Akkusativ | einen | eine | ein | –
| Dativ | einem | einer | einem | –
| Genitiv | eines | einer | eines | –
**kein** (no, not a) takes the endings of **ein**, and has a plural: Nominativ and Akkusativ **keine**, Dativ **keinen**, Genitiv **keiner**.
- **ein** has no plural: ein Hund → Hunde (no article). Negative: **keine** Hunde.
- Use **kein** to negate a noun with ein or no article, **nicht** for the rest: Ich habe **keine** Zeit. Ich komme **nicht**.
= Ich habe einen Bruder, aber keine Schwester. | I have a brother but no sister.
= Wir wohnen in einem Haus mit einem Garten. | We live in a house with a garden.

# A1 | Possessives: mein, dein, sein, ihr…
@ Whose: one possessive per person, with the endings of ein
| Person | Possessive | Example
| ich | mein | mein Vater
| du | dein | deine Mutter
| er / es | sein | sein Haus
| sie (she) | ihr | ihr Bruder
| wir | unser | unsere Kinder
| ihr (you all) | euer | eure Stadt
| sie (they) | ihr | ihr Auto
| Sie (polite) | Ihr | Ihr Name
The ending depends on the thing owned (its gender and case), not on the owner: **seine** Mutter (his mother), **ihr** Vater (her father).
| Case | m. | f. | n. | pl.
| Nominativ | mein | meine | mein | meine
| Akkusativ | meinen | meine | mein | meine
| Dativ | meinem | meiner | meinem | meinen
| Genitiv | meines | meiner | meines | meiner
- Every possessive takes these endings: dein**en**, sein**em**, unser**e**, Ihr**er**…
- **euer** drops its e before an ending: **eure**, **euren**, **eurem**.
= Ich fahre mit meinem Bruder und seiner Freundin. | I’m going with my brother and his girlfriend.
= Habt ihr eure Schlüssel? | Do you (all) have your keys?

# A1 | Personal pronouns
@ ich, mich, mir: the pronouns in each case, and the reflexive ones
| Nominativ | Akkusativ | Dativ | Reflexive
| ich | mich | mir | mich / mir
| du | dich | dir | dich / dir
| er | ihn | ihm | sich
| sie | sie | ihr | sich
| es | es | ihm | sich
| wir | uns | uns | uns
| ihr | euch | euch | euch
| sie | sie | ihnen | sich
| Sie | Sie | Ihnen | sich
- A pronoun takes the gender of the noun it replaces: Der Tisch? **Er** ist neu. Ich kaufe **ihn**.
- Reflexive verbs: **sich freuen, sich waschen, sich setzen**: Ich freue **mich**. With another object, the Dativ: Ich wasche **mir** die Hände.
- Two objects: a pronoun before a noun (Ich gebe **ihm** das Buch), the Akkusativ pronoun first (Ich gebe **es ihm**).
= Kannst du mir helfen? — Ja, ich helfe dir gern. | Can you help me? — Yes, I’d be glad to help you.
= Wir treffen uns um acht. | We’re meeting at eight.

# A2 | Prepositions and their cases
@ Which case comes after each preposition: Akkusativ, Dativ, both, or Genitiv
| Case | Prepositions | Example
| Akkusativ | durch, für, gegen, ohne, um, bis | Das ist **für dich**.
| Dativ | aus, bei, mit, nach, seit, von, zu, gegenüber, ab | Ich fahre **mit dem** Bus.
| Akkusativ or Dativ | an, auf, hinter, in, neben, über, unter, vor, zwischen | Ich gehe **in den** Park. / Ich bin **im** Park.
| Genitiv | wegen, trotz, während, statt, innerhalb, außerhalb | **Wegen des** Regens bleiben wir zu Hause.
The nine two-way prepositions take the **Akkusativ** for a movement towards (Wohin? where to?), and the **Dativ** for a place (Wo? where?).
| Preposition | Wohin? (Akkusativ) | Wo? (Dativ)
| in | Ich gehe in die Küche. | Ich bin in der Küche.
| auf | Ich lege das Buch auf den Tisch. | Das Buch liegt auf dem Tisch.
| an | Ich hänge das Bild an die Wand. | Das Bild hängt an der Wand.
| unter | Die Katze läuft unter das Bett. | Die Katze schläft unter dem Bett.
| neben | Stell dich neben mich! | Er sitzt neben mir.
| zwischen | Ich stelle die Lampe zwischen die Stühle. | Die Lampe steht zwischen den Stühlen.
Pairs of verbs go with them: **legen / liegen** (lay / lie), **stellen / stehen** (stand up / stand), **setzen / sitzen** (sit down / sit), **hängen** (hang, both).
| Short form | = | Example
| am | an dem | am Montag, am Meer
| ans | an das | ans Meer fahren
| im | in dem | im Kino
| ins | in das | ins Kino gehen
| beim | bei dem | beim Arzt
| vom | von dem | vom Bahnhof
| zum | zu dem | zum Bahnhof
| zur | zu der | zur Schule
- In everyday speech **wegen** and **trotz** often take the Dativ: wegen dem Regen.
- **bis** is mostly used without an article (bis Montag) or with another preposition (bis zum Bahnhof).
= Seit einem Jahr wohne ich bei meiner Tante. | I’ve been living at my aunt’s for a year.
= Wir gehen ohne ihn ins Restaurant. | We’re going to the restaurant without him.

# A2 | Adjective endings
@ The ending of an adjective before a noun: after der, after ein, and with no article
After der, die, das (and dieser, jeder, welcher), the article already shows the case: the adjective takes **-e** or **-en**.
| Case | m. | f. | n. | pl.
| Nominativ | der gute Mann | die gute Frau | das gute Kind | die guten Kinder
| Akkusativ | den guten Mann | die gute Frau | das gute Kind | die guten Kinder
| Dativ | dem guten Mann | der guten Frau | dem guten Kind | den guten Kindern
| Genitiv | des guten Mannes | der guten Frau | des guten Kindes | der guten Kinder
After ein, kein and the possessives, the adjective shows the gender where ein has no ending (**guter**, **gutes**):
| Case | m. | f. | n. | pl.
| Nominativ | ein guter Mann | eine gute Frau | ein gutes Kind | keine guten Kinder
| Akkusativ | einen guten Mann | eine gute Frau | ein gutes Kind | keine guten Kinder
| Dativ | einem guten Mann | einer guten Frau | einem guten Kind | keinen guten Kindern
| Genitiv | eines guten Mannes | einer guten Frau | eines guten Kindes | keiner guten Kinder
With no article, the adjective takes the endings of der itself (except the Genitiv masculine and neuter: **-en**):
| Case | m. | f. | n. | pl.
| Nominativ | guter Wein | gute Milch | gutes Brot | gute Freunde
| Akkusativ | guten Wein | gute Milch | gutes Brot | gute Freunde
| Dativ | gutem Wein | guter Milch | gutem Brot | guten Freunden
| Genitiv | guten Weines | guter Milch | guten Brotes | guter Freunde
- After a verb (sein, werden, bleiben) the adjective has no ending: Der Wein ist **gut**.
= Ich trinke gern kalten Kaffee mit warmer Milch. | I like drinking cold coffee with warm milk.
= Sie wohnt in einem kleinen Dorf. | She lives in a small village.

# A2 | dieser, jeder, welcher: words like der
@ Determiners that take the endings of der
| Case | m. | f. | n. | pl.
| Nominativ | dieser | diese | dieses | diese
| Akkusativ | diesen | diese | dieses | diese
| Dativ | diesem | dieser | diesem | diesen
| Genitiv | dieses | dieser | dieses | dieser
- The same endings: **dieser** (this), **jeder** (every, singular only), **welcher** (which), **jener** (that, formal), **mancher** (some), **solcher** (such), **alle** (all, plural).
- An adjective after them takes -e or -en, as after der: diese**n** schön**en** Tag.
= Welchen Film möchtest du sehen? — Diesen hier. | Which film would you like to see? — This one.
= Ich gehe jeden Morgen joggen. | I go jogging every morning.

# A1 | Question words
@ Who, what, where, when, how, why
| Question word | Meaning | Example
| wer / wen / wem / wessen | who (each case) | **Wen** rufst du an?
| was | what | **Was** machst du?
| wo | where | **Wo** wohnst du?
| wohin | where to | **Wohin** fährst du?
| woher | where from | **Woher** kommst du?
| wann | when | **Wann** beginnt der Film?
| wie | how | **Wie** geht es dir?
| warum | why | **Warum** lernst du Deutsch?
| welcher | which | **Welche** Farbe magst du?
| wie viel / wie viele | how much / how many | **Wie viele** Geschwister hast du?
| was für ein | what kind of | **Was für ein** Auto hast du?
- In a question with a question word, the verb comes second: **Wo wohnst** du?
- Things after a preposition: **wo(r)- + preposition**: **Womit** schreibst du? **Worauf** wartest du? People: **Mit wem**? **Auf wen**?
= Woher kommst du und wohin fährst du? | Where do you come from and where are you going?

# B1 | Relative pronouns
@ der, die, das as “who, which, that”: the case comes from the relative clause
| Case | m. | f. | n. | pl.
| Nominativ | der | die | das | die
| Akkusativ | den | die | das | die
| Dativ | dem | der | dem | denen
| Genitiv | dessen | deren | dessen | deren
- Gender and number come from the noun it refers to, the case from its role in the relative clause.
- The verb goes to the end of the relative clause, which is set off by commas.
- After a preposition, the preposition comes first: der Freund, **mit dem** ich spiele.
- After **alles, etwas, nichts, das**: **was**. After a place: **wo**.
= Das ist der Mann, den ich gestern gesehen habe. | That is the man (whom) I saw yesterday.
= Die Kinder, denen ich helfe, sind sehr nett. | The children I help are very nice.

# A2 | Conjunctions and word order
@ Where the verb goes after und, weil, dass…
| Group | Conjunctions | The verb
| Joining two main clauses | und, aber, oder, denn, sondern | stays second: Ich bleibe, **denn** ich **bin** krank.
| Starting a subordinate clause | weil, dass, wenn, ob, als, obwohl, damit, bevor, nachdem | goes to the end: …, **weil** ich krank **bin**.
| Adverbs joining two clauses | deshalb, trotzdem, dann, also | comes right after: **Deshalb bleibe** ich zu Hause.
- **wenn** is “if” and “whenever”; **als** is “when”, once, in the past: **Als** ich klein war, …
- A subordinate clause first: the main verb comes right after it: **Wenn** du Zeit hast, **komm** vorbei!
= Ich weiß nicht, ob er heute kommt. | I don’t know whether he is coming today.
= Ich bin müde, aber ich gehe noch einkaufen. | I’m tired, but I’m still going shopping.
"""
