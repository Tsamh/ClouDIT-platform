import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useTheme } from '@/context/ThemeContext'
import { useAuth } from '@/context/AuthContext'
import { useView } from '@/context/ViewContext'
import { DARK, LIGHT } from '@/components/palette'
import { GpuCard } from '@/components/GpuCard'
import { JobStatusBadge } from '@/components/JobStatusBadge'
import { UploadPanel } from '@/components/UploadPanel'
<<<<<<< HEAD
import { CodeWorkspace } from '@/pages/CodeWorkspace'
import { createSocket } from '@/lib/socket'
import { formatDate, formatDuration } from '@/lib/format'
import api from '@/lib/api'
import type { GpuDevice, Job } from '@/lib/types'

// Le tableau de bord n'affiche qu'UNE section a la fois, selon la sidebar (ViewContext).
=======
import { createSocket } from '@/lib/socket'
import api from '@/lib/api'
import type { GpuDevice, Job } from '@/lib/types'

// Le tableau de bord n'affiche qu'UNE section a la fois, selon la sidebar (ViewContext) :
// Nouveau calcul (centre), Tableau de bord (vue d'ensemble), Mes executions, GPU.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
export function Dashboard() {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const { token } = useAuth()
  const { section, setSection } = useView()
  const navigate = useNavigate()
  const [gpus, setGpus] = useState<GpuDevice[]>([])
  const [jobs, setJobs] = useState<Job[]>([])
<<<<<<< HEAD
  const [, setTick] = useState(0)
=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

  const loadGpus = () => api.get('/gpus').then(({ data }) => setGpus(data)).catch(() => {})
  const loadJobs = () => api.get('/jobs').then(({ data }) => setJobs(data)).catch(() => {})

  useEffect(() => {
    loadGpus(); loadJobs()
    const interval = setInterval(loadGpus, 5000)
<<<<<<< HEAD
    const ticker = setInterval(() => setTick((t) => t + 1), 1000)
    return () => { clearInterval(interval); clearInterval(ticker) }
=======
    return () => clearInterval(interval)
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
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
<<<<<<< HEAD
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 cd-anim-left">
      {gpus.map((d, i) => <GpuCard key={d.global_id} device={d} delay={i * 0.06} />)}
=======
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
      {gpus.map((d) => <GpuCard key={d.global_id} device={d} />)}
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
      {gpus.length === 0 && <p style={{ color: c.textMuted, fontSize: 13 }}>Aucun GPU detecte.</p>}
    </div>
  )

  const jobsTable = (
<<<<<<< HEAD
    <div className="cd-anim-right" style={{ background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 12, overflow: 'hidden' }}>
=======
    <div style={{ background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 12, overflow: 'hidden' }}>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
      <table style={{ width: '100%', borderCollapse: 'collapse' }}>
        <thead>
          <tr>
            <th style={th}>Point d'entree</th><th style={th}>Statut</th>
<<<<<<< HEAD
            <th style={th}>Progression</th><th style={th}>Duree</th>
            <th style={th}>Cree</th><th style={th}></th>
=======
            <th style={th}>Progression</th><th style={th}>Cree</th><th style={th}></th>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
          </tr>
        </thead>
        <tbody>
          {jobs.map((j) => (
<<<<<<< HEAD
            <tr key={j.id} className="cd-row" style={{ cursor: 'pointer' }} onClick={() => navigate(`/jobs/${j.id}`)}>
              <td style={td}>{j.spec?.params?.entrypoint ?? j.spec?.job_type}</td>
              <td style={td}><JobStatusBadge status={j.status} /></td>
              <td style={td}>{Number(j.progress).toFixed(0)}%</td>
              <td style={{ ...td, color: c.textMuted }}>{formatDuration(j.started_at, j.finished_at)}</td>
              <td style={{ ...td, color: c.textMuted }}>{formatDate(j.created_at)}</td>
=======
            <tr key={j.id} style={{ cursor: 'pointer' }} onClick={() => navigate(`/jobs/${j.id}`)}>
              <td style={td}>{j.spec?.params?.entrypoint ?? j.spec?.job_type}</td>
              <td style={td}><JobStatusBadge status={j.status} /></td>
              <td style={td}>{Number(j.progress).toFixed(0)}%</td>
              <td style={{ ...td, color: c.textMuted }}>{new Date(j.created_at).toLocaleString()}</td>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
              <td style={{ ...td, color: c.accent }}>Details</td>
            </tr>
          ))}
          {jobs.length === 0 && (
<<<<<<< HEAD
            <tr><td style={{ ...td, color: c.textMuted }} colSpan={6}>Aucune execution pour l'instant.</td></tr>
=======
            <tr><td style={{ ...td, color: c.textMuted }} colSpan={5}>Aucune execution pour l'instant.</td></tr>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
          )}
        </tbody>
      </table>
    </div>
  )

<<<<<<< HEAD
  if (section === 'code') return <CodeWorkspace />

  return (
    <div style={{ padding: 28 }}>
      {section === 'new' && (
        <div className="cd-anim-up" style={{ maxWidth: 680, margin: '0 auto' }}>
=======
  return (
    <div style={{ padding: 28 }}>
      {section === 'new' && (
        <div style={{ maxWidth: 680, margin: '0 auto' }}>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
          <UploadPanel onSubmitted={(job) => { setJobs((p) => [job, ...p]); navigate(`/jobs/${job.id}`) }} />
        </div>
      )}

      {section === 'dashboard' && (
        <div>
          <h1 style={h1}>Tableau de bord</h1>
          <h2 style={h2}>Etat des GPU</h2>
          {gpuGrid}
          <h2 style={{ ...h2, marginTop: 28 }}>Mes executions</h2>
          {jobsTable}
        </div>
      )}

      {section === 'executions' && (
        <div>
          <h1 style={h1}>Mes executions</h1>
          <button
<<<<<<< HEAD
            className="cd-btn"
=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
            onClick={() => setSection('dashboard')}
            style={{ display: 'inline-flex', alignItems: 'center', gap: 6, background: 'none', border: `1px solid ${c.border}`, color: c.textPrimary, borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13, marginBottom: 16 }}
          >
            &larr; Retour
          </button>
          {jobsTable}
        </div>
      )}

      {section === 'gpu' && (
        <div>
          <h1 style={h1}>GPU</h1>
          {gpuGrid}
        </div>
      )}
    </div>
  )
}
