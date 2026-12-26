import { useEffect, useRef, useState } from 'react'
import type { TabProps } from '../App'
import { Headword, Letters, SentenceCheck, Spoken, TypeTag } from '../components/common'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { gloss, t } from '../lib/i18n'
import type { CheckResult, EntryType, OptLevel } from '../lib/types'

interface Prompt {
  type: EntryType
  art: string
  word: string
  lvl: OptLevel
  en: string
  fr: string
  de?: string
  it?: string
  note: string
}

/** Write a sentence using a random word from the deck (or the starter list when the deck is empty). */
export default function WriteTab(_props: TabProps) {
  const { lang, words, ready, toast } = useApp()
  const [starters, setStarters] = useState<Prompt[]>([])
  const [pick, setPick] = useState<string | null>(null) // the word chosen with "New word"
  const [seed] = useState(Math.random)
  const [text, setText] = useState('')
  const box = useRef<HTMLTextAreaElement>(null)
  const [res, setRes] = useState<CheckResult | null>(null)
  const [checking, runCheck] = useAction()

  useEffect(() => {
    api.levels.starters(lang).then(setStarters, () => setStarters([]))
  }, [lang])

  const pool: Prompt[] = !ready ? [] : words.length ? words : starters
  const p = pool.find((x) => x.word === pick) ?? pool[Math.floor(seed * pool.length)] ?? null

  const pickNew = () => {
    const others = pool.filter((x) => x !== p)
    const list = others.length ? others : pool
    setText('')
    setRes(null)
    setPick(list.length ? list[Math.floor(Math.random() * list.length)].word : null)
  }

  const check = () => {
    if (!p) return
    if (!text.trim()) return toast(t('Write a sentence first'))
    runCheck(async () =>
      setRes(
        await api.ai.checkSentence({
          lang,
          type: p.type,
          word: p.word,
          art: p.art,
          lvl: p.lvl,
          text,
          en: p.en,
          fr: p.fr,
        }),
      ),
    )
  }

  return (
    <div className="split">
      <div className="split-a">
        <div className="box">
          <div className="mu">{t('Write a sentence using:')}</div>
          <div style={{ fontSize: '1.4rem', fontWeight: 700, margin: '6px 0' }}>
            {p ? (
              <>
                <Headword lang={lang} art={p.art} word={p.word} say />
                <TypeTag type={p.type} />
              </>
            ) : (
              '—'
            )}
          </div>
          <div className="mu">
            {p ? [gloss(p), p.note].filter(Boolean).join(' / ') : t('Add words, or generate some in Levels first.')}
          </div>
          <Spoken text={text}>
            <textarea
              ref={box}
              rows={3}
              value={text}
              placeholder={t('Your sentence…')}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => {
                // Enter checks the sentence, Shift+Enter makes a new line
                if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
                  e.preventDefault()
                  if (!checking && p) check()
                }
              }}
            />
          </Spoken>
          <Letters target={box} value={text} onChange={setText} />
          <div className="row">
            <button onClick={check} disabled={checking || !p}>
              {checking ? t('Checking…') : t('Check')}
            </button>
            <button className="g" onClick={pickNew}>
              {t('New word')}
            </button>
          </div>
        </div>
      </div>
      <div className="split-b">
        {res && p ? (
          <SentenceCheck r={res} word={p.word} />
        ) : (
          <div className="box placeholder desk">{t('The correction appears here.')}</div>
        )}
      </div>
    </div>
  )
}
