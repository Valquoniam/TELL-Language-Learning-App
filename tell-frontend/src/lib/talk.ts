import { cleanWord } from './lang'
import type { Word } from './types'

/** A word of a message, with the punctuation around it kept apart: "Hallo," → pre "", word "Hallo", post ",". */
export type Token = { space: string } | { pre: string; word: string; post: string; i: number }

export function tokenize(text: string): Token[] {
  let i = 0
  return text.split(/(\s+)/).map((t) => {
    const word = cleanWord(t)
    if (!word) return { space: t }
    const k = t.indexOf(word)
    return { pre: t.slice(0, k), word, post: t.slice(k + word.length), i: i++ }
  })
}

const PRONOUNS = new Set(['ich', 'du', 'er', 'sie', 'es', 'er/sie/es', 'wir', 'ihr', 'sie/sie', 'man'])
// Auxiliaries open the compound tenses (ich habe gemacht, ich würde machen): they belong to haben, sein, werden
const AUX = new Set(
  `habe hast hat haben habt hatte hattest hatten hattet hätte hättest hätten hättet bin bist ist sind seid sei seist
  seien seiet war warst waren wart wäre wärst wären wärt werde wirst wird werden werdet würde würdest würden würdet
  wurde wurdest wurden wurdet`.split(/\s+/),
)
const AUX_VERBS = new Set(['haben', 'sein', 'werden'])

type Hit = { w: Word; particle?: string }
/** Every form the deck shows (entry, plural, conjugated or compared forms), lower-cased → the entries it belongs to. */
export type FormIndex = Map<string, Hit[]>

export function formIndex(words: Word[]): FormIndex {
  const m: FormIndex = new Map()
  const add = (form: string, w: Word, particle?: string) => {
    const k = cleanWord(form).toLowerCase()
    if (k.length < 2) return
    const hits = m.get(k) ?? []
    if (!hits.some((h) => h.w.id === w.id && h.particle === particle)) m.set(k, [...hits, { w, particle }])
  }
  for (const w of words) {
    const base = w.word.replace(/^sich /, '')
    if (!base.includes(' ') || w.type === 'verb') add(base.split(' ')[0], w)
    if (w.plural) {
      add(w.plural, w)
      if (!/[ns]$/.test(w.plural)) add(w.plural + 'n', w) // dative plural: mit den Kindern
    }
    if (w.art && w.type === 'word') add(w.word + (/[sßxz]$/.test(w.word) ? 'es' : 's'), w) // genitive: des Hauses
    if (w.pp) add(w.pp.split(' ').pop()!, w)
    for (const g of w.conj ?? []) {
      if (/gegenteil|opposite/i.test(g.name)) continue // "voll" is not a form of leer
      for (const f of g.forms) {
        const t = f.split(/\s+/).map(cleanWord).filter(Boolean)
        if (w.type === 'verb') {
          // "er macht auf" → macht (+ the particle auf); skip the auxiliary of a compound tense
          const rest = PRONOUNS.has(t[0]?.toLowerCase()) ? t.slice(1) : t
          const verb = rest[0]
          if (!verb || (AUX.has(verb.toLowerCase()) && !AUX_VERBS.has(base))) continue
          const last = rest[rest.length - 1]
          const particle = rest.length > 1 && w.word.replace(/^sich /, '').startsWith(last) ? last : undefined
          add(verb, w, particle)
        } else if (w.type === 'adj') {
          const stem = base.slice(0, 3).toLowerCase()
          t.filter((x) => x.toLowerCase().startsWith(stem)).forEach((x) => add(x, w))
        }
      }
    }
  }
  return m
}

/**
 * The deck entry a word of a message belongs to, if any. `after` are the words that follow it in the message: a
 * separable verb is only matched when its particle comes later (Ich stehe um 7 auf → aufstehen).
 */
export function findInDeck(index: FormIndex, word: string, after: string[] = []): Word | undefined {
  const k = word.toLowerCase()
  let hits = index.get(k)
  if (!hits) {
    // an adjective before a noun: kleinem, schönen…
    for (const end of ['em', 'en', 'er', 'es', 'e']) {
      const h = k.endsWith(end) && index.get(k.slice(0, -end.length))
      if (h && h.some((x) => x.w.type === 'adj')) {
        hits = h.filter((x) => x.w.type === 'adj')
        break
      }
    }
  }
  if (!hits) return undefined
  const later = new Set(after.map((a) => a.toLowerCase()))
  const separable = hits.find((h) => h.particle && later.has(h.particle.toLowerCase()))
  if (separable) return separable.w
  return (hits.find((h) => !h.particle) ?? hits[0]).w
}

/** Read a text aloud in the language being learned (when the device can). */
export function speak(text: string, tts: string): boolean {
  const synth = window.speechSynthesis
  if (!synth) return false
  synth.cancel()
  const u = new SpeechSynthesisUtterance(text)
  u.lang = tts
  u.rate = 0.95
  synth.speak(u)
  return true
}

type Recognition = {
  lang: string
  interimResults: boolean
  continuous: boolean
  onresult: ((e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null
  onend: (() => void) | null
  onerror: ((e: { error: string }) => void) | null
  start: () => void
  stop: () => void
}
type RecognitionCtor = new () => Recognition

/** Speech-to-text, when the browser has it (Chrome, Edge, Safari). */
export function recognition(): RecognitionCtor | null {
  const w = window as unknown as { SpeechRecognition?: RecognitionCtor; webkitSpeechRecognition?: RecognitionCtor }
  return w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null
}
