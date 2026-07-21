import { useEffect, useState } from 'react'
import { Outlet, useNavigate } from 'react-router-dom'
import logo from '@/assets/logo.png'
import { ThemeToggle } from '@/components/ThemeToggle'
import { SettingsModal } from '@/components/SettingsModal'
import { QuotaCard } from '@/components/QuotaCard'
import { useTheme } from '@/context/ThemeContext'
import { useAuth } from '@/context/AuthContext'
import { useQuota } from '@/context/QuotaContext'
import { useView } from '@/context/ViewContext'
import type { Section } from '@/context/ViewContext'
import { DARK, LIGHT } from '@/components/palette'
import { IcDashboard, IcUpload, IcCode, IcList, IcChip, IcSettings, IcLogout, IcChevron, IcHome } from '@/components/icons'

// Ossature applicative (charte DIT). La sidebar pilote la section affichee.
// Responsive : sous 861px, la sidebar devient un tiroir ouvert par un bouton menu.
// Le clic sur le logo mene a l'accueil (choix Charger des fichiers / Coder).
const NAV: { id: Section; label: string; Icon: (p: { size?: number }) => JSX.Element }[] = [
  { id: 'home', label: 'Accueil', Icon: IcHome },
  { id: 'new', label: 'Nouveau calcul', Icon: IcUpload },
  { id: 'code', label: 'Code', Icon: IcCode },
  { id: 'dashboard', label: 'Tableau de bord', Icon: IcDashboard },
  { id: 'executions', label: 'Mes exécutions', Icon: IcList },
  { id: 'gpu', label: 'GPU', Icon: IcChip },
]

const useIsMobile = () => {
  const [mobile, setMobile] = useState(() => window.matchMedia('(max-width: 860px)').matches)
  useEffect(() => {
    const mq = window.matchMedia('(max-width: 860px)')
    const onChange = (e: MediaQueryListEvent) => setMobile(e.matches)
    mq.addEventListener('change', onChange)
    return () => mq.removeEventListener('change', onChange)
  }, [])
  return mobile
}

export function AppShell() {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const { user, logout } = useAuth()
  const { quota } = useQuota()
  const { section, setSection } = useView()
  const navigate = useNavigate()
  const [showMenu, setShowMenu] = useState(false)
  const [showSettings, setShowSettings] = useState(false)
  const [confirmLogout, setConfirmLogout] = useState(false)
  const isMobile = useIsMobile()
  const [drawerOpen, setDrawerOpen] = useState(false)
  const [collapsed, setCollapsed] = useState(false)   // repli de la sidebar (PC)

  const nav = user?.role === 'admin' ? [...NAV, { id: 'admin' as Section, label: 'Administration', Icon: IcSettings }] : NAV

  const go = (id: Section) => {
    setSection(id)
    navigate('/')
    setDrawerOpen(false)
  }

  const goHome = () => {
    setSection('home')
    navigate('/')
    setDrawerOpen(false)
  }

  const doLogout = () => {
    setConfirmLogout(false)
    logout()
    navigate('/auth')
  }

  const sidebar = (
    <aside
      className={isMobile ? undefined : 'cd-anim-left'}
      style={{
        width: isMobile ? 280 : (collapsed ? 0 : 280),
        minWidth: 0, flexShrink: 0, display: 'flex', flexDirection: 'column',
        background: c.sidebar,
        borderRight: !isMobile && collapsed ? 'none' : `1px solid ${c.border}`,
        overflow: 'hidden',
        transition: 'background 0.3s, transform 0.3s ease, width 0.3s cubic-bezier(0.22,0.61,0.36,1)',
        ...(isMobile
          ? {
              position: 'fixed', top: 0, left: 0, height: '100vh', zIndex: 300,
              transform: drawerOpen ? 'translateX(0)' : 'translateX(-110%)',
              boxShadow: drawerOpen ? '0 0 40px rgba(0,0,0,0.35)' : 'none',
            }
          : { position: 'sticky', top: 0, height: '100vh' }),
      }}
    >
      <div style={{ width: 280, display: 'flex', flexDirection: 'column', height: '100%' }}>
      <div style={{ padding: '20px 16px 12px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <button onClick={goHome} title="Accueil" style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0, display: 'flex' }} className="cd-btn">
          <img src={logo} alt="DIT" style={{ height: 32, objectFit: 'contain' }} />
        </button>
        <ThemeToggle />
      </div>

      <nav style={{ padding: '0 8px', flex: 1, overflowY: 'auto' }}>
        {nav.map(({ id, label, Icon }) => (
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

      {quota && <div style={{ margin: '0 12px 10px' }}><QuotaCard /></div>}

      <div style={{ margin: '0 12px 12px', padding: 16, background: c.card, borderRadius: 12, border: `1px solid ${c.border}` }}>
        <p style={{ color: c.textPrimary, fontWeight: 700, fontSize: 13, margin: '0 0 4px' }}>Infrastructure GPU</p>
        <p style={{ color: c.textMuted, fontSize: 12, lineHeight: 1.5, margin: 0 }}>
          Ecrivez du code ou téléversez un script/notebook : il s'execute dans un conteneur isole sur le GPU.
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
            <div style={{ padding: '8px 14px', color: c.textMuted, fontSize: 12 }}>Rôle : {user?.role}</div>
            <div style={{ height: 1, background: c.divider, margin: '4px 0' }} />
            <button
              onClick={() => { setShowMenu(false); setShowSettings(true) }}
              style={{ display: 'flex', alignItems: 'center', gap: 10, width: '100%', padding: '8px 14px', background: 'none', border: 'none', cursor: 'pointer', color: c.textPrimary, fontSize: 13, transition: 'background 0.15s ease' }}
              onMouseEnter={(e) => { e.currentTarget.style.background = c.hoverBg }}
              onMouseLeave={(e) => { e.currentTarget.style.background = 'none' }}
            >
              <IcSettings size={16} /><span>Paramètres</span>
            </button>
            <button
              onClick={() => { setShowMenu(false); setConfirmLogout(true) }}
              style={{ display: 'flex', alignItems: 'center', gap: 10, width: '100%', padding: '8px 14px', background: 'none', border: 'none', cursor: 'pointer', color: c.textPrimary, fontSize: 13, transition: 'background 0.15s ease' }}
              onMouseEnter={(e) => { e.currentTarget.style.background = c.hoverBg }}
              onMouseLeave={(e) => { e.currentTarget.style.background = 'none' }}
            >
              <IcLogout size={16} /><span>Se déconnecter</span>
            </button>
          </div>
        )}
      </div>
      </div>
    </aside>
  )

  return (
    <div style={{ display: 'flex', minHeight: '100vh', background: c.bg, transition: 'background 0.3s' }}>
      {/* Barre superieure mobile */}
      {isMobile && (
        <header style={{
          position: 'fixed', top: 0, left: 0, right: 0, height: 54, zIndex: 250,
          display: 'flex', alignItems: 'center', gap: 12, padding: '0 12px',
          background: c.sidebar, borderBottom: `1px solid ${c.border}`,
        }}>
          <button
            onClick={() => setDrawerOpen(true)}
            aria-label="Menu"
            style={{ background: 'none', border: `1px solid ${c.border}`, borderRadius: 8, cursor: 'pointer', color: c.textPrimary, padding: '6px 9px', display: 'flex' }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><line x1="3" y1="6" x2="21" y2="6" /><line x1="3" y1="12" x2="21" y2="12" /><line x1="3" y1="18" x2="21" y2="18" /></svg>
          </button>
          <button onClick={goHome} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0, display: 'flex', flex: 1 }}>
            <img src={logo} alt="DIT" style={{ height: 28, objectFit: 'contain' }} />
          </button>
          <ThemeToggle />
        </header>
      )}

      {/* Fond assombri derriere le tiroir mobile */}
      {isMobile && drawerOpen && (
        <div onClick={() => setDrawerOpen(false)} style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.45)', zIndex: 290 }} />
      )}

      {sidebar}

      {/* Bouton replier/afficher la sidebar (PC), qui suit le bord de la sidebar */}
      {!isMobile && (
        <button
          onClick={() => setCollapsed((v) => !v)}
          title={collapsed ? 'Afficher le menu' : 'Masquer le menu'}
          aria-label={collapsed ? 'Afficher le menu' : 'Masquer le menu'}
          style={{
            position: 'fixed', top: 14, left: collapsed ? 10 : 290, zIndex: 260,
            width: 30, height: 30, borderRadius: 8, border: `1px solid ${c.border}`,
            background: c.sidebar, color: c.textMuted, cursor: 'pointer',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            transition: 'left 0.3s cubic-bezier(0.22,0.61,0.36,1), background 0.3s, transform 0.2s ease',
            boxShadow: '0 2px 10px rgba(0,0,0,0.12)',
          }}
          onMouseEnter={(e) => { e.currentTarget.style.transform = 'scale(1.08)' }}
          onMouseLeave={(e) => { e.currentTarget.style.transform = 'none' }}
        >
          <span style={{ display: 'inline-flex', transform: collapsed ? 'rotate(-90deg)' : 'rotate(90deg)', transition: 'transform 0.3s ease' }}>
            <IcChevron size={16} />
          </span>
        </button>
      )}

      <main
        style={{ flex: 1, minWidth: 0, background: c.bg, transition: 'background 0.3s', paddingTop: isMobile ? 54 : 0 }}
        onClick={() => showMenu && setShowMenu(false)}
      >
        <Outlet />
      </main>

      {showSettings && <SettingsModal onClose={() => setShowSettings(false)} />}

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
            <h3 style={{ color: c.textPrimary, fontSize: 16, fontWeight: 700, margin: '0 0 8px' }}>Se déconnecter ?</h3>
            <p style={{ color: c.textMuted, fontSize: 13, margin: '0 0 20px' }}>
              Voulez-vous vraiment vous déconnecter de votre session ?
            </p>
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
              <button className="cd-btn" onClick={() => setConfirmLogout(false)} style={{ padding: '8px 16px', borderRadius: 8, border: `1px solid ${c.border}`, background: 'none', color: c.textPrimary, cursor: 'pointer', fontSize: 13 }}>
                Annuler
              </button>
              <button className="cd-btn" onClick={doLogout} style={{ padding: '8px 16px', borderRadius: 8, border: 'none', background: '#e5615e', color: '#fff', cursor: 'pointer', fontSize: 13, fontWeight: 600 }}>
                Se déconnecter
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
