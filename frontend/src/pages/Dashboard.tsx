import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useTheme } from '@/context/ThemeContext'
import { useAuth } from '@/context/AuthContext'
import { useView } from '@/context/ViewContext'
import { DARK, LIGHT } from '@/components/palette'
import { GpuCard } from '@/components/GpuCard'
import { QuotaCard } from '@/components/QuotaCard'
import { JobStatusBadge } from '@/components/JobStatusBadge'
import { UploadPanel } from '@/components/UploadPanel'
import { CodeWorkspace } from '@/pages/CodeWorkspace'
import { Home } from '@/pages/Home'
import { AdminPanel } from '@/pages/AdminPanel'
import { createSocket } from '@/lib/socket'
import { formatDate, formatDuration } from '@/lib/format'
import { deleteJobs } from '@/lib/jobsApi'
import api from '@/lib/api'
import type { GpuDevice, Job } from '@/lib/types'

// Le tableau de bord n'affiche qu'UNE section a la fois, selon la sidebar (ViewContext).
export function Dashboard() {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const { token, user } = useAuth()
  const { section, setSection } = useView()
  const navigate = useNavigate()
  const [gpus, setGpus] = useState<GpuDevice[]>([])
  const [jobs, setJobs] = useState<Job[]>([])
  const [, setTick] = useState(0)

  // Selection d'executions (page "Mes exécutions") pour suppression en lot.
  const [selectMode, setSelectMode] = useState(false)
  const [selectedIds, setSelectedIds] = useState<string[]>([])
  const [confirmDel, setConfirmDel] = useState(false)
  const [deleting, setDeleting] = useState(false)

  const toggleId = (id: string) =>
    setSelectedIds((p) => (p.includes(id) ? p.filter((x) => x !== id) : [...p, id]))
  const allSelected = jobs.length > 0 && selectedIds.length === jobs.length
  const toggleAll = () => setSelectedIds(allSelected ? [] : jobs.map((j) => j.id))
  const exitSelect = () => { setSelectMode(false); setSelectedIds([]) }

  const doDelete = async () => {
    setDeleting(true)
    try {
      const { deleted } = await deleteJobs(selectedIds)
      setJobs((p) => p.filter((j) => !deleted.includes(j.id)))
      exitSelect()
      setConfirmDel(false)
    } catch { /* l'erreur reste visible via l'etat inchange */ } finally {
      setDeleting(false)
    }
  }

  const loadGpus = () => api.get('/gpus').then(({ data }) => setGpus(data)).catch(() => {})
  const loadJobs = () => api.get('/jobs').then(({ data }) => setJobs(data)).catch(() => {})

  useEffect(() => {
    loadGpus(); loadJobs()
    const interval = setInterval(loadGpus, 5000)
    const ticker = setInterval(() => setTick((t) => t + 1), 1000)
    return () => { clearInterval(interval); clearInterval(ticker) }
  }, [])

  useEffect(() => {
    if (!token) return
    const socket = createSocket(token)
    socket.on('job:update', (event: { job?: Job }) => {
      const updated = event.job
      if (!updated) return
      setJobs((prev) => {
        const i = prev.findIndex((j) => j.id === updated.id)
        if (i === -1) return [updated, ...prev]
        const copy = [...prev]; copy[i] = updated; return copy
      })
    })
    return () => { socket.disconnect() }
  }, [token])

  const h1 = { color: c.textPrimary, fontSize: 22, fontWeight: 700, margin: '0 0 20px' } as const
  const h2 = { color: c.textPrimary, fontSize: 15, fontWeight: 600, margin: '0 0 12px' } as const
  const th = { textAlign: 'left', color: c.textMuted, fontWeight: 600, fontSize: 11, textTransform: 'uppercase', letterSpacing: '0.03em', padding: '10px 12px', borderBottom: `1px solid ${c.border}` } as const
  const td = { padding: '10px 12px', borderBottom: `1px solid ${c.border}`, fontSize: 14, color: c.textPrimary } as const

  const gpuGrid = (
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 cd-anim-left">
      {gpus.map((d, i) => <GpuCard key={d.global_id} device={d} delay={i * 0.06} />)}
      {gpus.length === 0 && <p style={{ color: c.textMuted, fontSize: 13 }}>Aucun GPU détecté.</p>}
    </div>
  )

  const jobsTable = (selectable = false) => {
    const selecting = selectable && selectMode
    const cols = selecting ? 7 : 6
    return (
      <div className="cd-anim-right cd-table-wrap" style={{ background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 12, overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', minWidth: 640 }}>
          <thead>
            <tr>
              {selecting && (
                <th style={{ ...th, width: 40 }}>
                  <input
                    type="checkbox"
                    title="Tout sélectionner"
                    checked={allSelected}
                    onChange={toggleAll}
                    style={{ accentColor: c.accent, width: 15, height: 15, cursor: 'pointer' }}
                  />
                </th>
              )}
              <th style={th}>Point d'entrée</th><th style={th}>Statut</th>
              <th style={th}>Progression</th><th style={th}>Durée</th>
              <th style={th}>Créé</th><th style={th}></th>
            </tr>
          </thead>
          <tbody>
            {jobs.map((j) => (
              <tr
                key={j.id}
                className="cd-row"
                style={{ cursor: 'pointer', background: selecting && selectedIds.includes(j.id) ? c.activeItem : undefined }}
                onClick={() => (selecting ? toggleId(j.id) : navigate(`/jobs/${j.id}`))}
              >
                {selecting && (
                  <td style={td} onClick={(e) => e.stopPropagation()}>
                    <input
                      type="checkbox"
                      checked={selectedIds.includes(j.id)}
                      onChange={() => toggleId(j.id)}
                      style={{ accentColor: c.accent, width: 15, height: 15, cursor: 'pointer' }}
                    />
                  </td>
                )}
                <td style={td}>{j.spec?.params?.entrypoint ?? j.spec?.job_type}</td>
                <td style={td}><JobStatusBadge status={j.status} /></td>
                <td style={td}>{Number(j.progress).toFixed(0)}%</td>
                <td style={{ ...td, color: c.textMuted }}>{formatDuration(j.started_at, j.finished_at)}</td>
                <td style={{ ...td, color: c.textMuted }}>{formatDate(j.created_at)}</td>
                <td style={{ ...td, color: c.accent }}>{selecting ? '' : 'Détails'}</td>
              </tr>
            ))}
            {jobs.length === 0 && (
              <tr><td style={{ ...td, color: c.textMuted }} colSpan={cols}>Aucune exécution pour l'instant.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    )
  }

  if (section === 'code') return <CodeWorkspace />
  if (section === 'home') return <Home />

  return (
    <div className="cd-page">
      {/* Garde stricte : la zone admin ne se rend JAMAIS pour un non-admin. */}
      {section === 'admin' && user?.role === 'admin' && <AdminPanel />}

      {section === 'new' && (
        <div className="cd-anim-left" style={{ maxWidth: 680, margin: '0 auto' }}>
          <button
            className="cd-btn"
            onClick={() => setSection('home')}
            style={{ display: 'inline-flex', alignItems: 'center', gap: 6, background: 'none', border: `1px solid ${c.border}`, color: c.textPrimary, borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13, marginBottom: 12 }}
          >
            &larr; Accueil
          </button>
          <UploadPanel onSubmitted={(job) => { setJobs((p) => [job, ...p]); navigate(`/jobs/${job.id}`) }} />
        </div>
      )}

      {section === 'dashboard' && (
        <div>
          <h1 className="cd-anim-left" style={h1}>Tableau de bord</h1>
          <h2 className="cd-anim-left cd-d1" style={h2}>État des GPU</h2>
          {gpuGrid}
          <div className="cd-anim-right cd-d2" style={{ marginTop: 28, maxWidth: 420 }}>
            <QuotaCard />
          </div>
          <h2 className="cd-anim-right cd-d2" style={{ ...h2, marginTop: 16 }}>Mes exécutions</h2>
          {jobsTable()}
        </div>
      )}

      {section === 'executions' && (
        <div>
          <h1 className="cd-anim-left" style={h1}>Mes exécutions</h1>
          <div className="cd-anim-right cd-d1" style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 16, flexWrap: 'wrap' }}>
            <button
              className="cd-btn"
              onClick={() => setSection('dashboard')}
              style={{ display: 'inline-flex', alignItems: 'center', gap: 6, background: 'none', border: `1px solid ${c.border}`, color: c.textPrimary, borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13 }}
            >
              &larr; Retour
            </button>
            <div style={{ flex: 1 }} />
            {selectMode && (
              <button
                className="cd-btn"
                disabled={selectedIds.length === 0}
                onClick={() => setConfirmDel(true)}
                style={{
                  display: 'inline-flex', alignItems: 'center', gap: 6, border: 'none', borderRadius: 8,
                  padding: '7px 14px', cursor: selectedIds.length ? 'pointer' : 'not-allowed', fontSize: 13, fontWeight: 600,
                  background: selectedIds.length ? '#e5615e' : c.card, color: selectedIds.length ? '#fff' : c.textFaint,
                }}
              >
                Supprimer {selectedIds.length > 0 ? `(${selectedIds.length})` : ''}
              </button>
            )}
            {selectMode && (
              <button
                className="cd-btn"
                onClick={toggleAll}
                style={{ border: `1px solid ${c.border}`, background: 'none', color: c.textPrimary, borderRadius: 8, padding: '7px 12px', cursor: 'pointer', fontSize: 13 }}
              >
                {allSelected ? 'Tout désélectionner' : 'Tout sélectionner'}
              </button>
            )}
            <button
              className="cd-btn"
              onClick={() => (selectMode ? exitSelect() : setSelectMode(true))}
              style={{
                border: `1px solid ${c.border}`, borderRadius: 8, padding: '7px 14px', cursor: 'pointer', fontSize: 13, fontWeight: 600,
                background: selectMode ? c.activeItem : c.card, color: c.textPrimary,
              }}
            >
              {selectMode ? 'Annuler' : 'Sélectionner'}
            </button>
          </div>
          {jobsTable(true)}
        </div>
      )}

      {section === 'gpu' && (
        <div>
          <h1 className="cd-anim-left" style={h1}>GPU</h1>
          {gpuGrid}
        </div>
      )}

      {/* Confirmation de suppression des executions selectionnees */}
      {confirmDel && (
        <div
          onClick={() => setConfirmDel(false)}
          style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000 }}
        >
          <div
            className="cd-anim-up"
            onClick={(e) => e.stopPropagation()}
            style={{ background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 14, padding: 24, width: 400, maxWidth: '90%' }}
          >
            <h3 style={{ color: c.textPrimary, fontSize: 16, fontWeight: 700, margin: '0 0 8px' }}>
              Supprimer {selectedIds.length} exécution{selectedIds.length > 1 ? 's' : ''} ?
            </h3>
            <p style={{ color: c.textMuted, fontSize: 13, margin: '0 0 20px', lineHeight: 1.5 }}>
              Cette action est définitive. Les exécutions encore en cours seront annulées puis supprimées.
              La suppression ne restitue pas le quota d'exécutions.
            </p>
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
              <button className="cd-btn" onClick={() => setConfirmDel(false)} style={{ padding: '8px 16px', borderRadius: 8, border: `1px solid ${c.border}`, background: 'none', color: c.textPrimary, cursor: 'pointer', fontSize: 13 }}>
                Annuler
              </button>
              <button className="cd-btn" onClick={doDelete} disabled={deleting} style={{ padding: '8px 16px', borderRadius: 8, border: 'none', background: '#e5615e', color: '#fff', cursor: 'pointer', fontSize: 13, fontWeight: 600 }}>
                {deleting ? 'Suppression...' : 'Supprimer'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
