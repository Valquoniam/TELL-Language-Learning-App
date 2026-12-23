/** The app's own language (menus, messages) and the translation shown on cards: the user's language.

`t('English text')` gives the text in the current language from the dictionary (i18n-dict.ts), keyed by the English
text itself, so the code stays readable; a missing entry shows the English (a test lists them). `{name}` in the
text is replaced by `vars.name`. The language is set once at start (the user's account, else the browser's) and on
a change the app is re-rendered from the top (App keys its shell on it). */
import { DICT } from './i18n-dict'
import { store } from './lang'

export type UiLang = 'en' | 'fr' | 'de' | 'it'

export const UI_LANGS: Record<UiLang, string> = {
  en: 'English',
  fr: 'Français',
  de: 'Deutsch',
  it: 'Italiano',
}

const KEY = 'tell-ui-lang'
const COLUMN = { fr: 0, de: 1, it: 2 } as const

const isUiLang = (x: unknown): x is UiLang => typeof x === 'string' && x in UI_LANGS

/** The browser's preferred language the app speaks (usually the same as the Google account's), else English. */
export function detectUiLang(): UiLang {
  const prefs = typeof navigator === 'undefined' ? [] : [...(navigator.languages ?? []), navigator.language]
  for (const p of prefs) {
    const code = (p || '').slice(0, 2).toLowerCase()
    if (isUiLang(code)) return code
  }
  return 'en'
}

let current: UiLang = (() => {
  const saved = store.get(KEY)
  return isUiLang(saved) ? saved : detectUiLang()
})()

export const uiLang = () => current

/** Change the language (remembered on this device; the caller also saves it to the account). */
export function setUiLang(l: string): UiLang {
  if (isUiLang(l)) {
    current = l
    store.set(KEY, l)
    if (typeof document !== 'undefined') document.documentElement.lang = l
  }
  return current
}

export function t(text: string, vars?: Record<string, string | number>): string {
  let out = current === 'en' ? text : (DICT[text]?.[COLUMN[current]] ?? text)
  if (vars) for (const [k, v] of Object.entries(vars)) out = out.replaceAll(`{${k}}`, String(v))
  return out
}

/** A card's translation in the user's language; English when it has none yet (French for… nobody else). */
export function gloss(x: { en?: string; fr?: string; de?: string; it?: string }): string {
  return (x[current] || x.en || x.fr || '').trim()
}

/** For AI answers that come in English and French (feedback, meanings): the user's one, else English. */
export const pick = (en: string, fr: string, mine?: string) => mine || (current === 'fr' ? fr || en : en || fr)

/** An app language's name in the app's language: "anglais" in French, "Englisch" in German. */
const UI_LANG_NAME: Record<UiLang, string> = { en: 'English', fr: 'French', de: 'German', it: 'Italian' }
export const uiLangName = (l: UiLang) => t(UI_LANG_NAME[l])

/** The languages someone can type a meaning in: theirs, then English. "français / anglais" in French. */
export const myLanguages = (sep: string) => [...new Set([uiLang(), 'en' as const])].map(uiLangName).join(sep)
