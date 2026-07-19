import { useState, useEffect } from 'react'
import { useSearchParams, useNavigate } from 'react-router-dom'
import logo from '@/assets/logo.png'
import { ThemeToggle } from '@/components/ThemeToggle'
import { PasswordField } from '@/components/PasswordField'
import { useAuth } from '@/context/AuthContext'
import './signup.css'

// Criteres de robustesse du mot de passe (les memes que ceux verifies par l'API).
const PWD_RULES: { label: string; test: (p: string) => boolean }[] = [
  { label: '8 caracteres minimum', test: (p) => p.length >= 8 },
  { label: 'Au moins une lettre', test: (p) => /[a-zA-Z]/.test(p) },
  { label: 'Une majuscule', test: (p) => /[A-Z]/.test(p) },
  { label: 'Un chiffre', test: (p) => /\d/.test(p) },
  { label: 'Un caractere special (!@#...)', test: (p) => /[^a-zA-Z0-9]/.test(p) },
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

  useEffect(() => {
    setActive(searchParams.get('mode') === 'register')
  }, [searchParams])

  const pwdOk = PWD_RULES.every((r) => r.test(pwd1))

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault()
    setMessage(null)
    if (!pwdOk) {
      setMessage({ text: 'Le mot de passe ne respecte pas tous les criteres.', ok: false })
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
            <h1>Creer un compte</h1>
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
              {loading ? 'Envoi...' : 'Creer un compte'}
            </button>
          </form>
        </div>

        {/* Connexion */}
        <div className="form-container sign-in">
          <form onSubmit={handleLogin}>
            <h1>Se connecter</h1>
            <span>Entrez votre email ou pseudo et votre mot de passe</span>
            <input type="text" placeholder="Email ou pseudo" value={identifier} onChange={(e) => setIdentifier(e.target.value)} required />
            <PasswordField value={loginPwd} onChange={setLoginPwd} placeholder="Mot de passe" />
            {!active && message && (
              <p style={{ fontSize: 12, color: message.ok ? '#014753' : '#dc2626', margin: '8px 0 0', textAlign: 'center' }}>{message.text}</p>
            )}
            <button type="submit" disabled={loading}>{loading ? 'Connexion...' : 'Se connecter'}</button>
          </form>
        </div>

        {/* Panneau glissant */}
        <div className="toggle-container">
          <div className="toggle">
            <div className="toggle-panel toggle-left">
              <img src={logo} alt="DIT" />
              <h1>Bon retour !</h1>
              <p>Connectez-vous pour acceder a votre espace de calcul</p>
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
    </div>
  )
}
