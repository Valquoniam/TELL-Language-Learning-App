import { describe, expect, it } from 'vitest'
import { deckCache, merge } from './deckCache'
import type { Word } from './types'

const w = (id: string, word: string, box = 0) => ({ id, word, box }) as Word

describe('deck sync', () => {
  it('applies only what changed: new entries added in order, edited ones replaced', () => {
    const cached = [w('1', 'Apfel'), w('2', 'Hund')]
    const merged = merge(cached, [w('2', 'Hund', 3), w('3', 'Baum')])
    expect(merged.map((x) => x.word)).toEqual(['Apfel', 'Baum', 'Hund'])
    expect(merged.find((x) => x.id === '2')?.box).toBe(3)
    expect(merge(cached, [])).toBe(cached) // nothing changed: same list, no re-render
  })

  it('does nothing without IndexedDB', async () => {
    expect(await deckCache.get('u:de')).toBeNull()
  })
})
