/** A tapped word: its meaning in context, as an entry (base form: the infinitive of a verb…) to add to the deck,
 * or its card when the deck has it. Used by Songs (the lyrics), the Translator and the example sentences of cards. */
import { X } from 'lucide-react'
import { useEffect, useState } from 'react'
import { api, errMsg } from '../lib/api'
import { useApp } from '../lib/context'
import { t } from '../lib/i18n'
import { findSame, findWord } from '../lib/words'
import type { Entry } from '../lib/types'
import { DeckWord, EntryCard, Example, Modal } from './common'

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

/** An example sentence whose words open their card when the deck has them, or else are looked up, to be added. */
export function WordExample({ text, className }: { text: string; className?: string }) {
  const { words } = useApp()
  const [tapped, setTapped] = useState<{ word: string; line: string } | null>(null)
  const known = tapped ? findWord(words, tapped.word) : undefined
  return (
    <>
      <Example text={text} className={className} onPick={(word, line) => setTapped({ word, line })} />
      {tapped && (
        // Clicks in the popup stay in it (a flashcard under it does not flip)
        <div onClick={(e) => e.stopPropagation()}>
          {known ? (
            <Modal open onClose={() => setTapped(null)}>
              <DeckWord w={known} />
            </Modal>
          ) : (
            <Lookup word={tapped.word} line={tapped.line} inline={false} onClose={() => setTapped(null)} />
          )}
        </div>
      )}
    </>
  )
}
