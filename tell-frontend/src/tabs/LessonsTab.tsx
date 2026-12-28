import { ArrowLeft, ArrowRight, Check, Languages, Sparkles, X } from 'lucide-react'
import { useEffect, useMemo, useState, type ReactNode } from 'react'
import type { TabProps } from '../App'
import { Correction, Speaker, Spoken } from '../components/common'
import { GrammarSheets, SectionSwitch, type Section } from '../components/Grammar'
import { Body, Rich } from '../components/LessonBody'
import { LessonTest } from '../components/LessonTest'
import { api, errMsg } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { t, UI_LANGS } from '../lib/i18n'
import { LANGS } from '../lib/lang'
import { fmtGrade, judge, lessonScores, PASS, saveGrade, saveScore, shuffled, testGrades } from '../lib/lessons'
import type {
  CheckResult,
  Lang,
  Lesson,
  LessonLevel,
  LessonSummary,
  QuizItem,
  ThemeQuiz,
  TranslateItem,
} from '../lib/types'

const LEVELS: LessonLevel[] = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
const LEVEL_NAME: Record<LessonLevel, string> = {
  A1: 'Beginner',
  A2: 'Elementary',
  B1: 'Intermediate',
  B2: 'Upper intermediate',
  C1: 'Advanced',
  C2: 'Mastery',
}

type View = { kind: 'list' } | { kind: 'lesson'; id: number } | { kind: 'theme'; quiz: ThemeQuiz; lvl: LessonLevel }

/** Lessons from A1 to C2: an explanation, examples, sentences to translate, a writing task, a quiz and a final test
 * graded out of 20; or a quiz the AI makes on any theme. */
export default function LessonsTab(_props: TabProps) {
  const { lang, uiLang, toast } = useApp()
  const [items, setItems] = useState<LessonSummary[] | null>(null)
  const [view, setView] = useState<View>({ kind: 'list' })
  const [scores, setScores] = useState(() => lessonScores(lang))
  const [grades, setGrades] = useState(() => testGrades(lang))
  // A lesson is finished when its final test is passed
  const finished = (id: number) => grades[id] >= PASS
  const [section, setSection] = useState<Section>('lessons')

  useEffect(() => {
    api.lessons.list(lang, uiLang).then(setItems, () => setItems([]))
  }, [lang, uiLang])

  const open = (v: View) => {
    setView(v)
    window.scrollTo(0, 0)
  }

  if (view.kind === 'lesson') {
    const i = items?.findIndex((x) => x.id === view.id) ?? -1
    const next = items && i >= 0 ? items[i + 1] : undefined
    return (
      <LessonView
        key={view.id}
        id={view.id}
        n={i + 1}
        head={items?.[i]}
        best={grades[view.id]}
        onBack={() => open({ kind: 'list' })}
        onNext={next ? () => open({ kind: 'lesson', id: next.id }) : undefined}
        onScore={(pc) => setScores(saveScore(lang, view.id, pc))}
        onGrade={(g) => {
          setGrades(saveGrade(lang, view.id, g))
          // The server keeps it too: a first pass validates the lesson and earns its XP
          api.lessons.result(lang, view.id, g).then(
            (r) => r.xp && toast(t('Lesson validated: +{xp} XP', { xp: r.xp })),
            () => {},
          )
        }}
      />
    )
  }
  if (view.kind === 'theme')
    return (
      <div className="lesson">
        <button className="g back" onClick={() => open({ kind: 'list' })}>
          <ArrowLeft size={16} aria-hidden /> {t('All lessons')}
        </button>
        <div className="lesson-head">
          <span className="lvl">{view.lvl}</span>
          <h2>{view.quiz.title}</h2>
          {view.quiz.intro && <p className="lede">{view.quiz.intro}</p>}
        </div>
        <Section n={1} title={t('Quiz')}>
          <Quiz items={view.quiz.quiz} />
        </Section>
        {view.quiz.translate.length > 0 && (
          <Section n={2} title={t('Translate')}>
            <TranslateList items={view.quiz.translate} lvl={view.lvl} lang={lang} />
          </Section>
        )}
      </div>
    )

  if (section === 'grammar') return <GrammarSheets onSection={setSection} />

  const done = items?.filter((x) => finished(x.id)).length ?? 0
  return (
    <div className="lessons">
      <div className="page-head">
        <h2>{t('Lessons')}</h2>
        <p className="mu">
          {items?.length
            ? t('{n} lessons in {language}, from A1 to C2. {done} finished.', {
                n: items.length,
                language: t(LANGS[lang].name),
                done,
              })
            : items
              ? t('No lessons for this language yet.')
              : t('Loading…')}
        </p>
        <SectionSwitch value="lessons" onChange={setSection} />
      </div>
      <ThemeForm onReady={(quiz, lvl) => open({ kind: 'theme', quiz, lvl })} />
      {LEVELS.map((lvl) => {
        const list = items?.filter((x) => x.lvl === lvl) ?? []
        if (!list.length) return null
        return (
          <div key={lvl} className="lesson-level">
            <h3>
              <span className="lvl">{lvl}</span> {t(LEVEL_NAME[lvl])}
            </h3>
            <ol className="lesson-list">
              {list.map((x) => (
                <li key={x.id}>
                  <button className="lesson-row" onClick={() => open({ kind: 'lesson', id: x.id })}>
                    <span className="num">{items!.indexOf(x) + 1}</span>
                    <span className="txt">
                      <b>{x.title}</b>
                      <span className="mu">{x.summary}</span>
                    </span>
                    {grades[x.id] !== undefined ? (
                      <span className={'lscore' + (grades[x.id] >= PASS ? ' done' : '')}>
                        {grades[x.id] >= PASS && <Check size={14} aria-label={t('Finished')} />}
                        {fmtGrade(grades[x.id], uiLang)}/20
                      </span>
                    ) : (
                      scores[x.id] !== undefined && <span className="lscore">{`${scores[x.id]}%`}</span>
                    )}
                  </button>
                </li>
              ))}
            </ol>
          </div>
        )
      })}
    </div>
  )
}

/** "Make a quiz on any theme": the AI writes a short lesson for that theme and level. */
function ThemeForm({ onReady }: { onReady: (q: ThemeQuiz, lvl: LessonLevel) => void }) {
  const { lang, uiLang, toast } = useApp()
  const [theme, setTheme] = useState('')
  const [lvl, setLvl] = useState<LessonLevel>('A2')
  const [busy, run] = useAction()
  const go = () => {
    if (theme.trim().length < 2) return toast(t('Type a theme first'))
    run(async () => onReady(await api.lessons.themeQuiz({ lang, lvl, theme: theme.trim(), ui: uiLang }), lvl))
  }
  return (
    <form
      className="box theme-form"
      onSubmit={(e) => {
        e.preventDefault()
        go()
      }}
    >
      <div className="theme-form-head">
        <Sparkles size={18} aria-hidden />
        <b>{t('A quiz on any theme')}</b>
      </div>
      <p className="mu small">
        {t('Type a theme (cooking, job interviews, the subjunctive…): the AI writes a quiz for you.')}
      </p>
      <div className="row">
        <input
          value={theme}
          onChange={(e) => setTheme(e.target.value)}
          placeholder={t('Theme')}
          aria-label={t('Theme')}
        />
        <select value={lvl} onChange={(e) => setLvl(e.target.value as LessonLevel)} aria-label={t('Level')}>
          {LEVELS.map((l) => (
            <option key={l}>{l}</option>
          ))}
        </select>
        <button disabled={busy}>{busy ? t('Writing…') : t('Make a quiz')}</button>
      </div>
    </form>
  )
}

function LessonView({
  id,
  n,
  head,
  best,
  onBack,
  onNext,
  onScore,
  onGrade,
}: {
  id: number
  n: number
  head?: { title: string; summary: string } // the title and summary in the learner's language, from the list
  best?: number
  onBack: () => void
  onNext?: () => void
  onScore: (pc: number) => void
  onGrade: (g: number) => void
}) {
  const { lang, uiLang, toast } = useApp()
  const [original, setOriginal] = useState<Lesson | null>(null)
  const [mine, setMine] = useState<Lesson | null>(null)
  const [showMine, setShowMine] = useState(false)
  const [translating, runTranslate] = useAction()

  useEffect(() => {
    api.lessons.get(lang, id).then(setOriginal, (e) => toast(errMsg(e)))
  }, [lang, id, toast])

  if (!original) return <p className="mu">{t('Loading…')}</p>
  const x = showMine && mine ? mine : original
  // Explanations are written in English; other speakers can have them in their language (the AI translates them once)
  const canTranslate = uiLang !== 'en' && uiLang !== lang
  const toggle = () => {
    if (showMine) return setShowMine(false)
    if (mine) return setShowMine(true)
    runTranslate(async () => {
      setMine(await api.lessons.inMyLanguage(lang, id, uiLang))
      setShowMine(true)
    })
  }

  return (
    <article className="lesson">
      <div className="lesson-bar">
        <button className="g back" onClick={onBack}>
          <ArrowLeft size={16} aria-hidden /> {t('All lessons')}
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
        <span className="mu small">{t('Lesson {n}', { n: n || x.id })}</span>
        <h2>{showMine && mine ? x.title : (head?.title ?? x.title)}</h2>
        <p className="lede">{showMine && mine ? x.summary : (head?.summary ?? x.summary)}</p>
      </div>
      <Section n={1} title={t('The basics')}>
        <Body blocks={x.body} />
      </Section>
      <Section n={2} title={t('Examples')}>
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
      </Section>
      <Section n={3} title={t('Translate')}>
        <TranslateList items={x.translate} lvl={x.lvl} lang={lang} source={showMine && mine ? uiLang : 'en'} />
      </Section>
      <Section n={4} title={t('Write')}>
        {x.write.map((task, i) => (
          <WriteTask key={i} task={task} lvl={x.lvl} />
        ))}
      </Section>
      <Section n={5} title={t('Quiz')}>
        <Quiz items={x.quiz} onDone={onScore} good={x.test.length ? t('Well done! Now the final test.') : undefined} />
      </Section>
      {x.test.length > 0 && (
        <Section n={6} title={t('Final test')}>
          <LessonTest items={x.test} best={best} onGrade={onGrade} onNext={onNext} />
        </Section>
      )}
      {onNext && (
        <button className="next-lesson" onClick={onNext}>
          {t('Next lesson')} <ArrowRight size={16} aria-hidden />
        </button>
      )}
    </article>
  )
}

function Section({ n, title, children }: { n: number; title: string; children: ReactNode }) {
  return (
    <div className="lesson-section">
      <h3>
        <span className="sec-n">{n}</span>
        {title}
      </h3>
      {children}
    </div>
  )
}

function TranslateList({
  items,
  lvl,
  lang,
  source = 'en',
}: {
  items: TranslateItem[]
  lvl: LessonLevel
  lang: Lang
  source?: 'en' | 'fr' | 'de' | 'it'
}) {
  return (
    <ol className="translate-list">
      {items.map((it, i) => (
        <TranslateOne key={i + it.src} item={it} lvl={lvl} lang={lang} source={source} />
      ))}
    </ol>
  )
}

/** One sentence to translate: checked against the accepted answers at once; the AI judges any other answer. */
function TranslateOne({
  item,
  lvl,
  lang,
  source,
}: {
  item: TranslateItem
  lvl: LessonLevel
  lang: Lang
  source: 'en' | 'fr' | 'de' | 'it'
}) {
  const [text, setText] = useState('')
  const [verdict, setVerdict] = useState<'ok' | 'accents' | 'no' | null>(null)
  const [ai, setAi] = useState<CheckResult | null>(null)
  const [asking, runAsk] = useAction()
  const check = () => {
    setAi(null)
    setVerdict(judge(text, item.answers))
  }
  const ask = () =>
    runAsk(async () =>
      setAi(
        await api.ai.checkExercise({
          lang,
          source,
          lvl: lvl === 'C2' ? 'C1' : lvl,
          src: item.src,
          reference: item.answers[0],
          text,
        }),
      ),
    )
  return (
    <li className="translate-one">
      <div className="src">{item.src}</div>
      <form
        className="row"
        onSubmit={(e) => {
          e.preventDefault()
          check()
        }}
      >
        <Spoken text={text}>
          <input
            value={text}
            onChange={(e) => {
              setText(e.target.value)
              setVerdict(null)
            }}
            placeholder={t('Your translation')}
            aria-label={t('Your translation')}
            lang={LANGS[lang].tts}
          />
        </Spoken>
        <button className="g" disabled={!text.trim()}>
          {t('Check')}
        </button>
      </form>
      {verdict === 'ok' && (
        <p className="verdict ok">
          <Check size={16} aria-hidden /> {t('Correct!')}
        </p>
      )}
      {verdict === 'accents' && (
        <p className="verdict near">
          {t('Almost: check the accents.')} <b>{item.answers[0]}</b>
        </p>
      )}
      {verdict === 'no' && !ai && (
        <div className="verdict no">
          <span>
            {t('Expected:')} <b>{item.answers[0]}</b>
          </span>
          <button className="g small" onClick={ask} disabled={asking}>
            {asking ? t('Checking…') : t('Mine is different: ask the AI')}
          </button>
        </div>
      )}
      {ai && <Correction r={ai} />}
    </li>
  )
}

function WriteTask({ task, lvl }: { task: string; lvl: LessonLevel }) {
  const { lang, uiLang, toast } = useApp()
  const [text, setText] = useState('')
  const [res, setRes] = useState<CheckResult | null>(null)
  const [busy, run] = useAction()
  const check = () => {
    if (!text.trim()) return toast(t('Write something first'))
    run(async () => setRes(await api.lessons.checkWriting({ lang, lvl, task, text, ui: uiLang })))
  }
  return (
    <div className="write-task">
      <p className="task">{task}</p>
      <Spoken text={text}>
        <textarea
          rows={5}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={t('Your text…')}
          lang={LANGS[lang].tts}
        />
      </Spoken>
      <button onClick={check} disabled={busy}>
        {busy ? t('Checking…') : t('Correct my text')}
      </button>
      {res && <Correction r={res} />}
    </div>
  )
}

/** Multiple choice: each answer shows at once whether it is right, and why; the score at the end. */
function Quiz({ items, onDone, good }: { items: QuizItem[]; onDone?: (pc: number) => void; good?: string }) {
  const [picked, setPicked] = useState<Record<number, number>>({})
  const order = useMemo(() => items.map((q, i) => shuffled(q.options, q.q + i)), [items])
  const answered = Object.keys(picked).length
  const right = items.filter((q, i) => picked[i] === q.answer).length
  const finished = answered === items.length && items.length > 0

  const choose = (qi: number, oi: number) => {
    if (picked[qi] !== undefined) return
    const next = { ...picked, [qi]: oi }
    setPicked(next)
    if (Object.keys(next).length === items.length) {
      const ok = items.filter((q, i) => next[i] === q.answer).length
      onDone?.(Math.round((ok / items.length) * 100))
    }
  }

  return (
    <div className="quiz">
      {items.map((q, qi) => {
        const mine = picked[qi]
        return (
          <fieldset key={qi} className="quiz-q">
            <legend>
              <span className="mu">{qi + 1}.</span> <Rich text={q.q} />
            </legend>
            <div className="quiz-opts">
              {order[qi].map(({ item, index }) => {
                const state =
                  mine === undefined ? '' : index === q.answer ? ' right' : index === mine ? ' wrong' : ' dim'
                return (
                  <button
                    key={index}
                    type="button"
                    className={'quiz-opt' + state}
                    onClick={() => choose(qi, index)}
                    aria-pressed={mine === index}
                    disabled={mine !== undefined}
                  >
                    {state === ' right' && <Check size={15} aria-hidden />}
                    {state === ' wrong' && <X size={15} aria-hidden />}
                    {item}
                  </button>
                )
              })}
            </div>
            {mine !== undefined && q.why && <p className="mu small why-line">{q.why}</p>}
          </fieldset>
        )
      })}
      {finished && (
        <div className={'quiz-score' + (right / items.length >= 0.8 ? ' good' : '')}>
          <b>
            {right} / {items.length}
          </b>{' '}
          {right / items.length >= 0.8
            ? (good ?? t('Well done: lesson finished!'))
            : t('Read the lesson again and try once more.')}
          <button className="g small" onClick={() => setPicked({})}>
            {t('Try again')}
          </button>
        </div>
      )}
    </div>
  )
}
