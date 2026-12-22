/** Helpers of the Lessons tab: checking a typed translation, shuffling quiz options, and lesson progress. */
import { store } from './lang'
import type { Lang } from './types'

/** Lower case, no punctuation, single spaces; ё counts as е (Russian prints it without dots most of the time). */
export function normalize(s: string): string {
  return s
    .normalize('NFC')
    .toLowerCase()
    .replace(/ё/g, 'е')
    .replace(/[.,!?;:«»"“”„‘’'¿¡…()\-–—]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
}

const bare = (s: string) => normalize(s).normalize('NFD').replace(/\p{M}/gu, '')

/** How a typed answer compares with the accepted ones: right, right but for accents, or wrong. */
export function judge(text: string, answers: string[]): 'ok' | 'accents' | 'no' {
  const n = normalize(text)
  if (!n) return 'no'
  if (answers.some((a) => normalize(a) === n)) return 'ok'
  if (answers.some((a) => bare(a) === bare(text))) return 'accents'
  return 'no'
}

/** The options in an order that is random but the same at each render (seeded by the question). */
export function shuffled<T>(items: T[], seed: string): { item: T; index: number }[] {
  let h = 2166136261
  for (const c of seed) h = Math.imul(h ^ c.charCodeAt(0), 16777619)
  const out = items.map((item, index) => ({ item, index }))
  for (let i = out.length - 1; i > 0; i--) {
    h = Math.imul(h ^ (h >>> 15), 2246822507) >>> 0
    const j = h % (i + 1)
    ;[out[i], out[j]] = [out[j], out[i]]
  }
  return out
}

/** Best quiz score (0–100) of each lesson finished, on this device: {lessonId: score}. */
const KEY = (lang: Lang) => `tell-lessons:${lang}`

export function lessonScores(lang: Lang): Record<number, number> {
  try {
    const v = JSON.parse(store.get(KEY(lang)) ?? '{}')
    return v && typeof v === 'object' ? v : {}
  } catch {
    return {}
  }
}

export function saveScore(lang: Lang, id: number, score: number): Record<number, number> {
  const all = lessonScores(lang)
  all[id] = Math.max(all[id] ?? 0, score)
  store.set(KEY(lang), JSON.stringify(all))
  return all
}
