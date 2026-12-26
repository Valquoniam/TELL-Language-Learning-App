"""Swahili grammar tables (format: see __init__.py)."""

TEXT = """
# A1 | Noun classes and agreement
@ Each class has its prefix, and the words that go with a noun take that class’s prefix
| Class | Singular / plural | Adjective (-zuri) | Verb (subject) | Possessive (-angu) | This
| m-wa (1/2) | mtu / watu | mtu mzuri / watu wazuri | a- / wa- | wangu / wangu | huyu / hawa
| m-mi (3/4) | mti / miti | mti mzuri / miti mizuri | u- / i- | wangu / yangu | huu / hii
| ji-ma (5/6) | jina / majina | jina zuri / majina mazuri | li- / ya- | langu / yangu | hili / haya
| ki-vi (7/8) | kitabu / vitabu | kitabu kizuri / vitabu vizuri | ki- / vi- | changu / vyangu | hiki / hivi
| n (9/10) | nyumba / nyumba | nyumba nzuri / nyumba nzuri | i- / zi- | yangu / zangu | hii / hizi
| u (11) | ufunguo / funguo | ufunguo mzuri | u- | wangu | huu
| ku (15) | kusoma (reading) | kusoma kuzuri | ku- | kwangu | huku
| pa (16) | mahali (place) | mahali pazuri | pa- | pangu | hapa
- m-wa is for people (mtoto, mwalimu); people and animals of other classes still agree like m-wa words: **mbwa mkubwa anakula** (the big dog is eating).
- The plural of u-words is in the n class (10): ufunguo → **funguo**, ukuta → **kuta**.
- Learn each noun with its plural: kitabu / vitabu, jicho / macho.
= Kitabu changu kizuri kiko mezani. | My nice book is on the table.
= Watoto wale wanacheza nje. | Those children are playing outside.

# A1 | Personal pronouns and verb prefixes
@ mimi, ni-: the pronouns, and the prefixes a verb takes for each person
| Pronoun | Subject prefix | Negative prefix | Object (infix) | Possessive
| mimi (I) | ni- | si- | -ni- | -angu
| wewe (you) | u- | hu- | -ku- | -ako
| yeye (he, she) | a- | ha- | -m- / -mw- | -ake
| sisi (we) | tu- | hatu- | -tu- | -etu
| ninyi (you all) | m- | ham- | -wa- / -ni- … -eni | -enu
| wao (they) | wa- | hawa- | -wa- | -ao
- The pronoun is usually left out: the prefix shows the person: **Ninasoma** (I am reading).
- The object goes between the tense and the stem: Ni-**na**-**ku**-penda → **Ninakupenda** (I love you). **-mw-** before a vowel: Ninamwona (I see him).
- Things take their class’s prefix as object: Nimekiona (I have seen it, the kitabu).
= Tunakupenda sana. | We love you very much.
= Hawajui Kiswahili. | They don’t know Swahili.

# A1 | Tenses
@ The tense goes between the subject prefix and the verb
| Tense | Marker | Example (kusoma, to read) | Negative
| Present | -na- | ninasoma (I’m reading) | sisomi
| Past | -li- | nilisoma (I read) | sikusoma
| Future | -ta- | nitasoma (I will read) | sitasoma
| Perfect | -me- | nimesoma (I have read) | sijasoma (I haven’t read yet)
| Habitual | hu- | husoma (I usually read) | –
- The negative present drops the tense and changes the final -a to **-i**: ninasoma → **sisomi**.
- One-syllable verbs keep **ku-** in these tenses: kula → ni**na**kula, ni**li**kula, ni**ta**kula.
= Jana nilisoma kitabu, kesho nitasoma gazeti. | Yesterday I read a book, tomorrow I’ll read a newspaper.

# A1 | Possessives: -angu, -ako, -ake…
@ Whose: the stem takes the prefix of the noun’s class
| Class | my (-angu) | your (-ako) | his, her (-ake) | our (-etu) | your, pl. (-enu) | their (-ao)
| m-wa (1) | wangu | wako | wake | wetu | wenu | wao
| m-wa (2) | wangu | wako | wake | wetu | wenu | wao
| m-mi (4) | yangu | yako | yake | yetu | yenu | yao
| ji-ma (5) | langu | lako | lake | letu | lenu | lao
| ki-vi (7) | changu | chako | chake | chetu | chenu | chao
| ki-vi (8) | vyangu | vyako | vyake | vyetu | vyenu | vyao
| n (9) | yangu | yako | yake | yetu | yenu | yao
| n (10) | zangu | zako | zake | zetu | zenu | zao
- The possessive comes after the noun: rafiki **yangu** (my friend), vitabu **vyetu** (our books).
- People in the n class (mama, baba, rafiki) usually take the n-class possessive: mama **yangu**, rafiki **zangu** (my friends).
- Classes 3 and 11 take the forms of class 1 (w-), class 6 those of class 4 (y-).
- Some fixed forms: **nyumbani kwangu** (at my home), **kwetu** (at our place, home).
= Gari lako ni zuri, lakini nyumba yao ni kubwa. | Your car is nice, but their house is big.

# A1 | Demonstratives: huyu, yule
@ This and that, by class
| Class | this | these | that (over there) | those
| m-wa (1/2) | huyu | hawa | yule | wale
| m-mi (3/4) | huu | hii | ule | ile
| ji-ma (5/6) | hili | haya | lile | yale
| ki-vi (7/8) | hiki | hivi | kile | vile
| n (9/10) | hii | hizi | ile | zile
| u (11) | huu | – | ule | –
| pa (16) | hapa | – | pale | –
- The demonstrative usually comes after the noun: kitabu **hiki** (this book), watu **wale** (those people).
- A third form, ending in **-o**, means “that one (we spoke of)”: huyo, hiyo, hicho.
= Mtoto huyu ni mdogo wangu. | This child is my younger sibling.

# A2 | Places: -ni, pa, ku, mu
@ Where: the -ni ending and the three place classes
| Form | Meaning | Example
| noun + -ni | at, in, to (a place) | nyumbani (at home), shuleni (at school), mjini (in town)
| pa- (16) | a definite place | hapa (here), pale (there), **pana** (there is, at this spot)
| ku- (17) | a general place, direction | huku (around here), kule (over there), **kuna** (there is)
| mu- (18) | inside | humu (in here), mle (in there), **mna** (there is, inside)
- **kuna** is “there is / there are” in general: **Kuna** watu wengi sokoni.
- The subject prefix + **-ko**, **-po** or **-mo** says where something is: Kitabu **kiko** mezani (the book is on the table). **Yuko** wapi? (Where is he?)
= Watoto wako shuleni. | The children are at school.

# A1 | Question words
@ Who, what, where, when, how, why
| Question word | Meaning | Example
| nani | who | Wewe ni **nani**?
| nini | what | Unataka **nini**?
| wapi | where | Unaenda **wapi**?
| lini | when | Utarudi **lini**?
| vipi | how | Ulikuja **vipi**?
| kwa nini | why | **Kwa nini** unacheka?
| -ngapi | how many (takes the class prefix) | Una watoto **wangapi**? Vitabu **vingapi**?
| -pi | which (takes the class prefix) | Kitabu **kipi**? Mtu **yupi**?
| gani | which, what kind | Rangi **gani**?
- A question word usually comes at the end, where the answer goes: Unakaa **wapi**? — Ninakaa Nairobi.
- **Je** at the start makes a yes/no question: **Je**, unasema Kiingereza?
= Unaitwa nani na unatoka wapi? | What is your name and where are you from?
"""
