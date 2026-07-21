import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useTheme } from '@/context/ThemeContext'
import { useView } from '@/context/ViewContext'
import { useCodeRun } from '@/context/CodeRunContext'
import { useQuota } from '@/context/QuotaContext'
import { DARK, LIGHT } from '@/components/palette'
import { FileExplorer } from '@/components/code/FileExplorer'
import { CodeEditor } from '@/components/code/CodeEditor'
import { NotebookView } from '@/components/code/NotebookView'
import { JobStatusBadge } from '@/components/JobStatusBadge'
import { JobOutputs } from '@/components/JobOutputs'
import { ProgressBar } from '@/components/ProgressBar'
import { IcSave, IcPlay, IcDownload } from '@/components/icons'
import { formatDuration } from '@/lib/format'
import {
  wsListFiles, wsReadFile, wsWriteFile, wsDeleteFile, wsUpload, wsRun, wsDownload,
} from '@/lib/workspaceApi'

const isScript = (name: string | null) => !!name && /\.(py|ipynb)$/i.test(name)
const isNotebook = (name: string | null) => !!name && /\.ipynb$/i.test(name)

// Section "Code" : IDE facon Jupyter. Repertoire persistant (code + datasets),
// editeur avec coloration, notebooks, execution dans le bac a sable et sortie en direct.
export function CodeWorkspace() {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const navigate = useNavigate()
  const { setSection } = useView()
  const { refresh: refreshQuota } = useQuota()

  // L'etat de l'editeur et de l'execution vit dans CodeRunContext : il survit
  // aux changements de page (le suivi temps reel aussi, via le socket du contexte).
  const {
    selected, setSelected, content, setContent, binary, setBinary,
    dirty, setDirty, runJob, setRunJob,
  } = useCodeRun()

  const [files, setFiles] = useState<string[]>([])
  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [opening, setOpening] = useState(false)
  const [, setTick] = useState(0)
  const outputRef = useRef<HTMLDivElement>(null)
  // Cache du contenu des fichiers : ouvrir un fichier deja visite est instantane
  // (le contenu affiche est rafraichi en arriere-plan).
  const cacheRef = useRef(new Map<string, { content: string; binary: boolean }>())
  const selectedRef = useRef<string | null>(selected)
  selectedRef.current = selected

  const refresh = () => {
    setLoading(true)
    wsListFiles().then(setFiles).catch(() => setError('Chargement impossible')).finally(() => setLoading(false))
  }
  useEffect(() => { refresh() }, [])

  // Chronometre du panneau d'execution : la duree avance en direct.
  const runActive = !!runJob && !['succeeded', 'failed', 'canceled'].includes(runJob.status)
  useEffect(() => {
    if (!runActive) return
    const t = setInterval(() => setTick((n) => n + 1), 1000)
    return () => clearInterval(t)
  }, [runActive])

  const open = async (path: string) => {
    setError(null)
    // Affichage immediat : selection tout de suite, cache si disponible.
    setSelected(path)
    setDirty(false)
    const cached = cacheRef.current.get(path)
    if (cached) {
      setBinary(cached.binary)
      setContent(cached.content)
    } else {
      setOpening(true)
      setBinary(false)
      setContent('')
    }
    try {
      const data = await wsReadFile(path)
      cacheRef.current.set(path, { content: data.content || '', binary: data.binary })
      // Ne pas ecraser l'editeur si l'utilisateur a change de fichier entre-temps.
      if (selectedRef.current === path) {
        setBinary(data.binary)
        setContent(data.content || '')
      }
    } catch {
      setError('Lecture du fichier impossible')
    } finally {
      setOpening(false)
    }
  }

  const saveText = async (path: string, text: string) => {
    setSaving(true)
    try {
      await wsWriteFile(path, text)
      cacheRef.current.set(path, { content: text, binary: false })
      setDirty(false)
      if (!files.includes(path)) refresh()
    } catch (e: any) {
      setError(e.response?.data?.message || 'Enregistrement impossible')
    } finally {
      setSaving(false)
    }
  }

  const createFile = async (name: string) => {
    try {
      await wsWriteFile(name, '')
      refresh()
      open(name)
    } catch (e: any) {
      setError(e.response?.data?.message || 'Création impossible')
    }
  }

  const upload = async (list: File[], subdir?: string) => {
    try {
      await wsUpload(list, subdir)
      refresh()
    } catch (e: any) {
      setError(e.response?.data?.message || 'Téléversement impossible')
    }
  }

  const removeMany = async (paths: string[]) => {
    try {
      await Promise.all(paths.map((path) => wsDeleteFile(path)))
      if (selected && paths.includes(selected)) { setSelected(null); setContent(''); setBinary(false) }
      refresh()
    } catch {
      setError('Suppression impossible')
      refresh()
    }
  }

  const remove = async (path: string) => {
    try {
      await wsDeleteFile(path)
      cacheRef.current.delete(path)
      if (selected === path) { setSelected(null); setContent(''); setBinary(false) }
      refresh()
    } catch {
      setError('Suppression impossible')
    }
  }

  // `freshText` : contenu a enregistrer AVANT l'execution (editeur ou notebook),
  // pour que toute modification faite dans l'interface soit prise en compte.
  const run = async (entrypoint: string, freshText?: string) => {
    setError(null)
    setRunning(true)
    // On efface le resultat precedent tout de suite : pas d'ancienne sortie affichee.
    setRunJob(null)
    try {
      if (freshText != null) {
        await wsWriteFile(entrypoint, freshText)
        cacheRef.current.set(entrypoint, { content: freshText, binary: false })
        if (selected === entrypoint) { setContent(freshText); setDirty(false) }
      } else if (dirty && selected && !binary) {
        await wsWriteFile(selected, content)
        setDirty(false)
      }
      const job = await wsRun(entrypoint)
      setRunJob(job)
      refreshQuota()
      // Defilement fluide jusqu'au panneau d'execution pour suivre le deroulement.
      setTimeout(() => {
        outputRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
      }, 120)
    } catch (e: any) {
      setError(e.response?.data?.message || 'Exécution impossible')
    } finally {
      setRunning(false)
    }
  }

  const toolBtn = { display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 12px', borderRadius: 8, border: `1px solid ${c.border}`, background: c.card, color: c.textPrimary, cursor: 'pointer', fontSize: 13 } as const

  const editorArea = () => {
    if (opening && selected && !cacheRef.current.get(selected)) {
      return <div style={{ color: c.textMuted, fontSize: 13, padding: 40, textAlign: 'center' }}>Ouverture de {selected}...</div>
    }
    if (!selected) {
      return <div style={{ color: c.textMuted, fontSize: 14, padding: 40, textAlign: 'center' }}>Sélectionnez un fichier à gauche, ou créez-en un pour commencer.</div>
    }
    if (binary) {
      return (
        <div style={{ padding: 24 }}>
          <p style={{ color: c.textPrimary, fontSize: 14, marginBottom: 12 }}>Fichier binaire (non éditable) : <strong>{selected}</strong></p>
          <button className="cd-btn" style={{ ...toolBtn, background: c.sidebar }} onClick={() => wsDownload(selected)}><IcDownload size={15} /> Télécharger</button>
        </div>
      )
    }
    if (isNotebook(selected)) {
      return (
        <NotebookView
          filename={selected}
          initialText={content}
          saving={saving}
          running={running}
          onSave={(text) => saveText(selected, text)}
          onRun={(text) => run(selected, text)}
        />
      )
    }
    return (
      <div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 12, alignItems: 'center' }}>
          <span style={{ color: c.textPrimary, fontSize: 13, fontWeight: 600, flex: 1 }}>{selected}{dirty ? ' *' : ''}</span>
          <button className="cd-btn cd-btn-pop" style={toolBtn} onClick={() => saveText(selected, content)} disabled={saving}><IcSave size={15} /> {saving ? '...' : 'Enregistrer'}</button>
          <button className="cd-btn" style={toolBtn} onClick={() => wsDownload(selected)}><IcDownload size={15} /> Télécharger</button>
          {isScript(selected) && (
            <button className="cd-btn cd-btn-pop" style={{ ...toolBtn, background: 'linear-gradient(115deg, #2e2e2e 10%, #014753 90%)', color: '#fff', border: 'none' }} onClick={() => run(selected)} disabled={running}>
              <IcPlay size={15} /> {running ? 'Lancement...' : 'Exécuter'}
            </button>
          )}
        </div>
        <CodeEditor filename={selected} value={content} onChange={(v) => { setContent(v); setDirty(true) }} minHeight={340} />
      </div>
    )
  }

  return (
    <div className="cd-page">
      <button
        className="cd-btn cd-anim-left"
        onClick={() => setSection('home')}
        style={{ display: 'inline-flex', alignItems: 'center', gap: 6, background: 'none', border: `1px solid ${c.border}`, color: c.textPrimary, borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13, marginBottom: 12 }}
      >
        &larr; Accueil
      </button>
      <h1 className="cd-anim-left" style={{ color: c.textPrimary, fontSize: 22, fontWeight: 700, margin: '0 0 6px' }}>Code</h1>
      <p className="cd-anim-left cd-d1" style={{ color: c.textMuted, fontSize: 13, margin: '0 0 18px' }}>
        Votre espace de travail persistant : éditez du code, des notebooks (.ipynb) et vos datasets, puis exécutez sur le GPU.
      </p>

      {error && <p style={{ color: '#e5615e', fontSize: 13, marginBottom: 12 }}>{error}</p>}

      <div className="grid grid-cols-1 lg:grid-cols-[260px_minmax(0,1fr)] gap-4">
        <div className="cd-anim-left">
          <FileExplorer
            files={files}
            selected={selected}
            loading={loading}
            onSelect={open}
            onDelete={remove}
            onDeleteMany={removeMany}
            onNew={createFile}
            onUpload={upload}
            onRefresh={refresh}
          />
        </div>

        <div className="cd-anim-right" style={{ background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 12, padding: 16, minHeight: 420 }}>
          {editorArea()}
        </div>
      </div>

      {/* Panneau de sortie du dernier job lance */}
      {runJob && (
        <div ref={outputRef} className="cd-anim-up" style={{ marginTop: 18, scrollMarginTop: 16, background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 12, padding: 18 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 12 }}>
            <strong style={{ color: c.textPrimary, fontSize: 14 }}>Exécution</strong>
            <JobStatusBadge status={runJob.status} />
            {runJob.started_at && (
              <span style={{ color: c.textMuted, fontSize: 12 }}>
                {formatDuration(runJob.started_at, runJob.finished_at)}
              </span>
            )}
            <div style={{ flex: 1 }} />
            <button className="cd-btn" style={{ ...toolBtn, background: c.card }} onClick={() => navigate(`/jobs/${runJob.id}`)}>Voir le détail</button>
          </div>
          <ProgressBar value={runJob.progress} />
          {runJob.result?.stdout != null && (
            <div style={{ marginTop: 12 }}>
              <div style={{ color: c.textMuted, fontSize: 12, marginBottom: 6 }}>Sortie</div>
              <pre style={{ background: c.card, border: `1px solid ${c.border}`, borderRadius: 8, padding: 12, fontSize: 13, color: c.textPrimary, whiteSpace: 'pre-wrap', overflowX: 'auto', maxHeight: 300 }}>{runJob.result.stdout || '(vide)'}</pre>
            </div>
          )}
          {runJob.result?.stderr ? (
            <pre style={{ marginTop: 8, background: c.card, border: '1px solid #e5615e', borderRadius: 8, padding: 12, fontSize: 12, color: '#e5615e', whiteSpace: 'pre-wrap', overflowX: 'auto', maxHeight: 200 }}>{runJob.result.stderr}</pre>
          ) : null}
          <JobOutputs job={runJob} />
        </div>
      )}
    </div>
  )
}
