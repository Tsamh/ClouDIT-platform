import { useRef, useState } from 'react'
import { useTheme } from '@/context/ThemeContext'
import { DARK, LIGHT } from '@/components/palette'
import { IcFile, IcTrash, IcFilePlus, IcUpload, IcRefresh } from '@/components/icons'

// Explorateur de l'espace de travail : liste des fichiers (code + datasets),
// creation d'un fichier, televersement (bouton ou glisser-deposer), suppression.
export function FileExplorer({
  files,
  selected,
  loading,
  onSelect,
  onDelete,
  onNew,
  onUpload,
  onRefresh,
}: {
  files: string[]
  selected: string | null
  loading: boolean
  onSelect: (path: string) => void
  onDelete: (path: string) => void
  onNew: (name: string) => void
  onUpload: (files: File[]) => void
  onRefresh: () => void
}) {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const inputRef = useRef<HTMLInputElement>(null)
  const [drag, setDrag] = useState(false)
  const [creating, setCreating] = useState(false)
  const [newName, setNewName] = useState('')

  const submitNew = () => {
    const name = newName.trim()
    if (name) onNew(name)
    setNewName('')
    setCreating(false)
  }

  const iconBtn = { display: 'inline-flex', alignItems: 'center', justifyContent: 'center', width: 30, height: 30, borderRadius: 7, border: `1px solid ${c.border}`, background: c.card, color: c.textMuted, cursor: 'pointer' } as const

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', minHeight: 420, background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 12, overflow: 'hidden' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '10px 12px', borderBottom: `1px solid ${c.border}` }}>
        <span style={{ color: c.textPrimary, fontSize: 13, fontWeight: 600, flex: 1 }}>Fichiers</span>
        <button className="cd-btn" style={iconBtn} title="Nouveau fichier" onClick={() => setCreating((v) => !v)}><IcFilePlus size={15} /></button>
        <button className="cd-btn" style={iconBtn} title="Televerser" onClick={() => inputRef.current?.click()}><IcUpload size={15} /></button>
        <button className="cd-btn" style={iconBtn} title="Rafraichir" onClick={onRefresh}><IcRefresh size={15} /></button>
        <input ref={inputRef} type="file" multiple style={{ display: 'none' }} onChange={(e) => { if (e.target.files) onUpload(Array.from(e.target.files)); e.currentTarget.value = '' }} />
      </div>

      {creating && (
        <div style={{ display: 'flex', gap: 6, padding: '8px 10px', borderBottom: `1px solid ${c.border}` }}>
          <input
            autoFocus
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') submitNew(); if (e.key === 'Escape') setCreating(false) }}
            placeholder="ex: main.py, notebook.ipynb"
            style={{ flex: 1, padding: '6px 9px', borderRadius: 7, border: `1px solid ${c.border}`, background: c.bg, color: c.textPrimary, fontSize: 12 }}
          />
          <button className="cd-btn" style={{ ...iconBtn, width: 'auto', padding: '0 10px', color: c.textPrimary }} onClick={submitNew}>OK</button>
        </div>
      )}

      <div
        onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
        onDragLeave={(e) => { e.preventDefault(); setDrag(false) }}
        onDrop={(e) => { e.preventDefault(); setDrag(false); if (e.dataTransfer.files) onUpload(Array.from(e.dataTransfer.files)) }}
        style={{ flex: 1, overflowY: 'auto', padding: 6, background: drag ? c.hoverBg : 'transparent', transition: 'background 0.15s ease' }}
      >
        {loading && <p style={{ color: c.textMuted, fontSize: 12, padding: 8 }}>Chargement...</p>}
        {!loading && files.length === 0 && (
          <p style={{ color: c.textMuted, fontSize: 12, padding: 10, lineHeight: 1.5 }}>
            Aucun fichier. Creez-en un ou glissez vos fichiers (code, datasets...) ici.
          </p>
        )}
        {files.map((f) => (
          <div
            key={f}
            className="cd-row"
            onClick={() => onSelect(f)}
            style={{
              display: 'flex', alignItems: 'center', gap: 8, padding: '7px 9px', borderRadius: 7, cursor: 'pointer',
              background: selected === f ? c.activeItem : 'transparent',
              color: selected === f ? c.textPrimary : c.textMuted, fontSize: 13,
              transition: 'background 0.12s ease',
            }}
          >
            <IcFile size={14} />
            <span style={{ flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{f}</span>
            <button
              title="Supprimer"
              onClick={(e) => { e.stopPropagation(); onDelete(f) }}
              style={{ background: 'none', border: 'none', color: c.textFaint, cursor: 'pointer', display: 'inline-flex', padding: 2 }}
              onMouseEnter={(e) => { e.currentTarget.style.color = '#e5615e' }}
              onMouseLeave={(e) => { e.currentTarget.style.color = c.textFaint }}
            >
              <IcTrash size={13} />
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}
