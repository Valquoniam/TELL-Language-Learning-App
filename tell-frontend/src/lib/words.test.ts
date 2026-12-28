import { describe, expect, it } from 'vitest'
import { cardHint, cardOrder, findWord, isOpposite, oppositeWords, inDeck, missingMeanings, needsForms } from './words'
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
  it('takes a pronoun or a separable particle of a form for what it is, not for the verb', () => {
    const verbs = [
      w('ändern', { lang: 'de', conj: [g('Imperativ', 'ändere!', 'ändert!', 'ändern Sie!')] }),
      w('einfallen', { lang: 'de', conj: [g('Präsens', 'mir fällt ein', 'es fällt ein')] }),
      w('sich waschen', { lang: 'de', conj: [g('Präsens', 'ich wasche mich', 'du wäschst dich')] }),
      w('ser', { lang: 'es', conj: [g('Presente', 'yo soy', 'él es')] }),
      w('hablar', { lang: 'es', conj: [g('Presente', 'yo hablo', 'él habla')] }),
    ]
    expect(findWord(verbs, 'Sie')).toBeUndefined()
    expect(findWord(verbs, 'ein')).toBeUndefined()
    expect(findWord(verbs, 'mich')).toBeUndefined()
    expect(findWord(verbs, 'ändern')?.id).toBe('ändern')
    expect(findWord(verbs, 'fällt')?.id).toBe('einfallen')
    expect(findWord(verbs, 'wasche')?.id).toBe('sich waschen')
    expect(findWord(verbs, 'es')?.id).toBe('ser') // in Spanish, es is a verb
    expect(findWord(verbs, 'habla')?.id).toBe('hablar')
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

describe('the order cards come in', () => {
  const card = (id: string, lvl: string, box = 0, due = 0, created_at = 0) =>
    ({ id, lvl, box, due, created_at }) as Word
  // A deck filled level by level: every A1 word added before the A2s, all due at once
  const deck = [
    ...Array.from({ length: 30 }, (_, i) => card('a1-' + i, 'A1', 0, 0, i)),
    ...Array.from({ length: 30 }, (_, i) => card('b2-' + i, 'B2', 0, 0, 100 + i)),
  ]

  it('lowest box first, then the most overdue', () => {
    const order = cardOrder([card('x', 'B2', 1, 0), card('y', 'A1', 0, 50), card('z', 'C1', 0, 10)], 1)
    expect(order.map((w) => w.id)).toEqual(['z', 'y', 'x'])
  })

  it('shuffles cards due together instead of starting with the oldest, the same way for one seed', () => {
    const firsts = new Set(Array.from({ length: 20 }, (_, s) => cardOrder(deck, s)[0].lvl))
    expect(firsts).toEqual(new Set(['A1', 'B2']))
    const tenB2 = (s: number) =>
      cardOrder(deck, s)
        .slice(0, 10)
        .filter((w) => w.lvl === 'B2').length
    expect(tenB2(7)).toBeGreaterThan(0)
    expect(cardOrder(deck, 7).map((w) => w.id)).toEqual(cardOrder(deck, 7).map((w) => w.id))
  })
})

describe('an adjective’s opposite', () => {
  it('is found under its name in every language taught', () => {
    for (const n of [
      'Gegenteil',
      'Kinyume',
      'Contrario',
      'Opuesto',
      'Opposto',
      'Oposto',
      'Motsats',
      'Tegendeel',
      'Contraire',
      'Противоположность',
    ])
      expect(isOpposite(n)).toBe(true)
    for (const n of ['Steigerung', 'Mit Nomen', 'Comparativo', 'Upatanisho']) expect(isOpposite(n)).toBe(false)
  })

  it('splits a list of opposites into words, a phrase staying whole', () => {
    expect(oppositeWords('leer, hohl')).toEqual(['leer', 'hohl'])
    expect(oppositeWords('hässlich / unschön')).toEqual(['hässlich', 'unschön'])
    expect(oppositeWords('nicht gut')).toEqual(['nicht gut'])
  })
})

describe('a word that is the opposite of a deck adjective', () => {
  const voll = {
    id: 'v',
    word: 'voll',
    art: '',
    plural: '',
    pp: '',
    type: 'adj',
    conj: [
      { name: 'Steigerung', forms: ['voll', 'voller', 'am vollsten'] },
      { name: 'Gegenteil', forms: ['leer'] },
    ],
  } as unknown as Word

  it('is not taken for a form of that adjective', () => {
    expect(findWord([voll], 'leer')).toBeUndefined()
    expect(findWord([voll], 'voller')?.word).toBe('voll') // its real forms still are
  })
})
