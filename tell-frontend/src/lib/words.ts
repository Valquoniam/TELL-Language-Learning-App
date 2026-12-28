import { LANGS } from './lang'
import type { Lang, Word } from './types'
import { t } from './i18n'

/** The same rule as the server: same spelling (any case, extra spaces ignored) and the same article. */
const key = (word: string, art: string) => word.trim().split(/\s+/).join(' ').toLowerCase() + '|' + art.trim()

/** The entry the deck already has for this word, if any (other than the one being edited). */
export function findSame(words: Word[], word: string, art: string, exceptId?: string | null): Word | undefined {
  if (!word.trim()) return undefined
  const k = key(word, art)
  return words.find((w) => w.id !== exceptId && key(w.word, w.art) === k)
}

/**
 * The parts named in a breakdown, in order: "ab (off, away) + holen (to fetch) → to pick up" gives ["ab", "holen"].
 * Suffixes and linking letters (-ung, -s-) are left out.
 */
export function whyParts(why: string): string[] {
  const head = why.split('→')[0]
  const out: string[] = []
  for (const m of head.matchAll(/(?:^|\+ )([^\s+()][^+()→:]*?) \(/g)) {
    const part = m[1].trim()
    if (!part.startsWith('-')) out.push(part.replace(/-$/, ''))
  }
  return out
}

/**
 * Other entries of the same family: sharing the main part (the last one: "holen" in ab + holen, "Schrank" in
 * kühl + Schrank), or being that part. abholen → nachholen, wiederholen; Freund → Freundin, freundlich.
 */
export function family(w: Word, words: Word[]): Word[] {
  const parts = whyParts(w.why)
  const root = (parts.length ? parts[parts.length - 1] : w.word.replace(/^sich /, '').split(' ')[0]).toLowerCase()
  if (root.length < 3) return []
  return words
    .filter((x) => x.id !== w.id)
    .filter((x) => {
      if (
        x.word
          .replace(/^sich /, '')
          .split(' ')[0]
          .toLowerCase() === root
      )
        return true
      const p = whyParts(x.why)
      return p.length > 0 && p[p.length - 1].toLowerCase() === root
    })
    .slice(0, 12)
}

/** A verb without its conjugation, or an adjective without its forms (they are fetched when the card is flipped). */
export function needsForms(w: Pick<Word, 'type' | 'conj' | 'pp'>): boolean {
  return (w.type === 'verb' && !(w.conj?.length && w.pp)) || (w.type === 'adj' && !w.conj?.length)
}

/** What the front of a flashcard asks for: only what its back will show. */
export function cardHint(w: Pick<Word, 'type' | 'art' | 'plural' | 'conj' | 'pp'> & { lang?: Lang }): string {
  if (w.art && w.lang && LANGS[w.lang].classes)
    return w.plural ? t('Noun class? Plural?') + ' ' : t('Noun class?') + ' '
  if (w.art && w.lang && LANGS[w.lang].tags) return w.plural ? t('Gender? Plural?') + ' ' : t('Gender?') + ' '
  if (w.art) return w.plural ? t('Article? Plural?') + ' ' : t('Article?') + ' '
  if (w.type === 'verb') return t('Conjugation?') + ' '
  if (w.type === 'word' && w.conj?.length) return t('Forms?') + ' ' // a possessive or demonstrative: mein, dieser…
  if (w.type !== 'adj') return ''
  if (!w.conj?.length) return t('Forms?') + ' '
  const has = (name: string) => w.conj!.some((g) => g.name.toLowerCase() === name && g.forms.length)
  return (has('steigerung') ? t('Comparative?') + ' ' : '') + (has('gegenteil') ? t('Opposite?') + ' ' : '')
}

/** The app languages an entry has no meaning in yet (never the language it belongs to). */
export function missingMeanings(w: Pick<Word, 'lang' | 'en' | 'fr' | 'de' | 'it'>): string[] {
  return (['en', 'fr', 'de', 'it'] as const).filter((k) => k !== w.lang && !(w[k] ?? '').trim())
}

/** The server's rule for "the same word" (crud/word.py same_key): spelled alike ignoring case and spaces, same article.
 * "die Bank" twice, but not "der See" and "die See", nor the verb "essen" and the noun "das Essen". */
export const sameKey = (word: string, art = '') =>
  word.split(/\s+/).filter(Boolean).join(' ').toLowerCase() + '|' + art.trim()

/** Whether the deck already holds this word. */
export const inDeck = (words: { word: string; art: string }[], word: string, art = '') => {
  const key = sameKey(word, art)
  return words.some((w) => sameKey(w.word, w.art) === key)
}

/** The deck entry a word of a sentence stands for, if any: the word itself (any case: a noun at the start of a
 * sentence), else its plural, past participle, one of its conjugated forms ("Hunde" → der Hund, "fährt" → fahren) or
 * an adjective with an ending ("frohe" → froh, "nuova" → nuovo). Entries of several words (idioms) are left out, and
 * so is an adjective's opposite (leer isn't a form of voll). */
export function findWord(words: Word[], token: string): Word | undefined {
  const tok = token.toLowerCase()
  if (!tok) return undefined
  const base = (w: Word) => w.word.replace(/^sich /, '').toLowerCase()
  const single = words.filter((w) => !base(w).includes(' '))
  // The opposite group isn't a form of the word: leer, the opposite of voll, is its own word
  const formOf = (w: Word) =>
    (w.conj ?? []).some((g) => !isOpposite(g.name) && g.forms.some((f) => verbIn(f, w) === tok))
  return (
    single.find((w) => base(w) === tok) ??
    single.find((w) => w.plural.toLowerCase() === tok || w.pp.toLowerCase() === tok) ??
    single.find(formOf) ??
    // an adjective, or an entry saved as a plain word without an article (models call adjectives «word» too)
    single.find((w) => (w.type === 'adj' || (w.type === 'word' && !w.art)) && adjForm(base(w), tok))
  )
}

/** The pronouns of each language (subject, object and reflexive): in a conjugated form they are never the verb. */
const PRONOUNS: Record<string, string[]> = {
  de: ['ich', 'du', 'er', 'sie', 'es', 'wir', 'ihr', 'man', 'mich', 'dich', 'sich', 'uns', 'euch', 'mir', 'dir'],
  fr: ['je', 'j’', 'tu', 'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles', 'me', 'te', 'se', 'm’', 't’', 's’', 'toi'],
  es: [
    'yo',
    'tú',
    'él',
    'ella',
    'usted',
    'nosotros',
    'vosotros',
    'ellos',
    'ellas',
    'ustedes',
    'me',
    'te',
    'se',
    'nos',
    'os',
  ],
  it: ['io', 'tu', 'lui', 'lei', 'noi', 'voi', 'loro', 'mi', 'ti', 'si', 'ci', 'vi'],
  pt: ['eu', 'tu', 'ele', 'ela', 'você', 'nós', 'vós', 'eles', 'elas', 'vocês', 'me', 'te', 'se', 'nos', 'vos'],
  nl: ['ik', 'jij', 'je', 'hij', 'zij', 'ze', 'wij', 'we', 'jullie', 'u', 'mij', 'me', 'zich', 'ons', 'jou'],
  sv: ['jag', 'du', 'han', 'hon', 'vi', 'ni', 'de', 'mig', 'dig', 'sig', 'oss', 'er'],
  ru: ['я', 'ты', 'он', 'она', 'оно', 'мы', 'вы', 'они'],
  sw: ['mimi', 'wewe', 'yeye', 'sisi', 'ninyi', 'wao'],
}

/** The languages whose verbs have a particle that leaves them (einfallen: fällt ein). */
const SEPARABLE = new Set(['de', 'nl', 'sv'])

/** The verb of a conjugated form: its last word, leaving out pronouns (ändern Sie! → ändern, ich wasche mich →
 * wasche) and the separable particle of the verb itself (fällt ein → fällt, for einfallen). */
function verbIn(form: string, w: Word): string {
  const toks = form
    .toLowerCase()
    .replace(/[!.,¡¿?]/g, '')
    .split(/\s+/)
    .filter(Boolean)
  const skip = new Set(PRONOUNS[w.lang] ?? [])
  const base = w.word.replace(/^sich /, '').toLowerCase()
  const words = toks.map((t) => t.split('/').pop() ?? '')
  // ein of einfallen: the start of the verb, with a whole verb after it (not wasche of waschen)
  const particle = (t: string, i: number) =>
    SEPARABLE.has(w.lang) && i > 0 && base.startsWith(t) && base.length - t.length >= 3
  const last = (ok: (t: string, i: number) => boolean) => words.findLast((t, i) => !skip.has(t) && ok(t, i))
  return last((t, i) => !particle(t, i)) ?? last(() => true) ?? words[words.length - 1] ?? ''
}

// Endings an adjective takes: German -e/-en/-er/-es/-em, French -e/-s/-es, Spanish, Italian and Portuguese -a/-o/-os/
// -as/-i/-e, Dutch -e, Swedish -a/-t
const ADJ_ENDINGS = ['e', 'en', 'er', 'es', 'em', 's', 'a', 'o', 'os', 'as', 'i', 't']

/** Whether a word is an adjective with an ending: froh → frohe, nuovo → nuova, petit → petites. */
function adjForm(adj: string, tok: string): boolean {
  if (adj.length < 3 || tok === adj) return false
  // Romance adjectives drop their own -o/-e before the ending (nuovo → nuov-a)
  const stems = /[oe]$/.test(adj) ? [adj, adj.slice(0, -1)] : [adj]
  return stems.some((st) => tok.startsWith(st) && ADJ_ENDINGS.includes(tok.slice(st.length)))
}

/** A number from a card id and a seed: sorting by it shuffles the cards, the same way for as long as the seed lasts. */
function mix(id: string, seed: number): number {
  let h = seed | 0
  for (let i = 0; i < id.length; i++) h = Math.imul(h ^ id.charCodeAt(i), 0x9e3779b1)
  return (h ^ (h >>> 15)) >>> 0
}

/** The order cards come in: lowest box first, then the most overdue; cards added together (a whole level list at
 * once, so all due at the same time) come shuffled, not oldest first, or a deck would always start with its A1 words. */
export function cardOrder(pool: Word[], seed: number): Word[] {
  return [...pool].sort((a, b) => a.box - b.box || a.due - b.due || mix(a.id, seed) - mix(b.id, seed))
}

/** The name the opposite group of an adjective has in each language taught ("Gegenteil", "Kinyume", "Contrario"…). */
const OPPOSITE =
  /^(gegenteil|kinyume|opposite|antonyms?|contrario|contrário|opuesto|antónimo|antonimo|opposto|oposto|motsats|motsatt|tegendeel|tegenovergestelde|contraire|antonyme|противоположн|антоним)/i

export function isOpposite(groupName: string): boolean {
  return OPPOSITE.test(groupName.trim())
}

/** The words in a form of the opposite group: "leer, hohl" → leer and hohl; "nicht gut" stays one. */
export function oppositeWords(form: string): string[] {
  return form
    .split(/[,;/]|\s[–-]\s/)
    .map((x) => x.trim())
    .filter(Boolean)
}
