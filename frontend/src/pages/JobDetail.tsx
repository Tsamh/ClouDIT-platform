import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useTheme } from '@/context/ThemeContext'
import { useAuth } from '@/context/AuthContext'
import { DARK, LIGHT } from '@/components/palette'
import { ProgressBar } from '@/components/ProgressBar'
import { JobStatusBadge } from '@/components/JobStatusBadge'
import { createSocket } from '@/lib/socket'
<<<<<<< HEAD
import { formatDate, formatDuration } from '@/lib/format'
=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
import api from '@/lib/api'
import type { Job } from '@/lib/types'

const TERMINAL = ['succeeded', 'failed', 'canceled']

<<<<<<< HEAD
// Detail d'une execution : suivi temps reel, duree (live tant que le job tourne),
// resultat (sortie du script), logs, annulation. Bouton retour a gauche.
=======
// Detail d'une execution : suivi temps reel, resultat (sortie du script), logs, annulation.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
export function JobDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const { token } = useAuth()
  const [job, setJob] = useState<Job | null>(null)
  const [error, setError] = useState<string | null>(null)
<<<<<<< HEAD
  const [, setTick] = useState(0)
=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

  useEffect(() => {
    api.get(`/jobs/${id}`).then(({ data }) => setJob(data)).catch(() => setError('Execution introuvable ou acces refuse'))
  }, [id])

  useEffect(() => {
    if (!token) return
    const socket = createSocket(token)
    socket.on('job:update', (event: { job?: Job }) => {
      if (event.job && event.job.id === id) setJob(event.job)
    })
    return () => { socket.disconnect() }
  }, [token, id])

<<<<<<< HEAD
  // Duree qui avance en direct pendant l'execution.
  useEffect(() => {
    if (!job || TERMINAL.includes(job.status)) return
    const t = setInterval(() => setTick((n) => n + 1), 1000)
    return () => clearInterval(t)
  }, [job?.status])

=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
  const onCancel = async () => {
    try {
      const { data } = await api.post(`/jobs/${id}/cancel`)
      setJob(data)
    } catch (err: any) {
      setError(err.response?.data?.message || 'Annulation impossible')
    }
  }

  if (error) return <div style={{ padding: 28 }}><p style={{ color: '#e5615e' }}>{error}</p></div>
  if (!job) return <div style={{ padding: 28, color: c.textMuted }}>Chargement...</div>

  const isTerminal = TERMINAL.includes(job.status)
  const result = job.result || {}
  const card = { background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 12, padding: 20 } as const
  const k = { color: c.textMuted, fontSize: 13 } as const
  const pre = { background: c.card, border: `1px solid ${c.border}`, borderRadius: 8, padding: 12, overflowX: 'auto', fontSize: 13, color: c.textPrimary, whiteSpace: 'pre-wrap' } as const

  return (
    <div style={{ padding: 28 }}>
<<<<<<< HEAD
      {/* Bouton retour a gauche, au-dessus du titre */}
      <button
        className="cd-btn"
        onClick={() => navigate('/')}
        style={{ display: 'inline-flex', alignItems: 'center', gap: 6, background: 'none', border: `1px solid ${c.border}`, color: c.textPrimary, borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13, marginBottom: 14 }}
      >
        &larr; Retour
      </button>

      <h1 style={{ color: c.textPrimary, fontSize: 20, fontWeight: 700, margin: '0 0 16px' }}>
        Execution — {job.spec?.params?.entrypoint ?? job.spec?.job_type}
      </h1>

      <div className="cd-anim-left" style={card}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <JobStatusBadge status={job.status} />
          {!isTerminal && (
            <button className="cd-btn" onClick={onCancel} style={{ background: '#e5615e', border: 'none', color: '#fff', borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13, fontWeight: 600 }}>
=======
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <h1 style={{ color: c.textPrimary, fontSize: 20, fontWeight: 700, margin: 0 }}>
          Execution — {job.spec?.params?.entrypoint ?? job.spec?.job_type}
        </h1>
        <button onClick={() => navigate('/')} style={{ background: 'none', border: `1px solid ${c.border}`, color: c.textPrimary, borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13 }}>
          Retour
        </button>
      </div>

      <div style={card}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <JobStatusBadge status={job.status} />
          {!isTerminal && (
            <button onClick={onCancel} style={{ background: '#e5615e', border: 'none', color: '#fff', borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13, fontWeight: 600 }}>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
              Annuler
            </button>
          )}
        </div>
        <div style={{ marginTop: 14 }}><ProgressBar value={job.progress} /></div>

<<<<<<< HEAD
        <div style={{ display: 'grid', gridTemplateColumns: '170px 1fr', gap: '8px 16px', marginTop: 16 }}>
=======
        <div style={{ display: 'grid', gridTemplateColumns: '160px 1fr', gap: '8px 16px', marginTop: 16 }}>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
          <div style={k}>Identifiant</div><div style={{ color: c.textPrimary, fontSize: 13 }}>{job.id}</div>
          <div style={k}>Placement</div>
          <div style={{ color: c.textPrimary, fontSize: 13 }}>
            {job.placement ? `${job.placement.node_id} · GPU ${job.placement.device_indices.join(', ')}` : 'en attente'}
          </div>
<<<<<<< HEAD
          <div style={k}>Duree d'execution</div>
          <div style={{ color: c.textPrimary, fontSize: 13 }}>{formatDuration(job.started_at, job.finished_at)}</div>
          <div style={k}>Code de sortie</div>
          <div style={{ color: c.textPrimary, fontSize: 13 }}>{result.exit_code != null ? result.exit_code : '—'}</div>
          <div style={k}>Cree le</div><div style={{ color: c.textPrimary, fontSize: 13 }}>{formatDate(job.created_at)}</div>
=======
          <div style={k}>Code de sortie</div>
          <div style={{ color: c.textPrimary, fontSize: 13 }}>{result.exit_code != null ? result.exit_code : '—'}</div>
          <div style={k}>Cree</div><div style={{ color: c.textPrimary, fontSize: 13 }}>{new Date(job.created_at).toLocaleString()}</div>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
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
<<<<<<< HEAD
=======
        {Array.isArray(result.output_files) && result.output_files.length > 0 && (
          <div style={{ marginTop: 12 }}>
            <div style={{ ...k, marginBottom: 6 }}>Fichiers produits</div>
            <pre style={pre}>{result.output_files.join('\n')}</pre>
          </div>
        )}
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
        {job.error && (
          <div style={{ marginTop: 12 }}>
            <pre style={{ ...pre, borderColor: '#e5615e', color: '#e5615e' }}>{job.error}</pre>
          </div>
        )}
      </div>
<<<<<<< HEAD

      <div className="cd-anim-right" style={{ ...card, marginTop: 18 }}>
        <div style={{ ...k, marginBottom: 6 }}>Parametres</div>
        <pre style={pre}>{JSON.stringify(job.spec.params, null, 2)}</pre>
      </div>
=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
    </div>
  )
}
