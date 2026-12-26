import { describe, expect, it } from 'vitest'
import { scale } from './chart'

describe('scale', () => {
  it('counts in whole steps, the top a step at or above the most', () => {
    expect(scale(0)).toEqual({ top: 1, ticks: [0, 1] })
    expect(scale(2)).toEqual({ top: 2, ticks: [0, 1, 2] })
    expect(scale(7)).toEqual({ top: 8, ticks: [0, 2, 4, 6, 8] })
    expect(scale(23)).toEqual({ top: 30, ticks: [0, 10, 20, 30] })
  })
})
