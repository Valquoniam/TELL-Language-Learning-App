"""Russian grammar tables (format: see __init__.py)."""

TEXT = """
# A1 | The six cases: what each one is for
@ The question each case answers, and when to use it
| Case | Question | Use | Example
| Именительный (nominative) | кто? что? | the subject; after это | **Мама** дома.
| Родительный (genitive) | кого? чего? | of; whose; нет (there is no); after numbers and сколько | Это дом **мамы**. У меня нет **брата**.
| Дательный (dative) | кому? чему? | to whom; age; мне нравится | Я звоню **маме**. **Мне** двадцать лет.
| Винительный (accusative) | кого? что? | the direct object; direction with в / на | Я вижу **маму**. Я иду в **школу**.
| Творительный (instrumental) | кем? чем? | with (с); by means of; a job with работать, быть | Я пишу **ручкой**. Он работает **врачом**.
| Предложный (prepositional) | о ком? о чём? где? | about (о); place with в / на | Я думаю о **маме**. Я живу в **Москве**.
- After numbers: **1** + nominative singular (один брат), **2, 3, 4** + genitive singular (два брата), **5 and more** + genitive plural (пять братьев).
- The accusative of a masculine animate noun (and of every animate plural) is like the genitive: Я вижу **брата**.
= У моей сестры нет машины. | My sister doesn’t have a car.
= Я пишу письмо другу. | I’m writing a letter to a friend.

# A1 | Noun endings
@ The endings of the three genders in every case
Singular (a masculine thing, a masculine person, a feminine and a neuter noun):
| Case | m. (thing) | m. (person) | f. | n.
| Именительный | стол | студент | мама | окно
| Родительный | стола | студента | мамы | окна
| Дательный | столу | студенту | маме | окну
| Винительный | стол | студента | маму | окно
| Творительный | столом | студентом | мамой | окном
| Предложный | столе | студенте | маме | окне
Plural:
| Case | m. (thing) | m. (person) | f. | n.
| Именительный | столы | студенты | мамы | окна
| Родительный | столов | студентов | мам | окон
| Дательный | столам | студентам | мамам | окнам
| Винительный | столы | студентов | мам | окна
| Творительный | столами | студентами | мамами | окнами
| Предложный | столах | студентах | мамах | окнах
- The soft forms take я, ю, е, и instead of а, у, о, ы: неделя → недели, неделе; море → моря, морю.
- After г, к, х, ж, ш, щ, ч write **и**, never ы: книги, ножи.
- Feminine nouns in -ь: дверь → двери (genitive, dative, prepositional), дверью (instrumental).
= Я читаю книгу о русских городах. | I’m reading a book about Russian cities.

# A1 | Personal pronouns
@ я, меня, мне: the pronouns in every case
| Именительный | Родительный | Дательный | Винительный | Творительный | Предложный
| я | меня | мне | меня | мной | обо мне
| ты | тебя | тебе | тебя | тобой | о тебе
| он, оно | его | ему | его | им | о нём
| она | её | ей | её | ей | о ней
| мы | нас | нам | нас | нами | о нас
| вы | вас | вам | вас | вами | о вас
| они | их | им | их | ими | о них
- After a preposition, the pronouns of он, она, оно, они take **н-**: у **него**, к **ней**, с **ними**.
- **себя** (oneself) has no nominative: себя, себе, собой, о себе: Он думает только о **себе**.
- To have: **у меня есть** (I have), **у тебя есть**, **у него есть**…
= У него есть брат, и я часто играю с ним. | He has a brother, and I often play with him.

# A1 | Possessives: мой, твой, наш…
@ Whose: мой, твой, наш, ваш, свой agree with the thing owned
| Case | m. | f. | n. | pl.
| Именительный | мой | моя | моё | мои
| Родительный | моего | моей | моего | моих
| Дательный | моему | моей | моему | моим
| Винительный | мой / моего | мою | моё | мои / моих
| Творительный | моим | моей | моим | моими
| Предложный | моём | моей | моём | моих
- **твой** and **свой** decline like мой; **наш** and **ваш** take the same endings with е: наш**его**, наш**ему**, наш**ей**, наш**ем**.
- **его** (his), **её** (her), **их** (their) never change: **его** сестра, в **её** доме.
- **свой** (one’s own) for the subject of the same clause: Он любит **свою** жену (his own); Он любит **его** жену (another man’s wife).
- The accusative masculine and plural: like the nominative for things, like the genitive for people and animals.
= Мы были у наших друзей в их новой квартире. | We were at our friends’ place in their new flat.

# A1 | Demonstratives: этот, тот
@ This and that, in every case
| Case | m. | f. | n. | pl.
| Именительный | этот | эта | это | эти
| Родительный | этого | этой | этого | этих
| Дательный | этому | этой | этому | этим
| Винительный | этот / этого | эту | это | эти / этих
| Творительный | этим | этой | этим | этими
| Предложный | этом | этой | этом | этих
- **тот** (that) takes the same endings: тот, та, то, те; того, той, тех; тем, теми.
- **это** alone means “this is, it is”: **Это** мой брат. **Это** мои книги.
= Этот дом старше, чем тот. | This house is older than that one.

# A2 | Prepositions and their cases
@ Which case comes after each preposition
| Case | Prepositions | Example
| Родительный | без, для, до, из, от, у, около, после, с (from), из-за | Я из **Франции**. После **урока**. У **окна**.
| Дательный | к, по | Я иду к **врачу**. Гуляю по **парку**.
| Винительный | в, на (where to?), через, про, за (for) | Я иду в **школу**. Спасибо за **помощь**.
| Творительный | с (with), за (behind), под, над, перед, между | Кофе с **молоком**. Перед **домом**.
| Предложный | в, на (where?), о (about), при | Я в **школе**. Книга о **войне**.
- **в / на**: the accusative for a direction (куда?), the prepositional for a place (где?): Я иду **в театр**. Я **в театре**.
- **на** for events, open places and some words: на работе, на концерте, на улице, на почте, на вокзале.
- **с**: with the genitive “from (off)”, with the instrumental “with”: **с** работы / **с** другом. Its opposite pairs: из ↔ в, с ↔ на, от ↔ к.
= Мы поедем на море с друзьями после экзаменов. | We’ll go to the sea with friends after the exams.

# A2 | Adjective endings
@ новый, новая, новое, новые in every case
| Case | m. | f. | n. | pl.
| Именительный | новый | новая | новое | новые
| Родительный | нового | новой | нового | новых
| Дательный | новому | новой | новому | новым
| Винительный | новый / нового | новую | новое | новые / новых
| Творительный | новым | новой | новым | новыми
| Предложный | новом | новой | новом | новых
- Stressed ending: **-ой** in the masculine nominative: молод**ой**, больш**ой**.
- Soft adjectives in -ний take soft endings: синий, синяя, синее, синие; синего, синему…
- After г, к, х, ж, ш, щ, ч: и instead of ы (русский, хороший), and е instead of unstressed о (хорошее, хорошего).
= Я живу в новом доме на большой улице. | I live in a new building on a big street.

# A1 | Question words
@ Who, what, where, when, how, why
| Question word | Meaning | Example
| кто | who | **Кто** это?
| что | what | **Что** ты делаешь?
| где / куда / откуда | where / where to / where from | **Куда** ты идёшь?
| когда | when | **Когда** ты придёшь?
| как | how | **Как** дела?
| почему / зачем | why / what for | **Почему** ты смеёшься?
| сколько | how much, how many (+ genitive) | **Сколько** это стоит?
| какой, какая, какое, какие | which, what kind | **Какая** сегодня погода?
| чей, чья, чьё, чьи | whose | **Чья** это сумка?
- кто and что decline: кого, кому, кем, о ком; чего, чему, чем, о чём: **С кем** ты говоришь?
= Откуда ты и сколько тебе лет? | Where are you from and how old are you?
"""
