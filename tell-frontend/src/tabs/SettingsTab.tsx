import {
  Check,
  Copy,
  ExternalLink,
  KeyRound,
  LogOut,
  Plug,
  Route,
  ShieldCheck,
  Signpost,
  Sparkles,
  X,
} from 'lucide-react'
import { useEffect, useState } from 'react'
import type { TabProps } from '../App'
import Feedback from '../components/Feedback'
import { startTour } from '../components/Tour'
import { replayWalkthrough } from '../lib/walkSteps'
import { api, errMsg } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { t, UI_LANGS, type UiLang, uiLang } from '../lib/i18n'
import { LANGS } from '../lib/lang'
import type { AIProvider, AISettings, AITest, Lang, ProviderId, Settings } from '../lib/types'
import { needsForms } from '../lib/words'

/** Profile, a few numbers, and which AI answers (Claude, OpenAI, Ollama or the demo). Opened from the header. */
export default function SettingsTab({ active, goTo }: TabProps) {
  const { toast } = useApp()
  const [s, setS] = useState<Settings | null>(null)
  const [error, setError] = useState('')

  // Fresh numbers each time the page is opened.
  useEffect(() => {
    if (!active) return
    api.settings
      .get()
      .then((r) => {
        setS(r)
        setError('')
      })
      .catch((e) => setError(errMsg(e)))
  }, [active])

  if (error) return <p className="mu">{error}</p>
  if (!s) return <p className="mu">{t('Loading…')}</p>
  return (
    <div className="split settings">
      <div>
        <Profile s={s} />
        <AppLanguage goTo={goTo} />
        <DeckTools />
      </div>
      <AIPicker
        ai={s.ai}
        onSaved={(ai) => {
          setS({ ...s, ai })
          toast(
            t('Now using {ai}', {
              ai: providerLabel(ai.providers.find((p) => p.id === ai.activeProvider)) ?? ai.activeProvider,
            }),
          )
        }}
        onKeys={(ai) => setS({ ...s, ai })}
      />
    </div>
  )
}

/** Housekeeping for the deck of the current language. */
function DeckTools() {
  const { lang, words, refresh, toast } = useApp()
  const [busy, run] = useAction()
  const noWhy = words.filter((w) => !w.why && w.type !== 'pattern').length
  const noForms = words.filter(needsForms).length

  const completeAll = () =>
    run(async () => {
      const { updated } = await api.words.completeMissing(lang)
      await refresh()
      toast(updated ? t('Completed {n} entries', { n: updated }) : t('Nothing left to fill in'))
    })

  return (
    <div className="box deck-tools">
      <h2>{t('Your deck')}</h2>
      <p className="mu small">
        {noForms > 0 && t('{n} verbs or adjectives have no forms yet.', { n: noForms }) + ' '}
        {noWhy
          ? t(
              '{n} of {total} entries have no “why” yet: mostly simple words with nothing to take apart (Hund, Tisch).',
              {
                n: noWhy,
                total: words.length,
              },
            )
          : t('Every entry explains why it means what it means.')}{' '}
        {t(
          'This fills in everything the built-in rules know (conjugations, comparison and opposites, prefixes, compounds); for the rest, use “Why does it mean that?” or “Regenerate” on the entry in the Deck.',
        )}
      </p>
      <button className="g" disabled={busy || !(noWhy || noForms)} onClick={completeAll}>
        {t(busy ? 'Working…' : 'Complete my deck')}
      </button>
    </div>
  )
}

/** The language of the app itself (menus, messages, the translation on cards). */
function AppLanguage({ goTo }: Pick<TabProps, 'goTo'>) {
  const { uiLang: current, setUiLang, auth } = useApp()
  return (
    <div className="box">
      <h2>{t('App language')}</h2>
      <p className="mu small">{t('Menus, messages and the translation shown on your cards.')}</p>
      <select aria-label={t('App language')} value={current} onChange={(e) => setUiLang(e.target.value as UiLang)}>
        {Object.entries(UI_LANGS).map(([code, name]) => (
          <option key={code} value={code}>
            {name}
          </option>
        ))}
      </select>
      <button className="g wide tour-replay" onClick={replayWalkthrough}>
        <Route className="i" aria-hidden />
        {t('Replay the walkthrough')}
      </button>
      <button className="g wide tour-replay" onClick={startTour}>
        <Signpost className="i" aria-hidden />
        {t('Replay the tutorial')}
      </button>
      {/* Also in the header, where phones have no room for them */}
      <Feedback page="settings" wide />
      {auth.status === 'signedIn' && auth.user.isAdmin && (
        <button className="g wide" onClick={() => goTo('admin')}>
          <ShieldCheck className="i" aria-hidden />
          {t('Admin')}
        </button>
      )}
    </div>
  )
}

/** Being on the leaderboard or not (everyone is, unless they leave it): the XP counts either way. */
function OnLeaderboard() {
  const { toast } = useApp()
  const [hidden, setHidden] = useState<boolean | null>(null)
  useEffect(() => {
    api.leaderboard.get('week').then(
      (b) => setHidden(b.hidden),
      () => {},
    )
  }, [])
  if (hidden === null) return null
  const change = (show: boolean) =>
    api.leaderboard.setHidden(!show).then(
      (r) => setHidden(r.hidden),
      (e) => toast(errMsg(e)),
    )
  return (
    <label className="check leaderboard-switch">
      <input type="checkbox" checked={!hidden} onChange={(e) => change(e.target.checked)} />
      {t('Show me on the leaderboard')}
    </label>
  )
}

function Profile({ s }: { s: Settings }) {
  const { signOut } = useApp()
  const { profile: p, stats } = s
  const since = new Date(p.createdAt).toLocaleDateString(uiLang(), { year: 'numeric', month: 'long', day: 'numeric' })
  const langs = Object.entries(stats.byLang).sort((a, b) => b[1] - a[1])
  return (
    <div className="box profile">
      <div className="profile-head">
        {p.picture ? (
          <img src={p.picture} alt="" referrerPolicy="no-referrer" />
        ) : (
          <span className="avatar big">{(p.name || p.email || '?').slice(0, 1).toUpperCase()}</span>
        )}
        <div>
          <h2>{p.name || t('Local user')}</h2>
          {p.email && <div className="mu">{p.email}</div>}
          <div className="mu small">{t('Learning since {date}', { date: since })}</div>
        </div>
      </div>
      <div className="stat-row">
        <div>
          <b>{stats.words}</b>
          <span>{t(stats.words === 1 ? 'entry' : 'entries')}</span>
        </div>
        <div>
          <b>{stats.known}</b>
          <span>{t('well known')}</span>
        </div>
        <div>
          <b>{stats.songs}</b>
          <span>{t(stats.songs === 1 ? 'song' : 'songs')}</span>
        </div>
      </div>
      {langs.length > 0 && (
        <ul className="lang-list">
          {langs.map(([l, n]) => (
            <li key={l}>
              <span>{LANGS[l as Lang]?.label ?? l}</span>
              <span className="mu">{n}</span>
            </li>
          ))}
        </ul>
      )}
      <OnLeaderboard />
      {p.signInEnabled ? (
        <button className="g" onClick={signOut}>
          <LogOut className="i" />
          {t('Sign out')}
        </button>
      ) : (
        <p className="mu small">
          {t(
            'Google sign-in is off, so there is one local user. Set TELL_GOOGLE_CLIENT_ID in tell-backend/.env to turn it on.',
          )}
        </p>
      )}
    </div>
  )
}

function AIPicker({
  ai,
  onSaved,
  onKeys,
}: {
  ai: AISettings
  onSaved: (ai: AISettings) => void
  onKeys: (ai: AISettings) => void
}) {
  const [provider, setProvider] = useState<ProviderId>(ai.activeProvider)
  const [model, setModel] = useState(ai.model)
  const [test, setTest] = useState<AITest | null>(null)
  const [saving, runSave] = useAction()
  const [testing, runTest] = useAction()
  const [geminiPreset, setGeminiPreset] = useState(false) // "Do it for me" in the Gemini guide
  const p = ai.providers.find((x) => x.id === provider)
  const changed = provider !== ai.activeProvider || model.trim() !== ai.model || ai.provider === ''

  const pick = (id: ProviderId) => {
    setProvider(id)
    setModel(ai.providers.find((x) => x.id === id)?.savedModel ?? '') // each provider keeps its own model
    setTest(null)
    setGeminiPreset(false)
  }
  const useGemini = () => {
    pick('openai')
    setGeminiPreset(true)
  }
  const save = () =>
    runSave(async () => {
      onSaved(await api.settings.chooseAI(provider, model.trim()))
    })
  const check = () =>
    runTest(async () => {
      setTest(null)
      setTest(await api.settings.testAI(provider, model.trim()))
    })

  const active = ai.providers.find((x) => x.id === ai.activeProvider)
  return (
    <div className="box ai-picker">
      <h2>{t('Your AI')}</h2>
      <p className="mu">
        {t('Answering now:')} <b>{providerLabel(active)}</b> · {ai.activeModel}
        {ai.provider === '' && ` (${t('server default')})`}
      </p>

      {!(active && isGemini(active.url)) && (
        <>
          <GeminiQuick onKeys={onKeys} onSaved={onSaved} />
          <GeminiGuide onUse={useGemini} />
        </>
      )}

      <div className="providers" role="radiogroup" aria-label={t('AI provider')}>
        {ai.providers.map((x) => (
          <button
            key={x.id}
            role="radio"
            aria-checked={provider === x.id}
            className={'provider' + (provider === x.id ? ' on' : '')}
            onClick={() => pick(x.id)}
          >
            <span className="provider-top">
              <b>{providerLabel(x)}</b>
              <span className={'pill' + (x.available ? ' ready' : '')}>{t(x.available ? 'Ready' : 'Not set up')}</span>
            </span>
            <span className="mu small">{t(x.available ? x.description : x.setupHint)}</span>
          </button>
        ))}
      </div>

      {p && (p.hasKeyField || p.hasUrlField) && (
        <KeyForm
          key={p.id + (geminiPreset ? '-gemini' : '')}
          p={p}
          presetUrl={geminiPreset ? GEMINI_URL : undefined}
          onSaved={(next) => {
            onKeys(next)
            setModel(next.providers.find((x) => x.id === p.id)?.savedModel ?? '') // a new address brings its own model
            setTest(null)
            setGeminiPreset(false)
          }}
        />
      )}

      {p && p.id !== 'fake' && (
        <label className="field">
          <span>{t('Model')}</span>
          <input
            value={model}
            onChange={(e) => {
              setModel(e.target.value)
              setTest(null)
            }}
            placeholder={
              p.defaultModel ? `${p.defaultModel} (${t('default')})` : t('The model the server is running (default)')
            }
            list={`models-${p.id}`}
            spellCheck={false}
            autoComplete="off"
          />
          <datalist id={`models-${p.id}`}>
            {p.models.map((m) => (
              <option key={m} value={m} />
            ))}
          </datalist>
        </label>
      )}

      <div className="row">
        <button onClick={save} disabled={saving || !changed || !p?.available}>
          {t(saving ? 'Saving…' : 'Save choice')}
        </button>
        <button className="g" onClick={check} disabled={testing || !p?.available}>
          <Plug className="i" />
          {t(testing ? 'Asking…' : 'Test')}
        </button>
      </div>

      {test && (
        <div className={'test-result' + (test.ok ? ' ok' : ' bad')} role="status">
          {test.ok ? <Check className="i ok-ic" /> : <X className="i bad-ic" />}
          {test.ok ? (
            <>
              <b>{test.model}</b> {t('answered in {s} s:', { s: (test.ms / 1000).toFixed(1) })} <i>{test.reply}</i>
            </>
          ) : (
            test.error
          )}
        </div>
      )}
      <p className="mu small">
        {t(
          'Keys you paste are stored encrypted with your account and never shown again in full. Without one, the server’s key is used if it has one.',
        )}
      </p>
    </div>
  )
}

/** The user's own API key and/or server address for one provider (stored encrypted, shown masked). */
function KeyForm({ p, presetUrl, onSaved }: { p: AIProvider; presetUrl?: string; onSaved: (ai: AISettings) => void }) {
  const [key, setKey] = useState('')
  const [url, setUrl] = useState(presetUrl ?? (p.urlIsOwn ? p.url : ''))
  const [busy, run] = useAction()
  // Your own server (Ollama, vLLM): an address to enter, the token is optional
  const selfHosted = p.id === 'ollama' || p.id === 'vllm'
  const example = p.id === 'vllm' ? 'http://localhost:8001/v1' : 'http://my-server:11434'
  const urlChanged = p.hasUrlField && url.trim() !== (p.urlIsOwn ? p.url : '')
  const save = (b: { apiKey?: string; url?: string }) =>
    run(async () => {
      onSaved(await api.settings.saveKeys(p.id, b))
      setKey('')
    })

  return (
    <div className="key-form">
      {p.hasUrlField && (
        <label className="field">
          <span>{t(selfHosted ? 'Server address' : 'API address (optional)')}</span>
          <input
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder={p.url && !p.urlIsOwn ? `${p.url} (${t('server default')})` : example}
            spellCheck={false}
            autoComplete="off"
            inputMode="url"
          />
        </label>
      )}
      {p.hasKeyField && (
        <label className="field">
          <span>{t(selfHosted ? 'Access token (optional)' : 'API key')}</span>
          {p.key && (
            <span className="key-saved">
              <KeyRound className="i" />
              <code>{p.key.masked}</code>
              <span className="mu small">{t(p.key.own ? 'yours' : 'from the server')}</span>
              {p.key.own && (
                <button className="g small" onClick={() => save({ apiKey: '' })} disabled={busy}>
                  {t('Remove')}
                </button>
              )}
            </span>
          )}
          <input
            type="password"
            value={key}
            onChange={(e) => setKey(e.target.value)}
            placeholder={
              p.key
                ? t('Paste a new key to replace it')
                : t('Paste your {name} key', { name: isGemini(url || p.url) ? 'Gemini' : p.label })
            }
            autoFocus={!!presetUrl}
            autoComplete="off"
            spellCheck={false}
          />
        </label>
      )}
      <button
        className="g"
        onClick={() => save({ apiKey: key.trim() || undefined, url: urlChanged ? url.trim() : undefined })}
        disabled={busy || (!key.trim() && !urlChanged)}
      >
        {t(busy ? 'Saving…' : p.hasKeyField && !selfHosted ? 'Save key' : 'Save')}
      </button>
    </div>
  )
}

/** Google's OpenAI-compatible address: Gemini answers through the "OpenAI" provider. */
const GEMINI_URL = 'https://generativelanguage.googleapis.com/v1beta/openai/'
const isGemini = (url: string) => url.includes('generativelanguage.googleapis.com')
/** A provider's name, except that "OpenAI" pointed at Google's address is Gemini. */
const providerLabel = (p: AIProvider | undefined) => p && (p.id === 'openai' && isGemini(p.url) ? 'Gemini' : p.label)

/** Gemini keys look like this: "AIza" and 35 more letters, digits, - or _. */
export const looksLikeGeminiKey = (s: string) => /^AIza[\w-]{30,}$/.test(s.trim())
const maskKey = (k: string) => k.slice(0, 6) + '…' + k.slice(-4)

/** The shortcut to a free Gemini key: open AI Studio, copy the key there, and back here TELL finds it on the
 * clipboard (or it is pasted), then saves it, picks the model, tests it and makes Gemini the AI, in one click. */
function GeminiQuick({ onKeys, onSaved }: { onKeys: (ai: AISettings) => void; onSaved: (ai: AISettings) => void }) {
  const { toast } = useApp()
  const [waiting, setWaiting] = useState(false) // AI Studio was opened: look at the clipboard on coming back
  const [found, setFound] = useState('')
  const [typed, setTyped] = useState('')
  const [error, setError] = useState('')
  const [busy, run] = useAction()

  const take = (text: string, quiet = false) => {
    const k = text.trim()
    if (looksLikeGeminiKey(k)) {
      setFound(k)
      setError('')
    } else if (!quiet) setError(t('This doesn’t look like a Gemini key (they start with “AIza”).'))
  }
  const fromClipboard = (quiet = false) =>
    navigator.clipboard?.readText().then(
      (text) => take(text, quiet),
      () => !quiet && setError(t('The clipboard can’t be read here: paste the key in the box instead.')),
    )
  useEffect(() => {
    if (!waiting || found) return
    const back = () => document.visibilityState !== 'hidden' && void fromClipboard(true)
    window.addEventListener('focus', back)
    document.addEventListener('visibilitychange', back)
    return () => {
      window.removeEventListener('focus', back)
      document.removeEventListener('visibilitychange', back)
    }
  }, [waiting, found]) // eslint-disable-line react-hooks/exhaustive-deps

  const connect = () =>
    run(async () => {
      setError('')
      const withKey = await api.settings.saveKeys('openai', { apiKey: found, url: GEMINI_URL })
      onKeys(withKey)
      const model = withKey.providers.find((x) => x.id === 'openai')?.savedModel ?? ''
      const test = await api.settings.testAI('openai', model)
      if (!test.ok) {
        setError(test.error)
        return
      }
      onSaved(await api.settings.chooseAI('openai', model))
      toast(t('Gemini is ready: TELL now answers with it.'))
    })

  return (
    <div className="gemini-quick">
      <b>
        <Sparkles className="i" />
        {t('The quickest way: a free Gemini key')}
      </b>
      <p className="mu small">
        {t('Google AI Studio opens in a new tab: click “Create API key”, copy the key and come back here.')}
      </p>
      {found ? (
        <div className="row">
          <span className="key-saved">
            <KeyRound className="i" />
            {t('Key found:')} <code>{maskKey(found)}</code>
          </span>
          <button onClick={connect} disabled={busy}>
            {t(busy ? 'Connecting…' : 'Use this key')}
          </button>
          <button className="g small" onClick={() => setFound('')} disabled={busy}>
            {t('Another key')}
          </button>
        </div>
      ) : (
        <>
          <div className="row">
            <a
              className="btn"
              href="https://aistudio.google.com/apikey"
              target="_blank"
              rel="noreferrer"
              onClick={() => setWaiting(true)}
            >
              {t('Get my free key')}
              <ExternalLink className="i" />
            </a>
            {waiting && typeof navigator.clipboard?.readText === 'function' && (
              <button className="g" onClick={() => void fromClipboard()}>
                <Copy className="i" />
                {t('Paste my key')}
              </button>
            )}
          </div>
          {waiting && (
            <input
              type="password"
              value={typed}
              onChange={(e) => {
                setTyped(e.target.value)
                take(e.target.value, true)
              }}
              placeholder={t('Paste your {name} key', { name: 'Gemini' })}
              aria-label={t('Gemini key')}
              autoComplete="off"
              spellCheck={false}
            />
          )}
        </>
      )}
      {error && (
        <p className="bad small" role="alert">
          {error}
        </p>
      )}
    </div>
  )
}

/** A step-by-step guide to a free (or very cheap) Gemini key from Google AI Studio, for users with no AI of their own. */
function GeminiGuide({ onUse }: { onUse: () => void }) {
  const { toast } = useApp()
  const copy = () =>
    navigator.clipboard?.writeText(GEMINI_URL).then(
      () => toast(t('Address copied')),
      () => {},
    )
  return (
    <details className="guide">
      <summary>
        <Signpost className="i" />
        {t('Rather do it by hand? Set up Gemini step by step')}
      </summary>
      <p className="mu small">
        {t(
          'Google’s Gemini has a free tier: no credit card, and enough for one learner every day. It takes about 3 minutes.',
        )}
      </p>
      <ol>
        <li>
          {t('Open Google AI Studio and sign in with your Google account:')}{' '}
          <a href="https://aistudio.google.com/apikey" target="_blank" rel="noreferrer">
            aistudio.google.com/apikey
            <ExternalLink className="i" />
          </a>
        </li>
        <li>
          {t(
            'Click “Create API key” (accept the terms if asked). When it asks for a project, choose “Default Gemini Project”. Then copy the key.',
          )}
        </li>
        <li>
          {t(
            'Back here, pick “OpenAI” below: it talks to any OpenAI-compatible API, and Gemini is one. The button does it and fills in Gemini’s address for you.',
          )}{' '}
          <button className="g small" onClick={onUse}>
            {t('Use Gemini')}
          </button>
        </li>
        <li>
          {t('If you fill it in yourself, the “API address (optional)” is:')}{' '}
          <span className="guide-url">
            <code>{GEMINI_URL}</code>
            <button className="g small" onClick={copy} aria-label={t('Copy the address')}>
              <Copy className="i" />
            </button>
          </span>
        </li>
        <li>{t('Paste your key in “API key”, then click “Save key”. The OpenAI card turns “Ready”.')}</li>
        <li>
          {t(
            'In “Model”, pick one from the list: a name ending in “-flash-lite” is the cheapest and fastest, “-flash” is a little smarter. The list shows the models Google offers today.',
          )}
        </li>
        <li>{t('Click “Test”. When Gemini answers, click “Save choice”: done!')}</li>
      </ol>

      <h3>{t('What it costs')}</h3>
      <p className="small">
        {t(
          'The free tier allows a limited number of requests per minute and per day. If you need more, turn on billing in AI Studio and pay per use: a “-flash-lite” model costs a fraction of a cent per exercise. You can set a budget alert in Google Cloud so there are no surprises.',
        )}
      </p>
      <p className="mu small">
        {t(
          'Good to know: on the free tier Google may use what you send to improve its products; with billing turned on, it doesn’t.',
        )}
      </p>

      <h3>{t('If something goes wrong')}</h3>
      <ul className="small">
        <li>{t('“API key not valid” (400): copy the key again, whole and without spaces.')}</li>
        <li>{t('“not found” (404): the model is retired or misspelled; pick one from the list instead.')}</li>
        <li>{t('“429”: the free limit is reached. Wait a minute (or until tomorrow), or turn on billing.')}</li>
      </ul>
    </details>
  )
}
