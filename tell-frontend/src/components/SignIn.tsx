import { GoogleLogin, GoogleOAuthProvider } from '@react-oauth/google'
import { useApp } from '../lib/context'
import Logo from './Logo'
import { t } from '../lib/i18n'

/** Full-screen welcome with Google's official "Sign in with Google" button. */
export default function SignIn({ clientId, error }: { clientId: string; error?: string }) {
  const { signIn } = useApp()
  // Google draws its button in an iframe: its own dark style in dark mode, the outlined one otherwise
  const dark = document.documentElement.dataset.theme === 'dark'
  return (
    <div className="signin">
      <div className="box signin-card">
        <span className="logo big-logo" aria-hidden>
          <Logo size={40} />
        </span>
        <h1>TELL</h1>
        <p className="tagline">The Educative Language Learner</p>
        <p className="mu">
          {t(
            'Flashcards, corrections, translation practice, songs and mock exams. Sign in to keep your words in sync on all your devices.',
          )}
        </p>
        <GoogleOAuthProvider clientId={clientId}>
          <div className="signin-button">
            <GoogleLogin
              onSuccess={(r) => r.credential && signIn(r.credential)}
              onError={() => undefined}
              text="continue_with"
              shape="pill"
              size="large"
              theme={dark ? 'filled_black' : 'outline'}
              width="280"
            />
          </div>
        </GoogleOAuthProvider>
        {error && <p className="signin-error">{error}</p>}
      </div>
    </div>
  )
}
