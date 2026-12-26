import { afterEach, describe, expect, it, vi } from 'vitest'
import { api } from './api'
import { prefetch, resetSentenceTranslations, sentencesOf } from './sentences'

afterEach(() => {
  resetSentenceTranslations()
  vi.restoreAllMocks()
})

describe('sentence translations', () => {
  it('asks for the sentences of the moment in one request, and never twice', async () => {
    const ask = vi.spyOn(api.ai, 'sentenceTranslations').mockImplementation(async (b) => ({
      target: b.ui,
      translations: Object.fromEntries(b.sentences.map((s) => [s, 'tr: ' + s])),
    }))
    await Promise.all([
      prefetch('de', 'fr', ['Der Hund schläft.', 'Ich bin müde.']),
      prefetch('de', 'fr', ['Ich bin müde.', '  ']),
    ])
    expect(ask).toHaveBeenCalledTimes(1)
    expect(ask.mock.calls[0][0].sentences).toEqual(['Der Hund schläft.', 'Ich bin müde.'])
    await prefetch('de', 'fr', ['Der Hund schläft.'])
    expect(ask).toHaveBeenCalledTimes(1) // already known
    await prefetch('de', 'it', ['Der Hund schläft.'])
    expect(ask).toHaveBeenCalledTimes(2) // another app language: another translation
  })

  it('a failed request leaves the cards without translation, not broken', async () => {
    const ask = vi.spyOn(api.ai, 'sentenceTranslations').mockRejectedValue(new Error('no AI'))
    await prefetch('sv', 'en', ['Jag är trött.'])
    await prefetch('sv', 'en', ['Jag är trött.'])
    expect(ask).toHaveBeenCalledTimes(1) // not asked again and again
  })

  it('reads one sentence per line', () => {
    expect(sentencesOf('Eins.\n\n Zwei. \n')).toEqual(['Eins.', ' Zwei. '])
  })
})
