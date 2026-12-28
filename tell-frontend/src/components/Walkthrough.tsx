/** The walkthrough: the first-visit road through the app. The parts open one by one: each step unlocks a tab and
 * asks for one thing to do there (answer a card, write a sentence…), done for real. Shown once per account (and
 * again when WALK_VERSION goes up), replayable from Settings. At the end, the tutorial plays as a recap. */
import { Check, Lock, X } from 'lucide-react'
import { useEffect, useState } from 'react'
import type { TabId } from '../App'
import { api, errMsg } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { t, UI_LANGS, type UiLang } from '../lib/i18n'
import { LANGS } from '../lib/lang'
import type { Lang, Level } from '../lib/types'
import { endWalk, goToStep, startWalk, useWalk, walkDoneHere, WALK_VERSION } from '../lib/walkthrough'
import { STEPS } from '../lib/walkSteps'
import { startTour } from './Tour'

export default function Walkthrough({ go }: { go: (t: TabId) => void }) {
  const { auth } = useApp()
  const { step, did } = useWalk()

  // First visit since this version: the account hasn't done it, and neither has this device
  const todo = auth.status === 'signedIn' && (auth.user.walkthrough ?? 0) < WALK_VERSION && !walkDoneHere()
  useEffect(() => {
    if (todo && step === null) startWalk(0)
  }, [todo, step])

  const s = step === null ? null : STEPS[step]
  // Open the step's tab, and outline what it talks about
  useEffect(() => {
    if (!s) return
    go(s.tab)
    const spot = s.spot
    if (!spot) return
    // The tab may still be loading (Settings fetches the AI first): outline the element once it is there
    let el: Element | null = null
    const find = () => {
      el = document.querySelector(spot)
      el?.classList.add('tour-spot')
      return !!el
    }
    const watch = new MutationObserver(() => find() && watch.disconnect())
    if (!find()) watch.observe(document.body, { childList: true, subtree: true })
    return () => {
      watch.disconnect()
      el?.classList.remove('tour-spot')
    }
    // Only when the step changes: `go` is a new function on every render, and the tab is free to change afterwards
    // oxlint-disable-next-line react-hooks/exhaustive-deps
  }, [step])

  if (!s || step === null) return null
  const done = !s.action || did.has(s.action)
  const last = step === STEPS.length - 1
  const next = () => (last ? endWalk() : goToStep(step + 1))

  return (
    <aside className="tour walk box" role="dialog" aria-label={t('Walkthrough')}>
      <div className="tour-top">
        <span className="mu small">{t('Step {n} of {total}', { n: step + 1, total: STEPS.length })}</span>
        <button className="g small" onClick={endWalk} title={t('Everything opens at once')}>
          {t('Skip the walkthrough')}
          <X size={14} aria-hidden />
        </button>
      </div>
      <div className="walk-bar" aria-hidden>
        <i style={{ width: `${((step + (done ? 1 : 0)) / STEPS.length) * 100}%` }} />
      </div>
      <b>{t(s.title)}</b>
      <p>{t(s.text)}</p>
      {s.extra === 'languages' && <Languages />}
      {s.extra === 'level' && <Starters />}
      {s.action && (
        <div className={'walk-todo' + (done ? ' ok' : '')} aria-live="polite">
          {done ? <Check size={16} aria-hidden /> : <Lock size={14} aria-hidden />}
          {t(done ? 'Done! On to the next part.' : 'Waiting for you to try it…')}
        </div>
      )}
      <div className="tour-nav">
        {step > 0 ? (
          <button className="g small" onClick={() => goToStep(step - 1)}>
            {t('Back')}
          </button>
        ) : (
          <span />
        )}
        {s.extra === 'finish' ? (
          <span className="walk-end">
            <button className="g small" onClick={endWalk}>
              {t('Not now')}
            </button>
            <button
              className="small"
              onClick={() => {
                endWalk()
                startTour()
              }}
            >
              {t('Start the recap')}
            </button>
          </span>
        ) : done ? (
          <button className="small" onClick={next}>
            {t('Next')}
          </button>
        ) : (
          <button className="g small" onClick={next} title={t('Go on without trying it')}>
            {t('Skip this step')}
          </button>
        )}
      </div>
    </aside>
  )
}

/** The language to learn and the app's language, right in the card. */
function Languages() {
  const { lang, setLang, uiLang, setUiLang } = useApp()
  return (
    <div className="walk-langs">
      <label>
        <span className="mu small">{t('I want to learn')}</span>
        <select value={lang} onChange={(e) => setLang(e.target.value as Lang)}>
          {Object.entries(LANGS).map(([k, v]) => (
            <option key={k} value={k}>
              {v.label}
            </option>
          ))}
        </select>
      </label>
      <label>
        <span className="mu small">{t('The app speaks')}</span>
        <select value={uiLang} onChange={(e) => setUiLang(e.target.value as UiLang)}>
          {Object.entries(UI_LANGS).map(([k, name]) => (
            <option key={k} value={k}>
              {name}
            </option>
          ))}
        </select>
      </label>
    </div>
  )
}

const LEVELS: Level[] = ['A1', 'A2', 'B1', 'B2', 'C1']

/** "Where are you?": the starters up to the level being worked on (the one after the level reached) are added. */
function Starters() {
  const { lang, upsertMany, toast } = useApp()
  const [at, setAt] = useState<number | null>(null) // -1: just starting; else the index of the level reached
  const [adding, run] = useAction()
  const upTo = at === null ? null : LEVELS[Math.min(at + 1, LEVELS.length - 1)]
  const add = () =>
    run(async () => {
      let n = 0
      try {
        for (const lvl of LEVELS.slice(0, LEVELS.indexOf(upTo!) + 1)) {
          const added = await api.levels.addStarters(lvl, lang)
          upsertMany(added)
          n += added.length
        }
        toast(n ? t('Added {n} words', { n }) : t('Already in your deck'))
      } catch (e) {
        toast(errMsg(e))
      }
    })
  return (
    <div className="walk-level">
      <div className="chips" role="group" aria-label={t('Your level')}>
        <button className={'chip' + (at === -1 ? ' on' : '')} aria-pressed={at === -1} onClick={() => setAt(-1)}>
          {t('Just starting')}
        </button>
        {LEVELS.map((l, i) => (
          <button key={l} className={'chip' + (at === i ? ' on' : '')} aria-pressed={at === i} onClick={() => setAt(i)}>
            {l}
          </button>
        ))}
      </div>
      {upTo && (
        <button className="wide" disabled={adding} onClick={add}>
          {adding
            ? t('Adding…')
            : upTo === 'A1'
              ? t('Add the A1 words ({language})', { language: t(LANGS[lang].name) })
              : t('Add the words from A1 to {lvl} ({language})', { lvl: upTo, language: t(LANGS[lang].name) })}
        </button>
      )}
    </div>
  )
}
