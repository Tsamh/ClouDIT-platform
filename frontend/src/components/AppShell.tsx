import { useState } from 'react'
import { Outlet, useNavigate } from 'react-router-dom'
import logo from '@/assets/logo.png'
import { ThemeToggle } from '@/components/ThemeToggle'
import { useTheme } from '@/context/ThemeContext'
import { useAuth } from '@/context/AuthContext'
import { useQuota } from '@/context/QuotaContext'
import { useView } from '@/context/ViewContext'
import type { Section } from '@/context/ViewContext'
import { DARK, LIGHT } from '@/components/palette'
import { IcDashboard, IcUpload, IcCode, IcList, IcChip, IcLogout, IcChevron } from '@/components/icons'

// Ossature applicative (charte DIT). La sidebar pilote la section affichee : chaque
// item n'affiche QUE sa section. La deconnexion demande une confirmation.
const NAV: { id: Section; label: string; Icon: (p: { size?: number }) => JSX.Element }[] = [
  { id: 'new', label: 'Nouveau calcul', Icon: IcUpload },
  { id: 'code', label: 'Code', Icon: IcCode },
  { id: 'dashboard', label: 'Tableau de bord', Icon: IcDashboard },
  { id: 'executions', label: 'Mes executions', Icon: IcList },
  { id: 'gpu', label: 'GPU', Icon: IcChip },
]

export function AppShell() {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const { user, logout } = useAuth()
  const { quota } = useQuota()
  const { section, setSection } = useView()
  const navigate = useNavigate()
  const [showMenu, setShowMenu] = useState(false)
  const [confirmLogout, setConfirmLogout] = useState(false)

  const go = (id: Section) => {
    setSection(id)
    navigate('/')
  }

  const doLogout = () => {
    setConfirmLogout(false)
    logout()
    navigate('/auth')
  }

  return (
    <div style={{ display: 'flex', minHeight: '100vh', background: c.bg, transition: 'background 0.3s' }}>
      <aside
        className="cd-anim-left"
        style={{
          width: 280, flexShrink: 0, display: 'flex', flexDirection: 'column', position: 'sticky', top: 0,
          height: '100vh', background: c.sidebar, borderRight: `1px solid ${c.border}`, transition: 'background 0.3s',
        }}
      >
        <div style={{ padding: '20px 16px 12px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <img src={logo} alt="DIT" style={{ height: 32, objectFit: 'contain' }} />
          <ThemeToggle />
        </div>

        <nav style={{ padding: '0 8px', flex: 1 }}>
          {NAV.map(({ id, label, Icon }) => (
            <button
              key={id}
              onClick={() => go(id)}
              style={{
                display: 'flex', alignItems: 'center', gap: 10, padding: '9px 12px', borderRadius: 8,
                border: 'none', cursor: 'pointer', width: '100%', textAlign: 'left', fontSize: 14, marginBottom: 2,
                background: section === id ? c.activeItem : 'transparent',
                color: section === id ? c.textPrimary : c.textMuted,
                fontWeight: section === id ? 600 : 400,
                transition: 'background 0.15s ease, color 0.15s ease, transform 0.15s ease',
              }}
              onMouseEnter={(e) => { if (section !== id) { e.currentTarget.style.background = c.hoverBg; e.currentTarget.style.color = c.hoverText }; e.currentTarget.style.transform = 'translateX(3px)' }}
              onMouseLeave={(e) => { if (section !== id) { e.currentTarget.style.background = 'transparent'; e.currentTarget.style.color = c.textMuted }; e.currentTarget.style.transform = 'none' }}
            >
              <Icon size={18} />
              <span style={{ flex: 1 }}>{label}</span>
            </button>
          ))}
        </nav>

        {/* Quota d'executions : fenetre glissante de 24h */}
        {quota && (
          <div style={{ margin: '0 12px 10px', padding: '12px 14px', background: c.card, borderRadius: 12, border: `1px solid ${c.border}` }}>
            <div style={{ display: 'flex', alignItems: 'baseline', marginBottom: 7 }}>
              <span style={{ color: c.textPrimary, fontWeight: 700, fontSize: 12, flex: 1 }}>Executions (24h)</span>
              <span style={{ color: quota.remaining === 0 ? '#e5615e' : c.textMuted, fontSize: 12, fontWeight: 600 }}>
                {quota.used}/{quota.limit}
              </span>
            </div>
            <div style={{ height: 6, borderRadius: 4, background: c.progressTrack, overflow: 'hidden' }}>
              <div
                style={{
                  height: '100%',
                  width: `${Math.min(100, (quota.used / Math.max(1, quota.limit)) * 100)}%`,
                  borderRadius: 4,
                  transition: 'width 0.4s ease, background 0.3s ease',
                  background:
                    quota.remaining === 0
                      ? '#e5615e'
                      : quota.used / Math.max(1, quota.limit) >= 0.75
                        ? '#f59e0b'
                        : 'linear-gradient(90deg, #014753, #4eb8cc)',
                }}
              />
            </div>
            {quota.remaining === 0 && quota.retry_at && (
              <p style={{ color: '#e5615e', fontSize: 11, margin: '7px 0 0', lineHeight: 1.4 }}>
                Limite atteinte. Reessayez vers{' '}
                {new Date(quota.retry_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}.
              </p>
            )}
          </div>
        )}

        <div style={{ margin: '0 12px 12px', padding: 16, background: c.card, borderRadius: 12, border: `1px solid ${c.border}` }}>
          <p style={{ color: c.textPrimary, fontWeight: 700, fontSize: 13, margin: '0 0 4px' }}>Infrastructure GPU</p>
          <p style={{ color: c.textMuted, fontSize: 12, lineHeight: 1.5, margin: 0 }}>
            Ecrivez du code ou televersez un script/notebook : il s'execute dans un conteneur isole sur le GPU.
          </p>
        </div>

        <div style={{ position: 'relative' }}>
          <button
            onClick={() => setShowMenu((v) => !v)}
            style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '12px 16px', borderTop: `1px solid ${c.border}`, background: 'none', border: 'none', cursor: 'pointer', width: '100%', textAlign: 'left', transition: 'background 0.15s ease' }}
            onMouseEnter={(e) => { e.currentTarget.style.background = c.hoverBg }}
            onMouseLeave={(e) => { e.currentTarget.style.background = 'none' }}
          >
            <div style={{
              width: 36, height: 36, borderRadius: '50%', flexShrink: 0, border: `2px solid ${c.userBorder}`,
              background: 'linear-gradient(115deg, #2e2e2e 10%, #014753 90%)', color: '#fff',
              display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: 14,
            }}>
              {(user?.username || '?').slice(0, 1).toUpperCase()}
            </div>
            <div style={{ flex: 1, minWidth: 0 }}>
              <p style={{ color: c.textPrimary, fontSize: 13, fontWeight: 600, margin: 0, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{user?.username}</p>
              <p style={{ color: c.textMuted, fontSize: 12, margin: 0, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{user?.email}</p>
            </div>
            <span style={{ color: c.textMuted }}><IcChevron size={16} /></span>
          </button>

          {showMenu && (
            <div className="cd-anim-up" style={{ position: 'absolute', bottom: 64, left: 8, right: 8, background: c.menuBg, border: `1px solid ${c.border}`, borderRadius: 12, padding: '6px 0', boxShadow: '0 8px 32px rgba(0,0,0,0.2)', zIndex: 100 }}>
              <div style={{ padding: '8px 14px', color: c.textMuted, fontSize: 12 }}>Role : {user?.role}</div>
              <div style={{ height: 1, background: c.divider, margin: '4px 0' }} />
              <button
                onClick={() => { setShowMenu(false); setConfirmLogout(true) }}
                style={{ display: 'flex', alignItems: 'center', gap: 10, width: '100%', padding: '8px 14px', background: 'none', border: 'none', cursor: 'pointer', color: c.textPrimary, fontSize: 13, transition: 'background 0.15s ease' }}
                onMouseEnter={(e) => { e.currentTarget.style.background = c.hoverBg }}
                onMouseLeave={(e) => { e.currentTarget.style.background = 'none' }}
              >
                <IcLogout size={16} /><span>Se deconnecter</span>
              </button>
            </div>
          )}
        </div>
      </aside>

      <main style={{ flex: 1, background: c.bg, transition: 'background 0.3s' }} onClick={() => showMenu && setShowMenu(false)}>
        <Outlet />
      </main>

      {confirmLogout && (
        <div
          onClick={() => setConfirmLogout(false)}
          style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000 }}
        >
          <div
            className="cd-anim-up"
            onClick={(e) => e.stopPropagation()}
            style={{ background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 14, padding: 24, width: 360, maxWidth: '90%' }}
          >
            <h3 style={{ color: c.textPrimary, fontSize: 16, fontWeight: 700, margin: '0 0 8px' }}>Se deconnecter ?</h3>
            <p style={{ color: c.textMuted, fontSize: 13, margin: '0 0 20px' }}>
              Voulez-vous vraiment vous deconnecter de votre session ?
            </p>
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
              <button className="cd-btn" onClick={() => setConfirmLogout(false)} style={{ padding: '8px 16px', borderRadius: 8, border: `1px solid ${c.border}`, background: 'none', color: c.textPrimary, cursor: 'pointer', fontSize: 13 }}>
                Annuler
              </button>
              <button className="cd-btn" onClick={doLogout} style={{ padding: '8px 16px', borderRadius: 8, border: 'none', background: '#e5615e', color: '#fff', cursor: 'pointer', fontSize: 13, fontWeight: 600 }}>
                Se deconnecter
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
