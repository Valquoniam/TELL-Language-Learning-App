import { ChevronDown, Lightbulb, Pencil, RotateCw, Sparkles, X } from 'lucide-react'
import { useEffect, useState } from 'react'
import type { TabProps } from '../App'
import { DeleteButton, Headword, LevelBadge, TypeTag, Why } from '../components/common'
import { WordExample, WordForms } from '../components/Lookup'
import { api, errMsg } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { gloss, t, uiLang } from '../lib/i18n'
import { LANGS, LEVELS, TYPE_LABEL } from '../lib/lang'
import type { EntryType, Level, Word, WordInput } from '../lib/types'
import { family } from '../lib/words'

type Status = '' | 'due' | 'new' | 'learning' | 'known'
type Sort = 'az' | 'newest' | 'weakest' | 'strongest'

interface Filters {
  q: string
  type: EntryType | ''
  lvl: Level | '' | 'none'
  status: Status
  sort: Sort
}

const EMPTY: Filters = { q: '', type: '', lvl: '', status: '', sort: 'az' }

const STATUS_LABEL: Record<Exclude<Status, ''>, string> = {
  due: 'To review now',
  new: 'New (never reviewed)',
  learning: 'Learning (mastery 1–3)',
  known: 'Known (mastery 4–5)',
}

function matches(w: Word, f: Filters, now: number) {
  const needle = f.q.trim().toLowerCase()
  if (needle && !`${w.art} ${w.word} ${w.plural} ${w.en} ${gloss(w)} ${w.note}`.toLowerCase().includes(needle))
    return false
  if (f.type && w.type !== f.type) return false
  if (f.lvl === 'none' ? w.lvl : f.lvl && w.lvl !== f.lvl) return false
  const box = w.box || 0
  if (f.status === 'due' && w.due > now) return false
  if (f.status === 'new' && box !== 0) return false
  if (f.status === 'learning' && (box < 1 || box > 3)) return false
  if (f.status === 'known' && box < 4) return false
  return true
}

const SORTS: Record<Sort, (a: Word, b: Word) => number> = {
  az: (a, b) => a.word.localeCompare(b.word),
  newest: (a, b) => b.created_at - a.created_at,
  weakest: (a, b) => a.box - b.box || a.word.localeCompare(b.word),
  strongest: (a, b) => b.box - a.box || a.word.localeCompare(b.word),
}

const COUNT: Record<EntryType | '', [string, string]> = {
  '': ['1 entry', '{n} entries'],
  word: ['1 word', '{n} words'],
  verb: ['1 verb', '{n} verbs'],
  adj: ['1 adjective', '{n} adjectives'],
  idiom: ['1 idiom', '{n} idioms'],
  pattern: ['1 construction', '{n} constructions'],
}

/** "1 verb", "12 verbs", "3 entries" */
const count = (n: number, type: EntryType | '') => t(COUNT[type][n === 1 ? 0 : 1], { n })

/** "due now", "due in 3 days"… */
function dueText(due: number, now: number) {
  if (!due || due <= now) return t('due now')
  const rtf = new Intl.RelativeTimeFormat(uiLang(), { numeric: 'auto' })
  const min = Math.round((due - now) / 60000)
  const when =
    min < 60
      ? rtf.format(min, 'minute')
      : min < 60 * 24
        ? rtf.format(Math.round(min / 60), 'hour')
        : rtf.format(Math.round(min / 1440), 'day')
  return t('due {when}', { when })
}

/** Learning progress: one leaf per Leitner box reached (0–5). */
function Progress({ box }: { box: number }) {
  return (
    <span className="progress" title={t('Mastery {n}/5', { n: box })} aria-label={t('Mastery {n} of 5', { n: box })}>
      {[1, 2, 3, 4, 5].map((i) => (
        <i key={i} className={i <= box ? 'on' : ''} />
      ))}
    </span>
  )
}

function Chips<T extends string>({
  label,
  value,
  options,
  onChange,
}: {
  label: string
  value: T
  options: [T, string][]
  onChange: (v: T) => void
}) {
  return (
    <div className="chips" role="group" aria-label={t(label)}>
      {options.map(([v, text]) => (
        <button
          key={v || 'all'}
          className={'chip' + (value === v ? ' on' : '')}
          aria-pressed={value === v}
          onClick={() => onChange(v)}
        >
          {t(text)}
        </button>
      ))}
    </div>
  )
}

/** Hand-edit a verb's participle, auxiliary and tables (or an adjective's forms): one form per line. */
function FormsEditor({ w, onDone }: { w: Word; onDone: () => void }) {
  const { lang, upsert, toast } = useApp()
  const [busy, run] = useAction()
  const [pp, setPp] = useState(w.pp)
  const [aux, setAux] = useState(w.aux)
  const [tables, setTables] = useState(() => (w.conj ?? []).map((g) => ({ name: g.name, text: g.forms.join('\n') })))
  const isVerb = w.type === 'verb'

  const save = () =>
    run(async () => {
      const conj = tables
        .map((g) => ({
          name: g.name,
          forms: g.text
            .split('\n')
            .map((x) => x.trim())
            .filter(Boolean),
        }))
        .filter((g) => g.forms.length)
      const body: Partial<WordInput> = {}
      if (isVerb && pp.trim() && pp.trim() !== w.pp) body.pp = pp.trim()
      if (isVerb && aux.trim() && aux.trim() !== w.aux) body.aux = aux.trim()
      // Tables left as they were aren't sent: a new participle or auxiliary then rewrites the compound tenses.
      if (JSON.stringify(conj) !== JSON.stringify(w.conj ?? [])) body.conj = conj
      if (Object.keys(body).length) {
        upsert(await api.words.update(w.id, body))
        toast(t('Forms saved'))
      }
      onDone()
    })

  return (
    <div className="forms-edit">
      {isVerb && (
        <div className="row">
          <label className="fl">
            <span>{lang === 'de' ? 'Partizip II' : t('Past participle')}</span>
            <input
              value={pp}
              placeholder={lang === 'de' ? 'Partizip II' : t('Past participle')}
              onChange={(e) => setPp(e.target.value)}
            />
          </label>
          {lang === 'de' ? (
            <select value={aux} onChange={(e) => setAux(e.target.value)} aria-label={t('Auxiliary')}>
              <option value="haben">mit haben</option>
              <option value="sein">mit sein</option>
            </select>
          ) : (
            <label className="fl">
              <span>{t('Auxiliary')}</span>
              <input value={aux} placeholder={t('Auxiliary')} onChange={(e) => setAux(e.target.value)} />
            </label>
          )}
        </div>
      )}
      <div className="cj cj-edit">
        {tables.map((g, i) => (
          <label key={g.name + i}>
            <b>{g.name}</b>
            <textarea
              rows={Math.max(3, g.text.split('\n').length)}
              value={g.text}
              aria-label={g.name}
              onChange={(e) => setTables((x) => x.map((y, j) => (j === i ? { ...y, text: e.target.value } : y)))}
            />
          </label>
        ))}
      </div>
      <p className="mu small">
        {t('One form per line.')}
        {isVerb && ' ' + t('Change the participle or auxiliary alone and the compound tenses follow.')}
      </p>
      <div className="row deck-actions">
        <button onClick={save} disabled={busy}>
          {t(busy ? 'Saving…' : 'Save forms')}
        </button>
        <button className="g" onClick={onDone} disabled={busy}>
          {t('Cancel')}
        </button>
      </div>
    </div>
  )
}

/** One entry of the deck: a summary line, and every detail once opened. */
interface CardProps {
  w: Word
  open: boolean
  onToggle: () => void
  /** Open another entry (from the word family). */
  onOpen: (id: string) => void
  now: number
}

function DeckCard({ w, open, onToggle, onOpen, now }: CardProps) {
  const { lang, words, upsert, drop, toast } = useApp()
  const [busy, run] = useAction()
  const [explaining, runExplain] = useAction()
  const kin = open ? family(w, words) : []

  const explain = () =>
    runExplain(async () => {
      const r = await api.words.explain(w.id)
      upsert(r)
      if (!r.why) toast(t('Nothing to take apart: it’s a simple word'))
    })
  const [editing, setEditing] = useState(false)
  const hasForms = w.type === 'verb' || w.type === 'adj'
  const sents = w.sents.split('\n').filter(Boolean)

  const regenerate = () =>
    run(async () => {
      upsert(await api.words.enrich(w.id, !!w.conj?.length))
      toast(t(w.type === 'verb' ? 'Conjugation updated' : 'Forms updated'))
    })

  const remove = async () => {
    try {
      await api.words.remove(w.id)
      drop(w.id)
    } catch (e) {
      toast(errMsg(e))
    }
  }

  return (
    <article id={'deck-' + w.id} className={'box deck-card' + (open ? ' open' : '')}>
      <div
        className="deck-head"
        role="button"
        tabIndex={0}
        aria-expanded={open}
        onClick={onToggle}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault()
            onToggle()
          }
        }}
      >
        <div className="deck-title">
          <b>
            <Headword lang={lang} art={w.art} word={w.word} say />
          </b>
          <TypeTag type={w.type} />
          <LevelBadge lvl={w.lvl} />
          <div className="mu deck-meaning">{gloss(w) || <i>{t('no translation yet')}</i>}</div>
        </div>
        <div className="deck-side">
          <Progress box={w.box || 0} />
          <span className="mu">{dueText(w.due, now)}</span>
        </div>
        <ChevronDown className="chev" size={18} aria-hidden />
      </div>

      {open && (
        <div className="deck-body">
          {w.plural && (
            <p>
              {t('Plural')}:{' '}
              <b>
                {lang === 'de' ? 'die ' : ''}
                {w.plural}
              </b>
            </p>
          )}
          {w.type === 'verb' && w.pp && (
            <p>
              {lang === 'de' ? 'Partizip II' : t('Past participle')}: <b>{w.pp}</b>
              {w.aux && (
                <span className="mu">
                  {' '}
                  · {t('auxiliary')} {w.aux}
                </span>
              )}
            </p>
          )}
          <p className="meanings">{gloss(w) || '—'}</p>
          {w.note && (
            <p className="mu">
              <Lightbulb className="i" />
              {w.note}
            </p>
          )}
          <Why why={w.why} />
          {kin.length > 0 && (
            <div className="family">
              <span className="lc">{t('FAMILY')}</span>
              {kin.map((x) => (
                <button key={x.id} className="chip" onClick={() => onOpen(x.id)}>
                  {x.word}
                </button>
              ))}
            </div>
          )}
          {editing ? (
            <FormsEditor w={w} onDone={() => setEditing(false)} />
          ) : (
            // A possessive or demonstrative (mein, dieser…) shows its forms too: they come from the starter list
            (hasForms || !!w.conj?.length) &&
            (w.conj?.length ? <WordForms conj={w.conj} /> : <p className="mu">{t('No forms yet.')}</p>)
          )}
          {sents.length > 0 && (
            <div className="sents">
              {sents.map((s, i) => (
                <WordExample key={i} text={s} />
              ))}
            </div>
          )}
          {!editing && (
            <div className="row deck-actions">
              {!w.why && (
                <button className="g" onClick={explain} disabled={explaining}>
                  <Sparkles className="i" />
                  {t(explaining ? 'Explaining…' : 'Why does it mean that?')}
                </button>
              )}
              {hasForms && !!w.conj?.length && (
                <button className="g" onClick={() => setEditing(true)}>
                  <Pencil className="i" />
                  {t('Edit forms')}
                </button>
              )}
              {hasForms && (
                <button className="g" onClick={regenerate} disabled={busy}>
                  {busy ? (
                    t('Working…')
                  ) : w.conj?.length ? (
                    <>
                      <RotateCw className="i" />
                      {t(w.type === 'verb' ? 'Regenerate conjugation' : 'Regenerate forms')}
                    </>
                  ) : (
                    t(w.type === 'verb' ? 'Conjugate' : 'Add forms')
                  )}
                </button>
              )}
              <DeleteButton onConfirm={remove} />
            </div>
          )}
        </div>
      )}
    </article>
  )
}

/** Browse the whole deck: search and filter by type, level and progress, and open any entry. */
const PAGE = 60 // entries listed at first; more on demand

export default function DeckTab({ goTo, focus }: TabProps) {
  const { lang, words, ready } = useApp()
  const [f, setF] = useState<Filters>(EMPTY)
  const [openId, setOpenId] = useState<string | null>(null)
  const [limit, setLimit] = useState(PAGE)
  // "Now" for due dates; refreshed on every interaction, since tabs stay mounted for hours.
  const [now, setNow] = useState(() => Date.now())
  const set = <K extends keyof Filters>(k: K, v: Filters[K]) => {
    setF((x) => ({ ...x, [k]: v }))
    setLimit(PAGE)
    setNow(Date.now())
  }

  /** Open an entry and bring it into view (from another tab, or from a word family). */
  const [scrollTo, setScrollTo] = useState<{ id: string } | null>(null)
  const reveal = (id: string) => {
    const all = { ...EMPTY, sort: f.sort }
    setF(all)
    setOpenId(id)
    const at = words
      .filter((w) => matches(w, all, now))
      .sort(SORTS[f.sort])
      .findIndex((w) => w.id === id)
    setLimit((n) => Math.max(n, at + 1))
    setScrollTo({ id })
  }

  // Sent here by "Already in your deck: open it": open that entry (derived during render, once per request)
  const [handled, setHandled] = useState(0)
  if (focus && focus.n !== handled) {
    setHandled(focus.n)
    reveal(focus.id)
  }
  // …then bring it into view once it is rendered
  useEffect(() => {
    if (scrollTo) document.getElementById('deck-' + scrollTo.id)?.scrollIntoView?.({ block: 'start' })
  }, [scrollTo])

  const list = words.filter((w) => matches(w, f, now)).sort(SORTS[f.sort])
  const filtered = JSON.stringify(f) !== JSON.stringify({ ...EMPTY, sort: f.sort })
  const summary = [
    filtered || list.length < 2 ? count(list.length, f.type) : t('All {list}', { list: count(list.length, '') }),
  ]
  if (f.lvl) summary.push(f.lvl === 'none' ? t('no level') : f.lvl)
  if (f.status)
    summary.push(
      t(STATUS_LABEL[f.status])
        .replace(/ \(.*\)/, '')
        .toLowerCase(),
    )

  return (
    <div className="split deck">
      <div className="split-a sticky">
        <div className="box deck-filters">
          <b>{t('Your deck')}</b>
          <input
            type="search"
            value={f.q}
            placeholder={t('Search a {lang} word, a meaning, a note…', { lang: t(LANGS[lang].name) })}
            onChange={(e) => set('q', e.target.value)}
          />
          <Chips
            label="Type"
            value={f.type}
            onChange={(v) => set('type', v)}
            options={[['', 'All'], ...(Object.entries(TYPE_LABEL) as [EntryType, string][])]}
          />
          <Chips
            label="Level"
            value={f.lvl}
            onChange={(v) => set('lvl', v)}
            options={[['', 'All levels'], ...LEVELS.map((l) => [l, l] as [Level, string]), ['none', 'No level']]}
          />
          <div className="row">
            <select
              value={f.status}
              onChange={(e) => set('status', e.target.value as Status)}
              aria-label={t('Progress')}
            >
              <option value="">{t('Any progress')}</option>
              {Object.entries(STATUS_LABEL).map(([k, v]) => (
                <option key={k} value={k}>
                  {t(v)}
                </option>
              ))}
            </select>
            <select value={f.sort} onChange={(e) => set('sort', e.target.value as Sort)} aria-label={t('Sort')}>
              <option value="az">A → Z</option>
              <option value="newest">{t('Newest first')}</option>
              <option value="weakest">{t('Least known first')}</option>
              <option value="strongest">{t('Best known first')}</option>
            </select>
          </div>
          {filtered && (
            <button className="g small" onClick={() => setF({ ...EMPTY, sort: f.sort })}>
              <X className="i" />
              {t('Clear filters')}
            </button>
          )}
        </div>
      </div>

      <div className="split-b">
        <p className="mu deck-summary">{ready ? summary.join(' · ') : t('Loading…')}</p>
        {ready && !words.length && (
          <div className="box placeholder">
            {t('Your deck is empty.')}
            <div className="row" style={{ marginTop: 12 }}>
              <button onClick={() => goTo('words')}>{t('Add a word')}</button>
              <button className="g" onClick={() => goTo('levels')}>
                {t('Load a level')}
              </button>
            </div>
          </div>
        )}
        {ready && !!words.length && !list.length && (
          <div className="box placeholder">{t('Nothing matches these filters.')}</div>
        )}
        <div className="deck-list">
          {list.slice(0, limit).map((w) => (
            <DeckCard
              key={w.id}
              w={w}
              now={now}
              onOpen={reveal}
              open={openId === w.id}
              onToggle={() => {
                setOpenId((id) => (id === w.id ? null : w.id))
                setNow(Date.now())
              }}
            />
          ))}
        </div>
        {list.length > limit && (
          <button className="g wide" onClick={() => setLimit((n) => n + PAGE)}>
            {t('Show {n} more ({left} left)', { n: Math.min(PAGE, list.length - limit), left: list.length - limit })}
          </button>
        )}
      </div>
    </div>
  )
}
