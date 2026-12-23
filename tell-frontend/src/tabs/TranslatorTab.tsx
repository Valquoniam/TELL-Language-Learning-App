import { Check, Lightbulb, PenLine, Sparkles, TriangleAlert } from 'lucide-react'
import { useState } from 'react'
import type { TabProps } from '../App'
import { Speaker, Spoken } from '../components/common'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { pick, t, uiLang, UI_LANGS } from '../lib/i18n'
import { wordDiff } from '../lib/diff'
import { LANGS } from '../lib/lang'
import type { StyledText, TranslateResult } from '../lib/types'

function StyleCard({ title, v }: { title: string; v: StyledText | null }) {
  if (!v?.text) return null
  return (
    <div className="box">
      <b>{title}</b>
      <span className="tag">{v.level}</span>
      <p className="big">
        {v.text} <Speaker text={v.text} />
      </p>
    </div>
  )
}

/** Translate French/English into the target language, or correct and score a sentence written in it. */
/** The user's language, by its English name (t() gives it in the app's language) */
const NAME = { en: 'English', fr: 'French', de: 'German', it: 'Italian' } as const

export default function TranslatorTab(_props: TabProps) {
  const { lang, toast } = useApp()
  const [text, setText] = useState('')
  const [r, setR] = useState<TranslateResult | null>(null)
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

  const same = r && r.corrected.trim() === asked

  return (
    <div className="split">
      <div className="split-a sticky">
        <div className="box">
          <b>{t('Translator')}</b>
          <div className="mu">
            {t('Write in {mine} to translate, or in {lang} to get corrected and scored.', {
              mine: [...new Set([NAME[uiLang()], 'English'])].map((n) => t(n)).join(t(' or ')),
              lang: t(LANGS[lang].name),
            })}
          </div>
          <Spoken text={text}>
            <textarea
              rows={4}
              value={text}
              placeholder={[...new Set([UI_LANGS[uiLang()], 'English', LANGS[lang].label])].join(', ') + '…'}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) go()
              }}
            />
          </Spoken>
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
                {!same && (
                  <p className="big corrected">
                    {wordDiff(asked, r.corrected).map((p, i) =>
                      p.changed ? <mark key={i}>{p.text}</mark> : <span key={i}>{p.text}</span>,
                    )}{' '}
                    <Speaker text={r.corrected} />
                  </p>
                )}
                {!!r.mistakes?.length && (
                  <div className="mistakes">
                    <b>
                      <TriangleAlert className="i" aria-hidden />
                      {t('What was wrong')}
                    </b>
                    <ul>
                      {r.mistakes.map((m, i) => (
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
                {r.suggestion && (
                  <div className="suggestion">
                    <b>
                      <Sparkles className="i" aria-hidden />
                      {t('More natural')}
                    </b>
                    <p className="big">
                      {r.suggestion} <Speaker text={r.suggestion} />
                    </p>
                  </div>
                )}
                {r.fr && <p>{r.fr}</p>}
                <p className="mu">{pick(r.meaningEn, r.meaningFr, r.meaningMine)}</p>
              </div>
            )}
            <StyleCard title={t('Written')} v={r.written} />
            <StyleCard title={t('Spoken')} v={r.spoken} />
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
