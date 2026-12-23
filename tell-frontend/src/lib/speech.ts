/** Reading text aloud with the device's own voices, in the right language.
 *
 * Setting only the language of an utterance isn't enough: a device with no voice for it reads the text with its
 * default (often English) voice, which mangles the pronunciation. So a voice of the language is chosen by hand, and
 * when the device has none, nothing is read and the caller is told. */

type VoiceLike = Pick<SpeechSynthesisVoice, 'lang' | 'name' | 'localService' | 'default'>

/** Voice names that usually mean a natural-sounding voice (Edge "Online (Natural)", Google, Apple "Enhanced"…). */
const GOOD = /natural|neural|online|google|premium|enhanced/i

const norm = (l: string) => l.replace('_', '-').toLowerCase()

/** The best voice for a language ("sw-KE"): the same region first, then any region of the language, natural-
 * sounding voices before robotic ones. Undefined when the device has no voice for the language. */
export function bestVoice<V extends VoiceLike>(voices: V[], tts: string): V | undefined {
  const want = norm(tts)
  const base = want.split('-')[0]
  let best: V | undefined
  let bestScore = -1
  for (const v of voices) {
    const l = norm(v.lang)
    if (l !== base && !l.startsWith(base + '-')) continue
    const score = (l === want ? 4 : 0) + (GOOD.test(v.name) ? 2 : 0) + (v.default ? 1 : 0)
    if (score > bestScore) [best, bestScore] = [v, score]
  }
  return best
}

/** The device's voices. Browsers load them late: wait a moment for them the first time. */
function voices(synth: SpeechSynthesis): Promise<SpeechSynthesisVoice[]> {
  const now = synth.getVoices()
  if (now.length) return Promise.resolve(now)
  return new Promise((done) => {
    const finish = () => {
      synth.removeEventListener?.('voiceschanged', finish)
      done(synth.getVoices())
    }
    synth.addEventListener?.('voiceschanged', finish)
    setTimeout(finish, 1500)
  })
}

export type SpeakResult = 'ok' | 'novoice' | 'noaudio'

/** Read a text aloud in a language ("sw-KE"). onEnd runs when it stops: finished, interrupted or failed. */
export async function speak(text: string, tts: string, onEnd?: () => void): Promise<SpeakResult> {
  const synth = typeof window !== 'undefined' ? window.speechSynthesis : undefined
  if (!synth || !text.trim()) return 'noaudio'
  synth.cancel()
  const all = await voices(synth)
  const voice = bestVoice(all, tts)
  // An empty list means the browser won't tell (some do that): let it choose from the language alone
  if (all.length && !voice) return 'novoice'
  const u = new SpeechSynthesisUtterance(text)
  u.lang = voice?.lang ?? tts
  if (voice) u.voice = voice
  u.rate = 0.9
  if (onEnd) {
    u.onend = onEnd
    u.onerror = onEnd
  }
  synth.speak(u)
  return 'ok'
}

export function stopSpeaking() {
  if (typeof window !== 'undefined') window.speechSynthesis?.cancel()
}
