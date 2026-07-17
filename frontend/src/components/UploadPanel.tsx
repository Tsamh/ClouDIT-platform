import { useRef, useState } from 'react'
import { useTheme } from '@/context/ThemeContext'
import { DARK, LIGHT } from '@/components/palette'
import { IcUpload } from '@/components/icons'
import api from '@/lib/api'
import type { Job } from '@/lib/types'

// Un fichier "script" est un .py ou un .ipynb (point d'entree possible).
const isScript = (name: string) => /\.(py|ipynb)$/i.test(name)
const fmtSize = (bytes: number) => (bytes < 1024 ? `${bytes} o` : `${(bytes / 1024).toFixed(1)} Ko`)

// Panneau "Nouveau calcul" : glisser-deposer des fichiers, retrait individuel,
// support .py et .ipynb, choix du point d'entree. Les fichiers partent en multipart.
export function UploadPanel({ onSubmitted }: { onSubmitted: (job: Job) => void }) {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const inputRef = useRef<HTMLInputElement>(null)

  const [files, setFiles] = useState<File[]>([])
  const [entrypoint, setEntrypoint] = useState('')
  const [gpuCount, setGpuCount] = useState(1)
  const [maxRuntime, setMaxRuntime] = useState(600)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [drag, setDrag] = useState(false)

  const defaultEntrypoint = (list: File[], current: string) => {
    if (current && list.some((f) => f.name === current)) return current
    const script = list.find((f) => isScript(f.name))
    return script ? script.name : ''
  }

  const addFiles = (incoming: FileList | File[]) => {
    const map = new Map(files.map((f) => [f.name, f]))
    Array.from(incoming).forEach((f) => map.set(f.name, f))
    const merged = Array.from(map.values())
    setFiles(merged)
    setEntrypoint((cur) => defaultEntrypoint(merged, cur))
    setError(null)
  }

  const removeFile = (name: string) => {
    const merged = files.filter((f) => f.name !== name)
    setFiles(merged)
    setEntrypoint((cur) => defaultEntrypoint(merged, cur))
  }

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    if (files.length === 0) {
      setError('Ajoutez au moins un fichier.')
      return
    }
    if (!files.some((f) => isScript(f.name))) {
      setError('Ajoutez un script .py ou un notebook .ipynb.')
      return
    }
    if (!entrypoint) {
      setError("Choisissez le point d'entree.")
      return
    }
    const fd = new FormData()
    files.forEach((f) => fd.append('files', f))
    fd.append('entrypoint', entrypoint)
    fd.append('gpu_count', String(gpuCount))
    fd.append('max_runtime_seconds', String(maxRuntime))

    setLoading(true)
    try {
      const { data } = await api.post('/jobs', fd)
      onSubmitted(data as Job)
      setFiles([]); setEntrypoint('')
    } catch (err: any) {
      setError(err.response?.data?.message || 'Soumission impossible')
    } finally {
      setLoading(false)
    }
  }

  const scripts = files.filter((f) => isScript(f.name))
  const label = { display: 'block', color: c.textMuted, fontSize: 12, marginBottom: 6, marginTop: 14 } as const
  const input = { width: '100%', padding: '9px 11px', borderRadius: 8, border: `1px solid ${c.border}`, background: c.bg, color: c.textPrimary, fontSize: 13 } as const

  return (
<<<<<<< HEAD
    <div className="cd-anim-up" style={{ background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 14, padding: 24 }}>
=======
    <div style={{ background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 14, padding: 24 }}>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4, color: c.textPrimary }}>
        <IcUpload size={20} />
        <h1 style={{ fontSize: 18, fontWeight: 700, margin: 0 }}>Nouveau calcul</h1>
      </div>
      <p style={{ color: c.textMuted, fontSize: 13, margin: '0 0 12px', lineHeight: 1.5 }}>
        Glissez-deposez votre script Python (.py) ou notebook (.ipynb) et vos fichiers ;
        ils seront executes dans un conteneur isole sur le GPU.
      </p>

      <form onSubmit={submit}>
        {/* Zone glisser-deposer */}
        <div
          onClick={() => inputRef.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
          onDragLeave={(e) => { e.preventDefault(); setDrag(false) }}
          onDrop={(e) => { e.preventDefault(); setDrag(false); if (e.dataTransfer.files) addFiles(e.dataTransfer.files) }}
          style={{
            border: `2px dashed ${drag ? c.accent : c.border}`, borderRadius: 12, padding: '28px 16px',
<<<<<<< HEAD
            textAlign: 'center', cursor: 'pointer', background: drag ? c.hoverBg : c.bg,
            transform: drag ? 'scale(1.01)' : 'none', transition: 'all 0.18s cubic-bezier(0.22,0.61,0.36,1)',
          }}
        >
          <div style={{ color: c.textMuted, display: 'flex', justifyContent: 'center', marginBottom: 8 }}><IcUpload size={26} /></div>
          <p style={{ color: c.textPrimary, fontSize: 14, fontWeight: 600, margin: '0 0 4px' }}>Glissez vos fichiers ici</p>
=======
            textAlign: 'center', cursor: 'pointer', background: drag ? c.hoverBg : c.bg, transition: 'all 0.15s',
          }}
        >
          <div style={{ color: c.textMuted, display: 'flex', justifyContent: 'center', marginBottom: 8 }}><IcUpload size={26} /></div>
          <p style={{ color: c.textPrimary, fontSize: 14, fontWeight: 600, margin: '0 0 4px' }}>
            Glissez vos fichiers ici
          </p>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
          <p style={{ color: c.textMuted, fontSize: 12, margin: 0 }}>ou cliquez pour parcourir (.py, .ipynb, donnees...)</p>
          <input
            ref={inputRef}
            type="file"
            multiple
            style={{ display: 'none' }}
            onChange={(e) => { if (e.target.files) addFiles(e.target.files); e.currentTarget.value = '' }}
          />
        </div>

        {/* Liste des fichiers avec retrait */}
        {files.length > 0 && (
          <div style={{ marginTop: 12, display: 'flex', flexDirection: 'column', gap: 6 }}>
            {files.map((f) => (
<<<<<<< HEAD
              <div key={f.name} className="cd-anim-left" style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px 10px', background: c.card, border: `1px solid ${c.border}`, borderRadius: 8 }}>
=======
              <div key={f.name} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px 10px', background: c.card, border: `1px solid ${c.border}`, borderRadius: 8 }}>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
                <span style={{ flex: 1, color: c.textPrimary, fontSize: 13, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {isScript(f.name) ? '▸ ' : ''}{f.name}
                </span>
                <span style={{ color: c.textMuted, fontSize: 11 }}>{fmtSize(f.size)}</span>
                <button
                  type="button"
                  onClick={() => removeFile(f.name)}
                  title="Retirer"
<<<<<<< HEAD
                  style={{ background: 'none', border: 'none', cursor: 'pointer', color: c.textMuted, fontSize: 16, lineHeight: 1, padding: 0, width: 20, transition: 'color 0.15s ease, transform 0.15s ease' }}
                  onMouseEnter={(e) => { e.currentTarget.style.color = '#e5615e'; e.currentTarget.style.transform = 'scale(1.2)' }}
                  onMouseLeave={(e) => { e.currentTarget.style.color = c.textMuted; e.currentTarget.style.transform = 'none' }}
=======
                  style={{ background: 'none', border: 'none', cursor: 'pointer', color: c.textMuted, fontSize: 16, lineHeight: 1, padding: 0, width: 20 }}
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
                >
                  &times;
                </button>
              </div>
            ))}
          </div>
        )}

        <label style={label}>Point d'entree (script a executer)</label>
        <select value={entrypoint} onChange={(e) => setEntrypoint(e.target.value)} style={input}>
          {scripts.length === 0 && <option value="">Aucun script .py / .ipynb</option>}
          {scripts.map((f) => <option key={f.name} value={f.name}>{f.name}</option>)}
        </select>

        <div style={{ display: 'flex', gap: 10 }}>
          <div style={{ flex: 1 }}>
            <label style={label}>GPU</label>
            <input type="number" min={1} value={gpuCount} onChange={(e) => setGpuCount(Number(e.target.value))} style={input} />
          </div>
          <div style={{ flex: 1 }}>
            <label style={label}>Duree max (s)</label>
            <input type="number" min={1} value={maxRuntime} onChange={(e) => setMaxRuntime(Number(e.target.value))} style={input} />
          </div>
        </div>

        {error && <p style={{ color: '#e5615e', fontSize: 12, marginTop: 12, marginBottom: 0 }}>{error}</p>}

        <button
          type="submit"
<<<<<<< HEAD
          className="cd-btn"
=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
          disabled={loading}
          style={{
            marginTop: 18, width: '100%', padding: '11px 14px', borderRadius: 8, border: 'none',
            cursor: loading ? 'not-allowed' : 'pointer', color: '#fff', fontSize: 14, fontWeight: 600,
            opacity: loading ? 0.6 : 1, background: 'linear-gradient(115deg, #2e2e2e 10%, #014753 90%)',
          }}
        >
          {loading ? 'Envoi...' : 'Lancer le calcul'}
        </button>
      </form>
    </div>
  )
}
