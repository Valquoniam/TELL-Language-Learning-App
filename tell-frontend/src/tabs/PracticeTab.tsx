import { useRef, useState } from 'react'
import type { TabProps } from '../App'
import { Correction } from '../components/common'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { LANGS, LEVELS } from '../lib/lang'
import type { CheckResult, OptLevel } from '../lib/types'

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
  source: 'fr' | 'en'
  lvl: OptLevel
}

/** Translate an AI-written French or English sentence into the language being learned. */
export default function PracticeTab(_props: TabProps) {
  const { lang, toast } = useApp()
  const [source, setSource] = useState<'fr' | 'en'>('fr')
  const [lvl, setLvl] = useState<OptLevel>('')
  const [theme, setTheme] = useState('')
  const [cur, setCur] = useState<Current | null>(null)
  const [text, setText] = useState('')
  const [res, setRes] = useState<CheckResult | null>(null)
  const [shown, setShown] = useState(false)
  const history = useRef<string[]>([])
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
    })

  const check = () => {
    if (!cur || !text.trim()) return toast('Write your translation first')
    runCheck(async () => {
      setRes(
        await api.ai.checkExercise({
          lang,
          source: cur.source,
          lvl: cur.lvl,
          src: cur.src,
          reference: cur.translation,
          text,
        }),
      )
      setShown(false)
    })
  }

  return (
    <div className="split wide-b">
      <div className="split-a sticky">
        <div className="box">
          <b>Translation exercise</b>
          <div className="row">
            <select value={source} onChange={(e) => setSource(e.target.value as 'fr' | 'en')}>
              <option value="fr">From French</option>
              <option value="en">From English</option>
            </select>
            <select value={lvl} onChange={(e) => setLvl(e.target.value as OptLevel)}>
              <option value="">All levels</option>
              {LEVELS.map((l) => (
                <option key={l}>{l}</option>
              ))}
            </select>
          </div>
          <input
            list="themes"
            value={theme}
            onChange={(e) => setTheme(e.target.value)}
            placeholder="Theme (e.g. restaurant, travel…), optional"
          />
          <datalist id="themes">
            {THEMES.map((t) => (
              <option key={t} value={t} />
            ))}
          </datalist>
          <button className="wide" style={{ marginTop: 4 }} onClick={generate} disabled={generating}>
            {generating ? 'Generating…' : 'New sentence'}
          </button>
        </div>
      </div>

      <div className="split-b">
        {!cur && <div className="box placeholder desk">Pick a level and a theme, then ask for a new sentence.</div>}
        {cur && (
          <div className="box">
            <div style={{ fontSize: '1.2rem', fontWeight: 600, marginBottom: 6 }}>{cur.src}</div>
            <textarea
              rows={3}
              value={text}
              placeholder={`Your ${LANGS[lang].name} translation…`}
              onChange={(e) => setText(e.target.value)}
            />
            <div className="row">
              <button onClick={check} disabled={checking}>
                {checking ? 'Checking…' : 'Check'}
              </button>
              <button className="g" onClick={() => (setShown(true), setRes(null))}>
                Show answer
              </button>
            </div>
            {res && (
              <Correction r={res}>
                <p className="mu">Model answer: {cur.translation}</p>
              </Correction>
            )}
            {shown && (
              <div className="box">
                <b>Answer</b>
                <p>{cur.translation}</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
