import { useState } from 'react'
import { useTheme } from '@/context/ThemeContext'
import { useAuth } from '@/context/AuthContext'
import { DARK, LIGHT } from '@/components/palette'
import { PasswordField } from '@/components/PasswordField'
import api from '@/lib/api'
import type { User } from '@/lib/types'

// Modale "Paramètres" : changer le pseudo, changer le mot de passe (ancien mot de
// passe exigé), activer les notifications par e-mail de fin d'exécution.
export function SettingsModal({ onClose }: { onClose: () => void }) {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const { user, updateUser } = useAuth()

  const [username, setUsername] = useState(user?.username || '')
  const [oldPwd, setOldPwd] = useState('')
  const [newPwd, setNewPwd] = useState('')
  const [newPwd2, setNewPwd2] = useState('')
  const [notify, setNotify] = useState(!!user?.notify_email)
  const [busy, setBusy] = useState<string | null>(null)
  const [msg, setMsg] = useState<{ text: string; ok: boolean } | null>(null)

  const say = (text: string, ok: boolean) => setMsg({ text, ok })

  const saveUsername = async () => {
    setBusy('username'); setMsg(null)
    try {
      const { data } = await api.put('/auth/profile', { username })
      updateUser(data as User)
      say('Pseudo mis à jour.', true)
    } catch (e: any) {
      say(e.response?.data?.message || 'Mise à jour impossible', false)
    } finally { setBusy(null) }
  }

  const savePassword = async () => {
    setMsg(null)
    if (newPwd !== newPwd2) { say('Les nouveaux mots de passe ne correspondent pas.', false); return }
    setBusy('password')
    try {
      await api.put('/auth/password', { old_password: oldPwd, new_password: newPwd })
      setOldPwd(''); setNewPwd(''); setNewPwd2('')
      say('Mot de passe modifié.', true)
    } catch (e: any) {
      say(e.response?.data?.message || 'Modification impossible', false)
    } finally { setBusy(null) }
  }

  const toggleNotify = async (enabled: boolean) => {
    setNotify(enabled); setMsg(null)
    try {
      const { data } = await api.put('/auth/notifications', { enabled })
      updateUser(data as User)
      say(enabled
        ? 'Notifications activées : vous recevrez un e-mail à la fin de chaque exécution.'
        : 'Notifications désactivées.', true)
    } catch (e: any) {
      setNotify(!enabled)
      say(e.response?.data?.message || 'Changement impossible', false)
    }
  }

  const label = { display: 'block', color: c.textMuted, fontSize: 12, margin: '0 0 6px' } as const
  const input = { width: '100%', padding: '9px 11px', borderRadius: 8, border: `1px solid ${c.border}`, background: c.bg, color: c.textPrimary, fontSize: 13 } as const
  const btn = { padding: '8px 14px', borderRadius: 8, border: 'none', background: 'linear-gradient(115deg, #2e2e2e 10%, #014753 90%)', color: '#fff', cursor: 'pointer', fontSize: 13, fontWeight: 600 } as const
  const section = { borderTop: `1px solid ${c.border}`, paddingTop: 16, marginTop: 16 } as const

  return (
    <div
      onClick={onClose}
      style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000, padding: 14 }}
    >
      <div
        className="cd-anim-up"
        onClick={(e) => e.stopPropagation()}
        style={{ background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 14, padding: 24, width: 440, maxWidth: '100%', maxHeight: '90vh', overflowY: 'auto' }}
      >
        <div style={{ display: 'flex', alignItems: 'center', marginBottom: 6 }}>
          <h3 style={{ color: c.textPrimary, fontSize: 17, fontWeight: 700, margin: 0, flex: 1 }}>Paramètres</h3>
          <button onClick={onClose} title="Fermer" style={{ background: 'none', border: 'none', color: c.textMuted, cursor: 'pointer', fontSize: 20, lineHeight: 1 }}>&times;</button>
        </div>
        <p style={{ color: c.textMuted, fontSize: 12.5, margin: '0 0 16px' }}>Compte : {user?.email}</p>

        {msg && (
          <p style={{ fontSize: 12.5, color: msg.ok ? '#16a34a' : '#e5615e', margin: '0 0 12px' }}>{msg.text}</p>
        )}

        {/* Pseudo */}
        <label style={label}>Nom d'utilisateur</label>
        <div style={{ display: 'flex', gap: 8 }}>
          <input style={{ ...input, flex: 1 }} value={username} onChange={(e) => setUsername(e.target.value)} />
          <button className="cd-btn" style={btn} disabled={busy === 'username' || username.trim() === user?.username} onClick={saveUsername}>
            {busy === 'username' ? '...' : 'Enregistrer'}
          </button>
        </div>

        {/* Mot de passe */}
        <div style={section} className="settings-pwd">
          <p style={{ color: c.textPrimary, fontSize: 13, fontWeight: 700, margin: '0 0 10px' }}>Changer le mot de passe</p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            <PasswordField value={oldPwd} onChange={setOldPwd} placeholder="Ancien mot de passe" />
            <PasswordField value={newPwd} onChange={setNewPwd} placeholder="Nouveau mot de passe" />
            <PasswordField value={newPwd2} onChange={setNewPwd2} placeholder="Confirmer le nouveau mot de passe" />
          </div>
          <button className="cd-btn" style={{ ...btn, marginTop: 10 }} disabled={busy === 'password' || !oldPwd || !newPwd} onClick={savePassword}>
            {busy === 'password' ? 'Modification...' : 'Modifier le mot de passe'}
          </button>
        </div>

        {/* Notifications */}
        <div style={section}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <div style={{ flex: 1 }}>
              <p style={{ color: c.textPrimary, fontSize: 13, fontWeight: 700, margin: '0 0 4px' }}>Notifications par e-mail</p>
              <p style={{ color: c.textMuted, fontSize: 12, margin: 0, lineHeight: 1.5 }}>
                Recevez un message personnalisé à la fin de chaque exécution (réussite ou échec).
              </p>
            </div>
            <button
              role="switch"
              aria-checked={notify}
              onClick={() => toggleNotify(!notify)}
              style={{
                width: 46, height: 26, borderRadius: 999, border: 'none', cursor: 'pointer', flexShrink: 0,
                background: notify ? 'linear-gradient(90deg, #014753, #4eb8cc)' : c.progressTrack,
                position: 'relative', transition: 'background 0.25s ease',
              }}
            >
              <span style={{
                position: 'absolute', top: 3, left: notify ? 23 : 3, width: 20, height: 20, borderRadius: '50%',
                background: '#fff', transition: 'left 0.25s cubic-bezier(0.22,0.61,0.36,1)', boxShadow: '0 1px 4px rgba(0,0,0,0.3)',
              }} />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
