import { ArrowRight } from 'lucide-react'
import { useRef, useState, type KeyboardEvent } from 'react'
import type { TabProps } from '../App'
import { Correction, Letters, Speaker, Spoken } from '../components/common'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { t, uiLang } from '../lib/i18n'
import { LANGS, LEVELS } from '../lib/lang'
import { useIsDesktop } from '../lib/media'
import type { CheckResult, OptLevel } from '../lib/types'

type Source = 'en' | 'fr' | 'de' | 'it'
const FROM: Record<Source, string> = {
  en: 'From English',
  fr: 'From French',
  de: 'From German',
  it: 'From Italian',
}

const THEMES = [
  'Daily life',
  'Restaurant',
  'Travel',
  'Work',
  'Family',
  'Shopping',
  'Health',
  'Housing',
  'Hobbies',
  'Sport',
  'Nature',
  'Politics',
]

interface Current {
  src: string
  translation: string
  source: Source
  lvl: OptLevel
}

/** Translate an AI-written sentence (in English or the user's language) into the language being learned. */
export default function PracticeTab(_props: TabProps) {
  const { lang, toast } = useApp()
  // English, and the user's own language when it is another one (never the language being learned)
  const sources = [...new Set<Source>([uiLang(), 'en'])].filter((s) => s !== lang)
  const [picked, setSource] = useState<Source>(sources[0])
  const source = sources.includes(picked) ? picked : sources[0]
  const [lvl, setLvl] = useState<OptLevel>('')
  const [theme, setTheme] = useState('')
  const [cur, setCur] = useState<Current | null>(null)
  const [text, setText] = useState('')
  const [res, setRes] = useState<CheckResult | null>(null)
  const [shown, setShown] = useState(false)
  const history = useRef<string[]>([])
  const box = useRef<HTMLTextAreaElement>(null)
  // What was checked last (Enter again then goes on), and the session's score: first tries only
  const [checked, setChecked] = useState('')
  const [score, setScore] = useState({ right: 0, tried: 0 })
  const counted = useRef(false)
  const desktop = useIsDesktop()
  const [generating, runGen] = useAction()
  const [checking, runCheck] = useAction()

  const generate = () =>
    runGen(async () => {
      const r = await api.ai.exercise({ lang, source, lvl, theme, history: history.current.slice(-10) })
      history.current.push(r.src)
      setCur({ ...r, source, lvl })
      setText('')
      setRes(null)
      setShown(false)
      setChecked('')
      counted.current = false
      requestAnimationFrame(() => box.current?.focus())
    })

  const check = () => {
    if (!cur || !text.trim()) return toast(t('Write your translation first'))
    runCheck(async () => {
      const r = await api.ai.checkExercise({
        lang,
        source: cur.source,
        lvl: cur.lvl,
        src: cur.src,
        reference: cur.translation,
        text,
      })
      setRes(r)
      setChecked(text)
      if (!counted.current) {
        counted.current = true
        setScore((s) => ({ right: s.right + (r.ok ? 1 : 0), tried: s.tried + 1 }))
      }
    })
  }

  // Enter checks; Enter again, once checked, goes on to a new sentence. Shift+Enter makes a new line.
  const onKey = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key !== 'Enter' || e.shiftKey || e.nativeEvent.isComposing) return
    e.preventDefault()
    if (checking || generating) return
    if ((res && text === checked) || (shown && !text.trim())) generate()
    else check()
  }
  const done = !!res || shown

  return (
    <div className="split wide-b">
      <div className="split-a sticky">
        <div className="box">
          <b>{t('Translation exercise')}</b>
          <div className="row">
            <select value={source} onChange={(e) => setSource(e.target.value as Source)}>
              {sources.map((s) => (
                <option key={s} value={s}>
                  {t(FROM[s])}
                </option>
              ))}
            </select>
            <select value={lvl} onChange={(e) => setLvl(e.target.value as OptLevel)}>
              <option value="">{t('All levels')}</option>
              {LEVELS.map((l) => (
                <option key={l}>{l}</option>
              ))}
            </select>
          </div>
          <input
            list="themes"
            value={theme}
            onChange={(e) => setTheme(e.target.value)}
            placeholder={t('Theme (e.g. restaurant, travel…), optional')}
          />
          <datalist id="themes">
            {THEMES.map((th) => (
              <option key={th} value={t(th)} />
            ))}
          </datalist>
          <button className="wide" style={{ marginTop: 4 }} onClick={generate} disabled={generating}>
            {t(generating ? 'Generating…' : 'New sentence')}
          </button>
          {score.tried > 0 && (
            <div className="session-score mu">
              {t('This session: {right} right out of {tried}', { right: score.right, tried: score.tried })}
            </div>
          )}
        </div>
      </div>

      <div className="split-b">
        {!cur && (
          <div className="box placeholder desk">{t('Pick a level and a theme, then ask for a new sentence.')}</div>
        )}
        {cur && (
          <div className="box">
            <div style={{ fontSize: '1.2rem', fontWeight: 600, marginBottom: 6 }}>{cur.src}</div>
            <Spoken text={text}>
              <textarea
                ref={box}
                rows={3}
                value={text}
                placeholder={t('Your {lang} translation…', { lang: t(LANGS[lang].name) })}
                onChange={(e) => setText(e.target.value)}
                onKeyDown={onKey}
              />
            </Spoken>
            <Letters target={box} value={text} onChange={setText} />
            <div className="row">
              <button className={done ? 'g' : ''} onClick={check} disabled={checking}>
                {t(checking ? 'Checking…' : res ? 'Check again' : 'Check')}
              </button>
              {!shown && (
                <button className="g" onClick={() => setShown(true)}>
                  {t('Show answer')}
                </button>
              )}
              {done && (
                <button onClick={generate} disabled={generating}>
                  {t(generating ? 'Generating…' : 'Next sentence')} <ArrowRight className="i" aria-hidden />
                </button>
              )}
              {desktop && !done && <span className="kbd-hint mu small">{t('Enter to check')}</span>}
            </div>
            {res && (
              <Correction r={res}>
                {!shown && (
                  <p className="mu">
                    {t('Model answer: {x}', { x: cur.translation })} <Speaker text={cur.translation} />
                  </p>
                )}
              </Correction>
            )}
            {shown && (
              <div className="box">
                <b>{t('Answer')}</b>
                <p>
                  {cur.translation} <Speaker text={cur.translation} />
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
