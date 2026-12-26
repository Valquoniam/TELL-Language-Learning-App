import { Pencil, X } from 'lucide-react'
import { useRef, useState } from 'react'
import type { TabProps } from '../App'
import { DeleteButton, Headword, Spoken, TypeTag, Why } from '../components/common'
import { WordForms } from '../components/Lookup'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { gloss, myLanguages, t, uiLang, uiLangName } from '../lib/i18n'
import { LANGS, LEVELS, tagMeaning, TYPE_LABEL, TYPE_TAG } from '../lib/lang'
import type { EntryType, OptLevel, Word, WordInput } from '../lib/types'
import { findSame, findWord } from '../lib/words'

type Form = Required<Omit<WordInput, 'lang' | 'conj'>>
const EMPTY: Form = {
  type: 'word',
  art: '',
  lvl: '',
  word: '',
  plural: '',
  en: '',
  fr: '',
  de: '',
  it: '',
  note: '',
  why: '',
  sents: '',
  pp: '',
  aux: '',
}

const PAGE = 100 // entries listed at first; more on demand

/** The verb forms typed in by hand: only those that differ from what the entry already has. */
function verbForms(f: Form, before?: Word): Partial<Form> {
  if (f.type !== 'verb') return {}
  const out: Partial<Form> = {}
  if (f.pp.trim() && f.pp.trim() !== before?.pp) out.pp = f.pp.trim()
  if (f.aux.trim() && f.aux.trim() !== before?.aux) out.aux = f.aux.trim()
  return out
}

// Translated when shown (t())
const PLACEHOLDER: Record<EntryType, string> = {
  word: 'Word (e.g. Hund)',
  verb: 'Infinitive (e.g. gehen)',
  adj: 'Adjective (e.g. schön)',
  idiom: 'Idiom (e.g. Daumen drücken)',
  pattern: 'Construction (e.g. je … desto …)',
}

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1)

export default function WordsTab({ goTo }: TabProps) {
  const { lang, words, ready, upsert, drop, toast } = useApp()
  const [f, setF] = useState<Form>(EMPTY)
  const [editId, setEditId] = useState<string | null>(null)
  const editing = words.find((w) => w.id === editId)
  const [limit, setLimit] = useState(PAGE)
  const same = findSame(words, f.word, f.type === 'word' ? f.art : '', editId)
  // A form of a word already in the deck ("frohe" when froh is there): said, but it can still be added
  const typed = f.word.trim()
  const formOf =
    !same && typed && !typed.includes(' ')
      ? findWord(
          words.filter((w) => w.id !== editId),
          typed,
        )
      : undefined
  const baseOf = formOf && formOf.word.toLowerCase() !== typed.toLowerCase() ? formOf : undefined
  const [q, setQ] = useState('')
  const [qt, setQt] = useState<EntryType | ''>('')
  const [filling, runFill] = useAction()
  const [suggesting, runSuggest] = useAction()
  const [sentencing, runSentence] = useAction()
  const [saving, runSave] = useAction()
  const suggested = useRef<string[]>([])

  const set = (k: keyof Form, v: string) => setF((x) => ({ ...x, [k]: v }))
  const isWord = f.type === 'word'
  const clear = () => {
    setF(EMPTY)
    setEditId(null)
  }

  const autofill = () => {
    const text = f.word.trim()
    if (!text) return toast(t('Type a word first'))
    runFill(async () => {
      const r = await api.ai.autofill(lang, text)
      setF((x) => {
        const keep = (cur: string, v: string) => (cur.trim() ? cur : v)
        return {
          ...x,
          // The type follows what the word is (a verb is a verb); an idiom or construction stays one.
          type: r.type === 'word' && (x.type === 'idiom' || x.type === 'pattern') && !r.art ? x.type : r.type,
          word: r.word,
          art: keep(x.art, r.art),
          lvl: (x.lvl || r.lvl) as OptLevel,
          plural: keep(x.plural, r.plural),
          en: keep(x.en, r.en),
          fr: keep(x.fr, r.fr),
          de: keep(x.de, r.de ?? ''),
          it: keep(x.it, r.it ?? ''),
          note: keep(x.note, r.note),
          why: keep(x.why, r.why ?? ''),
          sents: keep(x.sents, r.sentences.join('\n')),
          pp: x.pp,
          aux: x.aux,
        }
      })
    })
  }

  const suggestWord = () =>
    runSuggest(async () => {
      const r = await api.ai.suggestWord(lang, f.type, f.lvl, suggested.current)
      suggested.current.push(r.word)
      setEditId(null)
      setF({
        type: r.type,
        art: r.art,
        lvl: f.lvl || r.lvl,
        word: r.word,
        plural: r.plural,
        en: r.en,
        fr: r.fr,
        de: r.de ?? '',
        it: r.it ?? '',
        note: r.note,
        why: r.why ?? '',
        sents: r.sentences.join('\n'),
        pp: '',
        aux: '',
      })
      toast(t('Suggestion ready: check it, then Save'))
      window.scrollTo(0, 0)
    })

  const suggestSentence = () => {
    if (!f.word.trim()) return toast(t('Enter a word first'))
    runSentence(async () => {
      const { sentence } = await api.ai.suggestSentence({
        lang,
        type: f.type,
        word: f.word.trim(),
        art: f.art,
        lvl: f.lvl,
        en: f.en,
        fr: f.fr,
        existing: f.sents.split('\n').filter((s) => s.trim()),
      })
      setF((x) => ({ ...x, sents: (x.sents.trim() ? x.sents.trim() + '\n' : '') + sentence }))
    })
  }

  const save = () => {
    if (!f.word.trim()) return toast(t('Enter a word'))
    if (same) return toast(t('“{word}” is already in your deck', { word: same.word }))
    runSave(async () => {
      const { pp: _pp, aux: _aux, why, ...rest } = f
      // An unchanged breakdown isn't sent, so renaming the entry gets a fresh one.
      const keepWhy = editing ? why !== editing.why : !!why.trim()
      const fields = { ...rest, ...verbForms(f, editing), ...(keepWhy ? { why } : {}) }
      const w = editId ? await api.words.update(editId, fields) : await api.words.create({ ...fields, lang })
      upsert(w)
      clear()
      toast(t('Saved'))
    })
  }

  const startEdit = (w: Word) => {
    setEditId(w.id)
    setF({
      type: w.type,
      art: w.art,
      lvl: w.lvl,
      word: w.word,
      plural: w.plural,
      en: w.en,
      fr: w.fr,
      de: w.de ?? '',
      it: w.it ?? '',
      note: w.note,
      why: w.why,
      sents: w.sents,
      pp: w.pp,
      aux: w.aux,
    })
    window.scrollTo(0, 0)
  }

  const remove = async (w: Word) => {
    try {
      await api.words.remove(w.id)
      drop(w.id)
      if (editId === w.id) clear()
    } catch {
      toast(t('Couldn’t delete'))
    }
  }

  const needle = q.toLowerCase()
  const list = words
    .filter((w) => (!qt || w.type === qt) && (w.word + ' ' + gloss(w) + ' ' + w.en).toLowerCase().includes(needle))
    .sort((a, b) => a.word.localeCompare(b.word))

  return (
    <div className="split wide-b">
      <div className="split-a sticky">
        <div className="box">
          <div className="row center">
            <b>{editId ? t('Edit entry') : t('Add an entry')}</b>
            <button className="g small" onClick={clear}>
              <X className="i" />
              {t('Clear')}
            </button>
          </div>
          <select value={f.type} onChange={(e) => set('type', e.target.value)}>
            <option value="word">{t('Word')}</option>
            <option value="verb">{t('Verb (auto-conjugated)')}</option>
            <option value="adj">{t('Adjective (auto forms)')}</option>
            <option value="idiom">{t('Idiom')}</option>
            <option value="pattern">{t('Construction (e.g. je … desto)')}</option>
          </select>
          <div className="row">
            {isWord && (
              <select value={f.art} onChange={(e) => set('art', e.target.value)}>
                <option value="">
                  {LANGS[lang].classes ? t('— (noun class)') : LANGS[lang].tags ? t('— (gender)') : t('— (no article)')}
                </option>
                {Object.keys(LANGS[lang].arts).map((a) => (
                  <option key={a} value={a}>
                    {LANGS[lang].tags ? `${a} · ${t(tagMeaning(lang, a))}` : a}
                  </option>
                ))}
              </select>
            )}
            <select value={f.lvl} onChange={(e) => set('lvl', e.target.value)}>
              <option value="">{t('Level')}</option>
              {LEVELS.map((l) => (
                <option key={l}>{l}</option>
              ))}
            </select>
          </div>
          <label className="fl">
            <span>{t(TYPE_TAG[f.type] ?? 'word')}</span>
            {/* Heard with its article (der Hund), not with a gender or class tag (Russian, Swahili) */}
            <Spoken text={f.word.trim() && f.art && !LANGS[lang].tags ? `${f.art} ${f.word}` : f.word}>
              <input
                value={f.word}
                placeholder={t(PLACEHOLDER[f.type])}
                onChange={(e) => set('word', e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') {
                    e.preventDefault()
                    autofill()
                  }
                }}
              />
            </Spoken>
          </label>
          {same && (
            <div className="dup" role="status">
              <span>
                {t('Already in your deck:')}{' '}
                <b>
                  <Headword lang={lang} art={same.art} word={same.word} />
                </b>
              </span>
              <button className="small" onClick={() => goTo('deck', same.id)}>
                {t('Open it')}
              </button>
            </div>
          )}
          {baseOf && (
            <div className="dup" role="status">
              <span>
                {t('“{form}” is a form of', { form: typed })}{' '}
                <b>
                  <Headword lang={lang} art={baseOf.art} word={baseOf.word} />
                </b>
                {', '}
                {t('already in your deck.')}
              </span>
              <button className="small" onClick={() => goTo('deck', baseOf.id)}>
                {t('Open it')}
              </button>
            </div>
          )}
          <button className="g wide" style={{ margin: '4px 0' }} disabled={filling} onClick={autofill}>
            {filling
              ? t('Filling in…')
              : t('Auto-fill from {from} / {lang}', {
                  from: myLanguages(' / '),
                  lang: t(LANGS[lang].name),
                })}
          </button>
          <button className="g wide" style={{ marginBottom: 4 }} disabled={suggesting} onClick={suggestWord}>
            {suggesting ? t('Thinking…') : t('Suggest a word to learn')}
          </button>
          {isWord && (
            <label className="fl">
              <span>{t('Plural')}</span>
              <input
                value={f.plural}
                placeholder={t('Plural (e.g. Hunde)')}
                onChange={(e) => set('plural', e.target.value)}
              />
            </label>
          )}
          {f.type === 'verb' && (
            <>
              <div className="row">
                <label className="fl">
                  <span>{lang === 'de' ? 'Partizip II' : t('Past participle')}</span>
                  <input
                    value={f.pp}
                    placeholder={lang === 'de' ? 'Partizip II' : t('Past participle')}
                    onChange={(e) => set('pp', e.target.value)}
                  />
                </label>
                {lang === 'de' ? (
                  <select value={f.aux} onChange={(e) => set('aux', e.target.value)} aria-label={t('Auxiliary')}>
                    <option value="">{t('Auxiliary: auto')}</option>
                    <option value="haben">haben</option>
                    <option value="sein">sein</option>
                  </select>
                ) : (
                  <label className="fl">
                    <span>{t('Auxiliary')}</span>
                    <input value={f.aux} placeholder={t('Auxiliary')} onChange={(e) => set('aux', e.target.value)} />
                  </label>
                )}
              </div>
              <p className="mu small hint">
                {lang === 'de'
                  ? t(
                      'Leave empty to have them filled in. Every tense is added when you save, Konjunktiv I and II included.',
                    )
                  : t('Leave empty to have them filled in. Every tense is added when you save.')}
              </p>
            </>
          )}
          {/* English, and the user's own language when it is another one */}
          <div className="row">
            {[...new Set(['en', uiLang()] as const)].map((k) => (
              <label className="fl" key={k}>
                <span>{uiLangName(k)}</span>
                <input value={f[k]} placeholder={cap(uiLangName(k))} onChange={(e) => set(k, e.target.value)} />
              </label>
            ))}
          </div>
          <label className="fl">
            <span>{t('Note')}</span>
            <input
              value={f.note}
              placeholder={t('Note: literal meaning, structure, word order…')}
              onChange={(e) => set('note', e.target.value)}
            />
          </label>
          <label className="fl">
            <span>{t('Why it means that')}</span>
            <textarea
              rows={2}
              value={f.why}
              placeholder={t(
                'Why it means that, e.g. ab (off) + holen (to fetch) → to pick up. Filled in when possible',
              )}
              onChange={(e) => set('why', e.target.value)}
            />
          </label>
          <label className="fl">
            <span>{t('Example sentences')}</span>
            <Spoken text={f.sents}>
              <textarea
                rows={3}
                value={f.sents}
                placeholder={t('Example sentences (one per line)')}
                onChange={(e) => set('sents', e.target.value)}
              />
            </Spoken>
          </label>
          <button className="g wide" style={{ marginBottom: 6 }} disabled={sentencing} onClick={suggestSentence}>
            {sentencing ? t('Suggesting…') : t('Suggest a sentence')}
          </button>
          <div className="row">
            <button disabled={!ready || saving || !!same} onClick={save}>
              {saving
                ? f.type === 'verb'
                  ? t('Conjugating…')
                  : f.type === 'adj'
                    ? t('Adding forms…')
                    : t('Saving…')
                : t('Save')}
            </button>
            <button className="g" onClick={clear}>
              {t('Clear')}
            </button>
          </div>
        </div>
      </div>

      <div className="split-b">
        <div className="row">
          <input
            value={q}
            placeholder={t('Search…')}
            onChange={(e) => {
              setQ(e.target.value)
              setLimit(PAGE)
            }}
          />
          <select
            value={qt}
            onChange={(e) => {
              setQt(e.target.value as EntryType | '')
              setLimit(PAGE)
            }}
          >
            <option value="">{t('All types')}</option>
            {Object.entries(TYPE_LABEL).map(([k, v]) => (
              <option key={k} value={k}>
                {t(v)}
              </option>
            ))}
          </select>
        </div>
        {!ready ? (
          <p className="mu">{t('Loading…')}</p>
        ) : !list.length ? (
          <p className="mu">{t('No words yet. Add one above, or load a level in Levels.')}</p>
        ) : (
          list.slice(0, limit).map((w) => (
            <div className="it" key={w.id}>
              <div>
                <b>
                  <Headword lang={lang} art={w.art} word={w.word} say />
                </b>
                <TypeTag type={w.type} />
                {w.plural && (
                  <span className="mu">
                    {' '}
                    · {t('pl.')} {w.plural}
                  </span>
                )}
                <div className="mu">
                  {gloss(w)}
                  {w.lvl && ' · ' + w.lvl}
                </div>
                {w.why && (
                  <div className="mu small">
                    <Why why={w.why} />
                  </div>
                )}
                {!!w.conj?.length && (
                  <details className="mu">
                    <summary>{w.type === 'verb' ? t('Conjugation') : t('Forms')}</summary>
                    <WordForms conj={w.conj} />
                  </details>
                )}
              </div>
              <button className="g" onClick={() => startEdit(w)} aria-label={t('Edit')}>
                <Pencil className="i" />
              </button>
              <DeleteButton onConfirm={() => remove(w)} />
            </div>
          ))
        )}
        {list.length > limit && (
          <button className="g wide" onClick={() => setLimit((n) => n + PAGE)}>
            {t('Show {n} more ({left} left)', { n: Math.min(PAGE, list.length - limit), left: list.length - limit })}
          </button>
        )}
      </div>
    </div>
  )
}
