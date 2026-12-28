import { Check, PenLine, Square, Volume2, X } from 'lucide-react'
import { useState, type MouseEvent, type ReactNode, type RefObject } from 'react'
import { markDiff, onlyDetails } from '../lib/diff'
import { useApp } from '../lib/context'
import { pick, t } from '../lib/i18n'
import { genderClass, LANGS, tagMeaning, TYPE_TAG } from '../lib/lang'
import { useSentenceTranslation } from '../lib/sentences'
import { tapPieces } from '../lib/tap'
import { isOpposite, oppositeWords } from '../lib/words'
import { speak, stopSpeaking } from '../lib/speech'
import { hasCyrillic, translit } from '../lib/translit'
import type { CheckResult, EntryType, Lang, Tense } from '../lib/types'

/** How a Russian word reads in Latin letters, under it (nothing for other languages). */
export function Reading({ lang, word }: { lang: Lang; word: string }) {
  if (lang !== 'ru' || !hasCyrillic(word)) return null
  return <div className="reading">{translit(word)}</div>
}

/** The article coloured by gender, followed by the word. Russian: the word, then its gender as a small tag;
 * Swahili: its noun class. With say, a speaker after it reads it aloud (with its article). */
export function Headword({ lang, art, word, say }: { lang: Lang; art: string; word: string; say?: boolean }) {
  if (LANGS[lang].tags)
    return (
      <>
        {word}
        {art && (
          <sup className={'gtag ' + genderClass(lang, art)} title={t(tagMeaning(lang, art))}>
            {art}
          </sup>
        )}
        {say && (
          <>
            {' '}
            <Speaker text={word} />
          </>
        )}
      </>
    )
  // Entries saved with the article in the word too ("der Horizont") show it once
  const bare = art && word.toLowerCase().startsWith(art.toLowerCase() + ' ') ? word.slice(art.length + 1) : word
  return (
    <>
      {art && <span className={genderClass(lang, art)}>{art} </span>}
      {bare}
      {say && (
        <>
          {' '}
          <Speaker text={(art ? art + ' ' : '') + bare} />
        </>
      )}
    </>
  )
}

/** A speaker button: reads the text aloud with a voice of the language being learned; pressed again, it stops.
 * When the device has no voice for the language, it says so instead of reading with a wrong-language voice. */
export function Speaker({ text, className = '' }: { text: string; className?: string }) {
  const { lang, toast } = useApp()
  const [on, setOn] = useState(false)
  const name = t(LANGS[lang].name)
  const click = async (e: MouseEvent) => {
    e.stopPropagation() // a flashcard under it does not flip, a deck row does not open
    if (on) return stopSpeaking()
    const r = await speak(text, LANGS[lang].tts, () => setOn(false))
    if (r === 'ok') setOn(true)
    else if (r === 'noaudio') toast(t('No audio on this device'))
    else
      toast(
        t('No {lang} voice on this device: add one in your system’s speech settings, then restart the browser.', {
          lang: name,
        }),
      )
  }
  return (
    <button
      type="button"
      className={'g icon small speaker ' + className}
      onClick={click}
      onKeyDown={(e) => e.stopPropagation()}
      disabled={!text.trim()}
      aria-label={t(on ? 'Stop' : 'Listen')}
      title={on ? t('Stop') : t('Listen in {lang}', { lang: name })}
    >
      {on ? <Square size={16} aria-hidden /> : <Volume2 size={16} aria-hidden />}
    </button>
  )
}

/** A text box with a speaker in its corner, to hear what was written in the language being learned. */
export function Spoken({ text, children }: { text: string; children: ReactNode }) {
  return (
    <div className="spoken">
      {children}
      <Speaker text={text} className="corner" />
    </div>
  )
}

export function TypeTag({ type }: { type: EntryType }) {
  const tag = TYPE_TAG[type]
  return tag ? <span className="tag">{t(tag)}</span> : null
}

/** A word's CEFR level (A1…C2) as a small badge, in capitals as levels are written. */
export function LevelBadge({ lvl }: { lvl?: string | null }) {
  return lvl ? <span className="lvl">{lvl.toUpperCase()}</span> : null
}

/**
 * Why a word means what it means. The parts are set in bold and the result after the arrow stands out:
 * **ab** (off, away) + **holen** (to fetch) → *to pick up*.
 */
export function Why({ why }: { why: string }) {
  if (!why) return null
  const arrow = why.indexOf('→')
  const head = arrow >= 0 ? why.slice(0, arrow) : why
  const result = arrow >= 0 ? why.slice(arrow + 1).trim() : ''
  const nodes: ReactNode[] = []
  let last = 0
  for (const m of head.matchAll(/(^|\+ )([^\s+()][^+()→:]*?)(?= \()/g)) {
    const start = m.index + m[1].length
    nodes.push(head.slice(last, start), <b key={start}>{m[2]}</b>)
    last = start + m[2].length
  }
  nodes.push(head.slice(last))
  return (
    <p className="why">
      <span className="lc">{t('WHY')}</span> {nodes}
      {result && (
        <>
          → <i>{result}</i>
        </>
      )}
    </p>
  )
}

/** Conjugation table of a verb, or forms of an adjective. With onPick, the words of an adjective's opposite can be
 * tapped, to open their card. */
export function Forms({ conj, onPick }: { conj: Tense[] | null; onPick?: (word: string) => void }) {
  if (!conj?.length) return null
  return (
    <div className="cj">
      {conj.map((tense, i) => (
        <div key={i}>
          <b>{tense.name}</b>
          {tense.forms.map((f, j) =>
            onPick && isOpposite(tense.name) ? (
              <div key={j}>
                {oppositeWords(f).map((w, k) => (
                  <span key={k}>
                    {k > 0 && ', '}
                    <span
                      className="sw"
                      role="button"
                      tabIndex={0}
                      onClick={(e) => {
                        e.stopPropagation() // a flashcard under it does not flip
                        onPick(w)
                      }}
                      onKeyDown={(e) => {
                        if (e.key !== 'Enter') return
                        e.stopPropagation()
                        onPick(w)
                      }}
                    >
                      {w}
                    </span>
                  </span>
                ))}
              </div>
            ) : (
              <div key={j}>{f}</div>
            ),
          )}
        </div>
      ))}
    </div>
  )
}

/** Feedback box for a corrected sentence: what it means as written, the correct way to say it, why. */
export function Correction({ r, children }: { r: CheckResult; children?: ReactNode }) {
  const text = r.text
  // A correction identical to what they wrote (e.g. "use the word") isn't worth repeating
  const fixed = !r.ok && r.corrected && r.corrected.trim() !== text?.trim() ? r.corrected : ''
  // Right, with only a capital letter or a full stop to fix: underlined, not called a mistake
  const details =
    r.ok && text && r.corrected.trim() !== text.trim() && onlyDetails(text, r.corrected) ? r.corrected : ''
  // In the user's language (the AI answers in English and French, and in theirs when it is another one)
  const meaning = pick(r.meaningEn ?? '', r.meaningFr ?? '', r.meaningMine)
  const why = pick(r.en, r.fr, r.mine)
  return (
    <div className="box correction">
      <b>
        {r.ok ? <Check className="i ok-ic" /> : <PenLine className="i" />}
        {r.ok ? t('Correct!') : t('Not quite')}
      </b>
      {meaning && (
        <div className="meaning">
          <div className="mu small">{text ? t('What “{text}” means', { text }) : t('What you wrote means')}</div>
          <p>{meaning}</p>
        </div>
      )}
      {details && (
        <div className="fixed details">
          <div className="mu small">{t('Just the details: capital letters and punctuation')}</div>
          <p className="big">
            <Marked original={text ?? ''} corrected={details} /> <Speaker text={details} />
          </p>
        </div>
      )}
      {fixed && (
        <div className="fixed">
          <div className="mu small">{t('The correct way to say it')}</div>
          <p className="big">
            {text ? <Marked original={text} corrected={fixed} /> : fixed} <Speaker text={fixed} />
          </p>
        </div>
      )}
      {r.better && r.better.trim() !== text?.trim() && r.better !== fixed && (
        <div className="fixed better">
          <div className="mu small">{t('More natural')}</div>
          <p className="big">
            {r.better} <Speaker text={r.better} />
          </p>
        </div>
      )}
      <div className="mu small">{r.ok ? t('Feedback') : t('Why')}</div>
      <p>{why}</p>
      {children}
    </div>
  )
}

/** The verdict on a sentence written with a word: “All good!”, or how it would be written and what that means in
 * the app's language (the meaning of the correction, never of the mistakes). */
export function SentenceCheck({ r, word }: { r: CheckResult; word: string }) {
  const { lang, uiLang } = useApp()
  const text = r.text ?? ''
  const fixed = !r.ok && r.corrected.trim() !== text.trim() ? r.corrected.trim() : ''
  // Right, with only a capital letter or a full stop to fix: underlined, not called a mistake
  const details =
    r.ok && text && r.corrected.trim() !== text.trim() && onlyDetails(text, r.corrected) ? r.corrected : ''
  const meaning = useSentenceTranslation(lang, uiLang, fixed)
  if (r.ok)
    return (
      <div className="box correction">
        <b>
          <Check className="i ok-ic" />
          {t('All good!')}
        </b>
        {details && (
          <div className="fixed details">
            <div className="mu small">{t('Just the details: capital letters and punctuation')}</div>
            <p className="big">
              <Marked original={text} corrected={details} /> <Speaker text={details} />
            </p>
          </div>
        )}
      </div>
    )
  return (
    <div className="box correction">
      {fixed ? (
        <>
          <div className="mu small">{`1. ${t('I would have written it like this:')}`}</div>
          <p className="big fixed">
            <Marked original={text} corrected={fixed} /> <Speaker text={fixed} />
          </p>
          <div className="mu small">{`2. ${t('What it means:')}`}</div>
          {meaning === undefined ? <p className="mu">{t('Translating…')}</p> : meaning && <p>{meaning}</p>}
        </>
      ) : (
        // Nothing to fix but the word itself: it isn't in the sentence
        <p>{t('Your sentence doesn’t use “{word}”: write one with it.', { word })}</p>
      )}
    </div>
  )
}

/** A corrected sentence with what changed marked: real fixes highlighted, capitals and punctuation underlined. */
export function Marked({ original, corrected }: { original: string; corrected: string }) {
  return (
    <span className="corrected">
      {markDiff(original, corrected).map((p, i) =>
        p.kind === 'fix' ? (
          <mark key={i}>{p.text}</mark>
        ) : p.kind === 'detail' ? (
          <u key={i} className="detail" title={t('Capital letters and punctuation')}>
            {p.text}
          </u>
        ) : (
          <span key={i}>{p.text}</span>
        ),
      )}
    </span>
  )
}

/** Letters a usual keyboard lacks, for each language (none where the phone or the alphabet already has them). */
const LETTERS: Partial<Record<Lang, string[]>> = {
  de: ['ä', 'ö', 'ü', 'ß', 'Ä', 'Ö', 'Ü'],
  fr: ['é', 'è', 'ê', 'à', 'â', 'ç', 'ù', 'û', 'ô', 'î', 'ï', 'ë', 'œ', '«', '»'],
  it: ['à', 'è', 'é', 'ì', 'ò', 'ù'],
  es: ['á', 'é', 'í', 'ó', 'ú', 'ñ', 'ü', '¿', '¡'],
  pt: ['ã', 'õ', 'á', 'â', 'à', 'é', 'ê', 'í', 'ó', 'ô', 'ú', 'ç'],
  sv: ['å', 'ä', 'ö', 'Å', 'Ä', 'Ö'],
  nl: ['é', 'è', 'ë', 'ï', 'ö'],
}

/** Buttons that type the language's special letters where the cursor is. */
export function Letters({
  target,
  value,
  onChange,
}: {
  target: RefObject<HTMLTextAreaElement | HTMLInputElement | null>
  value: string
  onChange: (v: string) => void
}) {
  const { lang } = useApp()
  const letters = LETTERS[lang]
  if (!letters) return null
  const put = (c: string) => {
    const el = target.current
    const [a, b] = [el?.selectionStart ?? value.length, el?.selectionEnd ?? value.length]
    onChange(value.slice(0, a) + c + value.slice(b))
    requestAnimationFrame(() => {
      el?.focus()
      el?.setSelectionRange(a + c.length, a + c.length)
    })
  }
  return (
    <div className="letters" role="group" aria-label={t('Special letters')}>
      {letters.map((c) => (
        <button key={c} type="button" className="g" onMouseDown={(e) => e.preventDefault()} onClick={() => put(c)}>
          {c}
        </button>
      ))}
    </div>
  )
}

export function Modal({ open, onClose, children }: { open: boolean; onClose: () => void; children: ReactNode }) {
  if (!open) return null
  return (
    <div className="modal" onClick={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal-inner">
        {children}
        <button
          className="g modal-close"
          style={{ width: '100%', marginTop: 8, background: 'var(--card)' }}
          onClick={onClose}
        >
          {t('Close')}
        </button>
      </div>
    </div>
  )
}

/** Text whose words can be tapped: each word, or a definite article with its noun (Das Geschäft, l’homme), calls onPick
 * with the word to look up and the whole text as context.
 * A tap goes no further (a flashcard under it does not flip). */
export function TappableText({ text, onPick }: { text: string; onPick: (word: string, line: string) => void }) {
  const { lang } = useApp()
  return (
    <>
      {tapPieces(text, lang).map((p, j) =>
        p.pick ? (
          <span
            key={j}
            className="sw"
            onClick={(e) => {
              e.stopPropagation()
              onPick(p.pick ?? '', text)
            }}
          >
            {p.text}
          </span>
        ) : (
          p.text
        ),
      )}
    </>
  )
}

/** An example sentence with a speaker to hear it, and its translation in the app's language under it (once it
 * comes). With onPick, its words can be tapped. */
export function Example({
  text,
  className = '',
  onPick,
}: {
  text: string
  className?: string
  onPick?: (word: string, line: string) => void
}) {
  const { lang, uiLang } = useApp()
  const tr = useSentenceTranslation(lang, uiLang, text)
  return (
    <div className={('example ' + className).trim()}>
      <i>{onPick ? <TappableText text={text} onPick={onPick} /> : text}</i> <Speaker text={text} />
      {tr && <div className="ex-tr">{tr}</div>}
    </div>
  )
}

/** A button that asks for a second tap before deleting. */
export function DeleteButton({ onConfirm }: { onConfirm: () => void }) {
  const [armed, setArmed] = useState(false)
  return (
    <button
      className="g"
      onClick={() => (armed ? onConfirm() : setArmed(true))}
      onBlur={() => setArmed(false)}
      aria-label={armed ? undefined : t('Delete')}
    >
      {armed ? t('Delete?') : <X className="i" />}
    </button>
  )
}
