import { describe, expect, it } from 'vitest'
import { wordDiff } from './diff'

const changed = (a: string, b: string) =>
  wordDiff(a, b)
    .filter((p) => p.changed)
    .map((p) => p.text)

describe('wordDiff', () => {
  it('marks the corrected words only', () => {
    expect(changed('ich habe meine bewerbung gesendet', 'Ich habe meine Bewerbung gesendet.')).toEqual([
      'Ich',
      'Bewerbung',
      'gesendet.',
    ])
  })
  it('marks added words, and nothing when the sentence is unchanged', () => {
    expect(changed('Ich gehe Schule', 'Ich gehe zur Schule')).toEqual(['zur'])
    expect(changed('Alles gut', 'Alles gut')).toEqual([])
  })
  it('keeps the spaces, so the parts join back into the sentence', () => {
    const s = 'Ich  habe es'
    expect(
      wordDiff('ich habe es', s)
        .map((p) => p.text)
        .join(''),
    ).toBe(s)
  })
})
