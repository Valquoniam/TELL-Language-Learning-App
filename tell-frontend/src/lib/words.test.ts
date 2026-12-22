import { describe, expect, it } from 'vitest'
import { cardHint, needsForms } from './words'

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
