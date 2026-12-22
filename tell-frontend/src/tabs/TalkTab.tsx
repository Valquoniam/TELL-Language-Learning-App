import { Check, Languages, Mic, MicOff, RotateCcw, Send, Volume2, VolumeX, X } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import type { TabId, TabProps } from '../App'
import { Forms, Headword, Modal, TypeTag, Why } from '../components/common'
import { api, errMsg } from '../lib/api'
import { useApp } from '../lib/context'
import { LANGS, LEVELS, store } from '../lib/lang'
import { useIsDesktop } from '../lib/media'
import { findInDeck, formIndex, recognition, speak, tokenize, type FormIndex } from '../lib/talk'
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
const BUDDY: Record<string, string> = { de: 'Lena', es: 'Lucía', it: 'Giulia', pt: 'Inês', sv: 'Astrid', nl: 'Sanne' }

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
      if (voice) speak(r.reply, tts)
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
    if (!Rec) return toast('Speech input isn’t available in this browser (try Chrome or Edge)')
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
    r.onerror = (e) => e.error !== 'aborted' && e.error !== 'no-speech' && toast('Microphone: ' + e.error)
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
              <span>{buddy} talks at level</span>
              <select value={lvl} onChange={(e) => pick('talk-lvl', setLvl)(e.target.value as Level)}>
                {LEVELS.map((l) => (
                  <option key={l} value={l}>
                    Level {l}
                  </option>
                ))}
              </select>
            </label>
            <label className="fl on">
              <span>Topic</span>
              <select value={topic} onChange={(e) => pick('talk-topic', setTopic)(e.target.value)}>
                {TOPICS.map((t) => (
                  <option key={t} value={t}>
                    {t || 'Any topic'}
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
              title="Read the buddy’s answers aloud"
            >
              {voice ? <Volume2 className="i" /> : <VolumeX className="i" />}
              Voice {voice ? 'on' : 'off'}
            </button>
            {turns.length > 0 && (
              <button className="g small" onClick={restart}>
                <RotateCcw className="i" />
                New conversation
              </button>
            )}
          </div>
        </div>

        <div className="talk" aria-live="polite">
          {!turns.length && !busy && (
            <div className="box talk-empty">
              <b>Talk with {buddy}</b>
              <p className="mu">
                {buddy} is a friendly native speaker who answers in {LANGS[lang].name} at level {lvl}. Write (or speak)
                in {LANGS[lang].name}; your mistakes get a gentle correction. Tap any word to see its card, or to make
                one and add it to your deck.
              </p>
              <button onClick={() => ask([])}>Let {buddy} start</button>
            </div>
          )}
          {turns.map((t, i) => (
            <Bubble
              key={i}
              t={t}
              index={index}
              tts={tts}
              onWord={(word, after) => setTapped({ word, line: t.text, after })}
            />
          ))}
          {busy && (
            <div className="msg buddy">
              <div className="bubble typing" aria-label={`${buddy} is typing`}>
                <span />
                <span />
                <span />
              </div>
            </div>
          )}
          {failed && !busy && (
            <button className="g" onClick={() => ask(turns)}>
              Try again
            </button>
          )}
          <div ref={end} />
        </div>

        <div className="box talk-input">
          <textarea
            rows={2}
            value={text}
            placeholder={`Write to ${buddy} in ${LANGS[lang].name}…`}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
                e.preventDefault()
                send()
              }
            }}
          />
          <div className="row">
            <button
              className={'g' + (listening ? ' sel' : '')}
              onClick={listen}
              aria-label={listening ? 'Stop listening' : 'Speak'}
              title={listening ? 'Stop listening' : `Speak in ${LANGS[lang].name}`}
            >
              {listening ? <MicOff className="i" /> : <Mic className="i" />}
              {listening ? 'Listening…' : 'Speak'}
            </button>
            <button onClick={send} disabled={busy || !text.trim()}>
              <Send className="i" />
              Send
            </button>
          </div>
        </div>
        <p className="mu small talk-legend">
          <span className="sw known">Underlined</span> words are already in your deck.
        </p>
      </div>

      <div className="split-b sticky">
        {desktop &&
          (panel || <div className="box placeholder">Click any word of the conversation to see its card here.</div>)}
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
  t,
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
  const tokens = tokenize(t.text)
  const words = tokens.flatMap((k) => ('word' in k ? [k.word] : []))
  return (
    <div className={'msg ' + t.role}>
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
      {t.role === 'buddy' ? (
        <div className="msg-tools">
          <button className="g small icon" onClick={() => speak(t.text, tts)} aria-label="Listen" title="Listen">
            <Volume2 className="i" />
          </button>
          {t.en && (
            <button
              className={'g small icon' + (showEn ? ' sel' : '')}
              onClick={() => setShowEn(!showEn)}
              aria-label="Translation"
              title="Translation"
            >
              <Languages className="i" />
            </button>
          )}
          {showEn && <span className="mu small">{t.en}</span>}
        </div>
      ) : t.fix ? (
        <div className="fix">
          <div>
            <span className="lc">BETTER</span> {t.fix}
          </div>
          {t.tip && <div className="mu small">{t.tip}</div>}
        </div>
      ) : t.fix === '' ? (
        <div className="ok-mark" title="No mistakes">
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
        <button className="g small" onClick={onClose} aria-label="Close">
          <X className="i" />
        </button>
      )}
      {inDeck ? (
        <DeckEntry w={inDeck} goTo={goTo} note={inDeck.id === added ? 'Added to your deck' : undefined} />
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
        {note ?? 'In your deck'}
        {w.box ? ` · box ${w.box}/5` : ''}
      </div>
      <b>
        <Headword lang={lang} art={w.art} word={w.word} />
      </b>{' '}
      <TypeTag type={w.type} />
      {w.lvl && <span className="mu small"> {w.lvl}</span>}
      {w.plural && <div className="mu">Plural: {(lang === 'de' ? 'die ' : '') + w.plural}</div>}
      {w.type === 'verb' && w.pp && (
        <div className="mu">
          {lang === 'de' ? 'Partizip II' : 'Past participle'}: {w.pp} {w.aux && `(${w.aux})`}
        </div>
      )}
      <div style={{ margin: '6px 0' }}>
        <span className="lc">EN</span> {w.en}
        <br />
        <span className="lc">FR</span> {w.fr}
      </div>
      <Why why={w.why} />
      {(w.type === 'verb' || w.type === 'adj') && <Forms conj={w.conj} />}
      {sents.map((s) => (
        <div className="mu" key={s}>
          <i>{s}</i>
        </div>
      ))}
      <button className="g" style={{ marginTop: 8 }} onClick={() => goTo('deck', w.id)}>
        Open in the Deck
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
        <div className="mu">{err ? `Couldn’t look this up: ${err}` : 'Making its card…'}</div>
        {err && (
          <button className="g" style={{ marginTop: 8 }} onClick={() => (setErr(''), setAttempt((a) => a + 1))}>
            Try again
          </button>
        )}
      </div>
    )

  const art = entry.art in LANGS[lang].arts ? entry.art : ''
  // The base form ("gehen" for "ging") may already be in the deck
  const same = findSame(words, entry.word, art)
  if (same)
    return <DeckEntry w={same} goTo={goTo} note={added ? 'Added to your deck' : `In your deck as “${same.word}”`} />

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
      <div className="mu small">New card</div>
      <b>
        <Headword lang={lang} art={art} word={entry.word} />
      </b>{' '}
      <TypeTag type={entry.type} />
      {entry.lvl && <span className="mu small"> {entry.lvl}</span>}
      {entry.plural && <div className="mu">Plural: {(lang === 'de' ? 'die ' : '') + entry.plural}</div>}
      <div style={{ margin: '6px 0' }}>
        <span className="lc">EN</span> {entry.en}
        <br />
        <span className="lc">FR</span> {entry.fr}
      </div>
      {entry.note && <div className="mu small">{entry.note}</div>}
      <div className="mu">
        <i>{sentence}</i>
      </div>
      <button style={{ marginTop: 8 }} onClick={add} disabled={adding}>
        {adding ? 'Adding…' : '+ Add to my deck'}
      </button>
    </div>
  )
}
