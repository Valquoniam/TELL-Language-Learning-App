"""Portuguese (European) grammar tables (format: see __init__.py)."""

TEXT = """
# A1 | Articles: o, a, um, uma
@ The definite and indefinite articles
| | m. | f. | m. pl. | f. pl.
| Definite (the) | o | a | os | as
| Indefinite (a, some) | um | uma | uns | umas
- In Portugal the article goes with first names and possessives: **o** Pedro, **a** minha casa.
- Countries usually take it (**o** Brasil, **a** França, **os** Estados Unidos), but not Portugal: Moro **em** Portugal.
= O Pedro comprou uma casa com uns amigos. | Pedro bought a house with some friends.

# A1 | Prepositions with the article: do, no, ao, pelo
@ de, em, a and por join the article
| | o | a | os | as | um | uma
| de (of, from) | do | da | dos | das | dum | duma
| em (in, on, at) | no | na | nos | nas | num | numa
| a (to) | ao | à | aos | às | – | –
| por (through, by) | pelo | pela | pelos | pelas | – | –
- With pronouns and demonstratives too: **dele**, **dela** (de + ele, ela), **deste**, **nesse**, **naquele**, **àquele**.
- **dum, num** are common in speech; in writing **de um, em um** are also correct.
= Vivo na rua do mercado, perto da estação. | I live on the market street, near the station.
= Vamos ao cinema pela ponte. | We’re going to the cinema over the bridge.

# A1 | Possessives: o meu, a tua…
@ Whose: the possessive agrees with the thing owned
| Owner | m. singular | f. singular | m. plural | f. plural
| eu | o meu | a minha | os meus | as minhas
| tu | o teu | a tua | os teus | as tuas
| ele, ela, você | o seu | a sua | os seus | as suas
| nós | o nosso | a nossa | os nossos | as nossas
| vós, vocês | o vosso | a vossa | os vossos | as vossas
| eles, elas, vocês | o seu | a sua | os seus | as suas
- **seu** can mean his, her, their or your (você): to be clear, Portuguese says **dele, dela, deles, delas** after the noun: o carro **dele** (his car).
- In Portugal **o seu** is often the polite “your”: **O seu** passaporte, por favor.
= A minha irmã e os amigos dela vêm jantar. | My sister and her friends are coming to dinner.
= Estes livros são nossos. | These books are ours.

# A1 | Demonstratives: este, esse, aquele
@ This, that and that over there
| Distance | m. | f. | m. pl. | f. pl. | neuter
| near me (aqui) | este | esta | estes | estas | isto
| near you (aí) | esse | essa | esses | essas | isso
| far from both (ali, lá) | aquele | aquela | aqueles | aquelas | aquilo
- They join de and em: **deste**, **desta**, **neste**, **nessa**, **daquele**, **naquilo**; a + aquele = **àquele**.
- The neuter forms are for a thing not named: O que é **isto**? **Isso** mesmo!
= Esta camisola é mais bonita do que essa. | This jumper is nicer than that one.
= Naquele tempo vivíamos no Porto. | Back then we lived in Porto.

# A1 | Personal pronouns
@ eu, me, mim: subject, object and after a preposition
| Subject | Direct object | Indirect object | Reflexive | After a preposition
| eu | me | me | me | mim (comigo)
| tu | te | te | te | ti (contigo)
| ele | o | lhe | se | ele
| ela | a | lhe | se | ela
| você | o, a | lhe | se | si, você (consigo)
| nós | nos | nos | nos | nós (connosco)
| vós | vos | vos | vos | vós (convosco)
| eles | os | lhes | se | eles
| elas | as | lhes | se | elas
| vocês | os, as | lhes | se | vocês
- In Portugal the object pronoun goes after the verb, with a hyphen: Vejo**-o**. Dá**-me** o livro.
- It goes before the verb after a negation, a question word, que and some adverbs: **Não o** vejo. **Quem te** disse? **Já me** lembro.
- o, a, os, as become **lo, la…** after -r, -s, -z (the letter drops: comprar + o = **comprá-lo**), and **no, na…** after a nasal sound (dão + o = **dão-no**).
- Me + o = **mo**, lhe + o = **lho**: Dá-**mo**! (Give it to me!)
= Não te conheço, mas conheço-o a ele. | I don’t know you, but I know him.

# A1 | Question words
@ Who, what, where, when, how, why
| Question word | Meaning | Example
| quem | who | **Quem** é?
| o que, que | what | **O que** fazes?
| qual, quais | which (one) | **Qual** preferes?
| onde / aonde / de onde | where / where to / where from | **De onde** és?
| quando | when | **Quando** chegas?
| como | how | **Como** estás?
| quanto, quanta, quantos, quantas | how much, how many | **Quantos** anos tens?
| porque, porquê | why | **Porque** choras? — **Porque** estou triste.
- At the end of a question, **porquê** has an accent: Choras **porquê**?
- In speech, **é que** often follows the question word: Onde **é que** moras?
= Onde é que trabalhas e quando é que acabas? | Where do you work and when do you finish?

# A2 | Prepositions: em, a, para, de, por
@ The main prepositions, and a versus para
| Preposition | Use | Example
| em | in, on, at (place, time) | Estou **em** casa. **No** domingo.
| a | to (a short visit); at (a time) | Vou **ao** médico. **Às** oito.
| para | to (to stay longer), for | Vou **para** Lisboa. É **para** ti.
| de | from, of, made of; transport | Sou **de** Braga. Vou **de** comboio.
| por | through, by, for (cause, price) | Passo **pelo** parque. Obrigado **por** tudo.
| com | with | Café **com** leite.
| até | until, as far as | **Até** amanhã!
= Vou para casa de autocarro. | I’m going home by bus.
"""
