import { describe, expect, it } from 'vitest'
import { hasCyrillic, translit } from './translit'

describe('translit', () => {
  it('reads Russian in Latin letters', () => {
    expect(translit('Привет')).toBe('Privet')
    expect(translit('борщ')).toBe('borshch')
    expect(translit('Как тебя зовут?')).toBe('Kak tebya zovut?')
    expect(translit('день')).toBe('den')
    expect(translit('Ёлка')).toBe('Yolka')
  })
  it('knows Cyrillic when it sees it', () => {
    expect(hasCyrillic('дом')).toBe(true)
    expect(hasCyrillic('Haus')).toBe(false)
  })
})
