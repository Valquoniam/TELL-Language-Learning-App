/** The first-visit tutorial: a small card that walks through the app, opening each tab as it goes and outlining what
 * it talks about. It is not a modal: the app stays usable around it. Shown once (when the deck is still empty), and
 * again from Settings → "Replay the tutorial" (startTour()). */
import { ArrowLeft, ArrowRight, X } from 'lucide-react'
import { useEffect, useState } from 'react'
import type { TabId } from '../App'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { t } from '../lib/i18n'
import { LANGS } from '../lib/lang'

const DONE_KEY = 'tell-tour'
const EVENT = 'tell-tour-start'

type Step = { tab: TabId; spot?: string; title: string; text: string; starters?: boolean }

const STEPS: Step[] = [
  {
    tab: 'words',
    spot: 'header > select',
    title: 'Welcome to TELL',
    text: "Choose the language you are learning here. The small menu next to it is the app's own language.",
  },
  {
    tab: 'levels',
    title: 'Start with the starters',
    text: 'Each level has a ready-made list of common words, with their translation and an example sentence. Add the A1 list to your deck in one tap, or pick another level below.',
    starters: true,
  },
  {
    tab: 'words',
    spot: 'section.on .box',
    title: 'Add your own words',
    text: 'Type a word you met and press Auto-fill: the translation, plural and examples are filled in for you.',
  },
  {
    tab: 'deck',
    title: 'Your deck',
    text: 'Every entry with its meaning, examples and conjugation. Filter by type, level or progress.',
  },
  {
    tab: 'cards',
    title: 'Review a little every day',
    text: 'Flashcards: say whether you knew the word. The ones you miss come back sooner, the ones you know come back later.',
  },
  {
    tab: 'lessons',
    title: 'Lessons from A1 to C2',
    text: 'The basics, a precise subject, sentences to translate, a writing task and a quiz. Or type any theme and get a quiz on it.',
  },
  {
    tab: 'write',
    title: 'Write sentences',
    text: 'Get one of your words and write a sentence with it: the AI corrects it, explains what was wrong and suggests a more natural one.',
  },
  {
    tab: 'practice',
    title: 'Translate sentences',
    text: 'Pick a level and a theme: you get a sentence to translate, then a correction of your translation.',
  },
  {
    tab: 'talk',
    title: 'Talk with a buddy',
    text: 'Chat with the AI in the language you learn, by writing or speaking. It answers at your level and corrects you.',
  },
  {
    tab: 'trad',
    title: 'Translator',
    text: 'Translate anything, both ways. Write in the language you learn and see what was wrong and how to say it more naturally.',
  },
  {
    tab: 'songs',
    title: 'Learn with songs',
    text: 'Find a song, read its lyrics with a translation, click a word to see its meaning and fill in the gaps.',
  },
  {
    tab: 'tests',
    title: 'Mock exams',
    text: 'Practise the official exams (Goethe for German): reading, listening, writing and speaking, with a timer and a mark.',
  },
  {
    tab: 'progress',
    title: 'Your progress',
    text: 'Your streak, the words you know and what you did each day.',
  },
  {
    tab: 'settings',
    spot: 'header .profile-btn',
    title: 'Settings',
    text: 'Choose which AI to use (Gemini is free), change your account, and replay this tutorial from here.',
  },
]

/** Opens the tutorial again from anywhere (Settings). */
export function startTour() {
  window.dispatchEvent(new Event(EVENT))
}

export default function Tour({ go }: { go: (t: TabId) => void }) {
  const { lang, words, ready, upsertMany, toast } = useApp()
  const [step, setStep] = useState<number | null>(null)
  const [adding, run] = useAction()

  // First visit: nothing in the deck yet and the tutorial never closed on this device.
  useEffect(() => {
    if (step === null && ready && !words.length && !localStorage.getItem(DONE_KEY)) setStep(0)
  }, [ready])
  useEffect(() => {
    const open = () => setStep(0)
    window.addEventListener(EVENT, open)
    return () => window.removeEventListener(EVENT, open)
  }, [])

  const s = step === null ? null : STEPS[step]
  // Open the step's tab, and outline what it talks about.
  useEffect(() => {
    if (!s) return
    go(s.tab)
    if (!s.spot) return
    const el = document.querySelector(s.spot)
    el?.classList.add('tour-spot')
    return () => el?.classList.remove('tour-spot')
  }, [step])

  if (!s || step === null) return null
  const close = () => {
    localStorage.setItem(DONE_KEY, 'done')
    setStep(null)
  }
  const last = step === STEPS.length - 1
  const hasA1 = words.some((w) => w.lvl === 'A1')
  const addA1 = () =>
    run(async () => {
      const added = await api.levels.addStarters('A1', lang)
      upsertMany(added)
      toast(added.length ? t('Added {n} words', { n: added.length }) : t('Already in your deck'))
    })

  return (
    <aside className="tour box" role="dialog" aria-label={t('Tutorial')}>
      <div className="tour-top">
        <span className="mu small">{t('Step {n} of {total}', { n: step + 1, total: STEPS.length })}</span>
        <button className="g small icon" onClick={close} aria-label={t('Close the tutorial')} title={t('Close')}>
          <X size={16} aria-hidden />
        </button>
      </div>
      <b>{t(s.title)}</b>
      <p>{t(s.text)}</p>
      {s.starters && (
        <button className="wide tour-add" disabled={!ready || adding || hasA1} onClick={addA1}>
          {t(adding ? 'Adding…' : hasA1 ? 'A1 is in your deck' : 'Add the A1 starters ({language})', {
            language: t(LANGS[lang].name),
          })}
        </button>
      )}
      <div className="tour-nav">
        {step > 0 ? (
          <button className="g small" onClick={() => setStep(step - 1)}>
            <ArrowLeft className="i" aria-hidden />
            {t('Back')}
          </button>
        ) : (
          <button className="g small" onClick={close}>
            {t('Skip')}
          </button>
        )}
        <span className="tour-dots" aria-hidden>
          {STEPS.map((_, i) => (
            <i key={i} className={i === step ? 'on' : ''} />
          ))}
        </span>
        <button className="small" onClick={last ? close : () => setStep(step + 1)}>
          {t(last ? "Let's go" : 'Next')}
          {!last && <ArrowRight className="i" aria-hidden />}
        </button>
      </div>
    </aside>
  )
}
