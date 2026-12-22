import { Check, Lightbulb, PenLine } from 'lucide-react'
import { useState } from 'react'
import type { TabProps } from '../App'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import type { StyledText, TranslateResult } from '../lib/types'

function StyleCard({ title, v }: { title: string; v: StyledText | null }) {
  if (!v?.text) return null
  return (
    <div className="box">
      <b>{title}</b>
      <span className="tag">{v.level}</span>
      <p className="big">{v.text}</p>
    </div>
  )
}

/** Translate French/English into the target language, or correct and score a sentence written in it. */
export default function TranslatorTab(_props: TabProps) {
  const { lang, toast } = useApp()
  const [text, setText] = useState('')
  const [r, setR] = useState<TranslateResult | null>(null)
  const [asked, setAsked] = useState('')
  const [busy, run] = useAction()

  const go = () => {
    const t = text.trim()
    if (!t) return toast('Write a sentence first')
    setR(null)
    run(async () => {
      setR(await api.ai.translate(lang, t))
      setAsked(t)
    })
  }

  const same = r && r.corrected.trim() === asked

  return (
    <div className="split">
      <div className="split-a sticky">
        <div className="box">
          <b>Translator</b>
          <div className="mu">
            Write in French or English to translate, or in the language you’re learning to get corrected and scored.
          </div>
          <textarea
            rows={4}
            value={text}
            placeholder="Français, English, Deutsch…"
            onChange={(e) => setText(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) go()
            }}
          />
          <button className="wide" onClick={go} disabled={busy}>
            {busy ? 'Working…' : 'Translate / Correct'}
          </button>
          <div className="mu desk" style={{ marginTop: 6 }}>
            <kbd>Ctrl</kbd> + <kbd>Enter</kbd> to send
          </div>
        </div>
      </div>

      <div className="split-b">
        {!r && (
          <div className="box placeholder desk">
            {busy ? 'Working…' : 'Your translation or correction appears here.'}
          </div>
        )}
        {r && (
          <>
            {r.target && (
              <div className="box">
                <div className="row">
                  <div>
                    <div className="mu">Naturalness</div>
                    <div className="score">{r.naturalness}/100</div>
                  </div>
                  <div>
                    <div className="mu">Your sentence level</div>
                    <div className="score">{r.level}</div>
                  </div>
                </div>
                <progress max={100} value={r.naturalness} />
                <p>
                  <b>
                    {same ? <Check className="i ok-ic" /> : <PenLine className="i" />}
                    {same ? 'No mistakes' : 'Correction'}
                  </b>
                </p>
                {!same && <p className="big">{r.corrected}</p>}
                <p>{r.fr}</p>
                <p className="mu">
                  <span className="lc">FR</span> {r.meaningFr}
                  <br />
                  <span className="lc">EN</span> {r.meaningEn}
                </p>
              </div>
            )}
            <StyleCard title="Written" v={r.written} />
            <StyleCard title="Spoken" v={r.spoken} />
            {!r.target && r.fr && (
              <p className="mu">
                <Lightbulb className="i" />
                {r.fr}
              </p>
            )}
          </>
        )}
      </div>
    </div>
  )
}
