import { afterEach, describe, expect, it } from 'vitest'
import { gloss, pick, setUiLang, t } from './i18n'
import { DICT } from './i18n-dict'
import { tKeys } from './i18n-keys'
import { CLASS_NAME, GENDER_NAME, LANGS, TYPE_LABEL, TYPE_TAG } from './lang'

// Every source file of the app as text (tests and the i18n files themselves left out)
const FILES = import.meta.glob<string>(['../**/*.{ts,tsx}', '!../**/*.test.*', '!./i18n*'], {
  query: '?raw',
  import: 'default',
  eager: true,
})

const placeholders = (s: string) => [...s.matchAll(/\{\w+\}/g)].map((m) => m[0]).sort()

describe('the dictionary', () => {
  it('has every text the app translates, in French, German and Italian', () => {
    const keys = new Set(Object.values(FILES).flatMap(tKeys))
    expect(Object.keys(FILES).length).toBeGreaterThan(15)
    // Texts given to t() through a variable
    for (const l of Object.values(LANGS)) keys.add(l.name)
    for (const v of [...Object.values(TYPE_LABEL), ...Object.values(TYPE_TAG)]) keys.add(v)
    for (const v of [...Object.values(GENDER_NAME), ...Object.values(CLASS_NAME)]) keys.add(v)
    expect(keys.size).toBeGreaterThan(300)
    const missing = [...keys].filter((k) => !DICT[k] || DICT[k].some((x) => !x.trim()))
    expect(missing).toEqual([])
  })

  it('keeps the {placeholders} of every text', () => {
    const wrong = Object.entries(DICT).filter(([en, tr]) =>
      tr.some((x) => placeholders(x).join() !== placeholders(en).join()),
    )
    expect(wrong.map(([en]) => en)).toEqual([])
  })
})

describe('t, gloss and pick', () => {
  afterEach(() => setUiLang('en'))

  it('speaks the chosen language and falls back to English', () => {
    setUiLang('de')
    expect(t('Add a word')).toBe('Wort hinzufügen')
    expect(t('{n} words', { n: 3 })).toBe('3 Wörter')
    expect(t('Not in the dictionary')).toBe('Not in the dictionary')
    setUiLang('en')
    expect(t('{n} words', { n: 3 })).toBe('3 words')
  })

  it('shows the card translation in the user’s language only, else English', () => {
    const card = { en: 'dog', fr: 'chien', de: 'Hund', it: '' }
    setUiLang('de')
    expect(gloss(card)).toBe('Hund')
    setUiLang('it')
    expect(gloss(card)).toBe('dog')
    setUiLang('fr')
    expect(gloss(card)).toBe('chien')
    expect(pick('in English', 'en français')).toBe('en français')
    setUiLang('en')
    expect(gloss(card)).toBe('dog')
    expect(pick('in English', 'en français', 'mine')).toBe('mine')
  })
})
