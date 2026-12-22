import type { EntryType, Lang, Level } from './types'

export const LEVELS: Level[] = ['A1', 'A2', 'B1', 'B2', 'C1']

/** Mirrors backend data/languages.py. arts maps each article to its gender class (m, f, n or ''). */
export const LANGS: Record<Lang, { label: string; name: string; tts: string; arts: Record<string, string> }> = {
  de: { label: 'Deutsch', name: 'German', tts: 'de-DE', arts: { der: 'm', die: 'f', das: 'n' } },
  es: { label: 'Español', name: 'Spanish', tts: 'es-ES', arts: { el: 'm', la: 'f' } },
  it: { label: 'Italiano', name: 'Italian', tts: 'it-IT', arts: { il: 'm', lo: 'm', la: 'f', 'l’': '' } },
  pt: { label: 'Português', name: 'Portuguese', tts: 'pt-PT', arts: { o: 'm', a: 'f' } },
  // Swedish: en (common gender) / ett (neuter); the definite article is a suffix (hunden)
  sv: { label: 'Svenska', name: 'Swedish', tts: 'sv-SE', arts: { en: '', ett: 'n' } },
  nl: { label: 'Nederlands', name: 'Dutch', tts: 'nl-NL', arts: { de: '', het: 'n' } },
  fr: { label: 'Français', name: 'French', tts: 'fr-FR', arts: { le: 'm', la: 'f', 'l’': '' } },
}

export const TYPE_LABEL: Record<EntryType, string> = {
  word: 'Words',
  verb: 'Verbs',
  adj: 'Adjectives',
  idiom: 'Idioms',
  pattern: 'Constructions',
}

export const TYPE_TAG: Partial<Record<EntryType, string>> = {
  verb: 'verb',
  adj: 'adjective',
  idiom: 'idiom',
  pattern: 'construction',
}

export const genderClass = (lang: Lang, art: string) => LANGS[lang].arts[art] ?? ''

/** Strip punctuation around a word (keeps letters of any script). */
export const cleanWord = (t: string) => t.replace(/^[^\p{L}]+|[^\p{L}]+$/gu, '')

/** Small wrapper around localStorage that never throws. */
export const store = {
  get(key: string): string | null {
    try {
      return localStorage.getItem(key)
    } catch {
      return null
    }
  },
  set(key: string, value: string) {
    try {
      localStorage.setItem(key, value)
    } catch {
      /* private mode */
    }
  },
}
