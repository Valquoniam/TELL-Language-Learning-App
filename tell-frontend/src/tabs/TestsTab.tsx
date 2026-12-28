import { Check, Hourglass, Play, X } from 'lucide-react'
import { useCallback, useEffect, useRef, useState } from 'react'
import type { TabProps } from '../App'
import { api, errMsg } from '../lib/api'
import { useApp } from '../lib/context'
import { pick, t } from '../lib/i18n'
import { LEVELS } from '../lib/lang'
import type { ExamMark, ExamModule, ExamPart, ExamSpec, ExamWriting, Level } from '../lib/types'

const MODULES: { id: ExamModule; label: string }[] = [
  { id: 'Lesen', label: 'Reading' },
  { id: 'Hören', label: 'Listening' },
  { id: 'Schreiben', label: 'Writing' },
]

interface Setup {
  level: Level
  module: ExamModule
}

type Result =
  | (Setup & { kind: 'quiz'; pc: number; ok: number; n: number; parts: { data: ExamPart; answers: number[] }[] })
  | (Setup & { kind: 'writing'; pc: number; mark: ExamMark })

const stopSpeech = () => window.speechSynthesis?.cancel()

/** Read a script aloud, one voice pitch per speaker ("Name: words" lines). */
function say(text: string, rate: number) {
  stopSpeech()
  const who: string[] = []
  text.split('\n').forEach((line) => {
    const m = line.match(/^([^:]{1,30}):\s*(.*)$/)
    const name = m ? m[1] : ''
    if (!who.includes(name)) who.push(name)
    const chunks = (m ? m[2] : line).match(/.{1,180}([.!?,;]\s|$)|.{1,180}\s|.+/g) ?? []
    chunks.forEach((s) => {
      const u = new SpeechSynthesisUtterance(s)
      u.lang = 'de-DE'
      u.rate = rate
      u.pitch = [1, 1.25, 0.8, 1.1][who.indexOf(name) % 4]
      speechSynthesis.speak(u)
    })
  })
}

function Clock({ left }: { left: number }) {
  return (
    <span className={'clock' + (left < 300 ? ' low' : '')}>
      <Hourglass className="i" />
      {left > 0 ? `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}` : t('Time’s up')}
    </span>
  )
}

function ExamRunner({
  setup,
  spec,
  onDone,
  onQuit,
}: {
  setup: Setup
  spec: ExamSpec
  onDone: (r: Result) => void
  onQuit: () => void
}) {
  const { toast } = useApp()
  const { level, module } = setup
  const { minutes, parts } = spec.exams[level][module]
  const writing = module === 'Schreiben'
  const [left, setLeft] = useState(minutes * 60)
  const [i, setI] = useState(0)
  const [data, setData] = useState<ExamPart | ExamWriting | null>(null)
  const [err, setErr] = useState('')
  const [attempt, setAttempt] = useState(0)
  const [marking, setMarking] = useState(false)
  const [choice, setChoice] = useState<number[]>([])
  const [texts, setTexts] = useState<string[]>([])
  const [plays, setPlays] = useState(0)
  const [showText, setShowText] = useState(false)
  const cache = useRef(new Map<number, Promise<ExamPart | ExamWriting>>())
  const done = useRef<{ data: ExamPart; answers: number[] }[]>([])

  const running = !!data && !marking

  // The clock only runs while a part is on screen (paused while the AI prepares or marks it).
  useEffect(() => {
    if (!running) return
    const timer = setInterval(() => setLeft((s) => s - 1), 1000)
    return () => clearInterval(timer)
  }, [running])

  useEffect(() => stopSpeech, [])

  const getPart = useCallback(
    (k: number) => {
      let p = cache.current.get(k)
      if (!p) {
        p = api.exams.part<ExamPart | ExamWriting>(level, module, k)
        p.catch(() => cache.current.delete(k))
        cache.current.set(k, p)
      }
      return p
    },
    [level, module],
  )

  useEffect(() => {
    let live = true
    stopSpeech()
    window.scrollTo(0, 0)
    getPart(i).then(
      (d) => {
        if (!live) return
        setData(d)
        setChoice([])
        setShowText(false)
        setPlays(writing ? 0 : (parts[i].plays ?? 0))
        // Prepare the next part in the background.
        if (!writing && i + 1 < parts.length) getPart(i + 1).catch(() => {})
      },
      (e) => live && setErr(errMsg(e)),
    )
    return () => {
      live = false
    }
  }, [i, attempt, getPart, writing, parts])

  const last = writing || i + 1 >= parts.length

  const nextPart = () => {
    const d = data as ExamPart
    done.current[i] = { data: d, answers: d.questions.map((_, k) => choice[k] ?? -1) }
    if (!last) {
      setData(null)
      setI(i + 1)
      return
    }
    stopSpeech()
    let ok = 0
    let n = 0
    done.current.forEach((p) =>
      p.data.questions.forEach((q, k) => {
        n++
        if (p.answers[k] === q.answer) ok++
      }),
    )
    onDone({ ...setup, kind: 'quiz', pc: Math.round((ok / n) * 100), ok, n, parts: done.current })
  }

  const submitWriting = async () => {
    const d = data as ExamWriting
    if (!texts.some((x) => x?.trim())) return toast(t('Write your texts first'))
    setMarking(true)
    try {
      const mark = await api.exams.mark(
        level,
        d.tasks,
        d.tasks.map((_, k) => texts[k] ?? ''),
      )
      onDone({ ...setup, kind: 'writing', pc: mark.score, mark })
    } catch (e) {
      toast(errMsg(e))
      setMarking(false)
    }
  }

  const body = () => {
    if (err)
      return (
        <>
          <p className="mu">{t('Couldn’t create this part: {err}', { err })}</p>
          <button
            onClick={() => {
              setErr('')
              setAttempt((a) => a + 1)
            }}
          >
            {t('Try again')}
          </button>
        </>
      )
    if (!data)
      return <p className="mu">{t('Preparing the tasks… this can take up to a minute. The timer is paused.')}</p>

    if ('tasks' in data)
      return (
        <div className="narrow">
          {data.tasks.map((task, k) => {
            const v = texts[k] ?? ''
            return (
              <div className="box" key={k}>
                <div className="tx">{task}</div>
                <textarea
                  rows={7}
                  value={v}
                  placeholder="Dein Text…"
                  onChange={(e) =>
                    setTexts((a) => {
                      const b = [...a]
                      b[k] = e.target.value
                      return b
                    })
                  }
                />
                <div className="mu">{t('{n} words', { n: v.split(/\s+/).filter(Boolean).length })}</div>
              </div>
            )
          })}
          <button className="wide" onClick={submitWriting} disabled={marking}>
            {t(marking ? 'Marking…' : 'Submit for marking')}
          </button>
        </div>
      )

    const listening = module === 'Hören'
    return (
      <div className="split exam-split">
        <div className="split-a sticky">
          <div className="box">
            <p>
              <b>{data.instructions}</b>
            </p>
            {listening && (
              <>
                <button
                  disabled={!plays}
                  onClick={() => {
                    if (!window.speechSynthesis) return toast(t('No audio on this device'))
                    setPlays((p) => p - 1)
                    say(data.text, spec.speechRate[level])
                  }}
                >
                  <Play className="i" />
                  {t('Play ({n} left)', { n: plays })}
                </button>{' '}
                <button className="g" onClick={() => setShowText(true)}>
                  {t('No sound? Show text')}
                </button>
              </>
            )}
            {(!listening || showText) && <div className="tx">{data.text}</div>}
          </div>
        </div>
        <div className="split-b">
          {data.questions.map((q, k) => (
            <div className="box q" key={k}>
              <b>
                {k + 1}. {q.q}
              </b>
              {q.options.map((o, j) => (
                <label key={j}>
                  <input
                    type="radio"
                    name={`q${i}-${k}`}
                    checked={choice[k] === j}
                    onChange={() =>
                      setChoice((c) => {
                        const d = [...c]
                        d[k] = j
                        return d
                      })
                    }
                  />
                  <span>{o}</span>
                </label>
              ))}
            </div>
          ))}
          <button className="wide" onClick={nextPart}>
            {t(last ? 'Finish' : 'Next part')}
          </button>
        </div>
      </div>
    )
  }

  return (
    <>
      <div className="row center exam-bar">
        <div>
          <b>
            {level} {module}
            {!writing && ` · ${t('part {i}/{n}', { i: i + 1, n: parts.length })}`}
          </b>
          {data && 'questions' in data && (
            <div className="mu">
              {t('{k}/{n} answered', { k: choice.filter((c) => c !== undefined).length, n: data.questions.length })}
            </div>
          )}
        </div>
        <Clock left={left} />
        <button
          className="g small"
          onClick={() => {
            stopSpeech()
            onQuit()
          }}
        >
          {t('Quit')}
        </button>
      </div>
      {body()}
    </>
  )
}

function ResultView({ r, passMark, onBack }: { r: Result; passMark: number; onBack: () => void }) {
  return (
    <div className="narrow">
      <div className="box">
        <div className="score">{r.pc}%</div>
        <b>{r.pc >= passMark ? t('Passed') : t('Not yet ({n}% needed)', { n: passMark })}</b>
        <div className="mu">
          {r.level} {r.module}, {r.kind === 'quiz' ? t('{k} of {n} correct', { k: r.ok, n: r.n }) : t('estimated mark')}
        </div>
      </div>
      {r.kind === 'quiz'
        ? r.parts.map((p, i) => (
            <div key={i}>
              <details className="box">
                <summary>
                  {t('Part {n}:', { n: i + 1 })} {t(r.module === 'Hören' ? 'transcript' : 'text')}
                </summary>
                <div className="tx">{p.data.text}</div>
              </details>
              {p.data.questions.map((q, k) => {
                const a = p.answers[k]
                const right = a === q.answer
                return (
                  <div className="box" key={k}>
                    {right ? (
                      <Check className="i ok-ic" aria-label={t('Right')} />
                    ) : (
                      <X className="i bad-ic" aria-label={t('Wrong')} />
                    )}
                    <b>{q.q}</b>
                    {!right && (
                      <div>
                        {t('Your answer:')} {a < 0 ? t('none') : q.options[a]}
                      </div>
                    )}
                    <div>
                      {t('Correct:')} {q.options[q.answer]}
                    </div>
                    <div className="mu">{q.why}</div>
                  </div>
                )
              })}
            </div>
          ))
        : r.mark.tasks.map((task, k) => (
            <div className="box" key={k}>
              <b>{t('Task {n}', { n: k + 1 })}</b>
              <p className="tx">{task.corrected}</p>
              <p>{pick(task.en, task.fr)}</p>
            </div>
          ))}
      <button className="wide" onClick={onBack}>
        {t('Back to tests')}
      </button>
    </div>
  )
}

export default function TestsTab(_props: TabProps) {
  const { lang, toast } = useApp()
  const [spec, setSpec] = useState<ExamSpec | null>(null)
  const [setup, setSetup] = useState<Setup>({ level: 'A1', module: 'Lesen' })
  const [running, setRunning] = useState(false)
  const [result, setResult] = useState<Result | null>(null)

  const [best, setBest] = useState<Record<string, number>>({})

  const loadScores = useCallback(() => {
    api.exams.scores().then(
      (list) => setBest(Object.fromEntries(list.map((s) => [s.level + s.module, s.best]))),
      () => {},
    )
  }, [])

  useEffect(() => {
    api.exams.spec().then(setSpec, (e) => toast(errMsg(e)))
    loadScores()
  }, [toast, loadScores])

  if (lang !== 'de')
    return (
      <p className="mu">{t('Mock exams are only available for German for now. Switch the language at the top.')}</p>
    )
  if (!spec) return <p className="mu">{t('Loading…')}</p>

  if (running)
    return (
      <ExamRunner
        setup={setup}
        spec={spec}
        onQuit={() => setRunning(false)}
        onDone={(r) => {
          setRunning(false)
          setResult(r)
          window.scrollTo(0, 0)
          api.exams.recordScore(r.level, r.module, r.pc).then(loadScores, () => {})
        }}
      />
    )

  if (result) return <ResultView r={result} passMark={spec.passMark} onBack={() => setResult(null)} />

  const { minutes, parts } = spec.exams[setup.level][setup.module]
  const myBest = best[setup.level + setup.module]
  const questions = parts.reduce((a, p) => a + (p.questions ?? 0), 0)

  return (
    <div className="narrow">
      <div className="box">
        <b>{t('Mock exam')}</b>
        <div className="row">
          <select value={setup.level} onChange={(e) => setSetup((s) => ({ ...s, level: e.target.value as Level }))}>
            {LEVELS.map((l) => (
              <option key={l}>{l}</option>
            ))}
          </select>
          <select
            value={setup.module}
            onChange={(e) => setSetup((s) => ({ ...s, module: e.target.value as ExamModule }))}
          >
            {MODULES.map((m) => (
              <option key={m.id} value={m.id}>
                {t(m.label)}
              </option>
            ))}
          </select>
        </div>
        <p className="mu">
          {t('{m} min, {n} parts', { m: minutes, n: parts.length })}
          {setup.module === 'Schreiben' ? '' : ', ' + t('{n} questions', { n: questions })}.{' '}
          {t('Pass mark {n}%.', { n: spec.passMark })}
          {myBest != null && ' ' + t('Your best: {n}%.', { n: myBest })}
        </p>
        <button className="wide" onClick={() => setRunning(true)}>
          {t('Start')}
        </button>
      </div>
      <p className="mu">
        {t(
          'Modelled on the Goethe-Zertifikat, with new AI-written tasks each time, so treat scores as estimates. Speaking isn’t included.',
        )}
      </p>
    </div>
  )
}
