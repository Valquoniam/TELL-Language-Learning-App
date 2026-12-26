import { describe, expect, it } from 'vitest'
import { bestVoice, voiceFor } from './speech'

const v = (lang: string, name: string, def = false) => ({ lang, name, localService: true, default: def })

describe('the voice that reads aloud', () => {
  const voices = [
    v('en-US', 'Samantha', true),
    v('sw-TZ', 'Microsoft Rehema'),
    v('sw-KE', 'Microsoft Zuri Online (Natural)'),
    v('de-DE', 'Anna'),
    v('de_DE', 'Google Deutsch'),
    v('fr-CA', 'Amélie'),
  ]

  it('speaks the language asked for, its own region first', () => {
    expect(bestVoice(voices, 'sw-KE')?.name).toBe('Microsoft Zuri Online (Natural)')
    expect(bestVoice(voices, 'sw-TZ')?.name).toBe('Microsoft Rehema')
  })

  it('prefers a natural-sounding voice, and reads underscores as hyphens', () => {
    expect(bestVoice(voices, 'de-DE')?.name).toBe('Google Deutsch')
  })

  it('takes another region of the language rather than none', () => {
    expect(bestVoice(voices, 'fr-FR')?.name).toBe('Amélie')
  })

  it('never falls back to a voice of another language', () => {
    expect(bestVoice(voices, 'ru-RU')).toBeUndefined()
    expect(bestVoice([v('swe-SE', 'Not Swahili')], 'sw-KE')).toBeUndefined()
  })
})

describe('waiting for the voices', () => {
  /** A device whose voice list grows after a while, as Chrome adds its online voices. */
  const device = (first: ReturnType<typeof v>[], later: ReturnType<typeof v>[]) => {
    let list = first
    const on = new Set<() => void>()
    return {
      getVoices: () => list,
      addEventListener: (_: string, f: () => void) => on.add(f),
      removeEventListener: (_: string, f: () => void) => on.delete(f),
      grow: () => {
        list = later
        on.forEach((f) => f())
      },
    }
  }

  it('waits for a voice of the language that comes late, though other voices are already there', async () => {
    const d = device([v('en-US', 'Zira')], [v('en-US', 'Zira'), v('de-DE', 'Google Deutsch')])
    const found = voiceFor(d, 'de-DE', 1000)
    d.grow()
    expect((await found).voice?.name).toBe('Google Deutsch')
  })

  it('says there is none when none comes', async () => {
    const d = device([v('en-US', 'Zira')], [v('en-US', 'Zira')])
    const r = await voiceFor(d, 'de-DE', 20)
    expect(r.voice).toBeUndefined()
    expect(r.all).toHaveLength(1)
  })
})
