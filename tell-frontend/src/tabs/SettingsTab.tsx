import { Check, KeyRound, LogOut, Plug, X } from 'lucide-react'
import { useEffect, useState } from 'react'
import type { TabProps } from '../App'
import { api, errMsg } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { t, UI_LANGS, type UiLang, uiLang } from '../lib/i18n'
import { LANGS } from '../lib/lang'
import type { AIProvider, AISettings, AITest, Lang, ProviderId, Settings } from '../lib/types'
import { needsForms } from '../lib/words'

/** Profile, a few numbers, and which AI answers (Claude, OpenAI, Ollama or the demo). Opened from the header. */
export default function SettingsTab({ active }: TabProps) {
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
        <AppLanguage />
        <DeckTools />
      </div>
      <AIPicker
        ai={s.ai}
        onSaved={(ai) => {
          setS({ ...s, ai })
          toast(
            t('Now using {ai}', {
              ai: ai.providers.find((p) => p.id === ai.activeProvider)?.label ?? ai.activeProvider,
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
      toast(updated ? t('Completed {n} entries', { n: updated }) : t('Nothing more the rules can add'))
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
function AppLanguage() {
  const { uiLang: current, setUiLang } = useApp()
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
    </div>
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
  const p = ai.providers.find((x) => x.id === provider)
  const changed = provider !== ai.activeProvider || model.trim() !== ai.model || ai.provider === ''

  const pick = (id: ProviderId) => {
    setProvider(id)
    setModel(id === ai.provider ? ai.model : '')
    setTest(null)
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

  return (
    <div className="box ai-picker">
      <h2>{t('Your AI')}</h2>
      <p className="mu">
        {t('Answering now:')} <b>{ai.providers.find((x) => x.id === ai.activeProvider)?.label}</b> · {ai.activeModel}
        {ai.provider === '' && ` (${t('server default')})`}
      </p>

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
              <b>{x.label}</b>
              <span className={'pill' + (x.available ? ' ready' : '')}>{t(x.available ? 'Ready' : 'Not set up')}</span>
            </span>
            <span className="mu small">{x.available ? x.description : x.setupHint}</span>
          </button>
        ))}
      </div>

      {p && (p.hasKeyField || p.hasUrlField) && (
        <KeyForm
          key={p.id}
          p={p}
          onSaved={(next) => {
            onKeys(next)
            setTest(null)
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
function KeyForm({ p, onSaved }: { p: AIProvider; onSaved: (ai: AISettings) => void }) {
  const [key, setKey] = useState('')
  const [url, setUrl] = useState(p.urlIsOwn ? p.url : '')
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
            placeholder={p.key ? t('Paste a new key to replace it') : t('Paste your {name} key', { name: p.label })}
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
