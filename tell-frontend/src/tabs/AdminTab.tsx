/** The admin page (admins only, opened from the header): how many people use the app, who they are, what they learn,
 * and the feedback they left. An admin can make someone else admin. */
import { Check, RotateCcw, Shield, ShieldOff, Trash2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import type { TabProps } from '../App'
import { api, errMsg } from '../lib/api'
import { useApp } from '../lib/context'
import { t, uiLang, uiLangName, type UiLang } from '../lib/i18n'
import { LANGS } from '../lib/lang'
import type { AdminStats, AdminUser, FeedbackItem, Lang } from '../lib/types'
import { scale } from '../lib/chart'

const learnName = (l: string) => (l in LANGS ? t(LANGS[l as Lang].name) : l || '–')
const appName = (l: string) => (['en', 'fr', 'de', 'it'].includes(l) ? uiLangName(l as UiLang) : l || '–')
const when = (ms: number) =>
  ms
    ? new Date(ms).toLocaleString(uiLang(), { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
    : '–'
const shortDay = (d: string) =>
  new Date(d + 'T12:00:00Z').toLocaleDateString(uiLang(), { day: 'numeric', month: 'short', timeZone: 'UTC' })

export default function AdminTab({ active }: TabProps) {
  const { toast } = useApp()
  const [stats, setStats] = useState<AdminStats | null>(null)
  const [users, setUsers] = useState<AdminUser[]>([])
  const [feedback, setFeedback] = useState<FeedbackItem[]>([])
  const [error, setError] = useState('')

  const load = () =>
    Promise.all([api.admin.stats(), api.admin.users(), api.admin.feedback()]).then(
      ([s, u, f]) => (setStats(s), setUsers(u), setFeedback(f), setError('')),
      (e) => setError(errMsg(e)),
    )
  useEffect(() => {
    if (active) load()
  }, [active])

  const act = async (f: () => Promise<unknown>) => {
    try {
      await f()
      await load()
    } catch (e) {
      toast(errMsg(e))
    }
  }

  if (error) return <p className="mu">{error}</p>
  if (!stats) return <p className="mu">{t('Loading…')}</p>
  const { top, ticks } = scale(Math.max(0, ...stats.days.map((d) => d.users)))

  return (
    <div className="admin">
      <div className="split">
        <div className="split-a">
          <div className="box">
            <h3>{t('Users')}</h3>
            <div className="stat-row">
              <div>
                <b>{stats.activeToday}</b>
                <span>{t('today')}</span>
              </div>
              <div>
                <b>{stats.active7}</b>
                <span>{t('in 7 days')}</span>
              </div>
              <div>
                <b>{stats.users}</b>
                <span>{t('in total')}</span>
              </div>
            </div>
            <p className="mu small">
              {t('{n} active in 30 days · {k} new this week', { n: stats.active30, k: stats.newUsers7 })}
            </p>
          </div>
          <div className="box">
            <h3>{t('Users per day')}</h3>
            <div className="y-chart">
              <div className="y-axis mu small" aria-hidden>
                {ticks.map((n) => (
                  <span key={n} style={{ bottom: `${(100 * n) / top}%` }}>
                    {n}
                  </span>
                ))}
              </div>
              <div className="prog-bars">
                {ticks.map((n) => (
                  <hr key={n} className="y-grid" style={{ bottom: `${(100 * n) / top}%` }} />
                ))}
                {stats.days.map((d) => (
                  <button
                    key={d.day}
                    title={`${shortDay(d.day)}: ${d.users}`}
                    aria-label={`${shortDay(d.day)}: ${d.users}`}
                  >
                    <i style={{ height: `${(100 * d.users) / top}%` }} />
                  </button>
                ))}
              </div>
            </div>
            <div className="prog-axis y-pad mu small">
              <span>{shortDay(stats.days[0].day)}</span>
              <span>{t('best: {n}/day', { n: Math.max(0, ...stats.days.map((d) => d.users)) })}</span>
              <span>{t('today')}</span>
            </div>
          </div>
        </div>
        <div className="split-b">
          <div className="box">
            <h3>{t('Languages learned')}</h3>
            <ul className="lang-list">
              {stats.learning.map((l) => (
                <li key={l.lang}>
                  <span>{learnName(l.lang)}</span>
                  <b>{l.users}</b>
                </li>
              ))}
              {!stats.learning.length && <li className="mu">{t('No words yet')}</li>}
            </ul>
            <h3>{t('App language')}</h3>
            <ul className="lang-list">
              {stats.appLangs.map((l) => (
                <li key={l.lang}>
                  <span>{appName(l.lang)}</span>
                  <b>{l.users}</b>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      <div className="box">
        <h3>{t('Feedback')}</h3>
        {!feedback.length && <p className="mu">{t('No feedback yet.')}</p>}
        {feedback.map((f) => (
          <div key={f.id} className={'feedback-item' + (f.done ? ' done' : '')}>
            <div className="mu small">
              {f.userName || f.userEmail} · {when(f.createdAt)}
              {f.page && ' · ' + f.page}
              {f.lang && ' · ' + learnName(f.lang)}
            </div>
            <p>{f.text}</p>
            <div className="row">
              <button className="g small" onClick={() => act(() => api.admin.setDone(f.id, !f.done))}>
                {f.done ? <RotateCcw className="i" aria-hidden /> : <Check className="i" aria-hidden />}
                {t(f.done ? 'Reopen' : 'Done')}
              </button>
              <button className="g small" onClick={() => act(() => api.admin.removeFeedback(f.id))}>
                <Trash2 className="i" aria-hidden />
                {t('Delete')}
              </button>
            </div>
          </div>
        ))}
      </div>

      <div className="box">
        <h3>{t('Who uses the app')}</h3>
        <div className="admin-users">
          <table>
            <thead>
              <tr>
                <th>{t('User')}</th>
                <th>{t('Last seen')}</th>
                <th>{t('Learning')}</th>
                <th>{t('Words')}</th>
                <th>{t('Days (30)')}</th>
                <th>{t('App language')}</th>
                <th>{t('Admin')}</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id}>
                  <td>
                    <b>{u.name || '–'}</b>
                    <div className="mu small">{u.email}</div>
                  </td>
                  <td>{when(u.lastSeenAt)}</td>
                  <td>{learnName(u.mainLang)}</td>
                  <td
                    title={Object.entries(u.words)
                      .map(([l, n]) => `${learnName(l)}: ${n}`)
                      .join(', ')}
                  >
                    {Object.values(u.words).reduce((a, b) => a + b, 0)}
                  </td>
                  <td>{u.daysActive}</td>
                  <td>{appName(u.uiLang)}</td>
                  <td>
                    {u.adminByConfig ? (
                      <span className="mu small" title={t('Set on the server (TELL_ADMIN_EMAILS)')}>
                        <Shield size={14} aria-hidden /> {t('Owner')}
                      </span>
                    ) : (
                      <button
                        className={'g small' + (u.admin ? ' sel' : '')}
                        onClick={() => act(() => api.admin.setAdmin(u.id, !u.admin))}
                      >
                        {u.admin ? <ShieldOff className="i" aria-hidden /> : <Shield className="i" aria-hidden />}
                        {t(u.admin ? 'Remove admin' : 'Make admin')}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
