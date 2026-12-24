import { Check, Lightbulb, PenLine, Sparkles, TriangleAlert } from 'lucide-react'
import { useRef, useState } from 'react'
import type { TabProps } from '../App'
import { Letters, Marked, Speaker, Spoken, TappableText } from '../components/common'
import { Lookup } from '../components/Lookup'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { myLanguages, pick, t, uiLang } from '../lib/i18n'
import { onlyDetails } from '../lib/diff'
import { LANGS } from '../lib/lang'
import { useIsDesktop } from '../lib/media'
import type { StyledText, TranslateResult } from '../lib/types'

type Pick = (word: string, line: string) => void

function StyleCard({ title, v, onPick }: { title: string; v: StyledText | null; onPick: Pick }) {
  if (!v?.text) return null
  return (
    <div className="box">
      <b>{title}</b>
      <span className="tag">{v.level}</span>
      <p className="big">
        <TappableText text={v.text} onPick={onPick} /> <Speaker text={v.text} />
      </p>
    </div>
  )
}

/** Translate French/English into the target language, or correct and score a sentence written in it. */

export default function TranslatorTab(_props: TabProps) {
  const { lang, toast } = useApp()
  const [text, setText] = useState('')
  const [r, setR] = useState<TranslateResult | null>(null)
  // A word tapped in a translation: its base form and meaning, to add to the deck
  const [tapped, setTapped] = useState<{ word: string; line: string } | null>(null)
  const onPick: Pick = (word, line) => setTapped({ word, line })
  const desktop = useIsDesktop()
  const [asked, setAsked] = useState('')
  const [busy, run] = useAction()

  const go = () => {
    const sentence = text.trim()
    if (!sentence) return toast(t('Write a sentence first'))
    setR(null)
    run(async () => {
      setR(await api.ai.translate(lang, sentence, uiLang()))
      setAsked(sentence)
    })
  }

  const box = useRef<HTMLTextAreaElement>(null)
  const exact = !!r && r.corrected.trim() === asked
  // Only capitals or punctuation changed: no mistake, the details are underlined
  const same = exact || (!!r && onlyDetails(asked, r.corrected))
  const mistakes = r?.mistakes ?? []
  const real = mistakes.filter((m) => !onlyDetails(m.wrong, m.right))
  const details = mistakes.filter((m) => onlyDetails(m.wrong, m.right))

  return (
    <div className="split">
      <div className="split-a sticky">
        <div className="box">
          <b>{t('Translator')}</b>
          <div className="mu">
            {t('Write in {mine} to translate, or in {lang} to get corrected and scored.', {
              mine: myLanguages(t(' or ')),
              lang: t(LANGS[lang].name),
            })}
          </div>
          <Spoken text={text}>
            <textarea
              ref={box}
              rows={4}
              value={text}
              placeholder={myLanguages(', ') + ', ' + t(LANGS[lang].name) + '…'}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) go()
              }}
            />
          </Spoken>
          <Letters target={box} value={text} onChange={setText} />
          <button className="wide" onClick={go} disabled={busy}>
            {busy ? t('Working…') : t('Translate / Correct')}
          </button>
          <div className="mu desk" style={{ marginTop: 6 }}>
            <kbd>Ctrl</kbd> + <kbd>Enter</kbd> {t('to send')}
          </div>
        </div>
      </div>

      <div className="split-b">
        {!r && (
          <div className="box placeholder desk">
            {busy ? t('Working…') : t('Your translation or correction appears here.')}
          </div>
        )}
        {r && (
          <>
            {r.target && (
              <div className="box">
                <div className="row">
                  <div>
                    <div className="mu">{t('Naturalness')}</div>
                    <div className="score">{r.naturalness}/100</div>
                  </div>
                  <div>
                    <div className="mu">{t('Your sentence level')}</div>
                    <div className="score">{r.level}</div>
                  </div>
                </div>
                <progress max={100} value={r.naturalness} />
                <p>
                  <b>
                    {same ? <Check className="i ok-ic" /> : <PenLine className="i" />}
                    {same ? t('No mistakes') : t('Correction')}
                  </b>
                </p>
                {!exact && (
                  <>
                    {same && <div className="mu small">{t('Just the details: capital letters and punctuation')}</div>}
                    <p className="big">
                      <Marked original={asked} corrected={r.corrected} /> <Speaker text={r.corrected} />
                    </p>
                  </>
                )}
                {!!real.length && (
                  <div className="mistakes">
                    <b>
                      <TriangleAlert className="i" aria-hidden />
                      {t('What was wrong')}
                    </b>
                    <ul>
                      {real.map((m, i) => (
                        <li key={i}>
                          <span className="fix-pair">
                            <del>{m.wrong}</del> → <ins>{m.right}</ins>
                          </span>
                          {m.why && <span className="why-line">{m.why}</span>}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {!!details.length && (
                  <div className="mistakes details">
                    <b>{t('Capital letters and punctuation')}</b>
                    <ul>
                      {details.map((m, i) => (
                        <li key={i}>
                          <span className="fix-pair">
                            {m.wrong} → <u className="detail">{m.right}</u>
                          </span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {r.suggestion && (
                  <div className="suggestion">
                    <b>
                      <Sparkles className="i" aria-hidden />
                      {t('More natural')}
                    </b>
                    <p className="big">
                      <TappableText text={r.suggestion} onPick={onPick} /> <Speaker text={r.suggestion} />
                    </p>
                  </div>
                )}
                {r.fr && <p>{r.fr}</p>}
                <p className="mu">{pick(r.meaningEn, r.meaningFr, r.meaningMine)}</p>
              </div>
            )}
            <StyleCard title={t('Written')} v={r.written} onPick={onPick} />
            <StyleCard title={t('Spoken')} v={r.spoken} onPick={onPick} />
            {(r.written?.text || r.spoken?.text || r.suggestion) && (
              <p className="mu small">
                {t(
                  desktop
                    ? 'Click any word to see its meaning and add it to your deck.'
                    : 'Tap any word to see its meaning and add it to your deck.',
                )}
              </p>
            )}
            {tapped && <Lookup word={tapped.word} line={tapped.line} inline={false} onClose={() => setTapped(null)} />}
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
