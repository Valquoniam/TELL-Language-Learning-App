import { useEffect, useMemo, useState } from 'react'
import type { TabProps } from '../App'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { LEVELS } from '../lib/lang'
import type { EntryType, Level, Starter, Word } from '../lib/types'

const KIND: Record<EntryType, [string, string]> = {
  word: ['noun', 'nouns'],
  verb: ['verb', 'verbs'],
  adj: ['adjective', 'adjectives'],
  idiom: ['idiom', 'idioms'],
  pattern: ['construction', 'constructions'],
}

/** "65 nouns · 40 verbs · 25 adjectives" */
function breakdown(items: Starter[]): string {
  return (Object.keys(KIND) as EntryType[])
    .map((t) => [t, items.filter((s) => s.type === t).length] as const)
    .filter(([, n]) => n)
    .map(([t, n]) => `${n} ${KIND[t][n === 1 ? 0 : 1]}`)
    .join(' · ')
}

function LevelBox({ L, starters, have }: { L: Level; starters: Starter[]; have: Set<string> }) {
  const { lang, words, ready, upsertMany, toast } = useApp()
  const [adding, runAdd] = useAction()
  const [genWords, runWords] = useAction()
  const [genIdioms, runIdioms] = useAction()
  const n = words.filter((w) => w.lvl === L).length
  const mine = starters.filter((s) => s.lvl === L)
  const allIn = mine.length > 0 && mine.every((s) => have.has(s.word))

  const act = (run: typeof runAdd, fn: () => Promise<Word[]>, noun: string, none: string) =>
    run(async () => {
      const added = await fn()
      upsertMany(added) // the server returns what it added: no need to download the deck again
      toast(added.length ? `Added ${added.length} ${noun}` : none)
    })

  return (
    <div className="box">
      <b>{L}</b> <span className="mu">· {n} in your deck</span>
      {mine.length ? (
        <details className="mu starters">
          <summary>Starters: {breakdown(mine)}</summary>
          {mine.map((s) => (s.art ? s.art + ' ' : '') + s.word).join(', ')}
        </details>
      ) : (
        <div className="mu">No starter list for this language yet: generate one below.</div>
      )}
      <div className="row" style={{ marginTop: 8 }}>
        <button
          className="g"
          disabled={!ready || adding || !mine.length || allIn}
          onClick={() => act(runAdd, () => api.levels.addStarters(L, lang), 'words', 'Already in your deck')}
        >
          {adding ? 'Adding…' : allIn ? 'Starters added' : 'Add starters'}
        </button>
        <button
          className="g"
          disabled={!ready || genWords}
          onClick={() => act(runWords, () => api.levels.generateWords(L, lang), 'words', 'No new words this time')}
        >
          {genWords ? 'Generating…' : 'Generate 15 words'}
        </button>
      </div>
      <button
        className="g wide"
        style={{ marginTop: 8 }}
        disabled={!ready || genIdioms}
        onClick={() => act(runIdioms, () => api.levels.generateIdioms(L, lang), 'entries', 'No new entries this time')}
      >
        {genIdioms ? 'Generating…' : 'Generate idioms & constructions'}
      </button>
    </div>
  )
}

export default function LevelsTab(_props: TabProps) {
  const { lang, words, ready, upsertMany, toast } = useApp()
  const [starters, setStarters] = useState<Starter[]>([])
  const [addingAll, runAll] = useAction()
  const have = useMemo(() => new Set(words.map((w) => w.word)), [words])
  const missing = starters.filter((s) => !have.has(s.word)).length

  const addAll = () =>
    runAll(async () => {
      const added: Word[] = []
      for (const L of LEVELS)
        if (starters.some((s) => s.lvl === L)) added.push(...(await api.levels.addStarters(L, lang)))
      upsertMany(added)
      toast(added.length ? `Added ${added.length} entries` : 'Already in your deck')
    })

  useEffect(() => {
    api.levels.starters(lang).then(setStarters, () => setStarters([]))
  }, [lang])

  return (
    <>
      <p className="mu">
        Starter words, idioms and constructions per level. Add them to your deck, or let AI generate more for that
        level.
      </p>
      {starters.length > 0 && (
        <div className="row center add-all">
          <span className="mu">
            {starters.length} starters from {LEVELS.filter((L) => starters.some((s) => s.lvl === L)).join(', ')}
            {missing ? ` · ${missing} not in your deck yet` : ' · all in your deck'}
          </span>
          <button disabled={!ready || addingAll || !missing} onClick={addAll}>
            {addingAll ? 'Adding…' : 'Add every level'}
          </button>
        </div>
      )}
      <div className="level-grid">
        {LEVELS.map((L) => (
          <LevelBox key={L} L={L} starters={starters} have={have} />
        ))}
      </div>
    </>
  )
}
