import { Lightbulb, RotateCw } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import type { TabProps } from '../App'
import {
  Forms,
  Headword,
  LevelBadge,
  Reading,
  SentenceCheck,
  Speaker,
  Spoken,
  TypeTag,
  Why,
} from '../components/common'
import { WordExample } from '../components/Lookup'
import { prefetch, sentencesOf } from '../lib/sentences'
import { api, errMsg } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { gloss, t, uiLang } from '../lib/i18n'
import { LEVELS, store, TYPE_LABEL } from '../lib/lang'
import type { CheckResult, EntryType, OptLevel, Word } from '../lib/types'
import { cardHint, cardOrder, needsForms } from '../lib/words'

interface Filters {
  lvl: OptLevel
  type: EntryType | ''
  /** "Review anyway": cards not yet due are shown too, until answered once in this round. */
  anyway: boolean
  done: ReadonlySet<string>
}

function inPool(w: Word, f: Filters, now: number, all = false) {
  return (
    (!f.lvl || w.lvl === f.lvl) &&
    (!f.type || w.type === f.type) &&
    (all || !(w.due > now) || (f.anyway && !f.done.has(w.id)))
  )
}

/** Pick a due card at random, favouring low boxes and avoiding the one just shown. */
function pickRandom(list: Word[], f: Filters, prevId: string | null): string | null {
  const now = Date.now()
  const p = list.filter((w) => inPool(w, f, now))
  if (!p.length) return null
  const c = p.filter((w) => w.id !== prevId)
  const scored = (c.length ? c : p).map((w) => [w, Math.random() / ((w.box || 0) + 1)] as const)
  scored.sort((a, b) => b[1] - a[1])
  return scored[0][0].id
}

/** One flashcard, with its own flip state and sentence check. Re-mounted for each new card. */
function CardView({ card, active, onAnswer }: { card: Word; active: boolean; onAnswer: (knew: boolean) => void }) {
  const { lang, upsert, toast } = useApp()
  const [flip, setFlip] = useState(false)
  const [enriching, setEnriching] = useState(false)
  const [text, setText] = useState('')
  const [res, setRes] = useState<CheckResult | null>(null)
  const [checking, runCheck] = useAction()

  const doFlip = async () => {
    const f = !flip
    setFlip(f)
    // A verb or adjective without its forms yet: fetch them the first time the card is turned.
    if (f && needsForms(card) && !enriching) {
      setEnriching(true)
      try {
        upsert(await api.words.enrich(card.id))
      } catch (e) {
        toast(errMsg(e))
      }
      setEnriching(false)
    }
  }

  // Keyboard: Space flips, ← again, → knew it (desktop; ignored while typing in a field).
  const keys = useRef({ doFlip, onAnswer })
  useEffect(() => {
    keys.current = { doFlip, onAnswer }
  })
  useEffect(() => {
    if (!active) return
    const onKey = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement
      if (e.ctrlKey || e.metaKey || e.altKey || el.closest('input, textarea, select, [contenteditable]')) return
      if (e.key === ' ') keys.current.doFlip()
      else if (e.key === 'ArrowLeft') keys.current.onAnswer(false)
      else if (e.key === 'ArrowRight') keys.current.onAnswer(true)
      else return
      e.preventDefault()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [active])

  const check = () => {
    if (!text.trim()) return toast(t('Write a sentence first'))
    runCheck(async () =>
      setRes(
        await api.ai.checkSentence({
          lang,
          type: card.type,
          word: card.word,
          art: card.art,
          lvl: card.lvl,
          text,
          en: card.en,
          fr: card.fr,
        }),
      ),
    )
  }

  const hint = cardHint(card)

  return (
    <>
      <div className="box fc" onClick={doFlip}>
        {flip ? (
          <>
            <div className="w">
              <Headword lang={lang} art={card.art} word={card.word} say /> <LevelBadge lvl={card.lvl} />
            </div>
            <Reading lang={lang} word={card.word} />
            {card.type === 'verb' && card.pp && (
              <div>
                {lang === 'de' ? 'Partizip II' : t('Past participle')}: <b>{card.pp}</b>
                {card.aux && <span className="mu"> ({card.aux})</span>}
              </div>
            )}
            {card.plural ? (
              <div>
                {t('Plural')}:{' '}
                <b>
                  {lang === 'de' ? 'die ' : ''}
                  {card.plural}
                </b>
              </div>
            ) : (
              card.art && <div className="mu">{t('No plural')}</div>
            )}
            <div style={{ margin: '8px 0' }}>{gloss(card)}</div>
            <Why why={card.why} />
            {(card.type === 'verb' || card.type === 'adj' || !!card.conj?.length) && <Forms conj={card.conj} />}
            {card.note && (
              <div className="mu" style={{ marginBottom: 6 }}>
                <Lightbulb className="i" />
                {card.note}
              </div>
            )}
            {sentencesOf(card.sents).map((s, i) => (
              <WordExample key={i} text={s} className="mu" />
            ))}
            {enriching && <div className="mu">{t('Loading the forms…')}</div>}
          </>
        ) : (
          <>
            <div className="w">
              {card.word} <Speaker text={card.word} /> <LevelBadge lvl={card.lvl} />
            </div>
            <TypeTag type={card.type} />
            <p className="mu">
              {hint}
              {t('Meaning?')}
              <br />
              {t('Tap to flip')}
            </p>
            <div className="mu">{t('Box {n}/5', { n: card.box || 0 })}</div>
          </>
        )}
      </div>

      <div className="row">
        <button className="g" onClick={() => onAnswer(false)}>
          {t('Again')}
        </button>
        <button onClick={() => onAnswer(true)}>{t('I knew it')}</button>
      </div>
      <p className="mu desk" style={{ textAlign: 'center', margin: '8px 0 0' }}>
        <kbd>{t('Space')}</kbd> {t('flip')} · <kbd>←</kbd> {t('again')} · <kbd>→</kbd> {t('I knew it')}
      </p>

      <div className="box">
        <div className="mu">{t('Write your own sentence with this card:')}</div>
        <Spoken text={text}>
          <textarea rows={2} value={text} placeholder={t('Your sentence…')} onChange={(e) => setText(e.target.value)} />
        </Spoken>
        <button onClick={check} disabled={checking}>
          {t(checking ? 'Checking…' : 'Check')}
        </button>
        {res && <SentenceCheck r={res} word={card.word} />}
      </div>
    </>
  )
}

export default function CardsTab({ active }: TabProps) {
  const { words, upsert, toast, lang, uiLang: ui } = useApp()
  const [f, setF] = useState<Filters>({ lvl: '', type: '', anyway: false, done: new Set() })
  const [firstMin, setFirstMin] = useState(() => store.get('wzi') || '10')
  const [curId, setCurId] = useState<string | null>(null)
  const [now, setNow] = useState(() => Date.now())
  const [seed] = useState(() => Math.floor(Math.random() * 2 ** 31)) // a new shuffle each visit

  // The chosen card, or else (first visit, filters changed, card deleted) the most urgent one.
  const pool = words.filter((w) => inPool(w, f, now))
  const chosen = pool.find((w) => w.id === curId)
  const order = cardOrder(pool, seed)
  const cur = chosen ?? order[0] ?? null
  // The next cards' sentences are translated ahead (one request), so the back of each card shows its translation
  const upcoming = order
    .slice(0, 10)
    .flatMap((w) => sentencesOf(w.sents))
    .join('\n')
  useEffect(() => {
    if (active && upcoming) prefetch(lang, ui, upcoming.split('\n'))
  }, [active, upcoming, lang, ui])

  const changeFilters = (patch: Partial<Filters>) => {
    setF((x) => ({ ...x, anyway: false, ...patch }))
    setCurId(null)
    setNow(Date.now())
  }

  const answer = async (knew: boolean) => {
    if (!cur) return
    try {
      const w = await api.words.review(cur.id, knew, +firstMin || 10)
      upsert(w)
      const nf = knew ? { ...f, done: new Set(f.done).add(cur.id) } : f
      setF(nf)
      setCurId(
        pickRandom(
          words.map((x) => (x.id === w.id ? w : x)),
          nf,
          cur.id,
        ),
      )
      setNow(Date.now())
    } catch (e) {
      toast(errMsg(e))
    }
  }

  const empty = () => {
    const all = words.filter((w) => inPool(w, f, now, true))
    if (!all.length) return <p className="mu">{t('No cards here yet.')}</p>
    const n = Math.min(...all.map((w) => w.due || 0))
    return (
      <>
        <p>
          <b>{t('All done for now.')}</b>
        </p>
        <p className="mu">
          {t('Next card due')}{' '}
          {new Date(n).toLocaleString(uiLang(), {
            weekday: 'short',
            day: 'numeric',
            month: 'short',
            hour: '2-digit',
            minute: '2-digit',
          })}
        </p>
        <div className="row">
          <button onClick={() => changeFilters({ anyway: true, done: new Set() })}>{t('Review anyway')}</button>
          <button className="g" onClick={() => setNow(Date.now())}>
            <RotateCw className="i" />
            {t('Refresh')}
          </button>
        </div>
      </>
    )
  }

  return (
    <div className="narrow">
      <div className="row">
        <select value={f.lvl} onChange={(e) => changeFilters({ lvl: e.target.value as OptLevel })}>
          <option value="">{t('All levels')}</option>
          {LEVELS.map((l) => (
            <option key={l}>{l}</option>
          ))}
        </select>
        <select value={f.type} onChange={(e) => changeFilters({ type: e.target.value as EntryType | '' })}>
          <option value="">{t('All types')}</option>
          {Object.entries(TYPE_LABEL).map(([k, v]) => (
            <option key={k} value={k}>
              {t(v)}
            </option>
          ))}
        </select>
      </div>
      <div className="row center">
        <span className="mu">{t('After “I knew it”, show again in')}</span>
        <select
          value={firstMin}
          onChange={(e) => {
            setFirstMin(e.target.value)
            store.set('wzi', e.target.value)
          }}
        >
          <option value="1">{t('1 min')}</option>
          <option value="10">{t('10 min')}</option>
          <option value="60">{t('1 hour')}</option>
          <option value="1440">{t('1 day')}</option>
        </select>
      </div>

      {cur ? (
        <CardView key={cur.id} card={cur} active={active} onAnswer={answer} />
      ) : (
        <div className="box fc">{empty()}</div>
      )}
    </div>
  )
}
