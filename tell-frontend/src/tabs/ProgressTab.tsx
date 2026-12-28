import { Flame, Medal, Trophy } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'
import type { TabProps } from '../App'
import { api, errMsg } from '../lib/api'
import { t, uiLang } from '../lib/i18n'
import { activity } from '../lib/progress'
import { LANGS } from '../lib/lang'
import type { DayStats, Leaderboard, Lang, Progress } from '../lib/types'

const WEEKS = 20 // the calendar: the last 20 weeks, one column per week (Monday on top)

const METRICS = [
  { id: 'reviews', label: 'Flashcards' },
  { id: 'added', label: 'Words added' },
  { id: 'learned', label: 'Learned' },
  { id: 'written', label: 'Written' },
] as const
type Metric = (typeof METRICS)[number]['id']

const dayLabel = (day: string, long = false) =>
  new Date(day + 'T12:00:00').toLocaleDateString(uiLang(), {
    weekday: long ? 'long' : 'short',
    day: 'numeric',
    month: long ? 'long' : 'short',
  })

/** The daily follow-up: the streak, today, a calendar of the last months and a 30-day chart. */
export default function ProgressTab({ active }: TabProps) {
  const [p, setP] = useState<Progress | null>(null)
  const [error, setError] = useState('')
  const [picked, setPicked] = useState<string | null>(null)
  const [metric, setMetric] = useState<Metric>('reviews')

  // Fresh numbers each time the page is opened (all languages together).
  useEffect(() => {
    if (!active) return
    api
      .progress(WEEKS * 7)
      .then((r) => {
        setP(r)
        setError('')
      })
      .catch((e) => setError(errMsg(e)))
  }, [active])

  if (error) return <p className="mu">{error}</p>
  if (!p) return <p className="mu">{t('Loading…')}</p>
  const shown = (picked && p.days.find((d) => d.day === picked)) || p.today
  return (
    <div className="split prog">
      <div>
        <div className="box">
          <div className="prog-streak">
            <Flame size={34} aria-hidden className={activity(p.today) ? 'lit' : ''} />
            <div>
              <b>{t(p.streak === 1 ? '{n} day' : '{n} days', { n: p.streak })}</b>
              <span className="mu">
                {t(
                  p.streak === 0
                    ? 'No streak yet: review a few cards to start one'
                    : activity(p.today)
                      ? 'in a row, today included'
                      : 'in a row: do something today to keep it',
                )}
              </span>
            </div>
          </div>
          <div className="stat-row">
            <div>
              <b>{p.best}</b>
              <span>
                <Trophy size={12} aria-hidden /> {t('best streak')}
              </span>
            </div>
            <div>
              <b>{p.xp.toLocaleString(uiLang())}</b>
              <span title={t('{xp} XP this week', { xp: p.weekXp.toLocaleString(uiLang()) })}>XP</span>
            </div>
            <div>
              <b>{p.activeDays}</b>
              <span>{t('active days')}</span>
            </div>
            <div>
              <b>{p.days.reduce((n, d) => n + d.learned, 0)}</b>
              <span title={t('in the last {n} weeks', { n: WEEKS })}>{t('words learned')}</span>
            </div>
          </div>
        </div>
        <DayCard d={shown} isToday={shown.day === p.today.day} />
      </div>
      <div>
        <Ranking active={active} />
        <div className="box">
          <h3>{t('Last {n} weeks', { n: WEEKS })}</h3>
          <Calendar days={p.days} picked={shown.day} onPick={setPicked} />
        </div>
        <div className="box">
          <h3>{t('Last {n} days', { n: 30 })}</h3>
          <div className="chips" role="group" aria-label={t('What to show')}>
            {METRICS.map((m) => (
              <button
                key={m.id}
                className={'chip' + (metric === m.id ? ' on' : '')}
                aria-pressed={metric === m.id}
                onClick={() => setMetric(m.id)}
              >
                {t(m.label)}
              </button>
            ))}
          </div>
          <Bars days={p.days.slice(-30)} metric={metric} picked={shown.day} onPick={setPicked} />
        </div>
      </div>
    </div>
  )
}

/** One day's numbers: today, or the day picked in the calendar or chart. */
function DayCard({ d, isToday }: { d: DayStats; isToday: boolean }) {
  const pct = d.reviews ? Math.round((100 * d.correct) / d.reviews) : null
  const rows: [string, number | string][] = [
    ['Flashcards reviewed', d.reviews],
    ['Answered right', pct === null ? '–' : `${d.correct} (${pct}%)`],
    ['Words added', d.added],
    ['Words learned', d.learned],
    ['Sentences written', d.written],
    ['Translations practised', d.practiced],
    ['Messages to your buddy', d.talked],
  ]
  return (
    <div className="box prog-day">
      <h3>{isToday ? t('Today') : dayLabel(d.day, true)}</h3>
      <dl>
        {rows.map(([k, v]) => (
          <div key={k} className={v ? '' : 'zero'}>
            <dt>{t(k)}</dt>
            <dd>{v}</dd>
          </div>
        ))}
      </dl>
    </div>
  )
}

/** Squares for each day, darker when more was done; weeks are columns, Monday on top. */
function Calendar({ days, picked, onPick }: { days: DayStats[]; picked: string; onPick: (d: string) => void }) {
  const { cells, max } = useMemo(() => {
    // Pad the start so the first column begins on a Monday.
    const first = new Date(days[0].day + 'T12:00:00')
    const pad = (first.getDay() + 6) % 7
    return {
      cells: [...Array<DayStats | null>(pad).fill(null), ...days],
      max: Math.max(1, ...days.map(activity)),
    }
  }, [days])
  const level = (d: DayStats) => {
    const a = activity(d)
    return a === 0 ? 0 : Math.min(4, 1 + Math.floor((3 * a) / max))
  }
  return (
    <>
      <div className="prog-cal" role="grid" aria-label={t('Activity per day')}>
        {cells.map((d, i) =>
          d ? (
            <button
              key={d.day}
              className={`l${level(d)}` + (d.day === picked ? ' sel' : '')}
              onClick={() => onPick(d.day)}
              title={`${dayLabel(d.day)}: ${t('{n} cards', { n: d.reviews })}, ${t('{n} words added', { n: d.added })}`}
              aria-label={`${dayLabel(d.day, true)}: ${t('{n} things done', { n: activity(d) })}`}
            />
          ) : (
            <span key={'pad' + i} />
          ),
        )}
      </div>
      <div className="prog-legend mu small" aria-hidden>
        {t('Less')} <i className="l0" />
        <i className="l1" />
        <i className="l2" />
        <i className="l3" />
        <i className="l4" /> {t('More')}
      </div>
    </>
  )
}

/** A bar per day for one number (flashcards, words added…). */
function Bars({
  days,
  metric,
  picked,
  onPick,
}: {
  days: DayStats[]
  metric: Metric
  picked: string
  onPick: (d: string) => void
}) {
  const top = Math.max(0, ...days.map((d) => d[metric]))
  const max = Math.max(1, top)
  const total = days.reduce((n, d) => n + d[metric], 0)
  return (
    <>
      <div className="prog-bars">
        {days.map((d) => (
          <button
            key={d.day}
            className={d.day === picked ? 'sel' : ''}
            onClick={() => onPick(d.day)}
            title={`${dayLabel(d.day)}: ${d[metric]}`}
            aria-label={`${dayLabel(d.day, true)}: ${d[metric]}`}
          >
            <i style={{ height: `${(100 * d[metric]) / max}%` }} />
          </button>
        ))}
      </div>
      <div className="prog-axis mu small">
        <span>{dayLabel(days[0].day)}</span>
        <span>{t('{n} in 30 days · best {top}/day', { n: total, top })}</span>
        <span>{t('today')}</span>
      </div>
    </>
  )
}

/** What earns XP, as the server counts it (services/xp.py). */
const EARN = [
  ['Flashcard answered', '1'],
  ['…and you knew it', '+1'],
  ['Word learned (box 4)', '10'],
  ['Word added', '2'],
  ['Sentence written or translated', '5'],
  ['Message to your buddy', '2'],
  ['Lesson validated (first time)', '70'],
  ['Mock exam module (first time)', '30'],
  ['Each day of your streak', '10 → 100'],
] as const

/** The leaderboard: everyone's XP this week or since the start, your own line marked (also when you're further down
 * or left the board). */
function Ranking({ active }: { active: boolean }) {
  const [period, setPeriod] = useState<'week' | 'all'>('week')
  const [b, setB] = useState<Leaderboard | null>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    if (!active) return
    let live = true
    api.leaderboard.get(period).then(
      (r) => live && (setB(r), setError('')),
      (e) => live && setError(errMsg(e)),
    )
    return () => {
      live = false
    }
  }, [active, period])
  const meBelow = b?.me && !b.rows.some((r) => r.me) ? b.me : null
  return (
    <div className="box ranking">
      <h3>
        <Medal className="i" aria-hidden /> {t('Leaderboard')}
      </h3>
      <div className="chips" role="group" aria-label={t('Period')}>
        {(['week', 'all'] as const).map((x) => (
          <button
            key={x}
            className={'chip' + (period === x ? ' on' : '')}
            aria-pressed={period === x}
            onClick={() => setPeriod(x)}
          >
            {t(x === 'week' ? 'This week' : 'All time')}
          </button>
        ))}
      </div>
      {error ? (
        <p className="mu">{error}</p>
      ) : !b ? (
        <p className="mu">{t('Loading…')}</p>
      ) : (
        <>
          {b.rows.length ? (
            <ol className="ranks">
              {b.rows.map((r) => (
                <RankRow key={r.rank} r={r} />
              ))}
            </ol>
          ) : (
            <p className="mu">{t('Nobody has earned XP yet this week: be the first!')}</p>
          )}
          {meBelow && (
            <ol className="ranks me-below">
              <RankRow r={meBelow} />
            </ol>
          )}
          {b.hidden && (
            <p className="mu small">{t('You left the leaderboard: others don’t see you. Settings brings you back.')}</p>
          )}
        </>
      )}
      <details className="earn">
        <summary>{t('How to earn XP')}</summary>
        <table>
          <tbody>
            {EARN.map(([what, n]) => (
              <tr key={what}>
                <td>{t(what)}</td>
                <td>{n}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  )
}

function RankRow({ r }: { r: Leaderboard['rows'][number] }) {
  const lang = LANGS[r.lang as Lang]
  return (
    <li className={r.me ? 'me' : ''}>
      <span className="rank">{r.rank || '–'}</span>
      {r.picture ? (
        <img src={r.picture} alt="" referrerPolicy="no-referrer" />
      ) : (
        <span className="avatar">{r.name[0]}</span>
      )}
      <span className="who">
        <b>{r.me ? t('{name} (you)', { name: r.name }) : r.name}</b>
        {lang && <span className="mu small">{t(lang.name)}</span>}
      </span>
      {r.streak > 0 && (
        <span className="mu small" title={t('{n}-day streak', { n: r.streak })}>
          <Flame size={12} aria-hidden /> {r.streak}
        </span>
      )}
      <b className="pts">{t('{xp} XP', { xp: r.xp.toLocaleString(uiLang()) })}</b>
    </li>
  )
}
