// @vitest-environment jsdom
import { cleanup, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { AppProvider } from './lib/context'
import { setUiLang } from './lib/i18n'
import type { Word } from './lib/types'

// A tiny in-memory stand-in for the backend.
function word(p: Partial<Word>): Word {
  return {
    id: Math.random().toString(36).slice(2),
    lang: 'de',
    type: 'word',
    art: '',
    lvl: 'A1',
    word: '',
    plural: '',
    en: '',
    fr: '',
    note: '',
    sents: '',
    conj: null,
    pp: '',
    aux: '',
    box: 0,
    due: 0,
    created_at: 0,
    ...p,
    why: p.why ?? '',
  }
}

let db: Word[]
let aiChoice = { provider: '', model: '' }
let savedKeys: Record<string, string> = {}
const profile = { id: 'local', email: '', name: 'Local user', picture: '', createdAt: 0, signInEnabled: false }
const stats = { words: 1, known: 0, byLang: { de: 1 }, songs: 0 }
const provider = (id: string, label: string, available: boolean, defaultModel: string) => ({
  id,
  label,
  description: label + ' models',
  available,
  setupHint: available ? '' : `Set TELL_${id.toUpperCase()}_API_KEY`,
  defaultModel,
  models: [defaultModel],
  hasKeyField: id !== 'fake',
  hasUrlField: id === 'openai' || id === 'ollama',
  key: savedKeys[id] ? { masked: savedKeys[id].slice(0, 6) + '…' + savedKeys[id].slice(-4), own: true } : null,
  url: '',
  urlIsOwn: false,
  savedModel: '',
})
const aiSettings = () => ({
  provider: aiChoice.provider,
  model: aiChoice.model,
  activeProvider: aiChoice.provider || 'fake',
  activeModel: aiChoice.model || (aiChoice.provider === 'claude' ? 'claude-sonnet-5-5' : 'canned'),
  serverDefault: 'fake',
  providers: [
    provider('claude', 'Claude', true, 'claude-sonnet-5-5'),
    provider('openai', 'OpenAI', !!savedKeys.openai, 'gpt-5-mini'),
    provider('ollama', 'Ollama', true, 'llama3.1'),
    provider('fake', 'Demo', true, 'canned'),
  ],
})
const LESSON = {
  id: 1,
  lvl: 'A1',
  title: 'Hallo!',
  summary: 'Greet people',
  exercises: 3,
  body: [
    { type: 'p', text: 'Say **Hallo** to friends.', items: [], rows: [] },
    {
      type: 'table',
      text: '',
      items: [],
      rows: [
        ['German', 'English'],
        ['Hallo', 'hello'],
      ],
    },
  ],
  examples: [{ text: 'Hallo, Anna!', en: 'Hi, Anna!' }],
  translate: [{ src: 'Good morning!', answers: ['Guten Morgen!'] }],
  quiz: [
    { q: 'Which is a greeting?', options: ['Hallo', 'Tisch'], answer: 0, why: 'Hallo means hello.' },
    { q: 'Good night is…', options: ['Gute Nacht', 'Guten Tag'], answer: 0, why: '' },
  ],
  write: ['Greet a friend.'],
  test: [
    {
      q: 'In the morning you say…',
      options: ['Guten Morgen', 'Gute Nacht', 'Tschüss'],
      answers: [],
      answer: 0,
      why: '',
    },
    { q: 'Type the greeting: … !', options: [], answers: ['Hallo'], answer: 0, why: '' },
  ],
}
let authRequired = false
let googleUser: { id: string; email: string; name: string; picture: string } | null = null // signed in with Google
let walkthrough = 1 // the walkthrough version the user finished: done, except in the walkthrough's own test
const json = (b: unknown, status = 200) =>
  new Response(status === 204 ? null : JSON.stringify(b), { status, headers: { 'Content-Type': 'application/json' } })

function fakeFetch(input: RequestInfo | URL, init?: RequestInit) {
  const url = String(input)
  const method = init?.method ?? 'GET'
  const body = init?.body ? JSON.parse(String(init.body)) : {}
  if (url === '/api/auth/config')
    return json({ googleClientId: authRequired ? 'test.apps.googleusercontent.com' : '', authRequired })
  if (url === '/api/auth/me')
    return authRequired
      ? googleUser
        ? json({ ...googleUser, walkthrough })
        : json({ detail: 'Please sign in' }, 401)
      : json({ id: 'local', email: '', name: 'Local user', picture: '', walkthrough })
  if (url === '/api/auth/walkthrough') {
    walkthrough = body.version
    return json({ id: 'local', email: '', name: 'Local user', picture: '', walkthrough })
  }
  if (url === '/api/auth/logout') {
    googleUser = null
    return json(null, 204)
  }
  if (url.startsWith('/api/words?')) return json(db)
  if (url.startsWith('/api/words/changes?')) return json({ words: db, count: db.length, now: Date.now() })
  if (url === '/api/words' && method === 'POST') {
    const w = word(body)
    db.push(w)
    return json(w)
  }
  const one = url.match(/^\/api\/words\/(\w+)$/)
  if (one && method === 'PATCH') {
    const w = db.find((x) => x.id === one[1])!
    Object.assign(w, body)
    return json({ ...w })
  }
  const review = url.match(/^\/api\/words\/(\w+)\/review$/)
  if (review) {
    const w = db.find((x) => x.id === review[1])!
    Object.assign(w, body.knew ? { box: w.box + 1, due: Date.now() + 600_000 } : { box: 0, due: 0 })
    return json({ ...w })
  }
  if (url.startsWith('/api/levels/starters'))
    return json([
      {
        lvl: 'A1',
        type: 'word',
        art: 'der',
        word: 'Hund',
        plural: 'Hunde',
        en: 'dog',
        fr: 'chien',
        note: '',
        sents: '',
      },
    ])
  if (url === '/api/lessons?lang=de&ui=en')
    return json([{ id: 1, lvl: 'A1', title: 'Hallo!', summary: 'Greet people', exercises: 3 }])
  if (url === '/api/lessons?lang=de&ui=fr')
    return json([{ id: 1, lvl: 'A1', title: 'Hallo ! Saluer', summary: 'Dire bonjour', exercises: 3 }])
  if (url === '/api/lessons/de/1') return json(LESSON)
  if (url === '/api/lessons/quiz')
    return json({
      title: `Quiz: ${body.theme}`,
      intro: 'Words for the kitchen.',
      quiz: [{ q: 'A pot is…', options: ['ein Topf', 'ein Hund'], answer: 0, why: '' }],
      translate: [],
    })
  if (url === '/api/songs?lang=de') return json([])
  if (url === '/api/ai/autofill')
    return json({
      type: 'word',
      word: 'Katze',
      art: 'die',
      plural: 'Katzen',
      lvl: 'A1',
      en: 'cat',
      fr: 'chat',
      note: '',
      sentences: ['Die Katze schläft.'],
    })
  if (url === '/api/ai/chat') {
    const last = body.messages.at(-1)
    if (!last)
      return json({ reply: 'Hallo! Ich habe zwei Hunde. Und du?', en: 'Hi! I have two dogs.', fix: '', tip: '' })
    const fix = /[.!?]$/.test(last.text) ? '' : last.text + '.'
    return json({ reply: 'Schön! Wie heißt sie?', en: 'Nice! What is her name?', fix, tip: fix && 'Add a full stop.' })
  }
  if (url === '/api/ai/lookup')
    return json({
      type: 'word',
      word: 'Katze',
      art: 'die',
      plural: 'Katzen',
      lvl: 'A1',
      en: 'cat',
      fr: 'chat',
      note: '',
      sentences: ['Die Katze schläft.'],
    })
  if (url === '/api/ai/check-sentence') {
    const text = JSON.parse(String(init?.body)).text as string
    const done = text.trim().endsWith('.')
    if (text === 'jetzt sind wir sogar fertig')
      // Right but for the capital and the full stop (the server says ok then)
      return json({ ok: true, corrected: 'Jetzt sind wir sogar fertig.', en: 'Well done!', fr: 'Bravo !' })
    return json({
      ok: done,
      corrected: done ? text : 'Jetzt sind wir sogar fertig.',
      better: done ? '' : 'Jetzt sind wir endlich fertig.',
      en: done ? 'Well done!' : 'The sentence is unfinished.',
      fr: done ? 'Bravo !' : 'La phrase est inachevée.',
      meaningEn: done ? 'Now we are even done.' : 'Now we are even',
      meaningFr: done ? 'Maintenant on a même fini.' : 'Maintenant nous sommes même',
    })
  }
  if (url === '/api/ai/sentence-translations') {
    const b = JSON.parse(String(init?.body)) as { ui: string; sentences: string[] }
    const known: Record<string, string> = { 'Jetzt sind wir sogar fertig.': 'Now we are even done.' }
    return json({
      target: b.ui,
      translations: Object.fromEntries(b.sentences.filter((x) => known[x]).map((x) => [x, known[x]])),
    })
  }
  if (url === '/api/ai/translate')
    return json({
      target: true,
      corrected: 'Ich bin müde.',
      naturalness: 80,
      level: 'A1',
      fr: 'Il manque le point.',
      meaningFr: 'Je suis fatigué.',
      meaningEn: 'I am tired.',
      written: { text: 'Ich bin müde.', level: 'A1' },
      spoken: null,
    })
  if (url === '/api/exams/spec')
    return json({
      exams: {
        A1: {
          Lesen: { minutes: 25, parts: [{ task: 't', questions: 1, plays: 0 }] },
          Hören: { minutes: 20, parts: [] },
          Schreiben: { minutes: 20, parts: [{ task: 'w' }] },
        },
      },
      speechRate: { A1: 0.8 },
      passMark: 60,
    })
  if (url === '/api/exams/part')
    return json({
      instructions: 'Lesen Sie.',
      text: 'Tom wohnt in Hamburg.',
      questions: [{ q: 'Tom wohnt in Hamburg.', options: ['Richtig', 'Falsch'], answer: 0, why: 'Text.' }],
    })
  if (url.startsWith('/api/progress?')) {
    const n = Number(new URL(url, 'http://x').searchParams.get('days'))
    const day = (i: number) => ({
      day: new Date(Date.UTC(2026, 11, 22 - i)).toISOString().slice(0, 10),
      added: i === 0 ? 2 : 0,
      reviews: i === 0 ? 12 : i === 1 ? 5 : 0,
      correct: i === 0 ? 9 : 4,
      learned: i === 0 ? 1 : 0,
      written: 0,
      talked: i === 0 ? 3 : 0,
      practiced: 0,
    })
    return json({
      today: day(0),
      streak: 2,
      best: 7,
      activeDays: 15,
      since: '2026-11-01',
      days: Array.from({ length: n }, (_, k) => day(n - 1 - k)),
      xp: 1240,
      weekXp: 85,
    })
  }
  if (url.startsWith('/api/leaderboard?')) {
    const me = { rank: 2, name: 'Local u.', picture: '', xp: 85, streak: 2, lang: 'de', me: true }
    return json({
      period: url.endsWith('all') ? 'all' : 'week',
      rows: [{ rank: 1, name: 'Ana S.', picture: '', xp: 120, streak: 9, lang: 'es', me: false }, me],
      me,
      hidden: false,
    })
  }
  if (url === '/api/settings') return json({ profile, stats, ai: aiSettings() })
  if (url === '/api/settings/ai' && method === 'PUT') {
    aiChoice = { provider: body.provider, model: body.model }
    return json(aiSettings())
  }
  if (url === '/api/settings/ai/keys') {
    if (body.apiKey !== undefined) savedKeys[body.provider] = body.apiKey
    return json(aiSettings())
  }
  if (url === '/api/settings/ai/test')
    return json({ ok: true, provider: body.provider, model: 'claude-sonnet-5-5', ms: 1234, reply: 'Hallo!', error: '' })
  if (url === '/api/exams/scores') return json([])
  if (url.startsWith('/api/exams/scores/')) return json({ level: 'A1', module: 'Lesen', best: body.score })
  return json({ detail: 'not mocked: ' + url }, 404)
}

beforeEach(() => {
  authRequired = false
  walkthrough = 1
  googleUser = null
  aiChoice = { provider: '', model: '' }
  savedKeys = {}
  db = [word({ word: 'Hund', art: 'der', plural: 'Hunde', en: 'dog', fr: 'chien' })]
  localStorage.clear()
  sessionStorage.clear() // the open tab (App keeps it there)
  vi.stubGlobal(
    'fetch',
    vi.fn(async (i: RequestInfo | URL, o?: RequestInit) => fakeFetch(i, o)),
  )
  window.scrollTo = vi.fn() as never
})
afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const setup = () => {
  const user = userEvent.setup()
  render(
    <AppProvider>
      <App />
    </AppProvider>,
  )
  const nav = async (name: RegExp) =>
    user.click(within(await screen.findByRole('navigation')).getByRole('button', { name }))
  return { user, nav }
}

describe('TELL app', () => {
  it('opens a lesson, checks a translation and scores the quiz', async () => {
    const { user, nav } = setup()
    await screen.findByText('1 entries')
    await nav(/Lessons/)
    const tab = document.querySelector('section.on') as HTMLElement
    await user.click(await within(tab).findByRole('button', { name: /Hallo!.*Greet people/ }))
    expect(await within(tab).findByText('Hallo', { selector: 'b' })).toBeTruthy()
    expect(within(tab).getByRole('table')).toBeTruthy()

    await user.type(within(tab).getByPlaceholderText('Your translation'), 'guten morgen')
    await user.click(within(tab).getByRole('button', { name: 'Check' }))
    expect(within(tab).getByText('Correct!')).toBeTruthy()

    await user.click(within(tab).getByRole('button', { name: 'Hallo' }))
    expect(within(tab).getByText('Hallo means hello.')).toBeTruthy()
    await user.click(within(tab).getByRole('button', { name: 'Guten Tag' }))
    expect(within(tab).getByText(/1 \/ 2/)).toBeTruthy()
    expect(JSON.parse(localStorage.getItem('tell-lessons:de')!)).toEqual({ 1: 50 })

    // The final test: one question at a time, then a grade out of 20
    await user.click(within(tab).getByRole('button', { name: 'Start the test' }))
    for (let i = 0; i < 2; i++) {
      const box = within(tab).queryByRole('textbox', { name: 'Your answer' })
      if (box) await user.type(box, 'hallo{Enter}')
      else await user.click(within(tab).getByRole('button', { name: 'Guten Morgen' }))
      await user.click(within(tab).getByRole('button', { name: 'Next' }))
    }
    expect(within(tab).getByText('Lesson validated!')).toBeTruthy()
    expect(JSON.parse(localStorage.getItem('tell-tests:de')!)).toEqual({ 1: 20 })

    // A quiz on any theme, written by the AI
    await user.click(within(tab).getByRole('button', { name: /All lessons/ }))
    await user.type(within(tab).getByRole('textbox', { name: 'Theme' }), 'Küche')
    await user.click(within(tab).getByRole('button', { name: 'Make a quiz' }))
    expect(await within(tab).findByText('Quiz: Küche')).toBeTruthy()
    expect(within(tab).getByRole('button', { name: 'ein Topf' })).toBeTruthy()
  })

  it("shows the lessons with their titles in the learner's language", async () => {
    setUiLang('fr')
    try {
      const { user, nav } = setup()
      await nav(/Leçons/)
      const tab = document.querySelector('section.on') as HTMLElement
      expect(await within(tab).findByText('Hallo ! Saluer')).toBeTruthy()
      expect(within(tab).getByText('Dire bonjour')).toBeTruthy()
      await user.click(within(tab).getByRole('button', { name: /Hallo ! Saluer/ }))
      expect(await within(tab).findByRole('heading', { name: 'Hallo ! Saluer' })).toBeTruthy()
    } finally {
      setUiLang('en')
    }
  })

  it('lists the deck and adds a word with auto-fill', async () => {
    const { user } = setup()
    expect(await screen.findByText('1 entries')).toBeTruthy()
    await user.type(screen.getByPlaceholderText(/Word \(e\.g\. Hund\)/), 'chat')
    await user.click(screen.getByRole('button', { name: /Auto-fill/ }))
    await waitFor(() => expect(screen.getByDisplayValue('Katze')).toBeTruthy())
    expect(screen.getByDisplayValue('Katzen')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Save' }))
    expect(await screen.findByText('2 entries')).toBeTruthy()
    expect(db.map((w) => w.word)).toContain('Katze')
  })

  it('says when a word is already in the deck and opens it there', async () => {
    db[0].why = 'from Old High German hunt → dog'
    const { user } = setup()
    await screen.findByText('1 entries')
    const words = document.querySelector('section.on') as HTMLElement
    await user.selectOptions(within(words).getAllByRole('combobox')[1], 'der')
    await user.type(within(words).getByPlaceholderText(/Word \(e\.g\. Hund\)/), 'hund')
    expect(within(words).getByRole('status').textContent).toMatch(/Already in your deck: der Hund/)
    expect((within(words).getByRole('button', { name: 'Save' }) as HTMLButtonElement).disabled).toBe(true)

    await user.click(within(words).getByRole('button', { name: 'Open it' }))
    const deck = document.querySelector('section.on') as HTMLElement
    await waitFor(() => expect(within(deck).getByRole('button', { expanded: true })).toBeTruthy())
    expect(within(deck).getByText('die Hunde')).toBeTruthy()
    expect(within(deck).getByText(/Old High German/)).toBeTruthy()
  })

  it('talks with the buddy, corrects me and turns tapped words into cards', async () => {
    const { user, nav } = setup()
    await screen.findByText('1 entries')
    await nav(/Talk/)
    const talk = document.querySelector('section.on') as HTMLElement
    await user.selectOptions((await within(talk).findAllByRole('combobox'))[0], 'B1')
    await user.click(within(talk).getByRole('button', { name: 'Let Lena start' }))
    expect(await within(talk).findByText('Hunde')).toBeTruthy()

    // "Hunde" is the plural of a card the deck has: its card opens, no AI needed
    expect(within(talk).getByText('Hunde').className).toContain('known')
    await user.click(within(talk).getByText('Hunde'))
    expect(await screen.findByText('In your deck')).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Open in the Deck' })).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Close' }))

    // My message gets a correction, the buddy answers
    await user.type(within(talk).getByPlaceholderText(/Write to Lena/), 'Ich habe eine Katze{Enter}')
    expect(await within(talk).findByText('Ich habe eine Katze.')).toBeTruthy()
    expect(within(talk).getByText('Add a full stop.')).toBeTruthy()
    expect(within(talk).getByText('heißt')).toBeTruthy()
    const sent = JSON.parse(String(vi.mocked(fetch).mock.calls.findLast((c) => c[0] === '/api/ai/chat')![1]!.body))
    expect(sent).toMatchObject({
      lvl: 'B1',
      messages: [{ role: 'buddy' }, { role: 'me', text: 'Ich habe eine Katze' }],
    })

    // A new word: its card is made, then added to the deck
    await user.click(within(talk).getAllByText('Katze')[0])
    await user.click(await screen.findByRole('button', { name: '+ Add to my deck' }))
    expect(await screen.findByText('Added to your deck')).toBeTruthy()
    expect(db.find((w) => w.word === 'Katze')?.art).toBe('die')
  })

  it('walks a new user through the app: tabs open one by one, each step waits for the real thing', async () => {
    walkthrough = 0 // never done
    const { user } = setup()
    const walk = await screen.findByRole('dialog', { name: 'Walkthrough' })
    expect(walk.textContent).toContain('Welcome to TELL')
    const navButton = (name: RegExp) => within(screen.getByRole('navigation')).getByRole('button', { name })
    expect((navButton(/Cards/) as HTMLButtonElement).disabled).toBe(true) // not reached yet
    expect((navButton(/Levels/) as HTMLButtonElement).disabled).toBe(false)

    await user.click(within(walk).getByRole('button', { name: 'Next' })) // welcome
    // The AI comes first: Settings opens on the free Gemini key shortcut, and the step waits for a saved choice
    expect(walk.textContent).toContain('Your AI, first')
    await waitFor(() => expect(document.querySelector('.gemini-quick.tour-spot')).toBeTruthy())
    expect(within(walk).getByText('Waiting for you to try it…')).toBeTruthy()
    await user.click(within(walk).getByRole('button', { name: 'Skip this step' }))
    expect(within(walk).getByText('I want to learn')).toBeTruthy()
    await user.click(within(walk).getByRole('button', { name: 'Next' })) // languages
    expect(walk.textContent).toContain('Your level')
    await user.click(within(walk).getByRole('button', { name: 'Skip this step' })) // the starters
    await user.click(within(walk).getByRole('button', { name: 'Skip this step' })) // the deck
    expect(walk.textContent).toContain('Flashcards')
    expect((navButton(/Cards/) as HTMLButtonElement).disabled).toBe(false)
    expect(within(walk).getByText('Waiting for you to try it…')).toBeTruthy()

    // Answering a card, for real, is what the step waits for
    const card = (await screen.findByText(/Tap to flip/)).closest('.fc') as HTMLElement
    await user.click(card)
    await user.click(screen.getByRole('button', { name: 'I knew it' }))
    expect(await within(walk).findByText('Done! On to the next part.')).toBeTruthy()
    expect(within(walk).getByRole('button', { name: 'Next' })).toBeTruthy()

    // Skipping the rest opens everything, and the account remembers it
    await user.click(within(walk).getByRole('button', { name: /Skip the walkthrough/ }))
    expect(screen.queryByRole('dialog', { name: 'Walkthrough' })).toBeNull()
    expect((navButton(/Tests/) as HTMLButtonElement).disabled).toBe(false)
    await waitFor(() => expect(walkthrough).toBe(1))
  })

  it('shows a flashcard, flips it and records the answer', async () => {
    const { user, nav } = setup()
    await screen.findByText('1 entries')
    await nav(/Cards/)
    const front = await screen.findByText(/Tap to flip/)
    const card = front.closest('.fc') as HTMLElement
    expect(card.querySelector('.lvl')?.textContent).toBe('A1') // the level beside the word, both sides
    await user.click(card)
    await waitFor(() => expect(card.textContent).toContain('dog'))
    expect(card.querySelector('.lvl')?.textContent).toBe('A1')
    await user.click(screen.getByRole('button', { name: 'I knew it' }))
    expect(await screen.findByText(/All done for now/)).toBeTruthy()
    expect(db[0].box).toBe(1)
  })

  it('checks my sentence: all good, or how I would have written it and what that means', async () => {
    const { user, nav } = setup()
    await nav(/Write/)
    const box = await screen.findByPlaceholderText('Your sentence…')
    await user.type(box, 'Jetzt sind wir sogar')
    await user.click(screen.getByRole('button', { name: 'Check' }))
    expect(await screen.findByText('1. I would have written it like this:')).toBeTruthy()
    // Their sentence corrected, the added word highlighted
    expect(document.querySelector('.fixed .corrected')?.textContent).toBe('Jetzt sind wir sogar fertig.')
    expect(document.querySelector('.fixed .corrected mark')?.textContent).toBe('fertig.')
    expect(screen.getByText('2. What it means:')).toBeTruthy()
    // The meaning is the translation of the correction, not of the mistake
    expect(await screen.findByText('Now we are even done.')).toBeTruthy()
    expect(screen.queryByText(/Now we are even$/)).toBeNull()

    await user.clear(box)
    await user.type(box, 'Jetzt sind wir sogar fertig.')
    await user.click(screen.getByRole('button', { name: 'Check' }))
    expect(await screen.findByText('All good!')).toBeTruthy()
    expect(screen.queryByText('1. I would have written it like this:')).toBeNull()
  })

  it('only underlines a forgotten capital or full stop, and Enter checks', async () => {
    const { user, nav } = setup()
    await nav(/Write/)
    const box = await screen.findByPlaceholderText('Your sentence…')
    await user.type(box, 'jetzt sind wir sogar fertig{Enter}')
    expect(await screen.findByText('All good!')).toBeTruthy()
    expect(screen.queryByText('1. I would have written it like this:')).toBeNull()
    expect(screen.getByText('Just the details: capital letters and punctuation')).toBeTruthy()
    const details = [...document.querySelectorAll('.details u.detail')].map((u) => u.textContent)
    expect(details).toEqual(['Jetzt', 'fertig.'])
    expect(document.querySelector('.details mark')).toBeNull()
    // German letters a keyboard may lack are typed where the cursor is
    await user.clear(box)
    await user.click(screen.getByRole('button', { name: 'ß' }))
    expect((box as HTMLTextAreaElement).value).toBe('ß')
  })

  it('translates and scores a sentence', async () => {
    const { user, nav } = setup()
    await nav(/Trad/)
    await user.type(await screen.findByPlaceholderText(/English, German/), 'Ich bin müde')
    await user.click(screen.getByRole('button', { name: /Translate \/ Correct/ }))
    expect(await screen.findByText('80/100')).toBeTruthy()
    expect(screen.getByText('Written')).toBeTruthy()
  })

  it('runs a mock exam to the result', async () => {
    const { user, nav } = setup()
    await nav(/Tests/)
    await user.click(await screen.findByRole('button', { name: 'Start' }))
    await user.click(await screen.findByLabelText('Richtig'))
    await user.click(screen.getByRole('button', { name: 'Finish' }))
    expect(await screen.findByText('100%')).toBeTruthy()
    expect(screen.getByText('Passed')).toBeTruthy()
  })

  it('shows the streak in the header and the daily follow-up', async () => {
    const { user } = setup()
    await user.click(await screen.findByRole('button', { name: 'Progress: 2-day streak' }))
    expect(await screen.findByText('2 days')).toBeTruthy()
    expect(screen.getByText('Flashcards reviewed').nextSibling?.textContent).toBe('12')
    expect(screen.getByText('Answered right').nextSibling?.textContent).toBe('9 (75%)')
    expect(screen.getByText('Messages in Talk').nextSibling?.textContent).toBe('3')
    // Picking yesterday in the calendar shows its numbers
    const cal = screen.getByRole('grid', { name: 'Activity per day' })
    expect(cal.querySelectorAll('button')).toHaveLength(140)
    await user.click(cal.querySelectorAll('button')[138])
    expect(screen.getByText('Flashcards reviewed').nextSibling?.textContent).toBe('5')
    await user.click(screen.getByRole('button', { name: 'Words added' }))
    expect(screen.getByText(/2 in 30 days/)).toBeTruthy()
  })

  it('ranks everyone by XP, my own line marked, this week or all time', async () => {
    const { user } = setup()
    expect(await screen.findByText('· 1,240 XP')).toBeTruthy() // in the header
    await user.click(screen.getByRole('button', { name: 'Progress: 2-day streak' }))
    const board = (await screen.findByText('Leaderboard')).closest('.ranking') as HTMLElement
    await waitFor(() => expect(board.querySelectorAll('.ranks li')).toHaveLength(2))
    const [first, mine] = [...board.querySelectorAll('.ranks li')]
    expect(first.textContent).toContain('Ana S.')
    expect(first.textContent).toContain('Spanish')
    expect(mine.classList.contains('me')).toBe(true)
    expect(mine.textContent).toContain('Local u. (you)')
    await user.click(within(board).getByRole('button', { name: 'All time' }))
    await waitFor(() =>
      expect(vi.mocked(fetch).mock.calls.some((c) => String(c[0]) === '/api/leaderboard?period=all')).toBe(true),
    )
    expect(within(board).getByText('How to earn XP')).toBeTruthy()
  })

  it('asks to sign in when the server requires Google sign-in', async () => {
    authRequired = true
    setup()
    expect(await screen.findByText(/Sign in to keep your words/)).toBeTruthy()
    expect(screen.queryByRole('navigation')).toBeNull()
  })

  it('signs out from the header, e.g. to switch Google account', async () => {
    authRequired = true
    googleUser = { id: 'u1', email: 'me@example.com', name: 'Me', picture: '' }
    const { user } = setup()
    await user.click(await screen.findByRole('button', { name: 'Sign out' }))
    expect(await screen.findByText(/Sign in to keep your words/)).toBeTruthy()
    expect(vi.mocked(fetch).mock.calls.some((c) => c[0] === '/api/auth/logout')).toBe(true)
  })

  it('opens the card of an adjective’s opposite when it is tapped', async () => {
    db.push(
      word({
        word: 'voll',
        type: 'adj',
        en: 'full',
        conj: [
          { name: 'Steigerung', forms: ['voll', 'voller', 'am vollsten'] },
          { name: 'Gegenteil', forms: ['leer'] },
        ],
      }),
      word({ word: 'leer', type: 'adj', en: 'empty' }),
    )
    const { user, nav } = setup()
    await screen.findByText('3 entries')
    await nav(/Deck/)
    const deck = document.querySelector('section.on') as HTMLElement
    await user.click(within(deck).getByText('voll'))
    // Only the opposite is tappable, not the comparison
    expect(within(deck).queryByText('voller')?.classList.contains('sw')).toBe(false)
    await user.click(within(deck).getByText('leer', { selector: '.sw' }))
    const modal = document.querySelector('.modal') as HTMLElement
    expect(within(modal).getByText('In your deck')).toBeTruthy()
    expect(within(modal).getByText('empty')).toBeTruthy()
  })

  it('browses the deck by type and level, with the full conjugation', async () => {
    db.push(
      word({
        word: 'fahren',
        type: 'verb',
        lvl: 'A2',
        en: 'to drive',
        pp: 'gefahren',
        aux: 'sein',
        conj: [
          { name: 'Präsens', forms: ['ich fahre', 'du fährst'] },
          { name: 'Futur I', forms: ['ich werde fahren'] },
        ],
      }),
      word({ word: 'gehen', type: 'verb', lvl: 'A1', en: 'to go' }),
    )
    const { user, nav } = setup()
    await screen.findByText('3 entries')
    await nav(/Deck/)
    const deck = document.querySelector('section.on') as HTMLElement
    await user.click(within(deck).getByRole('button', { name: 'Verbs' }))
    await user.click(within(deck).getByRole('button', { name: 'A2' }))
    expect(within(deck).getByText('1 verb · A2')).toBeTruthy()
    expect(within(deck).queryByText('gehen')).toBeNull()
    expect(within(deck).queryByText('Hund')).toBeNull()

    await user.click(within(deck).getByText('fahren'))
    expect(within(deck).getByText('Futur I')).toBeTruthy()
    expect(within(deck).getByText('ich werde fahren')).toBeTruthy()
    expect(within(deck).getByText('gefahren')).toBeTruthy()

    // Fix a form by hand: the tables become text areas, one form per line
    await user.click(within(deck).getByRole('button', { name: 'Edit forms' }))
    const praesens = within(deck).getByRole('textbox', { name: 'Präsens' })
    await user.clear(praesens)
    await user.type(praesens, 'ich fahre gern')
    await user.click(within(deck).getByRole('button', { name: 'Save forms' }))
    expect(await within(deck).findByText('ich fahre gern')).toBeTruthy()
    expect(db.find((w) => w.word === 'fahren')!.conj![0].forms).toEqual(['ich fahre gern'])
  })

  it('renders every tab without crashing', async () => {
    const { nav } = setup()
    for (const t of [/Deck/, /Write/, /Practice/, /Levels/, /Songs/]) await nav(t)
    expect(await screen.findByText(/No songs yet/)).toBeTruthy()
    expect(screen.getAllByText(/der Hund|Hund/).length).toBeGreaterThan(0)
  })

  it('gets a free Gemini key in one click: AI Studio opens, the copied key is found and Gemini set up', async () => {
    const key = 'AIzaSyD-abcdefghijklmnopqrstuvwxyz0123'
    const readText = vi.fn().mockResolvedValue(key)
    const { user } = setup() // before the clipboard: user-event puts its own
    Object.defineProperty(navigator, 'clipboard', { value: { readText, writeText: vi.fn() }, configurable: true })
    await user.click(await screen.findByRole('button', { name: 'Settings' }))
    const link = await screen.findByRole('link', { name: /Get my free key/ })
    expect(link.getAttribute('href')).toBe('https://aistudio.google.com/apikey')
    link.addEventListener('click', (e) => e.preventDefault()) // no new tab in the test
    await user.click(link)

    // Back on the tab, the key on the clipboard is found
    window.dispatchEvent(new Event('focus'))
    expect(await screen.findByText('AIzaSy…0123')).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Use this key' }))
    expect(await screen.findByText('Gemini is ready: TELL now answers with it.')).toBeTruthy()
    expect(savedKeys.openai).toBe(key)
    expect(aiChoice.provider).toBe('openai')
  })

  it('tells a pasted text that is not a Gemini key apart', async () => {
    const { user } = setup()
    Object.defineProperty(navigator, 'clipboard', {
      value: { readText: vi.fn().mockResolvedValue('hello'), writeText: vi.fn() },
      configurable: true,
    })
    await user.click(await screen.findByRole('button', { name: 'Settings' }))
    const link = await screen.findByRole('link', { name: /Get my free key/ })
    link.addEventListener('click', (e) => e.preventDefault())
    await user.click(link)
    await user.click(screen.getByRole('button', { name: 'Paste my key' }))
    expect(await screen.findByRole('alert')).toHaveProperty('textContent', expect.stringContaining('AIza'))
  })

  it('walks through setting up Gemini from the guide in Settings', async () => {
    const { user } = setup()
    await user.click(await screen.findByRole('button', { name: 'Settings' }))
    await user.click(await screen.findByText(/Set up Gemini step by step/))
    expect(screen.getByRole('link', { name: /aistudio.google.com\/apikey/ }).getAttribute('href')).toBe(
      'https://aistudio.google.com/apikey',
    )

    // "Use Gemini" picks OpenAI and fills in Google's OpenAI-compatible address
    await user.click(screen.getByRole('button', { name: 'Use Gemini' }))
    expect(screen.getByRole('radio', { name: /OpenAI/ }).getAttribute('aria-checked')).toBe('true')
    expect((screen.getByRole('textbox', { name: /API address/ }) as HTMLInputElement).value).toBe(
      'https://generativelanguage.googleapis.com/v1beta/openai/',
    )
    await user.type(screen.getByPlaceholderText('Paste your Gemini key'), 'AIzaSyTest123456')
    await user.click(screen.getByRole('button', { name: 'Save key' }))
    expect(await screen.findByText('AIzaSy…3456')).toBeTruthy()
    expect(savedKeys.openai).toBe('AIzaSyTest123456')
  })

  it('opens Settings from the header and switches the AI to Claude', async () => {
    const { user } = setup()
    await user.click(await screen.findByRole('button', { name: 'Settings' }))
    expect(await screen.findByText('Local user')).toBeTruthy()
    expect(screen.getByText(/Answering now/).textContent).toContain('Demo')

    // OpenAI isn't set up: paste a key, it comes back masked and the card turns Ready.
    await user.click(screen.getByRole('radio', { name: /OpenAI.*Not set up/ }))
    await user.type(screen.getByPlaceholderText('Paste your OpenAI key'), 'sk-proj-abcdef123456')
    await user.click(screen.getByRole('button', { name: 'Save key' }))
    expect(await screen.findByText('sk-pro…3456')).toBeTruthy()
    expect(savedKeys.openai).toBe('sk-proj-abcdef123456')
    expect(screen.getByRole('radio', { name: /OpenAI.*Ready/ })).toBeTruthy()

    await user.click(screen.getByRole('radio', { name: /Claude/ }))
    await user.click(screen.getByRole('button', { name: /^Test$/ }))
    expect(await screen.findByText(/answered in 1.2 s/)).toBeTruthy()
    await user.click(screen.getByRole('button', { name: 'Save choice' }))
    await waitFor(() => expect(aiChoice.provider).toBe('claude'))
    expect(await screen.findByText('Now using Claude')).toBeTruthy()
  })
})
