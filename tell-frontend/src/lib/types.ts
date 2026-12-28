export type Lang = 'de' | 'es' | 'it' | 'pt' | 'sv' | 'nl' | 'fr' | 'ru' | 'sw'
export type EntryType = 'word' | 'verb' | 'adj' | 'idiom' | 'pattern'
export type Level = 'A1' | 'A2' | 'B1' | 'B2' | 'C1'
export type OptLevel = Level | ''

export interface Tense {
  name: string
  forms: string[]
}

/** A saved flashcard entry. */
export interface Word {
  id: string
  lang: Lang
  type: EntryType
  art: string
  lvl: OptLevel
  word: string
  plural: string
  en: string
  fr: string
  /** German and Italian translations, for learners who speak those ("" = none yet: English is shown). */
  de?: string
  it?: string
  note: string
  /** Why it means what it means: "ab (off, away) + holen (to fetch) → to pick up" */
  why: string
  sents: string
  conj: Tense[] | null
  pp: string
  aux: string
  box: number
  due: number
  created_at: number
}

/** What the learner can send. A verb's pp, aux and conj are optional: typed in by hand, they win over generated ones. */
export type WordInput = Pick<
  Word,
  'lang' | 'type' | 'art' | 'lvl' | 'word' | 'plural' | 'en' | 'fr' | 'de' | 'it' | 'note' | 'sents'
> &
  Partial<Pick<Word, 'why'>> &
  Partial<Pick<Word, 'pp' | 'aux' | 'conj'>>

/** An entry proposed by the AI (not saved yet). */
export interface Entry {
  type: EntryType
  word: string
  art: string
  plural: string
  lvl: OptLevel
  en: string
  fr: string
  de?: string
  it?: string
  note: string
  why?: string
  sentences: string[]
}

export interface Starter {
  lvl: Level
  type: EntryType
  art: string
  word: string
  plural: string
  en: string
  fr: string
  de?: string
  it?: string
  note: string
  sents: string
}

export interface CheckResult {
  /** A more natural sentence with the asked word, when theirs could be better (empty otherwise) */
  better?: string
  ok: boolean
  /** The correct way to say it (= their text when ok) */
  corrected: string
  /** Why: the mistakes explained, or praise */
  en: string
  fr: string
  /** What their text, exactly as written, means */
  meaningEn?: string
  meaningFr?: string
  /** The same two in the user's language when it is German or Italian */
  mine?: string
  meaningMine?: string
  /** The sentence that was checked (added by lib/api.ts, not sent by the server) */
  text?: string
}

export interface StyledText {
  text: string
  level: string
}

export interface Mistake {
  wrong: string
  right: string
  /** Why, in the user's language */
  why: string
}

export interface TranslateResult {
  target: boolean
  corrected: string
  /** A more natural way to say it (empty when the correction already is) */
  suggestion?: string
  mistakes?: Mistake[]
  naturalness: number
  level: string
  /** The explanation, in the user's language (the field kept its first name) */
  fr: string
  meaningFr: string
  meaningEn: string
  /** What their text means, in the user's language when it is German or Italian */
  meaningMine?: string
  written: StyledText | null
  spoken: StyledText | null
}

export interface Exercise {
  src: string
  translation: string
}

export interface Song {
  id: string
  lang: Lang
  title: string
  artist: string
  text: string
}

/** The lyrics translated line by line ("" for an empty line), into the page language or English. */
export interface SongTranslation {
  target: 'en' | 'fr' | 'de' | 'it'
  lines: string[]
}

export type ExamModule = 'Lesen' | 'Hören' | 'Schreiben'

export interface ExamPartSpec {
  task: string
  questions?: number
  plays?: number
}

export interface ExamSpec {
  exams: Record<Level, Record<ExamModule, { minutes: number; parts: ExamPartSpec[] }>>
  speechRate: Record<Level, number>
  passMark: number
}

export interface ExamScore {
  level: Level
  module: ExamModule
  best: number
}

export interface ExamQuestion {
  q: string
  options: string[]
  answer: number
  why: string
}

export interface ExamPart {
  instructions: string
  text: string
  questions: ExamQuestion[]
}

export interface ExamWriting {
  tasks: string[]
}

export interface ExamMark {
  score: number
  tasks: { corrected: string; en: string; fr: string }[]
}

// ---------------------------------------------------------------- Settings
export type ProviderId = 'claude' | 'openai' | 'ollama' | 'vllm' | 'fake'

export interface AIProvider {
  id: ProviderId
  label: string
  description: string
  /** Set up on the server (API key or URL in tell-backend/.env). */
  available: boolean
  setupHint: string
  defaultModel: string
  models: string[]
  /** Settings shows an API key input / a server address input for it. */
  hasKeyField: boolean
  hasUrlField: boolean
  /** The key in use, masked ("sk-ant…a1b2"): the user's own or the server's. */
  key: { masked: string; own: boolean } | null
  url: string
  urlIsOwn: boolean
  /** The model last chosen or tested for it (per address, for OpenAI-compatible): '' = none yet. */
  savedModel: string
}

export interface AISettings {
  /** '' = the server default (TELL_LLM_MODE). */
  provider: ProviderId | ''
  /** '' = the provider's default model. */
  model: string
  activeProvider: ProviderId
  activeModel: string
  serverDefault: ProviderId
  providers: AIProvider[]
}

export interface Settings {
  profile: { id: string; email: string; name: string; picture: string; createdAt: number; signInEnabled: boolean }
  stats: { words: number; known: number; byLang: Record<string, number>; songs: number }
  ai: AISettings
}

export interface AITest {
  ok: boolean
  provider: ProviderId
  model: string
  ms: number
  reply: string
  error: string
}

/** One message of a conversation with the talking buddy, as kept by the app. */
export interface ChatTurn {
  role: 'me' | 'buddy'
  text: string
  /** buddy: English translation */
  en?: string
  /** me: the message corrected (empty when it was fine), and why */
  fix?: string
  tip?: string
}

export interface ChatReply {
  reply: string
  en: string
  fix: string
  tip: string
}

/** One local day of activity. */
export interface DayStats {
  day: string // YYYY-MM-DD
  added: number
  reviews: number
  correct: number
  learned: number
  written: number
  talked: number
  practiced: number
}

export interface Progress {
  today: DayStats
  streak: number
  best: number
  activeDays: number
  since: string
  days: DayStats[] // oldest first
  xp: number // all the XP earned
  weekXp: number // …since Monday
}

/** One line of the leaderboard: a first name and initial, never an email. */
export interface LeaderRow {
  rank: number // 0: not on the board (left it, or no XP yet)
  name: string
  picture: string
  xp: number
  streak: number
  lang: string // the language they learn most
  me: boolean
}

export interface Leaderboard {
  period: 'week' | 'all'
  rows: LeaderRow[]
  me: LeaderRow | null
  hidden: boolean
}

// ── Lessons (A1–C2): the hand-written ones, and the quizzes the AI makes on a theme
export type LessonLevel = Level | 'C2'

export interface LessonSummary {
  id: number
  lvl: LessonLevel
  title: string
  summary: string
  exercises: number
  /** Questions in its final test */
  tested: number
}

/** A paragraph (text), a bullet list (items) or a table (rows, the first one its header). */
export interface LessonBlock {
  type: 'p' | 'list' | 'table'
  text: string
  items: string[]
  rows: string[][]
}

export interface QuizItem {
  q: string
  options: string[]
  /** Index of the right option */
  answer: number
  why: string
  /** The accepted typed answers, when there are no options (final test only) */
  answers?: string[]
}

export interface TranslateItem {
  src: string
  /** Accepted translations; the first is shown as the answer */
  answers: string[]
}

export interface Lesson extends LessonSummary {
  body: LessonBlock[]
  examples: { text: string; en: string }[]
  translate: TranslateItem[]
  quiz: QuizItem[]
  write: string[]
  /** The final test, graded out of 20 */
  test: QuizItem[]
}

/** A grammar reference sheet: tables and short explanations (data/grammar on the server). */
export interface GrammarSheet {
  id: number
  lvl: LessonLevel
  title: string
  summary: string
  body: LessonBlock[]
  examples: { text: string; en: string }[]
}

export interface ThemeQuiz {
  title: string
  intro: string
  quiz: QuizItem[]
  translate: TranslateItem[]
}

// ── Admin page

export interface AdminStats {
  users: number
  activeToday: number
  active7: number
  active30: number
  newUsers7: number
  openFeedback: number
  /** Users per day (UTC), oldest first. */
  days: { day: string; users: number }[]
  /** Main language learned (the one with the most words), and the app's language. */
  learning: { lang: string; users: number }[]
  appLangs: { lang: string; users: number }[]
}

export interface AdminUser {
  id: string
  name: string
  email: string
  picture: string
  createdAt: number
  lastSeenAt: number
  uiLang: string
  mainLang: string
  words: Record<string, number>
  daysActive: number
  aiProvider: string
  admin: boolean
  adminByConfig: boolean
}

export interface FeedbackItem {
  id: string
  text: string
  page: string
  lang: string
  createdAt: number
  done: boolean
  userName: string
  userEmail: string
}
