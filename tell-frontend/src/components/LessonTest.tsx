import { ArrowRight, Check, GraduationCap, RotateCcw, X } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { useApp } from '../lib/context'
import { t } from '../lib/i18n'
import { LANGS } from '../lib/lang'
import { fmtGrade, grade, judge, PASS, shuffled } from '../lib/lessons'
import type { QuizItem } from '../lib/types'
import { Letters } from './common'
import { Rich } from './LessonBody'

/** What the learner answered: an option (index) or a typed text, and the points it got (1, ½ for accents, 0). */
type Answer = { pick?: number; text?: string; points: number }

/** The final test of a lesson: one question at a time, multiple choice or typed, then a grade out of 20 (PASS
 * validates the lesson) and the questions missed. */
export function LessonTest({
  items,
  best,
  onGrade,
  onNext,
}: {
  items: QuizItem[]
  best?: number
  onGrade: (g: number) => void
  onNext?: () => void
}) {
  const { uiLang } = useApp()
  const [round, setRound] = useState(0) // 0: not started; each new try gets new orders
  const [answers, setAnswers] = useState<Answer[]>([])
  const order = useMemo(() => shuffled(items, `test${round}`).map((x) => x.index), [items, round])
  const cur = answers.length < items.length ? order[answers.length] : undefined
  const [shown, setShown] = useState<Answer | null>(null) // the answer to the current question, before Next

  const start = () => {
    setAnswers([])
    setShown(null)
    setRound((r) => r + 1)
  }
  const next = () => {
    if (!shown) return
    const all = [...answers, shown]
    setAnswers(all)
    setShown(null)
    if (all.length === items.length) onGrade(grade(sum(all), items.length))
  }

  if (!round)
    return (
      <div className="test-intro box">
        <GraduationCap size={22} aria-hidden />
        <div>
          <b>{t('{n} questions on the whole lesson, graded out of 20.', { n: items.length })}</b>
          <p className="mu small">
            {t('{pass}/20 validates the lesson.', { pass: PASS })}
            {best !== undefined && ' ' + t('Your best: {grade}/20.', { grade: fmtGrade(best, uiLang) })}
          </p>
        </div>
        <button onClick={start}>{t('Start the test')}</button>
      </div>
    )

  if (cur === undefined) {
    const g = grade(sum(answers), items.length)
    const missed = order.map((qi, i) => ({ q: items[qi], a: answers[i] })).filter((x) => x.a.points < 1)
    return (
      <div className="test-end">
        <div className={'test-grade' + (g >= PASS ? ' good' : '')}>
          <span className="g-num">
            {fmtGrade(g, uiLang)}
            <small>/20</small>
          </span>
          <span>
            <b>{g >= PASS ? t('Lesson validated!') : t('Not validated yet')}</b>
            <span className="mu small">
              {g >= PASS
                ? t('{right} right answers out of {n}.', { right: fmtGrade(sum(answers), uiLang), n: items.length })
                : t('You need {pass}/20: read the lesson again, then try once more.', { pass: PASS })}
            </span>
          </span>
        </div>
        {missed.length > 0 && (
          <div className="test-missed">
            <h4>{t('To look at again')}</h4>
            <ol>
              {missed.map(({ q, a }, i) => (
                <li key={i}>
                  <Rich text={q.q} />
                  <span className="mine">
                    <X size={14} aria-hidden /> {mineText(q, a) || '—'}
                  </span>
                  <span className="right">
                    <Check size={14} aria-hidden /> {rightText(q)}
                  </span>
                  {q.why && <span className="mu small">{q.why}</span>}
                </li>
              ))}
            </ol>
          </div>
        )}
        <div className="row">
          <button className="g" onClick={start}>
            <RotateCcw size={16} aria-hidden /> {t('Take the test again')}
          </button>
          {g >= PASS && onNext && (
            <button onClick={onNext}>
              {t('Next lesson')} <ArrowRight size={16} aria-hidden />
            </button>
          )}
        </div>
      </div>
    )
  }

  const q = items[cur]
  return (
    <div className="test-run">
      <div className="test-progress">
        <span className="mu small">{t('Question {n} of {total}', { n: answers.length + 1, total: items.length })}</span>
        <div className="bar" aria-hidden>
          <span style={{ width: `${(answers.length / items.length) * 100}%` }} />
        </div>
      </div>
      <TestQuestion key={`${round}-${cur}`} q={q} shown={shown} onAnswer={setShown} onNext={next} />
    </div>
  )
}

const sum = (a: Answer[]) => a.reduce((s, x) => s + x.points, 0)
const rightText = (q: QuizItem) => (q.options.length ? q.options[q.answer] : (q.answers ?? [])[0])
const mineText = (q: QuizItem, a: Answer) => (q.options.length ? q.options[a.pick ?? -1] : a.text)

function TestQuestion({
  q,
  shown,
  onAnswer,
  onNext,
}: {
  q: QuizItem
  shown: Answer | null
  onAnswer: (a: Answer) => void
  onNext: () => void
}) {
  const { lang } = useApp()
  const [text, setText] = useState('')
  const input = useRef<HTMLInputElement>(null)
  const nextBtn = useRef<HTMLButtonElement>(null)
  const opts = useMemo(() => shuffled(q.options, q.q), [q])
  const typed = !q.options.length
  const verdict = shown && typed ? judge(shown.text ?? '', q.answers ?? []) : null

  useEffect(() => {
    if (shown) nextBtn.current?.focus()
    else input.current?.focus()
  }, [shown])

  return (
    <fieldset className="quiz-q test-q">
      <legend>
        <Rich text={q.q} />
      </legend>
      {typed ? (
        <form
          className="test-typed"
          onSubmit={(e) => {
            e.preventDefault()
            if (shown || !text.trim()) return
            const v = judge(text, q.answers ?? [])
            onAnswer({ text, points: v === 'ok' ? 1 : v === 'accents' ? 0.5 : 0 })
          }}
        >
          <div className="row">
            <input
              ref={input}
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder={t('Your answer')}
              aria-label={t('Your answer')}
              lang={LANGS[lang].tts}
              readOnly={!!shown}
              autoComplete="off"
            />
            {!shown && (
              <button className="g" disabled={!text.trim()}>
                {t('Check')}
              </button>
            )}
          </div>
          {!shown && <Letters target={input} value={text} onChange={setText} />}
        </form>
      ) : (
        <div className="quiz-opts">
          {opts.map(({ item, index }) => {
            const state = !shown ? '' : index === q.answer ? ' right' : index === shown.pick ? ' wrong' : ' dim'
            return (
              <button
                key={index}
                type="button"
                className={'quiz-opt' + state}
                onClick={() => onAnswer({ pick: index, points: index === q.answer ? 1 : 0 })}
                disabled={!!shown}
              >
                {state === ' right' && <Check size={15} aria-hidden />}
                {state === ' wrong' && <X size={15} aria-hidden />}
                {item}
              </button>
            )
          })}
        </div>
      )}
      {shown && (
        <div className="test-feedback">
          {verdict === 'ok' || (!typed && shown.points === 1) ? (
            <p className="verdict ok">
              <Check size={16} aria-hidden /> {t('Correct!')}
            </p>
          ) : verdict === 'accents' ? (
            <p className="verdict near">
              {t('Almost: check the accents (half a point).')} <b>{(q.answers ?? [])[0]}</b>
            </p>
          ) : (
            <p className="verdict no">
              {t('Expected:')} <b>{rightText(q)}</b>
            </p>
          )}
          {q.why && <p className="mu small why-line">{q.why}</p>}
          <button ref={nextBtn} onClick={onNext}>
            {t('Next')} <ArrowRight size={16} aria-hidden />
          </button>
        </div>
      )}
    </fieldset>
  )
}
