import { googleLogout } from '@react-oauth/google'
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react'
import { api, ApiError, errMsg, setUnauthorizedHandler, type User } from './api'
import { deckCache, merge } from './deckCache'
import { setUiLang as applyUiLang, uiLang as currentUiLang, t, type UiLang } from './i18n'
import { LANGS, store } from './lang'
import type { Lang, Word } from './types'
import { missingMeanings } from './words'

export type Auth =
  | { status: 'loading'; message?: string }
  | { status: 'offline'; message: string }
  | { status: 'signedOut'; clientId: string; error?: string }
  | { status: 'signedIn'; user: User; authRequired: boolean }

interface AppState {
  auth: Auth
  signIn: (googleCredential: string) => Promise<void>
  signOut: () => Promise<void>
  lang: Lang
  setLang: (l: Lang) => void
  /** The user's own language: the app's menus and the translation shown on cards. */
  uiLang: UiLang
  setUiLang: (l: UiLang) => void
  /** The deck for the current language. */
  words: Word[]
  ready: boolean
  refresh: () => Promise<void>
  /** Insert or replace a word in the local list after the server saved it. */
  upsert: (w: Word) => void
  /** Same for many at once (one re-render). */
  upsertMany: (ws: Word[]) => void
  drop: (id: string) => void
  toast: (msg: string) => void
  toastMsg: string
}

const Ctx = createContext<AppState | null>(null)

function initialLang(): Lang {
  const s = store.get('wzl')
  return s && s in LANGS ? (s as Lang) : 'de'
}

export function AppProvider({ children }: { children: ReactNode }) {
  const [auth, setAuth] = useState<Auth>({ status: 'loading' })
  const clientId = useRef('')
  const [lang, setLangState] = useState<Lang>(initialLang)
  const [uiLang, setUiLangState] = useState<UiLang>(currentUiLang)
  const [words, setWords] = useState<Word[]>([])
  const [ready, setReady] = useState(false)
  const [toastMsg, setToastMsg] = useState('')
  const timer = useRef<number | undefined>(undefined)

  const toast = useCallback((msg: string) => {
    setToastMsg(msg)
    clearTimeout(timer.current)
    timer.current = window.setTimeout(() => setToastMsg(''), 2600)
  }, [])

  // Who is signed in? (When the server has no Google client id, everyone is the local user.)
  useEffect(() => {
    setUnauthorizedHandler(() =>
      setAuth({ status: 'signedOut', clientId: clientId.current, error: 'Please sign in again' }),
    )
    let cancelled = false
    ;(async () => {
      try {
        // The dev servers start together and Vite is ready seconds before the backend: keep asking for ~20 s
        // (proxy errors are 5xx, a stopped server is a network error) before showing "Can't reach the server".
        let cfg: Awaited<ReturnType<typeof api.auth.config>> | undefined
        for (let attempt = 1; !cfg; attempt++) {
          try {
            cfg = await api.auth.config()
          } catch (e) {
            const retryable = !(e instanceof ApiError) || e.status >= 500
            if (!retryable || attempt >= 20 || cancelled) throw e
            if (attempt === 2) setAuth({ status: 'loading', message: 'Waiting for the server…' })
            await new Promise((r) => setTimeout(r, 1000))
          }
        }
        if (cancelled) return
        clientId.current = cfg.googleClientId
        try {
          setAuth({ status: 'signedIn', user: await api.auth.me(), authRequired: cfg.authRequired })
        } catch (e) {
          if (e instanceof ApiError && e.status === 401) setAuth({ status: 'signedOut', clientId: cfg.googleClientId })
          else throw e
        }
      } catch (e) {
        if (!cancelled) setAuth({ status: 'offline', message: errMsg(e) })
      }
    })()
    return () => {
      cancelled = true
    }
  }, [])

  const signIn = useCallback(async (credential: string) => {
    try {
      const user = await api.auth.google(credential)
      setAuth({ status: 'signedIn', user, authRequired: true })
    } catch (e) {
      setAuth({ status: 'signedOut', clientId: clientId.current, error: errMsg(e) })
    }
  }, [])

  const signOut = useCallback(async () => {
    try {
      await api.auth.logout()
    } finally {
      // Google must not sign the same account straight back in: the next visit shows its account chooser
      try {
        googleLogout()
      } catch {
        /* Google's script not loaded (sign-in off) */
      }
      setWords([])
      synced.current = null
      deckCache.clear()
      setAuth({ status: 'signedOut', clientId: clientId.current })
    }
  }, [])

  const setUiLang = useCallback((l: UiLang) => {
    setUiLangState(applyUiLang(l))
    api.auth.setLanguage(l).catch(() => {}) // kept on this device anyway; the account follows next time
  }, [])

  // Signed in: the account's language wins (chosen on another device, or Google's); a new account gets the one
  // detected from the browser.
  const accountLang = auth.status === 'signedIn' ? auth.user.ui_lang : undefined
  useEffect(() => {
    if (accountLang === undefined) return
    if (accountLang) setUiLangState(applyUiLang(accountLang))
    else api.auth.setLanguage(currentUiLang()).catch(() => {})
  }, [accountLang])

  const setLang = useCallback((l: Lang) => {
    store.set('wzl', l)
    setLangState(l)
  }, [])

  const signedIn = auth.status === 'signedIn'
  const userId = signedIn ? auth.user.id : null

  // Server time of the last sync of this deck (null until the first one): local edits keep it, so the next
  // sync sends them back once, which is harmless.
  const synced = useRef<{ key: string; at: number } | null>(null)
  const cacheKey = userId ? `${userId}:${lang}` : ''

  /** Load the deck: from the browser cache at once, then only what changed on the server since. */
  const sync = useCallback(
    async (full = false) => {
      if (!userId) return
      const key = `${userId}:${lang}`
      try {
        const cached = full ? null : await deckCache.get(key)
        if (cached) {
          setWords(cached.words)
          setReady(true)
          const ch = await api.words.changes(lang, cached.syncedAt)
          const merged = merge(cached.words, ch.words)
          // Fewer here than on the server, or more: something was deleted or added elsewhere → reload in full
          if (merged.length === ch.count) {
            synced.current = { key, at: ch.now }
            setWords(merged)
            deckCache.set(key, { words: merged, syncedAt: ch.now })
            return
          }
        }
        const all = await api.words.changes(lang, 0)
        synced.current = { key, at: all.now }
        setWords(all.words)
        deckCache.set(key, { words: all.words, syncedAt: all.now })
      } catch (e) {
        toast(t('Couldn’t load your words:') + ' ' + errMsg(e))
      }
      setReady(true)
    },
    [lang, toast, userId],
  )
  const refresh = useCallback(() => sync(), [sync])

  useEffect(() => {
    setReady(false)
    setWords([])
    synced.current = null
    sync()
  }, [sync])

  // Keep the cache up to date with local edits (a second after the last one)
  useEffect(() => {
    const s = synced.current
    if (!s || s.key !== cacheKey) return
    const t = setTimeout(() => deckCache.set(s.key, { words, syncedAt: s.at }), 1000)
    return () => clearTimeout(t)
  }, [words, cacheKey])

  // Every entry gets its meaning in the four app languages: the starters have theirs (the server fills them in on
  // load); the others (your own, older AI ones) are translated by the AI here, in the background, a few seconds
  // after the deck changes. Silent: without an AI it simply tries again on the next change.
  const untranslated = words.filter((w) => (w.en || w.fr) && missingMeanings(w).length).length
  const tried = useRef('')
  useEffect(() => {
    const key = `${cacheKey}:${untranslated}`
    if (!ready || !untranslated || tried.current === key) return
    const timer = setTimeout(async () => {
      tried.current = key
      try {
        for (let round = 0, left = untranslated; left > 0 && round < 20; round++) {
          const r = await api.words.translateMissing(lang)
          if (r.words.length) setWords((ws) => merge(ws, r.words))
          if (!r.words.length || r.left >= left) break
          left = r.left
        }
      } catch {
        // no AI set up, or it failed: the meanings stay as they are
      }
    }, 3000)
    return () => clearTimeout(timer)
  }, [ready, untranslated, cacheKey, lang])

  const upsertMany = useCallback((changed: Word[]) => {
    if (changed.length) setWords((ws) => merge(ws, changed))
  }, [])
  const upsert = useCallback(
    (w: Word) =>
      setWords((ws) => (ws.some((x) => x.id === w.id) ? ws.map((x) => (x.id === w.id ? w : x)) : [...ws, w])),
    [],
  )
  const drop = useCallback((id: string) => setWords((ws) => ws.filter((x) => x.id !== id)), [])

  return (
    <Ctx.Provider
      value={{
        auth,
        signIn,
        signOut,
        lang,
        setLang,
        uiLang,
        setUiLang,
        words,
        ready,
        refresh,
        upsert,
        upsertMany,
        drop,
        toast,
        toastMsg,
      }}
    >
      {children}
    </Ctx.Provider>
  )
}

export function useApp(): AppState {
  const c = useContext(Ctx)
  if (!c) throw new Error('useApp must be used inside AppProvider')
  return c
}

/** Run an async action with a busy flag; errors become a toast. */
export function useAction() {
  const { toast } = useApp()
  const [busy, setBusy] = useState(false)
  const run = useCallback(
    async <T,>(fn: () => Promise<T>): Promise<T | undefined> => {
      setBusy(true)
      try {
        return await fn()
      } catch (e) {
        toast(errMsg(e))
        return undefined
      } finally {
        setBusy(false)
      }
    },
    [toast],
  )
  return [busy, run] as const
}
