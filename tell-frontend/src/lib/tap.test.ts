import { describe, expect, it } from 'vitest'
import { tapPieces } from './tap'

/** The pieces that can be tapped, as "text→word". */
const taps = (text: string, lang: string) =>
  tapPieces(text, lang)
    .filter((p) => p.pick)
    .map((p) => `${p.text.trim()}→${p.pick}`)

describe('tapPieces', () => {
  it('puts an article with its noun, which is what gets looked up', () => {
    expect(taps('Das Geschäft ist vorübergehend geschlossen.', 'de')).toEqual([
      'Das Geschäft→Geschäft',
      'ist→ist',
      'vorübergehend→vorübergehend',
      'geschlossen.→geschlossen',
    ])
    expect(taps('Das Buch liegt auf dem Tisch.', 'de')).toContain('dem Tisch.→Tisch')
    expect(taps('Ich wohne im alten Haus', 'de')).toContain('im alten Haus→Haus')
  })
  it('leaves a German article alone when no noun follows: das is then a pronoun', () => {
    expect(taps('Das ist gut', 'de')).toEqual(['Das→Das', 'ist→ist', 'gut→gut'])
    expect(taps('Atmen Sie tief ein.', 'de')).toEqual(['Atmen→Atmen', 'Sie→Sie', 'tief→tief', 'ein.→ein'])
  })
  it('in French and Italian, takes the noun out of an elided article, and tells an object pronoun from an article', () => {
    expect(taps('J’aime l’homme', 'fr')).toEqual(['J’aime→aime', 'l’homme→homme'])
    expect(taps('Je le vois dans la rue', 'fr')).toEqual(['Je→Je', 'le→le', 'vois→vois', 'dans→dans', 'la rue→rue'])
    expect(taps('Il mio amico', 'it')).toEqual(['Il mio amico→amico'])
  })
})
