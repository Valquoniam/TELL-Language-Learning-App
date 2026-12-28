import { Check, Languages, Mic, MicOff, RotateCcw, Send, Volume2, VolumeX, X } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import type { TabId, TabProps } from '../App'
import { Headword, Modal, Spoken, TypeTag, Why } from '../components/common'
import { WordExample, WordForms } from '../components/Lookup'
import { api, errMsg } from '../lib/api'
import { useApp } from '../lib/context'
import { gloss, t } from '../lib/i18n'
import { LANGS, LEVELS, store } from '../lib/lang'
import { useIsDesktop } from '../lib/media'
import { speak } from '../lib/speech'
import { findInDeck, formIndex, recognition, tokenize, type FormIndex } from '../lib/talk'
import type { ChatTurn, Entry, Level, Word } from '../lib/types'
import { findSame } from '../lib/words'

const TOPICS = [
  '',
  'Small talk',
  'Food and cooking',
  'At the café',
  'Shopping',
  'Travel',
  'Work',
  'Hobbies and sport',
  'Family and friends',
  'Weekend plans',
  'Films, books and music',
  'At the doctor',
  'Where I live',
]
const BUDDY: Record<string, string> = {
  de: 'Lena',
  es: 'Lucía',
  it: 'Giulia',
  pt: 'Inês',
  sv: 'Astrid',
  nl: 'Sanne',
  fr: 'Camille',
  ru: 'Катя',
  sw: 'Neema',
}

type Tapped = { word: string; line: string; after: string[] }

function load(lang: string): ChatTurn[] {
  try {
    const v = JSON.parse(store.get('talk:' + lang) ?? '[]')
    return Array.isArray(v) ? v : []
  } catch {
    return []
  }
}

/** Chat with a buddy who answers in the language, at the level chosen. Tap any word to see or make its card. */
export default function TalkTab({ goTo }: TabProps) {
  const { lang, words, toast } = useApp()
  const buddy = BUDDY[lang] ?? 'Alex'
  const tts = LANGS[lang].tts
  const [lvl, setLvl] = useState<Level>(() => (store.get('talk-lvl') as Level) || 'A2')
  const [topic, setTopic] = useState(() => store.get('talk-topic') ?? '')
  const [voice, setVoice] = useState(() => store.get('talk-voice') === '1')
  const [turns, setTurnsState] = useState<ChatTurn[]>(() => load(lang))
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [failed, setFailed] = useState(false)
  const [tapped, setTapped] = useState<Tapped | null>(null)
  const [listening, setListening] = useState(false)
  const rec = useRef<{ stop: () => void } | null>(null)
  const end = useRef<HTMLDivElement>(null)
  const desktop = useIsDesktop()
  const index = useMemo(() => formIndex(words), [words])

  const setTurns = (t: ChatTurn[]) => {
    setTurnsState(t)
    store.set('talk:' + lang, JSON.stringify(t.slice(-60)))
  }
  const pick =
    <T,>(key: string, set: (v: T) => void) =>
    (v: T) => (set(v), store.set(key, String(v)))

  useEffect(() => {
    end.current?.scrollIntoView?.({ behavior: 'smooth', block: 'nearest' })
  }, [turns.length, busy])

  /** Ask the buddy for its next message after `history`. */
  const ask = async (history: ChatTurn[]) => {
    setBusy(true)
    setFailed(false)
    try {
      const r = await api.ai.chat({
        lang,
        lvl,
        topic,
        messages: history.map(({ role, text }) => ({ role, text })),
      })
      const last = history[history.length - 1]
      const before = last?.role === 'me' ? [...history.slice(0, -1), { ...last, fix: r.fix, tip: r.tip }] : history
      setTurns([...before, { role: 'buddy', text: r.reply, en: r.en }])
      if (voice) void speak(r.reply, tts)
    } catch (e) {
      setFailed(true)
      toast(errMsg(e))
    }
    setBusy(false)
  }

  const send = () => {
    const t = text.trim()
    if (!t || busy) return
    rec.current?.stop()
    const history: ChatTurn[] = [...turns, { role: 'me', text: t }]
    setTurns(history)
    setText('')
    ask(history)
  }

  const restart = () => {
    window.speechSynthesis?.cancel()
    setTurns([])
    setTapped(null)
    setFailed(false)
  }

  const Rec = recognition()
  const listen = () => {
    if (!Rec) return toast(t('Speech input isn’t available in this browser (try Chrome or Edge)'))
    if (listening) return rec.current?.stop()
    const r = new Rec()
    r.lang = tts
    r.interimResults = false
    r.continuous = false
    const start = text
    r.onresult = (e) => {
      const said = Array.from(e.results, (x) => x[0].transcript).join(' ')
      setText((start ? start + ' ' : '') + said)
    }
    r.onerror = (e) => e.error !== 'aborted' && e.error !== 'no-speech' && toast(t('Microphone:') + ' ' + e.error)
    r.onend = () => setListening(false)
    rec.current = r
    setListening(true)
    r.start()
  }

  const panel = tapped && (
    <WordPanel
      key={tapped.word + '|' + tapped.line}
      tapped={tapped}
      index={index}
      goTo={(t, id) => {
        if (!desktop) setTapped(null) // leave the modal behind
        goTo(t, id)
      }}
      onClose={desktop ? () => setTapped(null) : undefined} // the modal has its own Close
    />
  )

  return (
    <div className="split">
      <div className="split-a">
        <div className="box talk-head">
          <div className="row">
            <label className="fl on">
              <span>{t('{name} talks at level', { name: buddy })}</span>
              <select value={lvl} onChange={(e) => pick('talk-lvl', setLvl)(e.target.value as Level)}>
                {LEVELS.map((l) => (
                  <option key={l} value={l}>
                    {t('Level {l}', { l })}
                  </option>
                ))}
              </select>
            </label>
            <label className="fl on">
              <span>{t('Topic')}</span>
              <select value={topic} onChange={(e) => pick('talk-topic', setTopic)(e.target.value)}>
                {TOPICS.map((tp) => (
                  <option key={tp} value={tp}>
                    {t(tp || 'Any topic')}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <div className="row talk-tools">
            <button
              className={'g small' + (voice ? ' sel' : '')}
              onClick={() => pick('talk-voice', (v: string) => setVoice(v === '1'))(voice ? '0' : '1')}
              aria-pressed={voice}
              title={t('Read the buddy’s answers aloud')}
            >
              {voice ? <Volume2 className="i" /> : <VolumeX className="i" />}
              {t(voice ? 'Voice on' : 'Voice off')}
            </button>
            {turns.length > 0 && (
              <button className="g small" onClick={restart}>
                <RotateCcw className="i" />
                {t('New conversation')}
              </button>
            )}
          </div>
        </div>

        <div className="talk" aria-live="polite">
          {!turns.length && !busy && (
            <div className="box talk-empty">
              <b>{t('Talk with {name}', { name: buddy })}</b>
              <p className="mu">
                {t(
                  '{name} is a friendly native speaker who answers in {lang} at level {lvl}. Write (or speak) in {lang}; your mistakes get a gentle correction. Tap any word to see its card, or to make one and add it to your deck.',
                  { name: buddy, lang: t(LANGS[lang].name), lvl },
                )}
              </p>
              <button onClick={() => ask([])}>{t('Let {name} start', { name: buddy })}</button>
            </div>
          )}
          {turns.map((turn, i) => (
            <Bubble
              key={i}
              t={turn}
              index={index}
              tts={tts}
              onWord={(word, after) => setTapped({ word, line: turn.text, after })}
            />
          ))}
          {busy && (
            <div className="msg buddy">
              <div className="bubble typing" aria-label={t('{name} is typing', { name: buddy })}>
                <span />
                <span />
                <span />
              </div>
            </div>
          )}
          {failed && !busy && (
            <button className="g" onClick={() => ask(turns)}>
              {t('Try again')}
            </button>
          )}
          <div ref={end} />
        </div>

        <div className="box talk-input">
          <Spoken text={text}>
            <textarea
              rows={2}
              value={text}
              lang={tts}
              placeholder={t('Write to {name} in {lang}…', { name: buddy, lang: t(LANGS[lang].name) })}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
                  e.preventDefault()
                  send()
                }
              }}
            />
          </Spoken>
          <div className="row">
            <button
              className={'g' + (listening ? ' sel' : '')}
              onClick={listen}
              aria-label={t(listening ? 'Stop listening' : 'Speak')}
              title={listening ? t('Stop listening') : t('Speak in {lang}', { lang: t(LANGS[lang].name) })}
            >
              {listening ? <MicOff className="i" /> : <Mic className="i" />}
              {t(listening ? 'Listening…' : 'Speak')}
            </button>
            <button onClick={send} disabled={busy || !text.trim()}>
              <Send className="i" />
              {t('Send')}
            </button>
          </div>
        </div>
        <p className="mu small talk-legend">
          <span className="sw known">{t('Underlined')}</span> {t('words are already in your deck.')}
        </p>
      </div>

      <div className="split-b sticky">
        {desktop &&
          (panel || (
            <div className="box placeholder">{t('Click any word of the conversation to see its card here.')}</div>
          ))}
      </div>
      {!desktop && tapped && (
        <Modal open onClose={() => setTapped(null)}>
          {panel}
        </Modal>
      )}
    </div>
  )
}

function Bubble({
  t: turn,
  index,
  tts,
  onWord,
}: {
  t: ChatTurn
  index: FormIndex
  tts: string
  onWord: (word: string, after: string[]) => void
}) {
  const [showEn, setShowEn] = useState(false)
  const tokens = tokenize(turn.text)
  const words = tokens.flatMap((k) => ('word' in k ? [k.word] : []))
  return (
    <div className={'msg ' + turn.role}>
      <div className="bubble">
        {tokens.map((k, j) =>
          'word' in k ? (
            <span key={j}>
              {k.pre}
              <span
                className={'sw' + (findInDeck(index, k.word, words.slice(k.i + 1)) ? ' known' : '')}
                role="button"
                tabIndex={0}
                onClick={() => onWord(k.word, words.slice(k.i + 1))}
                onKeyDown={(e) =>
                  (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), onWord(k.word, words.slice(k.i + 1)))
                }
              >
                {k.word}
              </span>
              {k.post}
            </span>
          ) : (
            k.space
          ),
        )}
      </div>
      {turn.role === 'buddy' ? (
        <div className="msg-tools">
          <button
            className="g small icon"
            onClick={() => void speak(turn.text, tts)}
            aria-label={t('Listen')}
            title={t('Listen')}
          >
            <Volume2 className="i" />
          </button>
          {turn.en && (
            <button
              className={'g small icon' + (showEn ? ' sel' : '')}
              onClick={() => setShowEn(!showEn)}
              aria-label={t('Translation')}
              title={t('Translation')}
            >
              <Languages className="i" />
            </button>
          )}
          {showEn && <span className="mu small">{turn.en}</span>}
        </div>
      ) : turn.fix ? (
        <div className="fix">
          <div>
            <span className="lc">{t('BETTER')}</span> {turn.fix}
          </div>
          {turn.tip && <div className="mu small">{turn.tip}</div>}
        </div>
      ) : turn.fix === '' ? (
        <div className="ok-mark" title={t('No mistakes')}>
          <Check className="i" />
        </div>
      ) : null}
    </div>
  )
}

/** The card of a tapped word: the deck's own when it has it, otherwise a new one to add. */
function WordPanel({
  tapped,
  index,
  goTo,
  onClose,
}: {
  tapped: Tapped
  index: FormIndex
  goTo: (t: TabId, open?: string) => void
  onClose?: () => void
}) {
  const [added, setAdded] = useState('')
  const inDeck = findInDeck(index, tapped.word, tapped.after)
  return (
    <div className="lookup-panel">
      {onClose && (
        <button className="g small" onClick={onClose} aria-label={t('Close')}>
          <X className="i" />
        </button>
      )}
      {inDeck ? (
        <DeckEntry w={inDeck} goTo={goTo} note={inDeck.id === added ? t('Added to your deck') : undefined} />
      ) : (
        <NewEntry tapped={tapped} goTo={goTo} onAdded={setAdded} />
      )}
    </div>
  )
}

function DeckEntry({ w, goTo, note }: { w: Word; goTo: (t: TabId, open?: string) => void; note?: string }) {
  const { lang } = useApp()
  const sents = w.sents.split('\n').filter(Boolean).slice(0, 2)
  return (
    <div className="box word-card">
      <div className="mu small in-deck">
        <Check className="i" />
        {note ?? t('In your deck')}
        {w.box ? ` · ${t('Mastery {n}/5', { n: w.box })}` : ''}
      </div>
      <b>
        <Headword lang={lang} art={w.art} word={w.word} say />
      </b>{' '}
      <TypeTag type={w.type} />
      {w.lvl && <span className="mu small"> {w.lvl}</span>}
      {w.plural && (
        <div className="mu">
          {t('Plural')}: {(lang === 'de' ? 'die ' : '') + w.plural}
        </div>
      )}
      {w.type === 'verb' && w.pp && (
        <div className="mu">
          {lang === 'de' ? 'Partizip II' : t('Past participle')}: {w.pp} {w.aux && `(${w.aux})`}
        </div>
      )}
      <div style={{ margin: '6px 0' }}>{gloss(w)}</div>
      <Why why={w.why} />
      {(w.type === 'verb' || w.type === 'adj' || !!w.conj?.length) && <WordForms conj={w.conj} />}
      {sents.map((s) => (
        <WordExample key={s} text={s} className="mu" />
      ))}
      <button className="g" style={{ marginTop: 8 }} onClick={() => goTo('deck', w.id)}>
        {t('Open in the Deck')}
      </button>
    </div>
  )
}

function NewEntry({
  tapped,
  goTo,
  onAdded,
}: {
  tapped: Tapped
  goTo: (t: TabId, open?: string) => void
  onAdded: (id: string) => void
}) {
  const { lang, words, upsert, toast } = useApp()
  const [entry, setEntry] = useState<Entry | null>(null)
  const [err, setErr] = useState('')
  const [attempt, setAttempt] = useState(0)
  const [adding, setAdding] = useState(false)
  const [added, setAdded] = useState(false)

  useEffect(() => {
    let live = true
    api.ai.lookup(lang, tapped.word, tapped.line).then(
      (r) => live && setEntry(r),
      (e) => live && setErr(errMsg(e)),
    )
    return () => {
      live = false
    }
  }, [lang, tapped.word, tapped.line, attempt])

  if (!entry)
    return (
      <div className="box">
        <b>{tapped.word}</b>
        <div className="mu">{err ? t('Couldn’t look this up: {err}', { err }) : t('Making its card…')}</div>
        {err && (
          <button className="g" style={{ marginTop: 8 }} onClick={() => (setErr(''), setAttempt((a) => a + 1))}>
            {t('Try again')}
          </button>
        )}
      </div>
    )

  const art = entry.art in LANGS[lang].arts ? entry.art : ''
  // The base form ("gehen" for "ging") may already be in the deck
  const same = findSame(words, entry.word, art)
  if (same)
    return (
      <DeckEntry
        w={same}
        goTo={goTo}
        note={added ? t('Added to your deck') : t('In your deck as “{word}”', { word: same.word })}
      />
    )

  const sentence = entry.sentences?.[0] || tapped.line
  const add = async () => {
    setAdding(true)
    try {
      const w = await api.words.create({
        lang,
        type: entry.type,
        lvl: entry.lvl,
        art,
        word: entry.word,
        plural: entry.plural,
        en: entry.en,
        fr: entry.fr,
        de: entry.de ?? '',
        it: entry.it ?? '',
        note: entry.note ?? '',
        sents: [sentence, tapped.line].filter((s, i, a) => s && a.indexOf(s) === i).join('\n'),
      })
      setAdded(true)
      onAdded(w.id)
      upsert(w)
    } catch (e) {
      toast(errMsg(e))
    }
    setAdding(false)
  }

  return (
    <div className="box word-card">
      <div className="mu small">{t('New card')}</div>
      <b>
        <Headword lang={lang} art={art} word={entry.word} say />
      </b>{' '}
      <TypeTag type={entry.type} />
      {entry.lvl && <span className="mu small"> {entry.lvl}</span>}
      {entry.plural && (
        <div className="mu">
          {t('Plural')}: {(lang === 'de' ? 'die ' : '') + entry.plural}
        </div>
      )}
      <div style={{ margin: '6px 0' }}>{gloss(entry)}</div>
      {entry.note && <div className="mu small">{entry.note}</div>}
      <div className="mu">
        <i>{sentence}</i>
      </div>
      <button style={{ marginTop: 8 }} onClick={add} disabled={adding}>
        {t(adding ? 'Adding…' : '+ Add to my deck')}
      </button>
    </div>
  )
}
