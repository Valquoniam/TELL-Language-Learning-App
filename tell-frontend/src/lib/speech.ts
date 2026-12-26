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

/** What is used of the browser's speech synthesis, to test it with a fake device. */
type Synth<V> = {
  getVoices(): V[]
  addEventListener?(type: 'voiceschanged', f: () => void): void
  removeEventListener?(type: 'voiceschanged', f: () => void): void
}

/** The device's voices and the best one for a language. Browsers load voices late and in steps: Chrome lists the
 * installed voices first and its online ones ("Google Deutsch") a moment later, and a voice just added in the system
 * settings may show up after the page loaded. So while no voice of the language is listed, wait a little for the
 * list to change before saying there is none. */
export function voiceFor<V extends VoiceLike>(
  synth: Synth<V>,
  tts: string,
  wait = 2000,
): Promise<{ all: V[]; voice: V | undefined }> {
  const look = () => {
    const all = synth.getVoices()
    return { all, voice: bestVoice(all, tts) }
  }
  const now = look()
  if (now.voice) return Promise.resolve(now)
  return new Promise((done) => {
    let timer: ReturnType<typeof setTimeout>
    const finish = (r: { all: V[]; voice: V | undefined }) => {
      clearTimeout(timer)
      synth.removeEventListener?.('voiceschanged', changed)
      done(r)
    }
    const changed = () => {
      const r = look()
      if (r.voice) finish(r)
    }
    synth.addEventListener?.('voiceschanged', changed)
    timer = setTimeout(() => finish(look()), wait)
  })
}

export type SpeakResult = 'ok' | 'novoice' | 'noaudio'

/** Read a text aloud in a language ("sw-KE"). onEnd runs when it stops: finished, interrupted or failed. */
export async function speak(text: string, tts: string, onEnd?: () => void): Promise<SpeakResult> {
  const synth = typeof window !== 'undefined' ? window.speechSynthesis : undefined
  if (!synth || !text.trim()) return 'noaudio'
  synth.cancel()
  const { all, voice } = await voiceFor(synth, tts)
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
