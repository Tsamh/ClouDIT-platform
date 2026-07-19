import { useEffect, useState } from 'react'
import { useTheme } from '@/context/ThemeContext'
import { DARK, LIGHT } from '@/components/palette'
import { IcDownload, IcFile } from '@/components/icons'
import { NotebookResult } from '@/components/code/NotebookResult'
import { downloadJobOutput, fetchJobOutputText, getJobOutputs } from '@/lib/jobsApi'
import type { Job } from '@/lib/types'

const TERMINAL = ['succeeded', 'failed', 'canceled']

// Bloc "resultats d'execution" : rendu du notebook execute (cellule par cellule,
// comme dans Jupyter) + liste telechargeable des fichiers generes.
export function JobOutputs({ job }: { job: Job }) {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const [outputs, setOutputs] = useState<string[]>([])
  const [nbText, setNbText] = useState<string | null>(null)

  const entrypoint: string = job.spec?.params?.entrypoint || ''
  const isNotebook = /\.ipynb$/i.test(entrypoint)

  useEffect(() => {
    setOutputs([])
    setNbText(null)
    if (!TERMINAL.includes(job.status)) return
    getJobOutputs(job.id)
      .then((names) => {
        setOutputs(names)
        if (isNotebook && names.includes(entrypoint)) {
          fetchJobOutputText(job.id, entrypoint).then(setNbText).catch(() => {})
        }
      })
      .catch(() => {})
  }, [job.id, job.status])

  const files = outputs.filter((n) => n !== entrypoint || !isNotebook)

  if (!nbText && files.length === 0) return null

  return (
    <div>
      {nbText && (
        <div style={{ marginTop: 14 }}>
          <div style={{ color: c.textMuted, fontSize: 12, marginBottom: 8, fontWeight: 600 }}>
            Notebook exécuté (sorties cellule par cellule)
          </div>
          <NotebookResult notebookText={nbText} />
        </div>
      )}

      {files.length > 0 && (
        <div style={{ marginTop: 14 }}>
          <div style={{ color: c.textMuted, fontSize: 12, marginBottom: 8, fontWeight: 600 }}>
            Fichiers générés ({files.length})
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
            {files.map((name) => (
              <div key={name} className="cd-file" style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '7px 10px', borderRadius: 8, border: `1px solid ${c.border}`, background: c.card, color: c.textPrimary, fontSize: 13 }}>
                <IcFile size={14} />
                <span style={{ flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{name}</span>
                <button
                  className="cd-btn"
                  title="Télécharger"
                  onClick={() => downloadJobOutput(job.id, name)}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '4px 10px', borderRadius: 7, border: `1px solid ${c.border}`, background: c.sidebar, color: c.textPrimary, cursor: 'pointer', fontSize: 12 }}
                >
                  <IcDownload size={13} /> Télécharger
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
