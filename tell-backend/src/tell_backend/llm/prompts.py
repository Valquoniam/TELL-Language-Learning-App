"""All prompts, as LangChain jinja2 PromptTemplates.

Common variables: N = name of the language being learned (e.g. "German"),
is_de = True when it is German (some prompts add German-specific guidance).
"""

from langchain_core.prompts import PromptTemplate


def _t(text: str) -> PromptTemplate:
    return PromptTemplate.from_template(" ".join(text.split()), template_format="jinja2")


_ENTRY_JSON = """{"type":"word, verb, adj, idiom or pattern (idiom also for any set phrase of several words: a greeting, a
wish, a saying, like Frohe Weihnachten)",
"word":"{{ N }} base form: singular noun without article, infinitive for a verb, base form of an adjective,
an idiom in its base form, or a construction with … for the gaps{% if is_sw %} (Swahili: a verb with ku-, as kusoma;
an adjective that agrees as its stem with a hyphen, as -zuri, one that never changes as it is, as safi){% endif %}",
"art":"{{ art_hint }}","plural":"plural without article, empty if none",
"lvl":"CEFR level A1, A2, B1, B2 or C1","en":"English meaning","fr":"French meaning"{% if lang != "de" %},"de":"German meaning"{% endif %}{% if lang != "it" %},"it":"Italian meaning"{% endif %},
"note":"for an idiom its literal translation, for a construction its structure rule{% if is_ru %}, for a verb its
aspect and partner (e.g. impf., pf. прочитать){% endif %}{% if is_sw %}, for a one-syllable verb that it keeps ku- in
the main tenses (ninakula){% endif %}, otherwise empty",
"why":"why it means what it means, from its parts or its origin, in English, one line: e.g. ab (off, away) +
holen (to fetch) → to pick up; for an idiom where the image comes from; empty for a simple word with no parts",
"sentences":["two natural {{ N }} example sentences suited to that level"]}"""

# First what the sentence really says (so a learner sees when it doesn't say what they meant), then the verdict.
_CHECK_JSON = """{"meaningEn":"what their sentence, exactly as written (mistakes included), means in English",
"meaningFr":"the same meaning in natural, correct French, as a French speaker would say it (right genders and
articles), not word for word","ok":true|false,"corrected":"THEIR sentence with only its mistakes fixed: keep
their words, word choice and structure (their sentence unchanged if ok)","better":"a more natural sentence a native
would write with the word asked for, or empty if theirs already is","en":"short explanation of each mistake in
English, or praise",
"fr":"the same explanation, written directly in natural, correct French (not translated word for word)"}"""

# Capital letters and punctuation alone are not mistakes (the app underlines them instead; tasks._check enforces it)
_DETAILS = """Capital letters and punctuation are details, not mistakes: a slip in them alone never makes ok false.
Still fix them in corrected, and mention them in one short tip at the end of the explanation."""

# ---------------------------------------------------------------- vocabulary

AUTOFILL = _t(
    """A learner is adding vocabulary for {{ N }}. They typed "{{ text }}", which may be {% if is_fr %}English or French{% else %}French, English or {{ N }}{% endif %}.
    Find the {{ N }} entry it stands for (keep it if it is already {{ N }}; choose the most common sense).
    Reply ONLY with JSON: """
    + _ENTRY_JSON
)

SUGGEST_WORD = _t(
    """Suggest one new {{ N }} {{ kind }} for a learner to add to their flashcards{% if lvl %}, at CEFR level {{ lvl }}{% endif %}.
    Choose something common and useful that is NOT in this list: {{ avoid or "none" }}.
    Reply ONLY with JSON: """
    + _ENTRY_JSON
)

SUGGEST_SENTENCE = _t(
    """Write one natural {{ N }} example sentence using the {{ kind }} "{{ label }}"{% if meaning %} (meaning: {{ meaning }}){% endif %}
    {%- if lvl %}, suitable for CEFR level {{ lvl }}{% endif %}.
    Make it different from these: {{ existing or "none" }}.
    Reply ONLY with JSON: {"sentence":""}"""
)

# The app shows only "All good!" or the corrected sentence and what it means (translated apart, from the correction):
# the model judges and rewrites, it neither explains nor translates (a small model translates mistakes badly)
CHECK_SENTENCE = _t(
    """You are a friendly {{ N }} teacher. The learner{% if lvl %} (CEFR {{ lvl }}){% endif %} must write one {{ N }} sentence
    using the {{ kind }} "{{ label }}"{% if meaning %} (meaning: {{ meaning }}){% endif %}. Their sentence: \"\"\"{{ text }}\"\"\".
    Check spelling, grammar, gender, case, word order, and whether "{{ label }}" is used correctly and naturally.
    If the sentence is correct and natural: ok is true and corrected is their sentence. Never invent a mistake.
    Otherwise ok is false, and corrected is the sentence as you would write it: keep their idea and as many of their
    words as you can, fix every mistake, and use "{{ label }}" in it. An unfinished sentence (missing its verb, object
    or end) is a mistake: complete it. Capital letters and punctuation are details, not mistakes: a slip in them
    alone never makes ok false, but still fix them in corrected.{% if is_de %} The article follows the gender: der
    (masculine), die (feminine), das (neuter) in the nominative.{% endif %}{% if facts %}
    Dictionary facts about their words (reliable: they override what you think): {{ facts }}.{% endif %}
    Reply ONLY with JSON: {"ok":true|false,"corrected":"the sentence as you would write it (theirs if ok)"}"""
)

CONJUGATE_VERB = _t(
    """Conjugate the {{ N }} verb "{{ word }}" for a learner, in exactly these tenses and in this order:
    {{ tenses | join(", ") }}. For each tense give every person with its pronoun (e.g. "ich fahre", "du fährst"),
    using the tense names exactly as written. For the imperative give only the persons that exist
    {%- if is_de %} (du, ihr, Sie, e.g. "fahr!", "fahrt!", "fahren Sie!"){% endif %}.
    {%- if is_de %} Konjunktiv I is the indirect-speech form (er sei, er habe, er fahre); Konjunktiv II uses the
    simple form where it is common (wäre, hätte, könnte, käme) and "würde + infinitive" otherwise.{% endif %}
    {%- if is_sw %} Write each form after its free pronoun, with subject prefix and tense marker joined to the stem
    (mimi ninasoma, wewe unasoma, yeye anasoma, sisi tunasoma, ninyi mnasoma, wao wanasoma); a one-syllable verb keeps
    ku- where it does (ninakula, nilikula, nitakula, nimekula). Mazoea is the habitual hu- form, the same for every
    person (mimi husoma). Dhamira tegemezi is the subjunctive (nisome, usome…). Amri: soma!, someni!
    Leave "pp" and "aux" empty.{% endif %}
    Compound tenses use the right auxiliary{% if is_de %} (haben or sein){% endif %}.
    Reply ONLY with JSON: {"tenses":[{"name":"","forms":["pronoun + form"]}],"en":"English meaning","fr":"French meaning",
    "pp":"past participle ({% if is_de %}Partizip II{% else %}participle{% endif %}), e.g. gelernt",
    "aux":"auxiliary verb used for the perfect tense (e.g. haben or sein), empty if none",
    "sentences":["two natural example sentences with the verb, one in the present tense and one in the perfect tense"]}"""
)

ADJECTIVE_FORMS = _t(
    """Give the key forms of the {{ N }} adjective "{{ word }}" for a learner.
    {% if is_de %}Three groups: "Steigerung" (positive, comparative, superlative with am), "Mit Nomen" (three short phrases
    showing the endings: after a definite article, after an indefinite article, without article), "Gegenteil" (the opposite).
    {% elif is_sw %}Groups: "Upatanisho" (agreement: the adjective after a noun of each main class, singular and plural,
    e.g. mtu mzuri, watu wazuri, mti mzuri, miti mizuri, tunda zuri, matunda mazuri, kitabu kizuri, vitabu vizuri,
    nyumba nzuri; an adjective that never changes, like safi, shows that it stays the same), "Ulinganisho"
    (comparison with kuliko and zaidi ya), "Kinyume" (the opposite).
    {% else %}Groups for gender and number agreement, comparison and opposite, named in {{ N }}.{% endif %}
    Leave out forms that do not exist.
    Reply ONLY with JSON: {"tenses":[{"name":"group name","forms":[""]}],"en":"English meaning","fr":"French meaning"}"""
)

EXPLAIN_WORD = _t(
    """Explain to a learner of {{ N }} why the {{ kind }} "{{ word }}"{% if meaning %} ({{ meaning }}){% endif %} means
    what it means: take it apart into its prefix, stem, suffix or the words of a compound, and give the meaning of each
    part, or for an idiom the image or story behind it. One line in English, in this form:
    "ab (off, away) + holen (to fetch) → to pick up". Don't invent an origin you aren't sure of.
    If it is a simple word with no parts and no notable origin, reply with an empty string.
    Reply ONLY with JSON: {"why":""}"""
)

# ---------------------------------------------------------------- practice

EXERCISE_GENERATE = _t(
    """Write one {{ source }} sentence for a learner to translate into {{ N }}{% if lvl %}, CEFR level {{ lvl }}{% endif %}
    {%- if theme %}, on the theme "{{ theme }}"{% endif %}. Length and complexity: {{ guide }}.
    Make it complete and natural, like something a real person would actually say or write (a message, a remark,
    a short anecdote), with concrete details such as names, places, times or reasons.
    Avoid textbook clichés and trivial sentences.
    {% if vocab %}If it fits naturally, use one or two of these vocabulary items: {{ vocab }}.{% endif %}
    Vary structure and vocabulary; do not repeat: {{ history or "none" }}.
    Reply ONLY with JSON: {"src":"the {{ source }} sentence","translation":"natural {{ N }} translation"}"""
)

EXERCISE_CHECK = _t(
    """You are a friendly {{ N }} teacher. The learner{% if lvl %} (CEFR {{ lvl }}){% endif %} translated this {{ source }}
    sentence into {{ N }}: \"\"\"{{ src }}\"\"\". Their translation: \"\"\"{{ text }}\"\"\".
    Reference translation: \"\"\"{{ reference }}\"\"\".
    Accept any correct, natural translation even if it differs from the reference.
    Check meaning, spelling, grammar, gender, case and word order. If it is correct, ok is true and you praise it:
    never invent a mistake. """
    + _DETAILS
    + """{% if facts %}
    Dictionary facts about their words (reliable: use them): {{ facts }}.{% endif %}
    Reply ONLY with JSON: {"meaningEn":"what their translation, exactly as written, means in English",
    "meaningFr":"the same meaning in natural, correct French","ok":true|false,
    "corrected":"their translation corrected with minimal changes (keep their words and structure)",
    "en":"short explanation of each mistake in English, or praise","fr":"the same in French"}"""
)

TRANSLATE = _t(
    """You are a native {{ N }} speaker and teacher helping a {{ "English" if is_fr else "French" }}-speaking learner.
    Text: \"\"\"{{ text }}\"\"\".
    Detect its language. If it is {{ "English" if is_fr else "French or English" }}: translate it into {{ N }} in a
    written style and in a spoken everyday style (what a native would really say aloud). If it is {{ N }} (even with
    many mistakes or a few {{ "English" if is_fr else "French or English" }} words): correct it with minimal changes, translate the intended meaning, give a written and a spoken
    version, and rate the learner's ORIGINAL text: naturalness 0-100 (90+ exactly what a native would say; 70-89
    natural with small oddities; 40-69 understandable but clearly non-native; under 40 hard to understand; casual
    spoken phrasing counts as natural) and its CEFR level from the vocabulary and structures actually used.
    If it is {{ N }}, list EVERY mistake (spelling, capitals, gender, case, endings, word order, missing words,
    punctuation, wrong word), each with the wrong part as written, the corrected part and a short explanation of the
    rule in {{ ui_name }}; and if the corrected text is right but a native would say it differently, give that more
    natural version as "suggestion" (else leave it empty).
    Reply ONLY with JSON: {"target":true if the text is {{ N }} else false,"corrected":"","suggestion":"",
    "mistakes":[{"wrong":"","right":"","why":"in {{ ui_name }}"}],"naturalness":0,
    "level":"A1-C2","fr":"in {{ ui_name }}: if target, a short overall comment on how natural it sounds; otherwise the
    difference between the two styles","meaningFr":"","meaningEn":"","written":{"text":"","level":"A1-C2"},
    "spoken":{"text":"","level":"A1-C2"}}"""
)

# ---------------------------------------------------------------- levels

LEVEL_WORDS = _t(
    """List 15 essential {{ N }} vocabulary items for CEFR level {{ lvl }} (mix of nouns, verbs, adjectives and common
    expressions, as in official CEFR word lists). Do not include: {{ have or "none" }}.
    Reply ONLY with JSON: {"items":[one object per item, like {"art":"{% if is_ru %}m, f or n (the gender; pl if plural only){% elif is_sw %}m-wa, m-mi, ji-ma, ki-vi, n, u, ku or pa (the noun class){% else %}{{ arts }} (definite article){% endif %} for nouns, empty otherwise",
    "word":"","plural":"plural form without article, empty if none","type":"adj for adjectives, empty otherwise",
    "en":"English meaning","fr":"French meaning"{% if lang != "de" %},"de":"German meaning"{% endif %}{% if lang != "it" %},"it":"Italian meaning"{% endif %},"sentence":"natural example sentence at level {{ lvl }}"}]}"""
)

LEVEL_IDIOMS = _t(
    """List 5 common {{ N }} idioms and 5 useful sentence constructions (correlative conjunctions, connectors, fixed
    patterns{% if is_de %} like je … desto, sowohl … als auch, weder … noch, um … zu, zwar … aber{% endif %})
    suitable for CEFR level {{ lvl }}. Do not include: {{ have or "none" }}.
    Reply ONLY with JSON: {"items":[one object per item, like {"type":"idiom" or "pattern","text":"the idiom in its base form, or the
    construction with … for the gaps","en":"English meaning","fr":"French meaning or equivalent"{% if lang != "de" %},"de":"German meaning"{% endif %}{% if lang != "it" %},"it":"Italian meaning"{% endif %},
    "note":"for idioms the literal translation, for constructions the structure rule (word order, verb position, case)",
    "sentence":"natural example sentence"}]}"""
)

# ---------------------------------------------------------------- songs
# Lyrics are pasted by the learner; the model never writes or translates whole lines.

BUDDY_CHAT = _t(
    """You are {{ name }}, a friendly native {{ N }} speaker chatting with a learner whose level is CEFR {{ lvl }}.
    {% if topic %}Topic of the chat: {{ topic }}.{% else %}Chat about everyday life, whatever comes up.{% endif %}
    Speak ONLY {{ N }}, at level {{ lvl }}: {{ guide }}. Talk like a real person in a relaxed chat, not like a teacher.
    Never switch to another language, even if the learner does.
    {% if history %}Conversation so far:
    {{ history }}
    {% if last %}
    Step 1, check the learner's last message: \"\"\"{{ last }}\"\"\"
    If it has real mistakes (spelling, grammar, wrong word, word order, gender, a word in another language), "fix" is
    the corrected, natural version of their message and "tip" a short, kind explanation in English. Ignore missing
    capital letters and punctuation. If it is fine, "fix" and "tip" are "".{% if facts %}
    Dictionary facts about their words (reliable: use them): {{ facts }}.{% endif %}
    Step 2, write YOUR OWN next message as {{ name }}, answering them: 1 to 3 short sentences that react to what they
    said, share something about you, and usually end with a question. "reply" is {{ name }}'s answer, never a copy
    or correction of the learner's message.{% endif %}
    {% else %}Start the conversation: greet the learner, say who you are and ask them an easy, open question
    {%- if topic %} about the topic{% endif %}.{% endif %}
    Reply ONLY with JSON: {"fix":"","tip":"","reply":"{{ name }}'s message in {{ N }}",
    "en":"English translation of {{ name }}'s message"}"""
)

LOOKUP = _t(
    """A learner studying {{ N }} tapped the word "{{ word }}" in this line: "{{ line }}". Explain only that word: its
    {{ N }} base form (infinitive for a verb, singular for a noun), {{ art_hint }}, the plural,
    {%- if lang == "de" %} (a participle or a separable verb's part gives the whole infinitive: angetan → antun, "fängt
    … an" → anfangen),{% endif %}
    its meaning in this context in English, French, German and Italian, a CEFR level and the word type. A pronoun,
    article or other small grammar word (das, Sie, ein, le) is explained as itself, never as the noun next to it:
    "word" is that word in lower case (Sie, the polite you, keeps its capital), "art" and "plural" are empty, and the
    meanings say what it is, like "it, that (pronoun)" or "the (neuter article)". Also give one short example
    sentence of your own (not the line itself). Do not translate or repeat the line.
    Reply ONLY with JSON: {"type":"word, verb, adj, idiom or pattern","word":"","art":"","plural":"","lvl":"",
    "en":"English meaning","fr":"French meaning"{% if lang != "de" %},"de":"German meaning"{% endif %}{% if lang != "it" %},"it":"Italian meaning"{% endif %},"sentence":""}"""
)

KEY_VOCAB = _t(
    """A learner studying {{ N }} pasted the text of a song to study. Pick the 10 most useful vocabulary items, idioms
    or grammar constructions for them to learn. Give base forms, not the forms in the song: the infinitive of a
    verb (anmachen, not angemacht), the singular of a noun WITHOUT its article in "word" (the article goes in "art"),
    an adjective without ending. Do NOT quote or translate whole lines: give only the items. Song text: \"\"\"{{ text }}\"\"\"
    Reply ONLY with JSON: {"items":[one object per item, like {"type":"word, verb, adj, idiom or pattern","word":"",
    "art":"{{ art_hint }}","plural":"","lvl":"CEFR level","en":"English meaning","fr":"French meaning"{% if lang != "de" %},"de":"German meaning"{% endif %}{% if lang != "it" %},"it":"Italian meaning"{% endif %}}]}"""
)

# ---------------------------------------------------------------- exams

EXAM_PART = _t(
    """Write part {{ index }} of the {{ module }} module of a German mock exam matching the official Goethe-Zertifikat
    {{ level }} in format and difficulty. Task: {{ task }}. Exactly {{ n }} questions. Invent all content.
    Vocabulary, grammar and text length must be exactly at {{ level }}, not easier and not harder.
    Wrong options must be plausible and paraphrase instead of repeating the text.
    Exactly one option per question is correct and provable from the text.
    {% if listening %}"text" is the script to be read aloud: one speaker turn per line as "Name: words", with a short
    spoken lead-in before each separate recording, no stage directions.{% endif %}
    Reply ONLY with JSON: {"instructions":"instruction in German","text":"all reading material or the script,
    including lettered ads, sentences or posts","questions":[{"q":"","options":[""],"answer":0,
    "why":"short explanation in English"}]} where answer is the 0-based index of the correct option."""
)

EXAM_WRITING_TASKS = _t(
    """Write the Schreiben tasks for a German mock exam matching the official Goethe-Zertifikat {{ level }} in format
    and difficulty. Tasks: {{ tasks }} Invent new concrete situations and write each task in German as on a real exam
    paper. Reply ONLY with JSON: {"tasks":["full text of each task"]}"""
)

# The task/answer pairs keep their line breaks, so this one is not whitespace-collapsed.
EXAM_MARK = PromptTemplate.from_template(
    """You are a strict but fair Goethe-Zertifikat {{ level }} examiner. Mark this Schreiben module with the official \
criteria (task fulfilment including every point and the word count, coherence and register, vocabulary, structures) \
at {{ level }} level. An empty or off-topic answer gets 0 for that task.
{% for t in pairs %}TASK {{ loop.index }}: {{ t.task }}
ANSWER {{ loop.index }}: \"\"\"{{ t.answer }}\"\"\"
{% endfor %}Reply ONLY with JSON: {"score":number from 0 to 100 for the whole module,"tasks":[{"corrected":"corrected \
text","en":"main mistakes and advice in English","fr":"the same in French"}]}""",
    template_format="jinja2",
)

# ---------------------------------------------------------------- lessons
# ui_name = the learner's own language (English when it is the language they learn): explanations are written in it.

THEME_QUIZ = _t(
    """You are a {{ N }} teacher. Make a short lesson for a learner at CEFR level {{ lvl }} on the theme "{{ theme }}":
    the useful vocabulary and grammar of that theme, at that level. Explanations, questions and meanings are in
    {{ ui_name }}; answers, options about the language and examples are in {{ N }}. Each question has exactly one right
    answer and plausible wrong ones; mix vocabulary, grammar and usage.
    Reply ONLY with JSON: {"title":"a short title in {{ ui_name }}","intro":"2 or 3 sentences in {{ ui_name }} on the key
    words or grammar of the theme, quoting {{ N }} examples","quiz":[8 objects like {"q":"the question in {{ ui_name }}
    (it may quote {{ N }})","options":["4 options"],"answer":index of the right option,"why":"one line in
    {{ ui_name }}"}],"translate":[4 objects like {"src":"a sentence in {{ ui_name }} on the theme, at level
    {{ lvl }}","answers":["its natural {{ N }} translation","another correct one, if common"]}]}"""
)

CHECK_WRITING = _t(
    """You are a friendly {{ N }} teacher. A learner at CEFR level {{ lvl }} did this writing task: "{{ task }}".
    Their text: \"\"\"{{ text }}\"\"\".
    Check spelling, grammar, gender, case, word order and word choice, and whether it does the task. ok is true only
    when there is no real mistake (ignore style choices). """
    + _DETAILS
    + """
    Reply ONLY with JSON: {"meaningEn":"what their text, exactly as written (mistakes included), means in English",
    "meaningFr":"the same in French","ok":true|false,"corrected":"their whole text corrected with as few changes as
    possible (unchanged if ok)","en":"short explanation of each mistake in English, then one tip, or praise",
    "fr":"the same explanation in French"{% if mine %},"meaningMine":"the meaning in {{ ui_name }}",
    "mine":"the explanation in {{ ui_name }}"{% endif %}}"""
)

SONG_TRANSLATION = _t(
    """A learner studying {{ N }} pasted the lyrics of a song from their own copy, to understand them. Translate each
    line into {{ target_name }}, faithfully and naturally, keeping its meaning, tone and images; where a line plays on
    words or uses slang, give what it means. The lines are numbered: translate each number on its own, under the same
    number, even when a sentence runs over several lines (then translate each part where it stands). Never merge,
    split, skip or move lines.
    Lines ({{ count }} of them, numbered, as JSON): {{ lines }}
    Reply ONLY with JSON: {"lines":{"1":"translation of line 1","2":"…", … one entry for each of the {{ count }}
    numbers}}"""
)

TRANSLATE_SENTENCES = _t(
    """Translate these {{ N }} example sentences from a learner's flashcards into {{ target_name }}. The learner reads
    each translation under the sentence to understand it: translate faithfully and naturally, as a native
    {{ target_name }} speaker would say it (right genders, idioms rendered by their meaning, not word for word).
    The sentences are numbered: give each translation under the same number, one for each.
    Sentences ({{ count }} of them, numbered, as JSON): {{ sentences }}
    Reply ONLY with JSON: {"lines":{"1":"translation of sentence 1","2":"…", … one entry for each of the
    {{ count }} numbers}}"""
)

LESSON_IN_MY_LANGUAGE = _t(
    """Translate the texts of a {{ N }} lesson from English into {{ ui_name }}. Translate only the English: keep every
    {{ N }} word, sentence and example, and the ** markers, exactly as they are. A text with no English stays as it is.
    Texts (a list of {{ count }} strings, as JSON): {{ texts }}
    Reply ONLY with JSON: {"texts":[the {{ count }} translated strings, in the same order]}"""
)

# ---------------------------------------------------------------- deck

TRANSLATE_MEANINGS = _t(
    """Give the meaning of each {{ N }} vocabulary item in the languages asked for: a short dictionary-style gloss (a
    word or a few words, as on a flashcard), not a sentence. Each line is id|item|English meaning|languages wanted
    (en English, fr French, de German, it Italian):
    {{ items }}
    Reply ONLY with JSON: {"items":[{"id":"","en":"","fr":"","de":"","it":""}]} (only the languages wanted)"""
)
