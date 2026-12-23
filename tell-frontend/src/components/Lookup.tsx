/** A tapped word: its meaning in context, as an entry (base form: the infinitive of a verb…) to add to the deck.
 * Used by Songs (the lyrics) and the Translator (the translations). */
import { X } from 'lucide-react'
import { useEffect, useState } from 'react'
import { api, errMsg } from '../lib/api'
import { useApp } from '../lib/context'
import { t } from '../lib/i18n'
import { cleanWord } from '../lib/lang'
import type { Entry } from '../lib/types'
import { EntryCard, Modal } from './common'

/** Text whose words can be tapped: each word calls onPick with itself (cleaned) and the whole text as context. */
export function TappableText({ text, onPick }: { text: string; onPick: (word: string, line: string) => void }) {
  return (
    <>
      {text.split(/(\s+)/).map((tok, j) =>
        cleanWord(tok) ? (
          <span key={j} className="sw" onClick={() => onPick(cleanWord(tok), text)}>
            {tok}
          </span>
        ) : (
          tok
        ),
      )}
    </>
  )
}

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
          {t('Try again')}
        </button>
      )}
    </div>
  )
}
