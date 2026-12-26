/** Grammar tables: a reference sheet per topic (articles, possessives, pronouns, prepositions and their cases…),
 * in the Lessons page. */
import { ArrowLeft, ArrowRight, Languages } from 'lucide-react'
import { useEffect, useState } from 'react'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { t, UI_LANGS } from '../lib/i18n'
import { LANGS } from '../lib/lang'
import type { GrammarSheet } from '../lib/types'
import { Speaker } from './common'
import { Body } from './LessonBody'

export type Section = 'lessons' | 'grammar'

/** Lessons or grammar tables: the two parts of the Lessons page. */
export function SectionSwitch({ value, onChange }: { value: Section; onChange: (s: Section) => void }) {
  return (
    <div className="chips section-switch" role="group" aria-label={t('Lessons')}>
      {(['lessons', 'grammar'] as const).map((s) => (
        <button
          key={s}
          className={'chip' + (value === s ? ' on' : '')}
          aria-pressed={value === s}
          onClick={() => onChange(s)}
        >
          {t(s === 'lessons' ? 'Lessons' : 'Grammar tables')}
        </button>
      ))}
    </div>
  )
}

export function GrammarSheets({ onSection }: { onSection: (s: Section) => void }) {
  const { lang, uiLang } = useApp()
  const [items, setItems] = useState<GrammarSheet[] | null>(null)
  // The sheet open, for the language it was opened in (another language shows the list)
  const [open, setOpen] = useState<{ lang: string; id: number } | null>(null)

  useEffect(() => {
    api.grammar.list(lang, uiLang).then(setItems, () => setItems([]))
  }, [lang, uiLang])

  const go = (id: number | null) => {
    setOpen(id === null ? null : { lang, id })
    window.scrollTo(0, 0)
  }

  const i = open?.lang === lang ? (items?.findIndex((x) => x.id === open.id) ?? -1) : -1
  if (items && i >= 0)
    return (
      <SheetView
        key={items[i].id}
        sheet={items[i]}
        onBack={() => go(null)}
        onNext={items[i + 1] ? () => go(items[i + 1].id) : undefined}
      />
    )

  return (
    <div className="lessons">
      <div className="page-head">
        <h2>{t('Grammar tables')}</h2>
        <p className="mu">
          {items?.length
            ? t('Articles, possessives, pronouns, prepositions…: the {language} forms at a glance.', {
                language: t(LANGS[lang].name),
              })
            : items
              ? t('No grammar tables for this language yet.')
              : t('Loading…')}
        </p>
        <SectionSwitch value="grammar" onChange={onSection} />
      </div>
      <ol className="lesson-list">
        {items?.map((x) => (
          <li key={x.id}>
            <button className="lesson-row" onClick={() => go(x.id)}>
              <span className="lvl">{x.lvl}</span>
              <span className="txt">
                <b>{x.title}</b>
                <span className="mu">{x.summary}</span>
              </span>
            </button>
          </li>
        ))}
      </ol>
    </div>
  )
}

function SheetView({ sheet, onBack, onNext }: { sheet: GrammarSheet; onBack: () => void; onNext?: () => void }) {
  const { lang, uiLang } = useApp()
  const [mine, setMine] = useState<GrammarSheet | null>(null)
  const [showMine, setShowMine] = useState(false)
  const [translating, runTranslate] = useAction()
  const x = showMine && mine ? mine : sheet
  // Explanations are in English; other speakers can have them in their language (the AI translates them once)
  const canTranslate = uiLang !== 'en' && uiLang !== lang
  const toggle = () => {
    if (showMine) return setShowMine(false)
    if (mine) return setShowMine(true)
    runTranslate(async () => {
      setMine(await api.grammar.inMyLanguage(lang, sheet.id, uiLang))
      setShowMine(true)
    })
  }

  return (
    <article className="lesson">
      <div className="lesson-bar">
        <button className="g back" onClick={onBack}>
          <ArrowLeft size={16} aria-hidden /> {t('All grammar tables')}
        </button>
        {canTranslate && (
          <button className="g small" onClick={toggle} disabled={translating}>
            <Languages size={16} aria-hidden />
            {translating
              ? t('Translating…')
              : showMine
                ? t('Show in English')
                : t('Show in {language}', { language: UI_LANGS[uiLang] })}
          </button>
        )}
      </div>
      <div className="lesson-head">
        <span className="lvl">{x.lvl}</span>
        <h2>{x.title}</h2>
        <p className="lede">{x.summary}</p>
      </div>
      <Body blocks={x.body} />
      {x.examples.length > 0 && (
        <ul className="examples">
          {x.examples.map((e, i) => (
            <li key={i}>
              <Speaker text={e.text} />
              <span>
                <span className="ex-t">{e.text}</span>
                <span className="mu">{e.en}</span>
              </span>
            </li>
          ))}
        </ul>
      )}
      {onNext && (
        <button className="next-lesson" onClick={onNext}>
          {t('Next table')} <ArrowRight size={16} aria-hidden />
        </button>
      )}
    </article>
  )
}
