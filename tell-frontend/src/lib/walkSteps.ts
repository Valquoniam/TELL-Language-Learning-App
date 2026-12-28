/** The walkthrough's steps (Walkthrough.tsx shows them), and the tabs they keep locked. */
import type { TabId } from '../App'
import { startWalk, useWalk, type WalkAction } from './walkthrough'

export interface Step {
  tab: TabId
  /** Tabs this step opens for good (with those of the steps before). */
  unlocks?: TabId[]
  /** What the learner has to do before going on (a step without one only explains). */
  action?: WalkAction
  /** What to outline on the page. */
  spot?: string
  title: string
  text: string
  /** The step's own controls in the card. */
  extra?: 'languages' | 'level' | 'finish'
}

export const STEPS: Step[] = [
  {
    tab: 'levels',
    unlocks: ['levels'],
    title: 'Hello! Welcome to TELL',
    text: 'TELL is a pretty big app, so let’s explore it one part at a time. Each step opens a new part and asks you to try it once. You can skip a step, or the whole walkthrough, whenever you like.',
  },
  {
    tab: 'settings',
    action: 'ai',
    spot: '.ai-picker',
    title: 'Your AI, first',
    text: 'Most of TELL runs on AI: filling in words, checking your sentences, talking with you. So let’s set it up first. Gemini is free (no credit card), and the guide below takes you through it in about 3 minutes. Save your choice to go on.',
  },
  {
    tab: 'levels',
    spot: 'header > select',
    title: 'Your languages',
    text: 'Pick the language you want to learn, and the language the app speaks to you in. Both can be changed later at the top of the page.',
    extra: 'languages',
  },
  {
    tab: 'levels',
    action: 'starters',
    title: 'Your level',
    text: 'Every language comes with ready-made words from A1 to C1. Tell us where you are, and we’ll add the words up to the level you’re working on.',
    extra: 'level',
  },
  {
    tab: 'deck',
    unlocks: ['deck'],
    action: 'deck',
    title: 'Your deck',
    text: 'All your words are here, with their meaning, forms and examples. Open a word, then tap a word of its example sentence to see its card.',
  },
  {
    tab: 'cards',
    unlocks: ['cards'],
    action: 'card',
    title: 'Flashcards',
    text: 'Review a little every day. Flip a card, then say whether you knew it: the words you miss come back sooner. Answer one card to go on.',
  },
  {
    tab: 'words',
    unlocks: ['words'],
    action: 'word',
    spot: 'section.on .box',
    title: 'Add your own words',
    text: 'Met a new word? Type it and press Auto-fill: its translation, forms and examples are filled in for you. Add one word to go on.',
  },
  {
    tab: 'lessons',
    unlocks: ['lessons'],
    action: 'lesson',
    title: 'Lessons',
    text: 'Short lessons for every level, with exercises and a final test out of 20. Open a lesson to go on.',
  },
  {
    tab: 'write',
    unlocks: ['write'],
    action: 'write',
    title: 'Write sentences',
    text: 'You get one of your words: write a sentence with it, and the AI tells you if it’s right, how it would write it, and what that means. Check one sentence to go on.',
  },
  {
    tab: 'practice',
    unlocks: ['practice', 'trad'],
    action: 'translate',
    title: 'Translate',
    text: 'Practice gives you sentences to translate at your level. Trad translates anything you type, both ways, and corrects you. Translate one sentence in either to go on.',
  },
  {
    tab: 'talk',
    unlocks: ['talk'],
    action: 'talk',
    title: 'Talk',
    text: 'Chat with Lena, a native speaker who answers at your level and gently corrects you. Tap any of her words to see its card. Send her a message to go on.',
  },
  {
    tab: 'songs',
    unlocks: ['songs'],
    action: 'song',
    title: 'Songs',
    text: 'Paste the lyrics of a song you like: each line gets its translation, and any word can be tapped. Add a song to go on.',
  },
  {
    tab: 'tests',
    unlocks: ['tests'],
    title: 'Mock exams',
    text: 'When you feel ready, try a mock exam for your level: reading, listening and writing, with a timer and a mark.',
  },
  {
    tab: 'progress',
    title: 'XP and your streak',
    text: 'Everything you do earns XP: here are your streak, your days and the leaderboard. Do a little every day to keep the flame alive.',
  },
  {
    tab: 'progress',
    title: 'Well done!',
    text: 'You went through the whole walkthrough. Now let’s recap, just to be sure: a quick tour of everything you saw.',
    extra: 'finish',
  },
]

const ALL_TABS: TabId[] = [
  'words',
  'levels',
  'deck',
  'cards',
  'lessons',
  'write',
  'practice',
  'talk',
  'trad',
  'songs',
  'tests',
]

/** The tabs still locked: none when the walkthrough isn't running. */
export function useLockedTabs(): ReadonlySet<TabId> {
  const { step } = useWalk()
  if (step === null) return new Set()
  const open = new Set(STEPS.slice(0, step + 1).flatMap((s) => s.unlocks ?? []))
  return new Set(ALL_TABS.filter((x) => !open.has(x)))
}

/** Opens the walkthrough again from Settings. */
export function replayWalkthrough() {
  startWalk(0)
}
