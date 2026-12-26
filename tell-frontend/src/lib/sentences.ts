/** Example sentences translated into the app's language, shown under them on the cards.
 *
 * The cards on screen ask for their sentences; the asks of a moment go to the server in one request, and the answers
 * are kept for the session. The server keeps them for everyone (services/sentences.py), so most come back at once. */
import { useEffect, useState } from 'react'
import { api } from './api'
import type { UiLang } from './i18n'
import type { Lang } from './types'

type Key = string // `${lang}|${ui}|${sentence}`
const done = new Map<Key, string>() // '' = none could be made (not asked again this session)
const waiting = new Map<Key, Promise<void>>()
let queue: { lang: Lang; ui: UiLang; text: string; resolve: () => void }[] = []
let timer: ReturnType<typeof setTimeout> | null = null

const keyOf = (lang: Lang, ui: UiLang, text: string): Key => `${lang}|${ui}|${text}`

async function flush() {
  timer = null
  const batch = queue
  queue = []
  // One request per (language, app language), up to 100 sentences each
  const groups = new Map<string, typeof batch>()
  for (const q of batch) groups.set(q.lang + '|' + q.ui, [...(groups.get(q.lang + '|' + q.ui) ?? []), q])
  for (const items of groups.values()) {
    for (let i = 0; i < items.length; i += 100) {
      const part = items.slice(i, i + 100)
      const { lang, ui } = part[0]
      let got: Record<string, string> = {}
      try {
        got = (await api.ai.sentenceTranslations({ lang, ui, sentences: part.map((p) => p.text) })).translations
      } catch {
        // No AI, or it failed: the cards just show no translation
      }
      for (const p of part) {
        done.set(keyOf(lang, ui, p.text), got[p.text] ?? '')
        waiting.delete(keyOf(lang, ui, p.text))
        p.resolve()
      }
    }
  }
}

/** Ask for these sentences' translations (they arrive with the next batch). */
export function prefetch(lang: Lang, ui: UiLang, texts: string[]): Promise<void> {
  const asked: Promise<void>[] = []
  for (const text of texts) {
    if (!text.trim()) continue
    const k = keyOf(lang, ui, text)
    if (done.has(k)) continue
    let p = waiting.get(k)
    if (!p) {
      p = new Promise<void>((resolve) => queue.push({ lang, ui, text, resolve }))
      waiting.set(k, p)
      timer ??= setTimeout(flush, 40)
    }
    asked.push(p)
  }
  return Promise.all(asked).then(() => undefined)
}

/** The translation of one sentence: undefined while it comes, '' when there is none. */
export function useSentenceTranslation(lang: Lang, ui: UiLang, text: string): string | undefined {
  const k = keyOf(lang, ui, text)
  const [, setTick] = useState(0)
  useEffect(() => {
    let live = true
    if (!done.has(k)) prefetch(lang, ui, [text]).then(() => live && setTick((n) => n + 1))
    return () => {
      live = false
    }
  }, [k, lang, ui, text])
  return text.trim() ? done.get(k) : ''
}

/** The sentences of an entry (one per line). */
export const sentencesOf = (sents: string) => sents.split('\n').filter((s) => s.trim())

/** For tests: forget what was fetched. */
export function resetSentenceTranslations() {
  done.clear()
  waiting.clear()
  queue = []
}
