import { describe, expect, it } from 'vitest'
import { markDiff, onlyDetails } from './diff'

const marked = (a: string, b: string, kind: 'detail' | 'fix') =>
  markDiff(a, b)
    .filter((p) => p.kind === kind)
    .map((p) => p.text)

describe('markDiff', () => {
  it('tells real fixes from capitals and punctuation', () => {
    const [a, b] = ['ich habe ein hund gesehen', 'Ich habe einen Hund gesehen.']
    expect(marked(a, b, 'fix')).toEqual(['einen'])
    expect(marked(a, b, 'detail')).toEqual(['Ich', 'Hund', 'gesehen.'])
  })
  it('marks added words, and nothing when the sentence is unchanged', () => {
    expect(marked('Ich gehe Schule', 'Ich gehe zur Schule', 'fix')).toEqual(['zur'])
    expect(markDiff('Alles gut', 'Alles gut').every((p) => p.kind === 'same')).toBe(true)
  })
  it('works for any alphabet', () => {
    expect(marked('меня зовут анна', 'Меня зовут Анна.', 'detail')).toEqual(['Меня', 'Анна.'])
    expect(marked('Ich bin mude', 'Ich bin müde.', 'fix')).toEqual(['müde.'])
  })
  it('keeps the spaces, so the parts join back into the sentence', () => {
    const s = 'Ich  habe es'
    expect(
      markDiff('ich habe es', s)
        .map((p) => p.text)
        .join(''),
    ).toBe(s)
  })
})

describe('onlyDetails', () => {
  it('is true for the same words with other capitals or punctuation', () => {
    expect(onlyDetails('ich habe einen hund', 'Ich habe einen Hund.')).toBe(true)
    expect(onlyDetails("wie geht's", "Wie geht's?")).toBe(true)
  })
  it('is false when a word changed, was added or removed', () => {
    expect(onlyDetails('Ich habe ein Hund', 'Ich habe einen Hund')).toBe(false)
    expect(onlyDetails('Ich bin bin müde', 'Ich bin müde')).toBe(false)
    expect(onlyDetails('', 'Hallo.')).toBe(false)
  })
})
