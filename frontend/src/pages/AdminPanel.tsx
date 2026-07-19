import { useEffect, useState } from 'react'
import { useTheme } from '@/context/ThemeContext'
import { DARK, LIGHT } from '@/components/palette'
import { JobStatusBadge } from '@/components/JobStatusBadge'
import { formatDate } from '@/lib/format'
import {
  adminDefaults, adminListUsers, adminResetLimits, adminRunning,
  adminSetAllLimits, adminSetUserLimits,
} from '@/lib/adminApi'
import type { AdminDefaults, AdminUser, RunningJob, UserLimits } from '@/lib/types'

const EMPTY: UserLimits = { max_executions_per_day: null, memory_mb: null, cpus: null }

// Page d'administration : liste des inscrits (recherche), limites par utilisateur
// (executions/24h, RAM, CPU — vide = défaut dynamique), application a tous,
// retour aux defauts, et executions en cours.
export function AdminPanel() {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT

  const [users, setUsers] = useState<AdminUser[]>([])
  const [q, setQ] = useState('')
  const [defaults, setDefaults] = useState<AdminDefaults | null>(null)
  const [running, setRunning] = useState<RunningJob[]>([])
  const [editing, setEditing] = useState<AdminUser | 'all' | null>(null)
  const [form, setForm] = useState<UserLimits>(EMPTY)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState<string | null>(null)

  const loadUsers = (query = q) => adminListUsers(query).then(setUsers).catch(() => {})
  const loadLive = () => {
    adminDefaults().then(setDefaults).catch(() => {})
    adminRunning().then(setRunning).catch(() => {})
  }

  useEffect(() => { loadUsers(''); loadLive(); const t = setInterval(loadLive, 10000); return () => clearInterval(t) }, [])
  useEffect(() => { const t = setTimeout(() => loadUsers(), 250); return () => clearTimeout(t) }, [q])

  const openUser = (u: AdminUser) => {
    setForm({ ...EMPTY, ...(u.limits || {}) })
    setEditing(u)
    setMessage(null)
  }

  const save = async () => {
    setSaving(true)
    setMessage(null)
    try {
      if (editing === 'all') await adminSetAllLimits(form)
      else if (editing) await adminSetUserLimits(editing.id, form)
      setEditing(null)
      loadUsers(); loadLive()
    } catch (e: any) {
      setMessage(e.response?.data?.message || 'Enregistrement impossible')
    } finally {
      setSaving(false)
    }
  }

  const resetAll = async () => {
    if (!window.confirm('Remettre les limites par défaut pour tout le monde ?')) return
    await adminResetLimits().catch(() => {})
    loadUsers(); loadLive()
  }

  const th = { textAlign: 'left', color: c.textMuted, fontWeight: 600, fontSize: 11, textTransform: 'uppercase', letterSpacing: '0.03em', padding: '10px 12px', borderBottom: `1px solid ${c.border}` } as const
  const td = { padding: '10px 12px', borderBottom: `1px solid ${c.border}`, fontSize: 13, color: c.textPrimary } as const
  const card = { background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 12 } as const
  const btn = { padding: '8px 14px', borderRadius: 8, border: `1px solid ${c.border}`, background: c.card, color: c.textPrimary, cursor: 'pointer', fontSize: 13, fontWeight: 600 } as const
  const input = { width: '100%', padding: '9px 11px', borderRadius: 8, border: `1px solid ${c.border}`, background: c.bg, color: c.textPrimary, fontSize: 13 } as const
  const label = { display: 'block', color: c.textMuted, fontSize: 12, margin: '14px 0 6px' } as const

  const limitBadge = (u: AdminUser) => {
    const l = u.limits
    if (!l || (l.max_executions_per_day == null && l.memory_mb == null && l.cpus == null)) {
      return <span style={{ color: c.textMuted }}>défaut</span>
    }
    const parts = []
    if (l.max_executions_per_day != null) parts.push(`${l.max_executions_per_day} exec/24h`)
    if (l.memory_mb != null) parts.push(`${l.memory_mb} Mo`)
    if (l.cpus != null) parts.push(`${l.cpus} CPU`)
    return <span style={{ color: c.accent }}>{parts.join(' · ')}</span>
  }

  return (
    <div>
      <h1 className="cd-anim-left" style={{ color: c.textPrimary, fontSize: 22, fontWeight: 700, margin: '0 0 16px' }}>Administration</h1>

      {/* Defauts dynamiques */}
      {defaults && (
        <div className="cd-anim-right" style={{ ...card, padding: 16, marginBottom: 18 }}>
          <p style={{ color: c.textPrimary, fontSize: 13, fontWeight: 700, margin: '0 0 6px' }}>Ressources par défaut (dynamiques)</p>
          <p style={{ color: c.textMuted, fontSize: 12.5, margin: 0, lineHeight: 1.6 }}>
            Machine : {Math.round(defaults.total_memory_mb / 1024)} Go de RAM, {defaults.total_cpus} CPU ·
            utilisateurs avec exécution en cours : {defaults.active_users}.
            Un utilisateur sans limite personnalisee reçoit actuellement
            <strong style={{ color: c.textPrimary }}> {Math.round(defaults.memory_mb_default / 1024 * 10) / 10} Go de RAM</strong> et
            <strong style={{ color: c.textPrimary }}> {defaults.cpus_default} CPU</strong> par execution,
            avec <strong style={{ color: c.textPrimary }}>{defaults.max_executions_default} exécutions / 24h</strong>.
          </p>
        </div>
      )}

      {/* Utilisateurs */}
      <div className="cd-anim-left" style={{ display: 'flex', gap: 10, alignItems: 'center', marginBottom: 12, flexWrap: 'wrap' }}>
        <h2 style={{ color: c.textPrimary, fontSize: 15, fontWeight: 600, margin: 0, flex: '1 1 auto' }}>Utilisateurs ({users.length})</h2>
        <button className="cd-btn" style={btn} onClick={() => { setForm(EMPTY); setEditing('all'); setMessage(null) }}>Pour tous</button>
        <button className="cd-btn" style={{ ...btn, color: '#e5615e', borderColor: '#e5615e' }} onClick={resetAll}>Par défaut</button>
      </div>

      <input
        className="cd-anim-left"
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="Rechercher un pseudo ou un email..."
        style={{ ...input, marginBottom: 12 }}
      />

      <div className="cd-anim-right cd-table-wrap" style={{ ...card, overflow: 'hidden', marginBottom: 26 }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', minWidth: 620 }}>
          <thead>
            <tr>
              <th style={th}>Pseudo</th><th style={th}>Email</th><th style={th}>Role</th>
              <th style={th}>En cours</th><th style={th}>Limites</th><th style={th}></th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} className="cd-row" style={{ cursor: 'pointer' }} onClick={() => openUser(u)}>
                <td style={{ ...td, fontWeight: 600 }}>{u.username}</td>
                <td style={{ ...td, color: c.textMuted }}>{u.email}</td>
                <td style={td}>{u.role}</td>
                <td style={td}>{u.active_jobs > 0 ? <span style={{ color: c.accent, fontWeight: 700 }}>{u.active_jobs}</span> : '—'}</td>
                <td style={td}>{limitBadge(u)}</td>
                <td style={{ ...td, color: c.accent }}>Configurer</td>
              </tr>
            ))}
            {users.length === 0 && <tr><td style={{ ...td, color: c.textMuted }} colSpan={6}>Aucun utilisateur trouvé.</td></tr>}
          </tbody>
        </table>
      </div>

      {/* Exécutions en cours */}
      <h2 className="cd-anim-left" style={{ color: c.textPrimary, fontSize: 15, fontWeight: 600, margin: '0 0 12px' }}>
        Exécutions en cours ({running.length})
      </h2>
      <div className="cd-anim-right cd-table-wrap" style={{ ...card, overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', minWidth: 560 }}>
          <thead>
            <tr>
              <th style={th}>Utilisateur</th><th style={th}>Script</th><th style={th}>Statut</th>
              <th style={th}>Progression</th><th style={th}>Lancée</th>
            </tr>
          </thead>
          <tbody>
            {running.map((j) => (
              <tr key={j.id} className="cd-row">
                <td style={{ ...td, fontWeight: 600 }}>{j.username}</td>
                <td style={td}>{j.spec?.params?.entrypoint ?? j.spec?.job_type}</td>
                <td style={td}><JobStatusBadge status={j.status} /></td>
                <td style={td}>{Number(j.progress).toFixed(0)}%</td>
                <td style={{ ...td, color: c.textMuted }}>{formatDate(j.created_at)}</td>
              </tr>
            ))}
            {running.length === 0 && <tr><td style={{ ...td, color: c.textMuted }} colSpan={5}>Aucune exécution en cours.</td></tr>}
          </tbody>
        </table>
      </div>

      {/* Modale de configuration */}
      {editing && (
        <div
          onClick={() => setEditing(null)}
          style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000 }}
        >
          <div
            className="cd-anim-up"
            onClick={(e) => e.stopPropagation()}
            style={{ background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 14, padding: 24, width: 420, maxWidth: '92%' }}
          >
            <h3 style={{ color: c.textPrimary, fontSize: 16, fontWeight: 700, margin: '0 0 4px' }}>
              {editing === 'all' ? 'Limites pour tous les utilisateurs' : `Limites de ${editing.username}`}
            </h3>
            <p style={{ color: c.textMuted, fontSize: 12.5, margin: '0 0 8px', lineHeight: 1.5 }}>
              Laissez un champ vide pour utiliser la valeur par défaut
              {defaults ? ` (actuellement ${defaults.max_executions_default} exec/24h, ${defaults.memory_mb_default} Mo, ${defaults.cpus_default} CPU — dynamique)` : ''}.
            </p>

            <label style={label}>Executions par 24h</label>
            <input type="number" min={1} style={input} placeholder={defaults ? `défaut : ${defaults.max_executions_default}` : 'défaut'}
              value={form.max_executions_per_day ?? ''}
              onChange={(e) => setForm({ ...form, max_executions_per_day: e.target.value === '' ? null : Number(e.target.value) })} />

            <label style={label}>RAM par exécution (Mo)</label>
            <input type="number" min={256} style={input} placeholder={defaults ? `défaut : ${defaults.memory_mb_default} (dynamique)` : 'défaut'}
              value={form.memory_mb ?? ''}
              onChange={(e) => setForm({ ...form, memory_mb: e.target.value === '' ? null : Number(e.target.value) })} />

            <label style={label}>CPU par exécution</label>
            <input type="number" min={0.5} step={0.5} style={input} placeholder={defaults ? `défaut : ${defaults.cpus_default} (équilibré selon la RAM)` : 'défaut'}
              value={form.cpus ?? ''}
              onChange={(e) => setForm({ ...form, cpus: e.target.value === '' ? null : Number(e.target.value) })} />

            {message && <p style={{ color: '#e5615e', fontSize: 12, margin: '10px 0 0' }}>{message}</p>}

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10, marginTop: 20 }}>
              <button className="cd-btn" style={btn} onClick={() => setEditing(null)}>Annuler</button>
              <button className="cd-btn" disabled={saving} onClick={save}
                style={{ ...btn, border: 'none', background: 'linear-gradient(115deg, #2e2e2e 10%, #014753 90%)', color: '#fff' }}>
                {saving ? 'Enregistrement...' : 'Enregistrer'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
