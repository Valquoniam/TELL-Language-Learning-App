import { describe, expect, it } from 'vitest'
import { bestVoice } from './speech'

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
