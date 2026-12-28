/** The walkthrough's state, outside React: it survives a change of the app's language (which re-creates the whole
 * app) and a reload. While it runs, the tabs not reached yet are locked, and each step waits for something to be done
 * in the app, seen from the requests that work (POST /words/…/review: a card was answered). */
import { useSyncExternalStore } from 'react'
import { api, onApiCall } from './api'

/** Raise it when the walkthrough changes enough to show it again once to everyone. */
export const WALK_VERSION = 1

const KEY = 'tell-walk' // the step while it runs; "done" once finished or skipped on this device

/** What a step can wait for. */
export type WalkAction =
  'ai' | 'starters' | 'deck' | 'card' | 'word' | 'lesson' | 'write' | 'translate' | 'talk' | 'song'

const CALLS: [WalkAction, RegExp][] = [
  ['ai', /^PUT \/settings\/ai$/], // "Save choice"
  ['starters', /^POST \/levels\/[^/]+\/starters$/],
  ['card', /^POST \/words\/[^/]+\/review$/],
  ['word', /^POST \/words$/],
  ['deck', /^POST \/ai\/lookup$/], // a word of an example tapped
  ['lesson', /^(GET \/lessons\/[a-z]+\/\d+|POST \/lessons\/in-my-language)$/],
  ['write', /^POST \/ai\/check-sentence$/],
  ['translate', /^POST \/ai\/(exercise\/check|translate)$/],
  ['talk', /^POST \/ai\/chat$/],
  ['song', /^POST \/songs$/],
]

interface State {
  step: number | null // null: not running
  did: ReadonlySet<WalkAction> // what was done since the current step began
}

function saved(): number | null {
  const v = typeof localStorage === 'undefined' ? null : localStorage.getItem(KEY)
  return v !== null && /^\d+$/.test(v) ? Number(v) : null
}

let state: State = { step: saved(), did: new Set() }
const listeners = new Set<() => void>()

function set(next: State) {
  state = next
  if (next.step === null) localStorage.removeItem(KEY)
  else localStorage.setItem(KEY, String(next.step))
  listeners.forEach((f) => f())
}

export function useWalk(): State {
  return useSyncExternalStore(
    (f) => {
      listeners.add(f)
      return () => listeners.delete(f)
    },
    () => state,
  )
}

/** Whether this device already finished it (the account says so too: User.walkthrough). */
export const walkDoneHere = () => localStorage.getItem(KEY) === 'done'

export function startWalk(step = 0) {
  set({ step, did: new Set() })
}

export function goToStep(step: number) {
  set({ step, did: new Set() })
}

/** Finished or skipped: everything is unlocked, and it won't open by itself again. */
export function endWalk() {
  set({ step: null, did: new Set() })
  localStorage.setItem(KEY, 'done')
  api.auth.setWalkthrough(WALK_VERSION).catch(() => {})
}

/** Something done in the app that no request shows (a word of the deck opened). */
export function noteWalk(action: WalkAction) {
  if (state.step === null || state.did.has(action)) return
  set({ ...state, did: new Set(state.did).add(action) })
}

onApiCall((method, path) => {
  const hit = CALLS.find(([, re]) => re.test(`${method} ${path}`))
  if (hit) noteWalk(hit[0])
})
