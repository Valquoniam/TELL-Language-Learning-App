import type { DayStats } from './types'

/** Everything done that day, one number: what colours its calendar square and lights the streak flame. */
export const activity = (d: DayStats) => d.reviews + d.added + d.written + d.talked + d.practiced
