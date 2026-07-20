import { useState, useEffect } from 'react'
import { useSearchParams, useNavigate } from 'react-router-dom'
import logo from '@/assets/logo.png'
import { ThemeToggle } from '@/components/ThemeToggle'
import { PasswordField } from '@/components/PasswordField'
import { useAuth } from '@/context/AuthContext'
import api from '@/lib/api'
import './signup.css'

// Criteres de robustesse du mot de passe (les memes que ceux verifies par l'API).
const PWD_RULES: { label: string; test: (p: string) => boolean }[] = [
  { label: '8 caractères minimum', test: (p) => p.length >= 8 },
  { label: 'Au moins une lettre', test: (p) => /[a-zA-Z]/.test(p) },
  { label: 'Une majuscule', test: (p) => /[A-Z]/.test(p) },
  { label: 'Un chiffre', test: (p) => /\d/.test(p) },
  { label: 'Un caractère spécial (!@#...)', test: (p) => /[^a-zA-Z0-9]/.test(p) },
]

// Affichage en direct des criteres : vert quand le critere est rempli, rouge sinon.
function PasswordChecklist({ password }: { password: string }) {
  return (
    <div className="pwd-checklist">
      {PWD_RULES.map(({ label, test }) => {
        const ok = test(password)
        return (
          <span key={label} className={`pwd-rule ${ok ? 'ok' : 'ko'}`}>
            {ok ? (
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12" /></svg>
            ) : (
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" /></svg>
            )}
            {label}
          </span>
        )
      })}
    </div>
  )
}

// Page d'authentification : panneau glissant (charte DIT) branche sur l'API JWT.
// Les champs mot de passe utilisent PasswordField (bouton afficher/masquer).
export function Auth() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { login, register } = useAuth()
  const [active, setActive] = useState(false)

  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [pwd1, setPwd1] = useState('')
  const [pwd2, setPwd2] = useState('')
  const [identifier, setIdentifier] = useState('')
  const [loginPwd, setLoginPwd] = useState('')

  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState<{ text: string; ok: boolean } | null>(null)

  // Mot de passe oublié : saisie de l'e-mail -> code reçu par e-mail -> nouveau mot de passe.
  const [forgotStep, setForgotStep] = useState<null | 'email' | 'code' | 'done'>(null)
  const [fEmail, setFEmail] = useState('')
  const [fCode, setFCode] = useState('')
  const [fPwd1, setFPwd1] = useState('')
  const [fPwd2, setFPwd2] = useState('')
  const [fMsg, setFMsg] = useState<string | null>(null)
  const [fBusy, setFBusy] = useState(false)

  const forgotRequest = async (e: React.FormEvent) => {
    e.preventDefault()
    setFMsg(null); setFBusy(true)
    try {
      await api.post('/auth/forgot', { email: fEmail })
      setForgotStep('code')
      setFMsg('Si un compte existe avec cette adresse, un code de confirmation vient de lui être envoyé (valable 15 minutes).')
    } catch (err: any) {
      setFMsg(err.response?.data?.message || 'Envoi impossible, réessayez.')
    } finally { setFBusy(false) }
  }

  const forgotConfirm = async (e: React.FormEvent) => {
    e.preventDefault()
    setFMsg(null)
    if (!PWD_RULES.every((r) => r.test(fPwd1))) { setFMsg('Le nouveau mot de passe ne respecte pas tous les critères.'); return }
    if (fPwd1 !== fPwd2) { setFMsg('Les mots de passe ne correspondent pas.'); return }
    setFBusy(true)
    try {
      await api.post('/auth/reset', { email: fEmail, code: fCode, new_password: fPwd1 })
      setForgotStep('done')
    } catch (err: any) {
      setFMsg(err.response?.data?.message || 'Code invalide ou expiré')
    } finally { setFBusy(false) }
  }

  const closeForgot = () => {
    setForgotStep(null); setFEmail(''); setFCode(''); setFPwd1(''); setFPwd2(''); setFMsg(null)
  }

  useEffect(() => {
    setActive(searchParams.get('mode') === 'register')
  }, [searchParams])

  const pwdOk = PWD_RULES.every((r) => r.test(pwd1))

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault()
    setMessage(null)
    if (!pwdOk) {
      setMessage({ text: 'Le mot de passe ne respecte pas tous les critères.', ok: false })
      return
    }
    if (pwd1 !== pwd2) {
      setMessage({ text: 'Les mots de passe ne correspondent pas.', ok: false })
      return
    }
    setLoading(true)
    try {
      await register(email, username, pwd1)
      navigate('/')
    } catch (err: any) {
      setMessage({ text: err.response?.data?.message || 'Inscription impossible', ok: false })
    } finally {
      setLoading(false)
    }
  }

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    setMessage(null)
    setLoading(true)
    try {
      await login(identifier, loginPwd)
      navigate('/')
    } catch (err: any) {
      setMessage({ text: err.response?.data?.message || 'Connexion impossible', ok: false })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="signup-body" style={{ position: 'relative' }}>
      <div style={{ position: 'absolute', top: 16, right: 16, zIndex: 9999 }}>
        <ThemeToggle />
      </div>

      <div className={`signup-container${active ? ' active' : ''}`}>
        {/* Inscription */}
        <div className="form-container sign-up">
          <form onSubmit={handleRegister}>
            <h1>Créer un compte</h1>
            <span>Plateforme de calcul GPU - Dakar Institute of Technology</span>
            <input type="text" placeholder="Pseudo" value={username} onChange={(e) => setUsername(e.target.value)} required />
            <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            <PasswordField value={pwd1} onChange={setPwd1} placeholder="Mot de passe" />
            <PasswordChecklist password={pwd1} />
            <PasswordField value={pwd2} onChange={setPwd2} placeholder="Confirmer le mot de passe" />
            {pwd2.length > 0 && (
              <span className={`pwd-rule ${pwd1 === pwd2 ? 'ok' : 'ko'}`} style={{ alignSelf: 'flex-start', marginTop: 4 }}>
                {pwd1 === pwd2 ? 'Les mots de passe correspondent' : 'Les mots de passe ne correspondent pas'}
              </span>
            )}
            {active && message && (
              <p style={{ fontSize: 12, color: message.ok ? '#014753' : '#dc2626', margin: '8px 0 0', textAlign: 'center' }}>{message.text}</p>
            )}
            <button type="submit" className="btn-create" disabled={loading}>
              {loading ? 'Envoi...' : 'Créer un compte'}
            </button>
            <a href="#" className="mobile-switch" onClick={(e) => { e.preventDefault(); setActive(false); setMessage(null) }}>
              Déjà un compte ? <strong>Se connecter</strong>
            </a>
          </form>
        </div>

        {/* Connexion */}
        <div className="form-container sign-in">
          <form onSubmit={handleLogin}>
            <h1>Se connecter</h1>
            <span>Entrez votre email ou pseudo et votre mot de passe</span>
            <input type="text" placeholder="Email ou pseudo" value={identifier} onChange={(e) => setIdentifier(e.target.value)} required />
            <PasswordField value={loginPwd} onChange={setLoginPwd} placeholder="Mot de passe" />
            <a
              href="#"
              onClick={(e) => { e.preventDefault(); setFEmail(identifier.includes('@') ? identifier.trim() : ''); setForgotStep('email') }}
              style={{ fontSize: 12, marginTop: 6 }}
            >
              Mot de passe oublié ?
            </a>
            {!active && message && (
              <p style={{ fontSize: 12, color: message.ok ? '#014753' : '#dc2626', margin: '8px 0 0', textAlign: 'center' }}>{message.text}</p>
            )}
            <button type="submit" disabled={loading}>{loading ? 'Connexion...' : 'Se connecter'}</button>
            <a href="#" className="mobile-switch" onClick={(e) => { e.preventDefault(); setActive(true); setMessage(null) }}>
              Pas encore de compte ? <strong>S'inscrire</strong>
            </a>
          </form>
        </div>

        {/* Panneau glissant */}
        <div className="toggle-container">
          <div className="toggle">
            <div className="toggle-panel toggle-left">
              <img src={logo} alt="DIT" />
              <h1>Bon retour !</h1>
              <p>Connectez-vous pour accéder à votre espace de calcul</p>
              <button className="hidden-btn" onClick={() => { setActive(false); setMessage(null) }}>Se connecter</button>
            </div>
            <div className="toggle-panel toggle-right">
              <img src={logo} alt="DIT" />
              <h1>Bienvenue !</h1>
              <p>Inscrivez-vous pour lancer vos calculs sur GPU</p>
              <button className="hidden-btn" onClick={() => { setActive(true); setMessage(null) }}>S'inscrire</button>
            </div>
          </div>
        </div>
      </div>

      {/* ── Mot de passe oublié ── */}
      {forgotStep && (
        <div
          onClick={closeForgot}
          style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.55)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 10000, padding: 14 }}
        >
          <div
            className="forgot-card"
            onClick={(e) => e.stopPropagation()}
            style={{ background: '#fff', borderRadius: 16, padding: 28, width: 400, maxWidth: '100%', boxShadow: '0 20px 60px rgba(0,0,0,0.35)' }}
          >
            {forgotStep === 'email' && (
              <form onSubmit={forgotRequest}>
                <h2 style={{ fontSize: 18, fontWeight: 800, margin: '0 0 8px' }}>Mot de passe oublié</h2>
                <p style={{ fontSize: 13, color: '#555', margin: '0 0 14px', lineHeight: 1.5 }}>
                  Entrez l'adresse e-mail de votre compte : nous vous enverrons un code de
                  confirmation pour choisir un nouveau mot de passe.
                </p>
                <input
                  type="email" required placeholder="Votre adresse e-mail" value={fEmail}
                  onChange={(e) => setFEmail(e.target.value)}
                  style={{ width: '100%', padding: '11px 13px', borderRadius: 8, border: '1px solid #d1d5db', fontSize: 13, background: '#f3f4f6' }}
                />
                {fMsg && <p style={{ fontSize: 12, color: '#b91c1c', margin: '10px 0 0' }}>{fMsg}</p>}
                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10, marginTop: 16 }}>
                  <button type="button" className="cd-btn" onClick={closeForgot} style={{ padding: '9px 16px', borderRadius: 8, border: '1px solid #d1d5db', background: 'none', cursor: 'pointer', fontSize: 13 }}>Annuler</button>
                  <button type="submit" className="cd-btn" disabled={fBusy} style={{ padding: '9px 16px', borderRadius: 8, border: 'none', background: 'linear-gradient(115deg, #2e2e2e 10%, #014753 90%)', color: '#fff', cursor: 'pointer', fontSize: 13, fontWeight: 600 }}>
                    {fBusy ? 'Envoi...' : 'Envoyer le code'}
                  </button>
                </div>
              </form>
            )}

            {forgotStep === 'code' && (
              <form onSubmit={forgotConfirm}>
                <h2 style={{ fontSize: 18, fontWeight: 800, margin: '0 0 8px' }}>Vérification</h2>
                <p style={{ fontSize: 12.5, color: '#166534', margin: '0 0 14px', lineHeight: 1.5 }}>
                  Si un compte existe avec cette adresse, un code de confirmation vient de lui
                  être envoyé (valable 15 minutes, 5 essais maximum).
                </p>
                <input
                  type="text" required inputMode="numeric" maxLength={6} placeholder="Code à 6 chiffres" value={fCode}
                  onChange={(e) => setFCode(e.target.value.replace(/\D/g, ''))}
                  style={{ width: '100%', padding: '11px 13px', borderRadius: 8, border: '1px solid #d1d5db', fontSize: 16, letterSpacing: '0.3em', textAlign: 'center', background: '#f3f4f6', marginBottom: 10 }}
                />
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  <PasswordField value={fPwd1} onChange={setFPwd1} placeholder="Nouveau mot de passe" />
                  <PasswordChecklist password={fPwd1} />
                  <PasswordField value={fPwd2} onChange={setFPwd2} placeholder="Confirmer le nouveau mot de passe" />
                </div>
                {fMsg && <p style={{ fontSize: 12, color: '#b91c1c', margin: '10px 0 0' }}>{fMsg}</p>}
                <div style={{ display: 'flex', justifyContent: 'space-between', gap: 10, marginTop: 16 }}>
                  <button type="button" className="cd-btn" onClick={() => { setForgotStep('email'); setFMsg(null) }} style={{ padding: '9px 14px', borderRadius: 8, border: '1px solid #d1d5db', background: 'none', cursor: 'pointer', fontSize: 12.5 }}>
                    &larr; Renvoyer un code
                  </button>
                  <button type="submit" className="cd-btn" disabled={fBusy || fCode.length !== 6} style={{ padding: '9px 16px', borderRadius: 8, border: 'none', background: 'linear-gradient(115deg, #2e2e2e 10%, #014753 90%)', color: '#fff', cursor: 'pointer', fontSize: 13, fontWeight: 600 }}>
                    {fBusy ? 'Vérification...' : 'Réinitialiser'}
                  </button>
                </div>
              </form>
            )}

            {forgotStep === 'done' && (
              <div style={{ textAlign: 'center' }}>
                <div style={{ width: 56, height: 56, margin: '0 auto 12px', borderRadius: '50%', background: '#dcfce7', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#16a34a" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12" /></svg>
                </div>
                <h2 style={{ fontSize: 18, fontWeight: 800, margin: '0 0 8px' }}>Mot de passe réinitialisé</h2>
                <p style={{ fontSize: 13, color: '#555', margin: '0 0 16px' }}>
                  Vous pouvez maintenant vous connecter avec votre nouveau mot de passe.
                </p>
                <button className="cd-btn" onClick={closeForgot} style={{ padding: '10px 22px', borderRadius: 8, border: 'none', background: 'linear-gradient(115deg, #2e2e2e 10%, #014753 90%)', color: '#fff', cursor: 'pointer', fontSize: 13, fontWeight: 600 }}>
                  Se connecter
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
