/** A tapped word: its meaning in context, as an entry (base form: the infinitive of a verb…) to add to the deck,
 * or its card when the deck has it. Used by Songs (the lyrics), the Translator and the example sentences of cards,
 * which are here too (a deck word, an entry to add), so that their own examples can be tapped in turn. */
import { X } from 'lucide-react'
import { useEffect, useState } from 'react'
import { api, errMsg } from '../lib/api'
import { useApp } from '../lib/context'
import { gloss, t } from '../lib/i18n'
import { LANGS } from '../lib/lang'
import { sentencesOf } from '../lib/sentences'
import { noteWalk } from '../lib/walkthrough'
import { findSame, findWord, inDeck } from '../lib/words'
import type { Entry, Word } from '../lib/types'
import { Example, Forms, Headword, LevelBadge, Modal, Reading, TypeTag, Why } from './common'

/** The meaning of a tapped word: in a modal on phones, in the side panel on desktop. */
export function Lookup({
  word,
  line,
  inline,
  onClose,
}: {
  word: string
  line: string
  inline: boolean
  onClose: () => void
}) {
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
  const { lang, words } = useApp()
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

  // Looked up as its base form ("ging" → gehen), the deck may have it after all: then its card
  const mine = entry ? findSame(words, entry.word, entry.art) : undefined
  if (mine) return <DeckWord w={mine} />
  return entry ? (
    <EntryCard e={entry} />
  ) : (
    <div className="box">
      <b>{word}</b>
      <div className="mu">{err ? t('Couldn’t look this up: {err}', { err }) : t('Looking up…')}</div>
      {err && (
        <button className="g" style={{ marginTop: 8 }} onClick={retry}>
          {t('Try again')}
        </button>
      )}
    </div>
  )
}

/** A tapped word's card: the deck's own when it has the word (even as another form), or else looked up, to be added.
 * Clicks in the popup stay in it (a flashcard under it does not flip). */
function WordPopup({ word, line, onClose }: { word: string; line: string; onClose: () => void }) {
  const { words } = useApp()
  const known = findWord(words, word)
  useEffect(() => noteWalk('deck'), []) // the walkthrough's Deck step: a word of an example tapped
  return (
    <div onClick={(e) => e.stopPropagation()}>
      {known ? (
        <Modal open onClose={onClose}>
          <DeckWord w={known} />
        </Modal>
      ) : (
        <Lookup word={word} line={line} inline={false} onClose={onClose} />
      )}
    </div>
  )
}

/** An example sentence whose words open their card when the deck has them, or else are looked up, to be added. */
export function WordExample({ text, className }: { text: string; className?: string }) {
  const [tapped, setTapped] = useState<{ word: string; line: string } | null>(null)
  return (
    <>
      <Example text={text} className={className} onPick={(word, line) => setTapped({ word, line })} />
      {tapped && <WordPopup word={tapped.word} line={tapped.line} onClose={() => setTapped(null)} />}
    </>
  )
}

/** A word's forms, its opposite tappable: "leer" opens the card of leer, or looks it up to be added. */
export function WordForms({ conj }: { conj: Word['conj'] }) {
  const [tapped, setTapped] = useState<string | null>(null)
  return (
    <>
      <Forms conj={conj} onPick={setTapped} />
      {tapped && <WordPopup word={tapped} line={tapped} onClose={() => setTapped(null)} />}
    </>
  )
}

/** A word of the deck, as its card shows it: what it means, its forms, its examples, and how well it is known. */
export function DeckWord({ w }: { w: Word }) {
  const { lang } = useApp()
  return (
    <div className="box deck-word">
      <div className="mu small">{t('In your deck')}</div>
      <div className="w">
        <Headword lang={lang} art={w.art} word={w.word} say /> <LevelBadge lvl={w.lvl} />
      </div>
      <Reading lang={lang} word={w.word} />
      <TypeTag type={w.type} />
      {w.plural && (
        <div>
          {t('Plural')}:{' '}
          <b>
            {lang === 'de' ? 'die ' : ''}
            {w.plural}
          </b>
        </div>
      )}
      {w.type === 'verb' && w.pp && (
        <div>
          {lang === 'de' ? 'Partizip II' : t('Past participle')}: <b>{w.pp}</b>
          {w.aux && <span className="mu"> ({w.aux})</span>}
        </div>
      )}
      <p className="meanings">{gloss(w) || '—'}</p>
      <Why why={w.why} />
      {w.note && <p className="mu">{w.note}</p>}
      {!!w.conj?.length && <WordForms conj={w.conj} />}
      {sentencesOf(w.sents).map((s, i) => (
        <WordExample key={i} text={s} className="mu" />
      ))}
      <div className="mu small">{t('Mastery {n}/5', { n: w.box || 0 })}</div>
    </div>
  )
}

/** An AI-proposed entry with an "Add to deck" button. */
export function EntryCard({ e, sentence }: { e: Entry; sentence?: string }) {
  const { lang, words, upsert } = useApp()
  const [state, setState] = useState<'idle' | 'busy' | 'added'>('idle')
  const art = e.art in LANGS[lang].arts ? e.art : ''
  const ex = sentence ?? e.sentences?.[0] ?? ''
  // Known from the start: the deck is already loaded (and an entry added here then counts as in it)
  const has = state !== 'added' && inDeck(words, e.word, art)

  const add = async () => {
    if (has) return
    setState('busy')
    try {
      const w = await api.words.create({
        lang,
        type: e.type,
        lvl: e.lvl,
        art,
        word: e.word,
        plural: e.plural,
        en: e.en,
        fr: e.fr,
        de: e.de ?? '',
        it: e.it ?? '',
        note: e.note ?? '',
        sents: ex,
      })
      upsert(w)
      setState('added')
    } catch {
      setState('idle')
    }
  }

  return (
    <div className="box">
      <b>
        <Headword lang={lang} art={art} word={e.word} say />
      </b>
      {e.plural && (
        <span className="mu">
          {' '}
          · {t('pl.')} {e.plural}
        </span>
      )}
      <div className="mu">
        {gloss(e)}
        {e.lvl && ' · ' + e.lvl}
      </div>
      {ex && <WordExample text={ex} className="mu" />}
      <button
        className="g"
        style={{ marginTop: 6 }}
        disabled={state === 'busy' || state === 'added' || has}
        onClick={add}
      >
        {state === 'added' ? t('Added') : has ? t('Already in your deck') : t('+ Add to deck')}
      </button>
    </div>
  )
}
