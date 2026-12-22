import type { Word } from './types'

/**
 * The deck, kept in the browser (IndexedDB) between visits: the app shows it at once and then only downloads what
 * changed since (GET /words/changes). Without IndexedDB (private mode, tests) every call quietly does nothing.
 */
export interface CachedDeck {
  words: Word[]
  /** Server time of the last sync, to pass as `since`. */
  syncedAt: number
}

const DB = 'tell'
const STORE = 'decks'

function open(): Promise<IDBDatabase | null> {
  if (typeof indexedDB === 'undefined') return Promise.resolve(null)
  return new Promise((resolve) => {
    try {
      const r = indexedDB.open(DB, 1)
      r.onupgradeneeded = () => r.result.createObjectStore(STORE)
      r.onsuccess = () => resolve(r.result)
      r.onerror = () => resolve(null)
    } catch {
      resolve(null)
    }
  })
}

async function run<T>(mode: IDBTransactionMode, fn: (s: IDBObjectStore) => IDBRequest<T>): Promise<T | null> {
  const db = await open()
  if (!db) return null
  return new Promise((resolve) => {
    try {
      const tx = db.transaction(STORE, mode)
      const req = fn(tx.objectStore(STORE))
      tx.oncomplete = () => (db.close(), resolve(req.result ?? null))
      tx.onerror = tx.onabort = () => (db.close(), resolve(null))
    } catch {
      db.close()
      resolve(null)
    }
  })
}

export const deckCache = {
  get: (key: string) => run<CachedDeck | undefined>('readonly', (s) => s.get(key)).then((v) => v ?? null),
  set: (key: string, deck: CachedDeck) => run('readwrite', (s) => s.put(deck, key)),
  /** On sign-out: nothing of the account stays on a shared computer. */
  clear: () => run('readwrite', (s) => s.clear()),
}

/** The cached deck with the entries that changed applied (new ones added, edited ones replaced). */
export function merge(words: Word[], changed: Word[]): Word[] {
  if (!changed.length) return words
  const byId = new Map(words.map((w) => [w.id, w]))
  for (const w of changed) byId.set(w.id, w)
  return [...byId.values()].sort((a, b) => a.word.localeCompare(b.word))
}
