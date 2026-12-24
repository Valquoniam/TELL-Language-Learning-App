"""Italian grammar tables (format: see __init__.py)."""

TEXT = """
# A1 | Articles: il, lo, la, un
@ The definite and indefinite articles: the next sound chooses the form
| Before | m. singular | m. plural | f. singular | f. plural
| a consonant | il libro | i libri | la casa | le case
| s + consonant, z, gn, ps, x, y | lo studente | gli studenti | la scuola | le scuole
| a vowel | l’amico | gli amici | l’amica | le amiche
The indefinite article (a, an):
| Before | m. | f.
| a consonant or vowel | un libro, un amico | una casa
| s + consonant, z, gn, ps | uno studente, uno zaino | una scuola
| a vowel (f.) | – | un’amica
- For “some”: **del, dello, della, dei, degli, delle** (di + article): Compro **del** pane e **degli** spinaci.
- The article goes with possessives (**il mio** libro) and with countries (**l’**Italia), but not with cities (Roma).
= Lo zio di Marco ha un’amica a Milano. | Marco’s uncle has a friend in Milan.
= Gli studenti leggono i libri in biblioteca. | The students read the books in the library.

# A1 | Prepositions with the article: del, nel, sul
@ di, a, da, in and su join the article
| | il | lo | l’ | la | i | gli | le
| di (of) | del | dello | dell’ | della | dei | degli | delle
| a (to, at) | al | allo | all’ | alla | ai | agli | alle
| da (from, at) | dal | dallo | dall’ | dalla | dai | dagli | dalle
| in (in) | nel | nello | nell’ | nella | nei | negli | nelle
| su (on) | sul | sullo | sull’ | sulla | sui | sugli | sulle
- **con** and **per** usually stay apart: **con il** treno, **per la** strada.
- With no article, they stay as they are: **a** Roma, **in** Italia, **di** Marco.
- **da** + a person: at / to someone’s place: Vado **dal** medico. Sono **da** Giulia.
= Il libro è sul tavolo, nella cucina. | The book is on the table, in the kitchen.
= Torno dall’ufficio alle sei. | I come back from the office at six.

# A1 | Possessives: il mio, la tua…
@ Whose: the possessive agrees with the thing owned, and takes the article
| Owner | m. singular | f. singular | m. plural | f. plural
| io | il mio | la mia | i miei | le mie
| tu | il tuo | la tua | i tuoi | le tue
| lui, lei, Lei | il suo | la sua | i suoi | le sue
| noi | il nostro | la nostra | i nostri | le nostre
| voi | il vostro | la vostra | i vostri | le vostre
| loro | il loro | la loro | i loro | le loro
- **suo** means his, her, its and your (Lei): **la sua** macchina (his or her car).
- One family member in the singular, without an adjective, takes no article: **mia** madre, **tuo** fratello. But: **le mie** sorelle, **la mia** mamma, **il mio** fratello minore, and always **il loro** padre.
- **loro** never changes.
= Mia sorella vive con i suoi amici a Torino. | My sister lives with her friends in Turin.
= Questa è la nostra casa. | This is our house.

# A1 | Demonstratives: questo, quello
@ This and that: quello changes like the article
| | m. singular | m. plural | f. singular | f. plural
| questo (this) | questo libro | questi libri | questa casa | queste case
| quello + consonant | quel libro | quei libri | quella casa | quelle case
| quello + s + consonant, z | quello studente | quegli studenti | quella scuola | quelle scuole
| quello + vowel | quell’amico | quegli amici | quell’amica | quelle amiche
- **questo** becomes **quest’** before a vowel: **quest’**anno.
- Alone, quello has its full forms: **quello**, **quella**, **quelli**, **quelle**: Prendo **quello**.
= Quel ragazzo è il fratello di quella ragazza. | That boy is that girl’s brother.

# A1 | Personal pronouns
@ io, mi, me: subject, object and stressed pronouns
| Subject | Direct object | Indirect object | Stressed | Reflexive
| io | mi | mi | me | mi
| tu | ti | ti | te | ti
| lui | lo | gli | lui | si
| lei | la | le | lei | si
| Lei (polite) | La | Le | Lei | si
| noi | ci | ci | noi | ci
| voi | vi | vi | voi | vi
| loro | li (m.), le (f.) | gli | loro | si
- The subject pronoun is usually left out: **Parlo** italiano.
- Object pronouns go before the verb, joined to an infinitive or a command: **Lo** vedo. Voglio veder**lo**. Guarda**lo**!
- Two pronouns: mi, ti, ci, vi, si become **me, te, ce, ve, se**, and gli / le become **glie-**: **me lo**, **te la**, **glielo**.
- **ci** for a place (Ci vado domani), **ne** for “of it, some” (Ne voglio due).
- In the passato prossimo, the participle agrees with lo, la, li, le: **L’**ho vist**a** (I saw her).
= Glielo do domani. | I’ll give it to him (to her) tomorrow.
= Quanti caffè bevi? — Ne bevo tre al giorno. | How many coffees do you drink? — I drink three a day.

# A2 | Prepositions with places
@ a Roma, in Italia, da Marco
| Place | In / to | From
| a city | **a** Roma | **da** Roma
| a country, region or big island | **in** Italia, **in** Toscana, **in** Sicilia | **dall’**Italia
| a country in the plural | **negli** Stati Uniti | **dagli** Stati Uniti
| a person’s place | **da** Marco, **dal** dentista | **da** Marco
| home, school, work | **a** casa, **a** scuola, **al** lavoro, **in** ufficio | **da** casa
= Abito a Firenze, ma lavoro in Germania. | I live in Florence but work in Germany.

# A1 | Question words
@ Who, what, where, when, how, why
| Question word | Meaning | Example
| chi | who | **Chi** è?
| che cosa, che, cosa | what | **Cosa** fai?
| quale, quali | which | **Quale** preferisci?
| dove | where | **Dove** abiti?
| quando | when | **Quando** parti?
| come | how | **Come** stai?
| perché | why; because | **Perché** ridi? — **Perché** sei buffo.
| quanto, quanta, quanti, quante | how much, how many | **Quanti** anni hai?
- **quale** loses its e before è: **Qual** è il tuo nome?
- **di dove**: where from: **Di dove** sei?
= Di dove sei e quando sei arrivato? | Where are you from and when did you arrive?

# B1 | Relative pronouns
@ che, cui, il quale: joining two sentences
| Pronoun | Use | Example
| che | who, which, that (subject or object) | Il ragazzo **che** parla è mio cugino.
| cui | after a preposition | La città **in cui** vivo. L’amico **di cui** ti ho parlato.
| il quale, la quale, i quali, le quali | formal; makes clear who is meant | La sorella di Marco, **la quale** vive a Roma.
| il cui, la cui… | whose | Lo scrittore **il cui** libro ho letto.
| quello che, ciò che | what (the thing that) | Non capisco **quello che** dici.
= È il film di cui tutti parlano. | It’s the film everyone is talking about.
"""
