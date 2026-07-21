import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useTheme } from '@/context/ThemeContext'
import { useAuth } from '@/context/AuthContext'
import { DARK, LIGHT } from '@/components/palette'
import { ProgressBar } from '@/components/ProgressBar'
import { JobStatusBadge } from '@/components/JobStatusBadge'
import { JobOutputs } from '@/components/JobOutputs'
import { createSocket } from '@/lib/socket'
import { formatDate, formatDuration } from '@/lib/format'
import api from '@/lib/api'
import type { Job } from '@/lib/types'

const TERMINAL = ['succeeded', 'failed', 'canceled']

// Detail d'une execution : suivi temps reel, duree (live tant que le job tourne),
// resultat (sortie du script), logs, annulation. Bouton retour a gauche.
export function JobDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const { token } = useAuth()
  const [job, setJob] = useState<Job | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [, setTick] = useState(0)

  useEffect(() => {
    api.get(`/jobs/${id}`).then(({ data }) => setJob(data)).catch(() => setError('Exécution introuvable ou accès refusé'))
  }, [id])

  useEffect(() => {
    if (!token) return
    const socket = createSocket(token)
    socket.on('job:update', (event: { job?: Job }) => {
      if (event.job && event.job.id === id) setJob(event.job)
    })
    return () => { socket.disconnect() }
  }, [token, id])

  // Duree qui avance en direct pendant l'execution.
  useEffect(() => {
    if (!job || TERMINAL.includes(job.status)) return
    const t = setInterval(() => setTick((n) => n + 1), 1000)
    return () => clearInterval(t)
  }, [job?.status])

  const onCancel = async () => {
    try {
      const { data } = await api.post(`/jobs/${id}/cancel`)
      setJob(data)
    } catch (err: any) {
      setError(err.response?.data?.message || 'Annulation impossible')
    }
  }

  if (error) return <div className="cd-page"><p style={{ color: '#e5615e' }}>{error}</p></div>
  if (!job) return <div className="cd-page" style={{ color: c.textMuted }}>Chargement...</div>

  const isTerminal = TERMINAL.includes(job.status)
  const result = job.result || {}
  const card = { background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 12, padding: 20 } as const
  const k = { color: c.textMuted, fontSize: 13 } as const
  const pre = { background: c.card, border: `1px solid ${c.border}`, borderRadius: 8, padding: 12, overflowX: 'auto', fontSize: 13, color: c.textPrimary, whiteSpace: 'pre-wrap' } as const

  return (
    <div className="cd-page">
      {/* Bouton retour a gauche, au-dessus du titre */}
      <button
        className="cd-btn"
        onClick={() => navigate('/')}
        style={{ display: 'inline-flex', alignItems: 'center', gap: 6, background: 'none', border: `1px solid ${c.border}`, color: c.textPrimary, borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13, marginBottom: 14 }}
      >
        &larr; Retour
      </button>

      <h1 style={{ color: c.textPrimary, fontSize: 20, fontWeight: 700, margin: '0 0 16px' }}>
        Exécution — {job.spec?.params?.entrypoint ?? job.spec?.job_type}
      </h1>

      <div className="cd-anim-left" style={card}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <JobStatusBadge status={job.status} />
          {!isTerminal && (
            <button className="cd-btn" onClick={onCancel} style={{ background: '#e5615e', border: 'none', color: '#fff', borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13, fontWeight: 600 }}>
              Annuler
            </button>
          )}
        </div>
        <div style={{ marginTop: 14 }}><ProgressBar value={job.progress} /></div>

        <div style={{ display: 'grid', gridTemplateColumns: '170px 1fr', gap: '8px 16px', marginTop: 16 }}>
          <div style={k}>Identifiant</div><div style={{ color: c.textPrimary, fontSize: 13 }}>{job.id}</div>
          <div style={k}>Placement</div>
          <div style={{ color: c.textPrimary, fontSize: 13 }}>
            {job.placement ? `${job.placement.node_id} · GPU ${job.placement.device_indices.join(', ')}` : 'en attente'}
          </div>
          <div style={k}>Durée d'exécution</div>
          <div style={{ color: c.textPrimary, fontSize: 13 }}>{formatDuration(job.started_at, job.finished_at)}</div>
          <div style={k}>Code de sortie</div>
          <div style={{ color: c.textPrimary, fontSize: 13 }}>{result.exit_code != null ? result.exit_code : '—'}</div>
          <div style={k}>Créé le</div><div style={{ color: c.textPrimary, fontSize: 13 }}>{formatDate(job.created_at)}</div>
        </div>

        {result.stdout != null && (
          <div style={{ marginTop: 16 }}>
            <div style={{ ...k, marginBottom: 6 }}>Sortie standard (stdout)</div>
            <pre style={pre}>{result.stdout || '(vide)'}</pre>
          </div>
        )}
        {result.stderr ? (
          <div style={{ marginTop: 12 }}>
            <div style={{ ...k, marginBottom: 6 }}>Erreurs (stderr)</div>
            <pre style={pre}>{result.stderr}</pre>
          </div>
        ) : null}
        {job.error && (
          <div style={{ marginTop: 12 }}>
            <pre style={{ ...pre, borderColor: '#e5615e', color: '#e5615e' }}>{job.error}</pre>
          </div>
        )}

        <JobOutputs job={job} />
      </div>

      <div className="cd-anim-right" style={{ ...card, marginTop: 18 }}>
        <div style={{ ...k, marginBottom: 6 }}>Paramètres</div>
        <pre style={pre}>{JSON.stringify(job.spec.params, null, 2)}</pre>
      </div>
    </div>
  )
}
