import { describe, expect, it } from 'vitest'
import { findInDeck, formIndex, tokenize } from './talk'
import type { Word } from './types'

const w = (p: Partial<Word>): Word =>
  ({ id: p.word, type: 'word', art: '', plural: '', pp: '', conj: null, why: '', sents: '', ...p }) as Word
const g = (name: string, ...forms: string[]) => ({ name, forms })

const deck = [
  w({ word: 'Hund', art: 'der', plural: 'Hunde' }),
  w({
    word: 'gehen',
    type: 'verb',
    pp: 'gegangen',
    conj: [g('Präsens', 'ich gehe', 'er/sie/es geht'), g('Präteritum', 'ich ging'), g('Perfekt', 'ich bin gegangen')],
  }),
  w({ word: 'stehen', type: 'verb', conj: [g('Präsens', 'ich stehe', 'er/sie/es steht')] }),
  w({ word: 'aufstehen', type: 'verb', conj: [g('Präsens', 'ich stehe auf', 'er/sie/es steht auf')] }),
  w({ word: 'leer', type: 'adj', conj: [g('Steigerung', 'leer', 'leerer', 'am leersten'), g('Gegenteil', 'voll')] }),
]
const index = formIndex(deck)
const find = (word: string, after: string[] = []) => findInDeck(index, word, after)?.word

describe('words of a conversation → deck cards', () => {
  it('finds a card from any of its forms', () => {
    expect(find('Hunde')).toBe('Hund')
    expect(find('Hunden')).toBe('Hund')
    expect(find('ging')).toBe('gehen')
    expect(find('gegangen')).toBe('gehen')
    expect(find('leersten')).toBe('leer')
    expect(find('leeren')).toBe('leer')
  })

  it('does not mistake auxiliaries or opposites for the word', () => {
    expect(find('bin')).toBeUndefined()
    expect(find('voll')).toBeUndefined()
    expect(find('Katze')).toBeUndefined()
  })

  it('prefers the separable verb when its particle comes later', () => {
    expect(find('stehe', ['um', 'sieben', 'auf'])).toBe('aufstehen')
    expect(find('stehe', ['hier'])).toBe('stehen')
  })

  it('keeps punctuation out of the words', () => {
    const t = tokenize('Hallo, wie geht’s?')
    expect(t.flatMap((k) => ('word' in k ? [k.word] : []))).toEqual(['Hallo', 'wie', 'geht’s'])
    expect(t[0]).toMatchObject({ word: 'Hallo', post: ',' })
  })
})
