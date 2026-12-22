// @vitest-environment jsdom
import { describe, expect, it } from 'vitest'
import { judge, lessonScores, normalize, saveScore, shuffled } from './lessons'

describe('lessons', () => {
  it('accepts a translation whatever the case, punctuation and ё', () => {
    expect(normalize('  Ёлка — Красивая! ')).toBe('елка красивая')
    expect(judge('меня зовут анна', ['Меня зовут Анна.'])).toBe('ok')
    expect(judge('Hi', ['Hallo!', 'Hi!'])).toBe('ok')
    expect(judge('Tengo frio', ['Tengo frío.'])).toBe('accents')
    expect(judge('Tengo calor', ['Tengo frío.'])).toBe('no')
    expect(judge('', ['x'])).toBe('no')
  })
  it('shuffles the same way each time, keeping every option', () => {
    const a = shuffled(['a', 'b', 'c', 'd'], 'q1')
    expect(shuffled(['a', 'b', 'c', 'd'], 'q1')).toEqual(a)
    expect(a.map((x) => x.item).sort()).toEqual(['a', 'b', 'c', 'd'])
    expect(a.every((x) => ['a', 'b', 'c', 'd'][x.index] === x.item)).toBe(true)
  })
  it('keeps the best score of each lesson', () => {
    saveScore('ru', 3, 80)
    saveScore('ru', 3, 40)
    expect(lessonScores('ru')[3]).toBe(80)
    expect(lessonScores('de')[3]).toBeUndefined()
  })
})
