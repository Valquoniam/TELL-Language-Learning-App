import { ChevronLeft, Languages, Pencil, X } from 'lucide-react'
import { useEffect, useState } from 'react'
import type { TabProps } from '../App'
import { DeleteButton, EntryCard, Modal } from '../components/common'
import { api, errMsg } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { t, uiLang } from '../lib/i18n'
import { cleanWord } from '../lib/lang'
import { useIsDesktop } from '../lib/media'
import type { Entry, Song, SongTranslation } from '../lib/types'

// Lyrics are pasted by the learner from their own copy; the AI never writes them. On request it translates them, line
// by line, into the page language, to read under the original.

const LANG_NAME = { en: 'English', fr: 'French', de: 'German', it: 'Italian' } as const

type Token = { text: string } | { pre: string; answer: string; post: string; gap: number }

/** Split lyrics into lines of tokens, turning about 1 word in 4 (of 4+ letters) into a gap. */
function makeGaps(text: string): Token[][] {
  let g = 0
  return text.split('\n').map((line) =>
    line.split(/(\s+)/).map((t) => {
      const w = cleanWord(t)
      if (w.length >= 4 && Math.random() < 0.25) {
        const k = t.indexOf(w)
        return { pre: t.slice(0, k), answer: w, post: t.slice(k + w.length), gap: g++ }
      }
      return { text: t }
    }),
  )
}

/** The meaning of a tapped word: in a modal on phones, in the side panel on desktop. */
function Lookup({ word, line, inline, onClose }: { word: string; line: string; inline: boolean; onClose: () => void }) {
  const [attempt, setAttempt] = useState(0)
  const result = <LookupResult key={attempt} word={word} line={line} retry={() => setAttempt((a) => a + 1)} />
  if (!inline)
    return (
      <Modal open onClose={onClose}>
        {result}
      </Modal>
    )
  return (
    <div className="lookup-panel">
      <button className="g small" onClick={onClose} aria-label={t('Close')}>
        <X className="i" />
      </button>
      {result}
    </div>
  )
}

function LookupResult({ word, line, retry }: { word: string; line: string; retry: () => void }) {
  const { lang } = useApp()
  const [entry, setEntry] = useState<Entry | null>(null)
  const [err, setErr] = useState('')

  useEffect(() => {
    let live = true
    api.ai.lookup(lang, word, line).then(
      (r) => live && setEntry(r),
      (e) => live && setErr(errMsg(e)),
    )
    return () => {
      live = false
    }
  }, [lang, word, line])

  return entry ? (
    <EntryCard e={entry} />
  ) : (
    <div className="box">
      <b>{word}</b>
      <div className="mu">{err ? t('Couldn’t look this up: {err}', { err }) : t('Looking up…')}</div>
      {err && (
        <button className="g" style={{ marginTop: 8 }} onClick={retry}>
          Try again
        </button>
      )}
    </div>
  )
}

function SongView({ song, onBack, onEdit }: { song: Song; onBack: () => void; onEdit: () => void }) {
  const { toast } = useApp()
  const [mode, setMode] = useState<'read' | 'gaps'>('read')
  const [gaps, setGaps] = useState<Token[][]>([])
  const [answers, setAnswers] = useState<string[]>([])
  const [checked, setChecked] = useState(false)
  const [tapped, setTapped] = useState<{ word: string; line: string } | null>(null)
  const [vocab, setVocab] = useState<Entry[]>([])
  const [analysing, runVocab] = useAction()
  const [translation, setTranslation] = useState<SongTranslation | null>(null)
  const [showTranslation, setShowTranslation] = useState(false)
  const [translating, runTranslate] = useAction()
  const desktop = useIsDesktop()
  // A song in the page's own language is translated into English
  const target = uiLang() === song.lang ? 'en' : uiLang()

  const translate = () => {
    setMode('read')
    if (translation?.target === target) return setShowTranslation((v) => !v) // another language: translate again
    runTranslate(async () => {
      setTranslation(await api.songs.translate(song.id, uiLang()))
      setShowTranslation(true)
    })
  }

  const startGaps = () => {
    setGaps(makeGaps(song.text))
    setAnswers([])
    setChecked(false)
    setVocab([])
    setMode('gaps')
  }

  const gapCount = gaps.reduce((n, l) => n + l.filter((tok) => 'gap' in tok).length, 0)
  const correct = (tok: { answer: string; gap: number }) =>
    (answers[tok.gap] ?? '').trim().toLowerCase() === tok.answer.toLowerCase()

  const check = () => {
    let k = 0
    gaps.flat().forEach((tok) => 'gap' in tok && correct(tok) && k++)
    setChecked(true)
    toast(t('{k} / {n} correct', { k, n: gapCount }))
  }

  return (
    <>
      <div className="row center">
        <button className="g small" onClick={onBack}>
          <ChevronLeft className="i" />
          {t('Back')}
        </button>
        <b>
          {song.title}
          {song.artist && ' – ' + song.artist}
        </b>
        <button className="g small" onClick={onEdit}>
          <Pencil className="i" aria-hidden />
          {t('Edit')}
        </button>
      </div>
      <a
        className="ab"
        target="_blank"
        rel="noopener noreferrer"
        href={'https://open.spotify.com/search/' + encodeURIComponent(song.title + ' ' + song.artist)}
      >
        {t('Open in Spotify')}
      </a>
      <div className="row">
        <button className={'g' + (mode === 'read' ? ' sel' : '')} onClick={() => (setMode('read'), setVocab([]))}>
          {t('Read')}
        </button>
        <button className={'g' + (mode === 'gaps' ? ' sel' : '')} onClick={startGaps}>
          {t('Fill the gaps')}
        </button>
        <button disabled={analysing} onClick={() => runVocab(async () => setVocab(await api.songs.keyVocab(song.id)))}>
          {t(analysing ? 'Analysing…' : 'Find key vocabulary')}
        </button>
        <button className="g" disabled={translating} onClick={translate}>
          <Languages className="i" />
          {translating
            ? t('Translating…')
            : showTranslation && mode === 'read' && translation?.target === target
              ? t('Hide the translation')
              : t('Translate into {lang}', { lang: t(LANG_NAME[target]) })}
        </button>
      </div>

      <p className="mu">
        {mode === 'read'
          ? t(
              desktop
                ? 'Click any word to see its meaning and add it to your deck.'
                : 'Tap any word to see its meaning and add it to your deck.',
            )
          : t('Type the missing words, then Check.')}
      </p>
      <div className="split wide-b">
        <div className="split-a">
          <div className="box lyrics">
            {mode === 'read'
              ? song.text.split('\n').map((line, i) => (
                  <div className="line" key={i}>
                    {line.split(/(\s+)/).map((t, j) =>
                      /\S/.test(t) ? (
                        <span
                          key={j}
                          className="sw"
                          onClick={() => cleanWord(t) && setTapped({ word: cleanWord(t), line })}
                        >
                          {t}
                        </span>
                      ) : (
                        t
                      ),
                    )}
                    {showTranslation && translation?.target === target && translation.lines[i] && (
                      <div className="tl">{translation.lines[i]}</div>
                    )}
                  </div>
                ))
              : gaps.map((line, i) => (
                  <div className="line" key={i}>
                    {line.map((t, j) =>
                      'gap' in t ? (
                        <span key={j}>
                          {t.pre}
                          <input
                            className={'gap' + (checked ? (correct(t) ? ' ok' : ' bad') : '')}
                            style={{ width: t.answer.length * 0.7 + 2 + 'em' }}
                            autoCapitalize="off"
                            autoComplete="off"
                            value={checked && !correct(t) ? t.answer : (answers[t.gap] ?? '')}
                            readOnly={checked}
                            onChange={(e) =>
                              setAnswers((a) => {
                                const b = [...a]
                                b[t.gap] = e.target.value
                                return b
                              })
                            }
                          />
                          {t.post}
                        </span>
                      ) : (
                        <span key={j}>{t.text}</span>
                      ),
                    )}
                  </div>
                ))}
            {mode === 'gaps' && (
              <button onClick={check} disabled={checked}>
                {t('Check')}
              </button>
            )}
          </div>
        </div>

        <div className="split-b sticky">
          {desktop && tapped && (
            <Lookup
              key={tapped.word + '|' + tapped.line}
              inline
              word={tapped.word}
              line={tapped.line}
              onClose={() => setTapped(null)}
            />
          )}
          {desktop && !tapped && !vocab.length && (
            <div className="box placeholder">
              {mode === 'read'
                ? t('Click any word in the lyrics to see its meaning here.')
                : t('Fill in the gaps, then Check.')}
            </div>
          )}
          {vocab.map((e, i) => (
            <EntryCard key={e.word + i} e={e} />
          ))}
        </div>
      </div>
      {!desktop && tapped && (
        <Lookup
          key={tapped.word + '|' + tapped.line}
          inline={false}
          word={tapped.word}
          line={tapped.line}
          onClose={() => setTapped(null)}
        />
      )}
    </>
  )
}

export default function SongsTab(_props: TabProps) {
  const { lang, toast } = useApp()
  const [songs, setSongs] = useState<Song[]>([])
  const [loaded, setLoaded] = useState(false)
  const [open, setOpen] = useState<Song | null>(null)
  const [title, setTitle] = useState('')
  const [artist, setArtist] = useState('')
  const [lyrics, setLyrics] = useState('')
  const [saving, runSave] = useAction()
  const [editing, setEditing] = useState<Song | null>(null)

  useEffect(() => {
    api.songs.list(lang).then(
      (s) => (setSongs(s), setLoaded(true)),
      () => toast(t('Couldn’t load songs')),
    )
  }, [lang, toast])

  const clear = () => (setTitle(''), setArtist(''), setLyrics(''), setEditing(null))

  // Fill the form with a song to correct its title, artist or lyrics
  const edit = (s: Song) => {
    setOpen(null)
    setEditing(s)
    setTitle(s.title)
    setArtist(s.artist)
    setLyrics(s.text)
    requestAnimationFrame(() => document.getElementById('song-form')?.scrollIntoView({ behavior: 'smooth' }))
  }

  const save = () => {
    if (!title.trim() || !lyrics.trim()) return toast(t('Add a title and the lyrics'))
    runSave(async () => {
      if (editing) {
        const s = await api.songs.update(editing.id, { title, artist, text: lyrics })
        setSongs((l) => l.map((x) => (x.id === s.id ? s : x)))
        clear()
        toast(t('Song updated'))
        return
      }
      const s = await api.songs.create({ lang, title, artist, text: lyrics })
      setSongs((l) => [...l, s])
      clear()
      toast(t('Song saved'))
    })
  }

  const remove = async (s: Song) => {
    try {
      await api.songs.remove(s.id)
      setSongs((l) => l.filter((x) => x.id !== s.id))
      if (editing?.id === s.id) clear()
    } catch (e) {
      toast(errMsg(e))
    }
  }

  if (open) return <SongView song={open} onBack={() => setOpen(null)} onEdit={() => edit(open)} />

  return (
    <div className="split">
      <div className="split-a">
        <b className="desk" style={{ margin: '14px 0 4px' }}>
          {t('Your songs')}
        </b>
        {loaded && !songs.length && <p className="mu">{t('No songs yet. Paste lyrics below to study a song.')}</p>}
        {songs.map((s) => (
          <div className="it" key={s.id}>
            <div>
              <b>{s.title}</b>
              <div className="mu">{s.artist}</div>
            </div>
            <button className="g" onClick={() => (setOpen(s), window.scrollTo(0, 0))}>
              {t('Open')}
            </button>
            <button className="g small icon" onClick={() => edit(s)} aria-label={t('Edit')} title={t('Edit')}>
              <Pencil size={16} aria-hidden />
            </button>
            <DeleteButton onConfirm={() => remove(s)} />
          </div>
        ))}
      </div>
      <div className="split-b">
        <div className="box" id="song-form">
          <b>{editing ? t('Edit the song') : t('Add a song')}</b>
          <div className="mu">{t('Paste the lyrics from your own copy. They’re saved privately on your server.')}</div>
          <input value={title} placeholder={t('Title')} onChange={(e) => setTitle(e.target.value)} />
          <input value={artist} placeholder={t('Artist')} onChange={(e) => setArtist(e.target.value)} />
          <textarea
            rows={6}
            value={lyrics}
            placeholder={t('Paste the lyrics here…')}
            onChange={(e) => setLyrics(e.target.value)}
          />
          <div className="row">
            <button onClick={save} disabled={saving || !loaded}>
              {editing ? t('Save changes') : t('Save song')}
            </button>
            <button className="g" onClick={clear}>
              {editing ? t('Cancel') : t('Clear')}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
