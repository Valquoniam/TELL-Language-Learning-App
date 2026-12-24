import { describe, expect, it } from 'vitest'
import { cardHint, findWord, inDeck, missingMeanings, needsForms } from './words'
import type { Word } from './types'

const g = (name: string, ...forms: string[]) => ({ name, forms })

describe('flashcard front', () => {
  it('only asks for what the back shows', () => {
    expect(cardHint({ type: 'word', art: 'der', plural: 'Hunde', conj: null, pp: '' })).toBe('Article? Plural? ')
    expect(cardHint({ type: 'word', art: 'der', plural: '', conj: null, pp: '' })).toBe('Article? ')
    const leer = [g('Steigerung', 'leer', 'leerer', 'am leersten'), g('Mit Nomen', 'der leere'), g('Gegenteil', 'voll')]
    expect(cardHint({ type: 'adj', art: '', plural: '', conj: leer, pp: '' })).toBe('Comparative? Opposite? ')
    expect(cardHint({ type: 'adj', art: '', plural: '', conj: [g('Mit Nomen', 'der tote')], pp: '' })).toBe('')
    expect(cardHint({ type: 'adj', art: '', plural: '', conj: null, pp: '' })).toBe('Forms? ')
  })

  it('knows when a verb or adjective still needs its forms', () => {
    expect(needsForms({ type: 'adj', conj: null, pp: '' })).toBe(true)
    expect(needsForms({ type: 'adj', conj: [g('Gegenteil', 'voll')], pp: '' })).toBe(false)
    expect(needsForms({ type: 'verb', conj: [g('Präsens', 'ich gehe')], pp: '' })).toBe(true)
    expect(needsForms({ type: 'word', conj: null, pp: '' })).toBe(false)
  })
})

describe('missingMeanings', () => {
  it('lists the app languages without a meaning, never the entry’s own language', () => {
    expect(missingMeanings({ lang: 'de', en: 'dog', fr: 'chien', de: '', it: '' })).toEqual(['it'])
    expect(missingMeanings({ lang: 'es', en: 'house', fr: '', de: 'Haus', it: 'casa' })).toEqual(['fr'])
    expect(missingMeanings({ lang: 'fr', en: 'cat', fr: '', de: 'Katze', it: 'gatto' })).toEqual([])
  })
})

describe('inDeck', () => {
  const deck = [
    { word: 'Liebe', art: 'die' },
    { word: 'essen', art: '' },
    { word: 'den Faden  verlieren', art: '' },
  ]
  it('finds a word whatever its case and spacing, with the same article', () => {
    expect(inDeck(deck, 'liebe', 'die')).toBe(true)
    expect(inDeck(deck, 'Den Faden verlieren')).toBe(true)
  })
  it('tells apart the same spelling with another article or none', () => {
    expect(inDeck(deck, 'Essen', 'das')).toBe(false)
    expect(inDeck(deck, 'Herz', 'das')).toBe(false)
  })
})

describe('findWord', () => {
  const w = (word: string, more: Partial<Word> = {}) =>
    ({ id: word, word, art: '', plural: '', pp: '', conj: null, ...more }) as Word
  const deck = [
    w('Hund', { art: 'der', plural: 'Hunde' }),
    w('fahren', { pp: 'gefahren', conj: [g('Präsens', 'ich fahre', 'du fährst', 'er fährt')] }),
    w('sich freuen'),
    w('ins Gras beißen'),
  ]
  it('finds the entry a word of a sentence stands for', () => {
    expect(findWord(deck, 'hund')?.id).toBe('Hund')
    expect(findWord(deck, 'Hunde')?.id).toBe('Hund')
    expect(findWord(deck, 'fährt')?.id).toBe('fahren')
    expect(findWord(deck, 'gefahren')?.id).toBe('fahren')
    expect(findWord(deck, 'freuen')?.id).toBe('sich freuen')
  })
  it('finds nothing for a word the deck lacks, nor inside an idiom', () => {
    expect(findWord(deck, 'Katze')).toBeUndefined()
    expect(findWord(deck, 'Gras')).toBeUndefined()
    expect(findWord(deck, '')).toBeUndefined()
  })
  it('finds an adjective from a form with an ending', () => {
    const adj = [w('froh', { type: 'adj' }), w('nuovo', { type: 'adj' }), w('petit', { type: 'word' }), ...deck]
    expect(findWord(adj, 'frohe')?.id).toBe('froh')
    expect(findWord(adj, 'frohen')?.id).toBe('froh')
    expect(findWord(adj, 'nuova')?.id).toBe('nuovo')
    expect(findWord(adj, 'petites')?.id).toBe('petit')
    expect(findWord(adj, 'Hunden')?.id).toBeUndefined() // a noun with an article: only its plural counts
    expect(findWord(adj, 'frohlich')).toBeUndefined()
  })
})
