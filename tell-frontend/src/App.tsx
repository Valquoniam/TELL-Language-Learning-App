import {
  BookMarked,
  BookOpen,
  Flame,
  Lock,
  Globe,
  GraduationCap,
  Languages,
  Layers,
  LibraryBig,
  LogOut,
  MessageCircle,
  MessagesSquare,
  Moon,
  Music,
  PenLine,
  Settings,
  ShieldCheck,
  Sun,
  Target,
} from 'lucide-react'
import { lazy, Suspense, useEffect, useState } from 'react'
import Feedback from './components/Feedback'
import Logo from './components/Logo'
import Tour from './components/Tour'
import Walkthrough from './components/Walkthrough'
import { useLockedTabs } from './lib/walkSteps'
import { api } from './lib/api'
import SignIn from './components/SignIn'
import { useApp } from './lib/context'
import { t, UI_LANGS, uiLang, type UiLang } from './lib/i18n'
import { LANGS } from './lib/lang'
import { activity } from './lib/progress'
import { useTheme } from './lib/theme'
import type { Lang } from './lib/types'
import WordsTab from './tabs/WordsTab'

// Every tab but Words is loaded the first time it is opened (smaller first download).
const AdminTab = lazy(() => import('./tabs/AdminTab'))
const CardsTab = lazy(() => import('./tabs/CardsTab'))
const DeckTab = lazy(() => import('./tabs/DeckTab'))
const LessonsTab = lazy(() => import('./tabs/LessonsTab'))
const LevelsTab = lazy(() => import('./tabs/LevelsTab'))
const PracticeTab = lazy(() => import('./tabs/PracticeTab'))
const ProgressTab = lazy(() => import('./tabs/ProgressTab'))
const SettingsTab = lazy(() => import('./tabs/SettingsTab'))
const SongsTab = lazy(() => import('./tabs/SongsTab'))
const TalkTab = lazy(() => import('./tabs/TalkTab'))
const TestsTab = lazy(() => import('./tabs/TestsTab'))
const TranslatorTab = lazy(() => import('./tabs/TranslatorTab'))
const WriteTab = lazy(() => import('./tabs/WriteTab'))

const TABS = [
  { id: 'words', Icon: BookOpen, label: 'Words', C: WordsTab },
  { id: 'levels', Icon: Target, label: 'Levels', C: LevelsTab },
  { id: 'deck', Icon: LibraryBig, label: 'Deck', C: DeckTab },
  { id: 'cards', Icon: Layers, label: 'Cards', C: CardsTab },
  { id: 'lessons', Icon: BookMarked, label: 'Lessons', C: LessonsTab },
  { id: 'write', Icon: PenLine, label: 'Write', C: WriteTab },
  { id: 'practice', Icon: MessagesSquare, label: 'Practice', C: PracticeTab },
  { id: 'talk', Icon: MessageCircle, label: 'Talk', C: TalkTab },
  { id: 'trad', Icon: Languages, label: 'Trad', C: TranslatorTab },
  { id: 'songs', Icon: Music, label: 'Songs', C: SongsTab },
  { id: 'tests', Icon: GraduationCap, label: 'Tests', C: TestsTab },
] as const

/** Pages opened from the header, not from the nav. */
const HEADER_PAGES = [
  { id: 'progress', C: ProgressTab },
  { id: 'settings', C: SettingsTab },
  { id: 'admin', C: AdminTab },
] as const

/** The nav tabs, plus Progress and Settings (opened from the header). */
export type TabId = (typeof TABS)[number]['id'] | (typeof HEADER_PAGES)[number]['id']

export default function App() {
  const { auth, toastMsg, uiLang } = useApp()
  const toast = toastMsg && <div className="toast">{toastMsg}</div>

  if (auth.status === 'loading') return <p className="mu signin">{auth.message ?? t('Loading…')}</p>
  if (auth.status === 'offline')
    return (
      <div className="signin">
        <div className="box signin-card">
          <b>{t('Can’t reach the server')}</b>
          <p className="mu">
            {auth.message}. {t('Is the backend running?')}
          </p>
          <button onClick={() => window.location.reload()}>{t('Try again')}</button>
        </div>
      </div>
    )
  if (auth.status === 'signedOut')
    return (
      <>
        <SignIn clientId={auth.clientId} error={auth.error} />
        {toast}
      </>
    )
  return (
    <>
      {/* Re-rendered from the top when the user changes the app's language */}
      <Shell key={uiLang} />
      {toast}
    </>
  )
}

const TAB_KEY = 'tell-tab'
const TAB_IDS: readonly string[] = [...TABS, ...HEADER_PAGES].map((x) => x.id)
function savedTab(): TabId {
  const t = typeof sessionStorage === 'undefined' ? null : sessionStorage.getItem(TAB_KEY)
  return t && TAB_IDS.includes(t) ? (t as TabId) : 'words'
}

/** The app itself, once someone is signed in. */
function Shell() {
  const { auth, lang, setLang, words, signOut, uiLang, setUiLang } = useApp()
  // The open tab survives a change of app language (which re-creates the whole shell) and a reload
  const [tab, setTab] = useState<TabId>(savedTab)
  useEffect(() => sessionStorage.setItem(TAB_KEY, tab), [tab])
  // Tabs are mounted the first time they are opened, then kept (their state survives switching)
  const [opened, setOpened] = useState<Set<TabId>>(() => new Set([tab]))
  if (!opened.has(tab)) setOpened(new Set(opened).add(tab))
  // An entry to open when going to the Deck ("Already in your deck: open it"); n makes the same id open again.
  const [focus, setFocus] = useState<Focus | null>(null)
  const user = auth.status === 'signedIn' && auth.authRequired ? auth.user : null
  const isAdmin = auth.status === 'signedIn' && !!auth.user.isAdmin
  const [theme, toggleTheme] = useTheme()
  const locked = useLockedTabs() // while the walkthrough runs: the parts not reached yet
  // On a phone the tab bar scrolls sideways: keep the open tab in view (also when a link elsewhere opens it).
  useEffect(() => {
    document.querySelector('nav button.on')?.scrollIntoView?.({ block: 'nearest', inline: 'nearest' })
  }, [tab])

  const go = (t: TabId, open?: string) => {
    setTab(t)
    if (open) setFocus((f) => ({ id: open, n: (f?.n ?? 0) + 1 }))
    else window.scrollTo(0, 0)
  }

  return (
    <>
      <header>
        <span className="logo mob" aria-hidden>
          <Logo size={24} />
        </span>
        <select value={lang} onChange={(e) => setLang(e.target.value as Lang)} aria-label={t('Language to learn')}>
          {Object.entries(LANGS).map(([k, v]) => (
            <option key={k} value={k}>
              {v.label}
            </option>
          ))}
        </select>
        <label className="ui-lang" title={t('App language')}>
          <Globe size={16} aria-hidden />
          <select value={uiLang} onChange={(e) => setUiLang(e.target.value as UiLang)} aria-label={t('App language')}>
            {Object.entries(UI_LANGS).map(([k, v]) => (
              <option key={k} value={k} title={v}>
                {k.toUpperCase()}
              </option>
            ))}
          </select>
        </label>
        <span className="mu count">{words.length ? t('{n} entries', { n: words.length }) : ''}</span>
        <StreakBadge tab={tab} on={tab === 'progress'} open={() => go('progress')} />
        <Feedback page={tab} />
        {isAdmin && (
          <button
            className={'g small icon admin-btn' + (tab === 'admin' ? ' sel' : '')}
            onClick={() => go('admin')}
            aria-label={t('Admin')}
            title={t('Admin')}
          >
            <ShieldCheck size={17} aria-hidden />
          </button>
        )}
        <button
          className="g small icon theme-toggle"
          onClick={toggleTheme}
          aria-label={theme === 'dark' ? t('Switch to light mode') : t('Switch to dark mode')}
          title={theme === 'dark' ? t('Light mode') : t('Dark mode')}
        >
          {theme === 'dark' ? <Sun size={17} aria-hidden /> : <Moon size={17} aria-hidden />}
        </button>
        <button
          className={'g small icon profile-btn' + (tab === 'settings' ? ' sel' : '') + (user ? ' has-user' : '')}
          onClick={() => go('settings')}
          aria-label={t('Settings')}
          title={user ? `${user.name || user.email}: ${t('profile and settings')}` : t('Profile and settings')}
        >
          {user?.picture ? (
            <img src={user.picture} alt="" referrerPolicy="no-referrer" />
          ) : user ? (
            <span className="avatar">{(user.name || user.email).slice(0, 1).toUpperCase()}</span>
          ) : (
            <Settings size={17} aria-hidden />
          )}
        </button>
        {user && (
          <button
            className="g small icon sign-out"
            onClick={signOut}
            aria-label={t('Sign out')}
            title={t('Sign out ({email}), e.g. to switch Google account', { email: user.email })}
          >
            <LogOut size={17} aria-hidden />
          </button>
        )}
      </header>
      <main>
        {/* A tab is mounted when first opened, then stays mounted so its state (e.g. a running exam) survives
            switching. The key resets them on a language change. */}
        {TABS.map(({ id, C }) => (
          <section key={id + lang} className={tab === id ? 'on' : ''}>
            {opened.has(id) && (
              <Suspense fallback={<p className="mu">{t('Loading…')}</p>}>
                <C active={tab === id} goTo={go} focus={focus} />
              </Suspense>
            )}
          </section>
        ))}
        {HEADER_PAGES.map(({ id, C }) => (
          <section key={id} className={tab === id ? 'on' : ''}>
            {opened.has(id) && (
              <Suspense fallback={<p className="mu">{t('Loading…')}</p>}>
                <C active={tab === id} goTo={go} focus={focus} />
              </Suspense>
            )}
          </section>
        ))}
      </main>
      <nav>
        <div className="nav-inner">
          <div className="brand" aria-hidden>
            <span className="logo">
              <Logo size={26} />
            </span>
            <span>
              TELL
              <small>The Educative Language Learner</small>
            </span>
          </div>
          {TABS.map(({ id, label, Icon }) => (
            <button
              key={id}
              className={(tab === id ? 'on' : '') + (locked.has(id) ? ' locked' : '')}
              onClick={() => go(id)}
              disabled={locked.has(id)}
              title={locked.has(id) ? t('Opens as you go through the walkthrough') : undefined}
              aria-current={tab === id ? 'page' : undefined}
            >
              {locked.has(id) ? (
                <Lock size={20} strokeWidth={1.8} aria-hidden />
              ) : (
                <Icon size={20} strokeWidth={tab === id ? 2.4 : 1.8} aria-hidden />
              )}
              <span>{t(label)}</span>
            </button>
          ))}
        </div>
      </nav>
      <Tour go={go} />
      <Walkthrough go={go} />
    </>
  )
}

/** The streak in the header (a flame and a number, and the XP on a computer); opens the Progress page. Refreshed on each tab change, so a
 * review session shows up as soon as you leave the cards. */
function StreakBadge({ tab, on, open }: { tab: TabId; on: boolean; open: () => void }) {
  const [streak, setStreak] = useState<{ n: number; today: boolean; xp: number } | null>(null)
  useEffect(() => {
    let live = true
    api
      .progress(0)
      .then((p) => {
        if (live) setStreak({ n: p.streak, today: activity(p.today) > 0, xp: p.xp ?? 0 })
      })
      .catch(() => {})
    return () => {
      live = false
    }
  }, [tab])
  if (!streak) return null
  return (
    <button
      className={'g small streak' + (streak.today ? ' lit' : '') + (on ? ' sel' : '')}
      onClick={open}
      aria-label={t('Progress: {n}-day streak', { n: streak.n })}
      title={
        streak.today
          ? t('{n}-day streak', { n: streak.n })
          : t('{n}-day streak: do something today to keep it', { n: streak.n })
      }
    >
      <Flame size={16} aria-hidden />
      <span>{streak.n}</span>
      {/* The XP too, where there is room for it */}
      <span className="xp">· {t('{xp} XP', { xp: streak.xp.toLocaleString(uiLang()) })}</span>
    </button>
  )
}

export interface Focus {
  id: string
  n: number
}

export interface TabProps {
  active: boolean
  /** Switch tabs; with an entry id, the Deck opens that entry. */
  goTo: (t: TabId, open?: string) => void
  focus?: Focus | null
}
