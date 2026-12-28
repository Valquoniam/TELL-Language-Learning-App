import type {
  AdminStats,
  AdminUser,
  FeedbackItem,
  GrammarSheet,
  AISettings,
  AITest,
  ProviderId,
  Settings,
  ChatReply,
  CheckResult,
  Entry,
  EntryType,
  ExamMark,
  ExamModule,
  ExamPart,
  ExamScore,
  ExamSpec,
  ExamWriting,
  Exercise,
  Lang,
  Lesson,
  LessonLevel,
  LessonSummary,
  Level,
  OptLevel,
  Leaderboard,
  Progress,
  Song,
  SongTranslation,
  Starter,
  ThemeQuiz,
  TranslateResult,
  Word,
  WordInput,
} from './types'
import type { UiLang } from './i18n'

const BASE = (import.meta.env.VITE_API_URL ?? '') + '/api'

export class ApiError extends Error {
  status: number
  code?: string
  /** The whole error body, e.g. the existing entry's id for a "duplicate". */
  data: Record<string, unknown>
  constructor(status: number, message: string, code?: string, data: Record<string, unknown> = {}) {
    super(message)
    this.status = status
    this.code = code
    this.data = data
  }
}

/** Called when the session has expired, so the app can show the sign-in screen. */
let onUnauthorized: () => void = () => {}
export function setUnauthorizedHandler(fn: () => void) {
  onUnauthorized = fn
}

export interface User {
  id: string
  email: string
  name: string
  picture: string
  /** The user's own language (en, fr, de, it); "" = not chosen yet. */
  ui_lang: string
  /** Sees the admin page. */
  isAdmin?: boolean
  /** The walkthrough version finished or skipped (0: never). */
  walkthrough?: number
}

/** The user's time zone, so the server counts progress per local day (a review at 23:30 counts for that evening). */
const TZ_HEADER: Record<string, string> = (() => {
  try {
    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone
    return tz ? { 'X-Timezone': tz } : ({} as Record<string, string>)
  } catch {
    return {}
  }
})()

/** Who wants to know about each request that worked ("POST", "/words"): the walkthrough sees what was done. */
const callListeners = new Set<(method: string, path: string) => void>()
export function onApiCall(f: (method: string, path: string) => void): () => void {
  callListeners.add(f)
  return () => callListeners.delete(f)
}

async function req<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  let r: Response
  try {
    r = await fetch(BASE + path, {
      credentials: 'include',
      method,
      headers: body === undefined ? TZ_HEADER : { ...TZ_HEADER, 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(0, 'Can’t reach the server')
  }
  if (r.status === 401 && !path.startsWith('/auth/')) onUnauthorized()
  if (!r.ok) {
    let d: { detail?: unknown; code?: string; [k: string]: unknown } = {}
    try {
      d = await r.json()
    } catch {
      /* not JSON */
    }
    const msg =
      typeof d.detail === 'string' ? d.detail : r.status === 422 ? 'Please check what you typed' : r.statusText
    throw new ApiError(r.status, msg, d.code, d)
  }
  const out = (r.status === 204 ? undefined : await r.json()) as T
  callListeners.forEach((f) => f(method, path.split('?')[0]))
  return out
}

/** A short message to show the learner for any error. */
export function errMsg(e: unknown): string {
  if (e instanceof ApiError) return e.message || 'Something went wrong'
  return 'Something went wrong'
}

const post = <T>(path: string, body: unknown = {}) => req<T>(path, 'POST', body)

// Answers that don't change during a session, shared by every caller (a failed request is forgotten, so it can be
// tried again).
const memo = new Map<string, Promise<unknown>>()
function once<T>(key: string, load: () => Promise<T>): Promise<T> {
  let p = memo.get(key) as Promise<T> | undefined
  if (!p) {
    p = load()
    memo.set(key, p)
    p.catch(() => memo.delete(key))
    if (memo.size > 500) memo.delete(memo.keys().next().value!)
  }
  return p
}

export const api = {
  auth: {
    config: () => req<{ googleClientId: string; authRequired: boolean }>('/auth/config'),
    me: () => req<User>('/auth/me'),
    google: (credential: string) => post<User>('/auth/google', { credential }),
    logout: () => post<void>('/auth/logout'),
    setLanguage: (uiLang: string) => req<User>('/auth/language', 'PUT', { uiLang }),
    /** The walkthrough was finished or skipped: it doesn't open by itself again, on any device. */
    setWalkthrough: (version: number) => req<User>('/auth/walkthrough', 'PUT', { version }),
  },
  words: {
    list: (lang: Lang) => req<Word[]>(`/words?lang=${lang}`),
    /** What changed since `since` (server ms; 0 = the whole deck), the deck's size now, and the next `since`. */
    changes: (lang: Lang, since: number) =>
      req<{ words: Word[]; count: number; now: number }>(`/words/changes?lang=${lang}&since=${since}`),
    create: (w: WordInput) => post<Word>('/words', w),
    /** PATCH: only the fields sent are changed. */
    update: (id: string, w: Partial<Omit<WordInput, 'lang'>>) => req<Word>(`/words/${id}`, 'PATCH', w),
    remove: (id: string) => req<void>(`/words/${id}`, 'DELETE'),
    review: (id: string, knew: boolean, firstIntervalMinutes: number) =>
      post<Word>(`/words/${id}/review`, { knew, first_interval_minutes: firstIntervalMinutes }),
    /** Conjugate a verb that has none yet; force: regenerate a verb's or adjective's forms (all tenses). */
    enrich: (id: string, force = false) => post<Word>(`/words/${id}/enrich${force ? '?force=true' : ''}`),
    /** Why the entry means what it means: by rule if possible, otherwise the AI. */
    explain: (id: string) => post<Word>(`/words/${id}/explain`),
    /** Fill in what the rules know for every entry missing it: conjugations, adjective forms, breakdowns (no AI). */
    completeMissing: (lang: Lang) => post<{ updated: number }>(`/words/complete-missing?lang=${lang}`),
    translateMissing: (lang: Lang) => post<{ words: Word[]; left: number }>('/words/translate-missing', { lang }),
  },
  levels: {
    /** The built-in list: fetched once per language and shared (the browser also caches it a day). */
    starters: (lang: Lang) => once(`starters:${lang}`, () => req<Starter[]>(`/levels/starters?lang=${lang}`)),
    // Each returns the entries actually added to the deck.
    addStarters: (lvl: Level, lang: Lang) => post<Word[]>(`/levels/${lvl}/starters`, { lang }),
    generateWords: (lvl: Level, lang: Lang) => post<Word[]>(`/levels/${lvl}/generate-words`, { lang }),
    generateIdioms: (lvl: Level, lang: Lang) => post<Word[]>(`/levels/${lvl}/generate-idioms`, { lang }),
  },
  ai: {
    autofill: (lang: Lang, text: string) => post<Entry>('/ai/autofill', { lang, text }),
    suggestWord: (lang: Lang, type: EntryType, lvl: OptLevel, avoid: string[]) =>
      post<Entry>('/ai/suggest-word', { lang, type, lvl, avoid }),
    suggestSentence: (b: {
      lang: Lang
      type: EntryType
      word: string
      art: string
      lvl: OptLevel
      en: string
      fr: string
      existing: string[]
    }) => post<{ sentence: string }>('/ai/suggest-sentence', b),
    sentenceTranslations: (b: { lang: Lang; ui: UiLang; sentences: string[] }) =>
      post<{ target: UiLang; translations: Record<string, string> }>('/ai/sentence-translations', b),
    checkSentence: (b: {
      lang: Lang
      type: EntryType
      word: string
      art: string
      lvl: OptLevel
      text: string
      en?: string
      fr?: string
    }) => post<CheckResult>('/ai/check-sentence', b).then((r) => ({ ...r, text: b.text })),
    exercise: (b: { lang: Lang; source: 'en' | 'fr' | 'de' | 'it'; lvl: OptLevel; theme: string; history: string[] }) =>
      post<Exercise>('/ai/exercise', b),
    checkExercise: (b: {
      lang: Lang
      source: 'en' | 'fr' | 'de' | 'it'
      lvl: OptLevel
      src: string
      reference: string
      text: string
    }) => post<CheckResult>('/ai/exercise/check', b).then((r) => ({ ...r, text: b.text })),
    translate: (lang: Lang, text: string, ui: string) => post<TranslateResult>('/ai/translate', { lang, text, ui }),
    /** Remembered for the session: tapping the same word of the same line again costs no AI call. */
    lookup: (lang: Lang, word: string, line: string) =>
      once(`lookup:${lang}:${word.toLowerCase()}:${line}`, () => post<Entry>('/ai/lookup', { lang, word, line })),
    /** The talking buddy's next message (it opens the conversation when there are no messages yet). */
    chat: (b: { lang: Lang; lvl: Level; topic: string; messages: { role: 'me' | 'buddy'; text: string }[] }) =>
      post<ChatReply>('/ai/chat', b),
  },
  lessons: {
    /** The lessons of a language, with their titles and summaries in the learner's language. */
    list: (lang: Lang, ui: string) =>
      once(`lessons:${lang}:${ui}`, () => req<LessonSummary[]>(`/lessons?lang=${lang}&ui=${ui}`)),
    get: (lang: Lang, id: number) => once(`lesson:${lang}:${id}`, () => req<Lesson>(`/lessons/${lang}/${id}`)),
    /** The lesson with its explanations and questions in the learner's language (the AI translates it once). */
    inMyLanguage: (lang: Lang, id: number, ui: string) =>
      once(`lesson:${lang}:${id}:${ui}`, () => post<Lesson>('/lessons/in-my-language', { lang, id, ui })),
    themeQuiz: (b: { lang: Lang; lvl: LessonLevel; theme: string; ui: string }) => post<ThemeQuiz>('/lessons/quiz', b),
    checkWriting: (b: { lang: Lang; lvl: LessonLevel; task: string; text: string; ui: string }) =>
      post<CheckResult>('/lessons/check-writing', b).then((r) => ({ ...r, text: b.text })),
    /** A final test's grade (out of 20): kept on the server; the first pass validates the lesson and earns its XP. */
    result: (lang: Lang, id: number, grade: number) =>
      post<{ best: number; passed: boolean; xp: number }>(`/lessons/${lang}/${id}/result`, { grade }),
  },
  grammar: {
    /** Every sheet of a language, with its title and summary in the learner's language. */
    list: (lang: Lang, ui: string) =>
      once(`grammar:${lang}:${ui}`, () => req<GrammarSheet[]>(`/grammar?lang=${lang}&ui=${ui}`)),
    /** A sheet with its explanations and table headings in the learner's language (the AI translates it once). */
    inMyLanguage: (lang: Lang, id: number, ui: string) =>
      once(`grammar:${lang}:${id}:${ui}`, () => post<GrammarSheet>('/grammar/in-my-language', { lang, id, ui })),
  },
  feedback: {
    send: (b: { text: string; page: string; lang: Lang }) => post<{ ok: boolean }>('/feedback', b),
  },
  admin: {
    stats: () => req<AdminStats>('/admin/stats'),
    users: () => req<AdminUser[]>('/admin/users'),
    setAdmin: (id: string, admin: boolean) => req<void>(`/admin/users/${id}/admin`, 'PUT', { admin }),
    feedback: () => req<FeedbackItem[]>('/admin/feedback'),
    setDone: (id: string, done: boolean) => req<void>(`/admin/feedback/${id}`, 'PATCH', { done }),
    removeFeedback: (id: string) => req<void>(`/admin/feedback/${id}`, 'DELETE'),
  },
  songs: {
    list: (lang: Lang) => req<Song[]>(`/songs?lang=${lang}`),
    create: (s: Omit<Song, 'id'>) => post<Song>('/songs', s),
    update: (id: string, s: Partial<Pick<Song, 'title' | 'artist' | 'text'>>) => req<Song>(`/songs/${id}`, 'PATCH', s),
    remove: (id: string) => req<void>(`/songs/${id}`, 'DELETE'),
    keyVocab: (id: string) => post<Entry[]>(`/songs/${id}/key-vocab`),
    translate: (id: string, ui: UiLang) => post<SongTranslation>(`/songs/${id}/translate`, { ui }),
  },
  exams: {
    spec: () => req<ExamSpec>('/exams/spec'),
    part: <T extends ExamPart | ExamWriting>(level: Level, module: ExamModule, index: number) =>
      post<T>('/exams/part', { level, module, index }),
    mark: (level: Level, tasks: string[], answers: string[]) =>
      post<ExamMark>('/exams/mark', { level, tasks, answers }),
    scores: () => req<ExamScore[]>('/exams/scores'),
    recordScore: (level: Level, module: ExamModule, score: number) =>
      req<ExamScore>(`/exams/scores/${level}/${encodeURIComponent(module)}`, 'PUT', { score }),
  },
  /** Streak, today's numbers and the last `days` days (days=0: only streak + today, for the header badge). */
  progress: (days = 140) => req<Progress>(`/progress?days=${days}`),
  leaderboard: {
    get: (period: 'week' | 'all') => req<Leaderboard>(`/leaderboard?period=${period}`),
    /** Leave the leaderboard (hidden) or come back to it: the XP counts either way. */
    setHidden: (hidden: boolean) => req<{ hidden: boolean }>('/leaderboard/visibility', 'PUT', { hidden }),
  },
  settings: {
    get: () => req<Settings>('/settings'),
    /** provider '' and model '' fall back to the server defaults. */
    chooseAI: (provider: ProviderId | '', model: string) => req<AISettings>('/settings/ai', 'PUT', { provider, model }),
    /** Save the user's own key / address for a provider: undefined = unchanged, '' = remove. Stored encrypted. */
    saveKeys: (provider: ProviderId, b: { apiKey?: string; url?: string }) =>
      req<AISettings>('/settings/ai/keys', 'PUT', { provider, ...b }),
    /** Without a provider, tests the saved choice. */
    testAI: (provider: ProviderId | '' = '', model = '') => post<AITest>('/settings/ai/test', { provider, model }),
  },
}
