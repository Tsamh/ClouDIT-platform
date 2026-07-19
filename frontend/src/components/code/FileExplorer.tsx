import { useMemo, useRef, useState } from 'react'
import { useTheme } from '@/context/ThemeContext'
import { DARK, LIGHT } from '@/components/palette'
import { IcFile, IcTrash, IcFilePlus, IcUpload, IcRefresh, IcChevron } from '@/components/icons'

// Explorateur de l'espace de travail : arborescence avec DOSSIERS (creation,
// televersement dans un dossier, suppression recursive), fichiers, glisser-deposer.
// Les fichiers ".keep" servent uniquement a materialiser les dossiers vides.

interface DirNode {
  name: string
  path: string
  dirs: DirNode[]
  files: { name: string; path: string }[]
}

function buildTree(paths: string[]): DirNode {
  const root: DirNode = { name: '', path: '', dirs: [], files: [] }
  for (const p of [...paths].sort()) {
    const segments = p.split('/')
    let node = root
    for (let i = 0; i < segments.length - 1; i++) {
      const dirPath = segments.slice(0, i + 1).join('/')
      let child = node.dirs.find((d) => d.path === dirPath)
      if (!child) {
        child = { name: segments[i], path: dirPath, dirs: [], files: [] }
        node.dirs.push(child)
      }
      node = child
    }
    const fileName = segments[segments.length - 1]
    if (fileName !== '.keep') node.files.push({ name: fileName, path: p })
  }
  return root
}

export function FileExplorer({
  files,
  selected,
  loading,
  onSelect,
  onDelete,
  onDeleteMany,
  onNew,
  onUpload,
  onRefresh,
}: {
  files: string[]
  selected: string | null
  loading: boolean
  onSelect: (path: string) => void
  onDelete: (path: string) => void
  onDeleteMany: (paths: string[]) => void
  onNew: (name: string) => void
  onUpload: (files: File[], subdir?: string) => void
  onRefresh: () => void
}) {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const inputRef = useRef<HTMLInputElement>(null)
  const [drag, setDrag] = useState(false)
  const [creating, setCreating] = useState<null | 'file' | 'dir'>(null)
  const [newName, setNewName] = useState('')
  const [currentDir, setCurrentDir] = useState('')
  const [openDirs, setOpenDirs] = useState<Set<string>>(new Set())

  const tree = useMemo(() => buildTree(files), [files])

  const toggleDir = (path: string) => {
    setOpenDirs((prev) => {
      const next = new Set(prev)
      if (next.has(path)) { next.delete(path); if (currentDir === path || currentDir.startsWith(path + '/')) setCurrentDir('') }
      else { next.add(path); setCurrentDir(path) }
      return next
    })
  }

  const submitNew = () => {
    const name = newName.trim().replace(/^\/+|\/+$/g, '')
    if (name) {
      const full = currentDir ? `${currentDir}/${name}` : name
      onNew(creating === 'dir' ? `${full}/.keep` : full)
    }
    setNewName('')
    setCreating(null)
  }

  const removeDir = (path: string) => {
    const inside = files.filter((f) => f === path || f.startsWith(path + '/'))
    if (inside.length === 0) return
    if (!window.confirm(`Supprimer le dossier « ${path} » et son contenu (${inside.filter((f) => !f.endsWith('/.keep')).length} fichier(s)) ?`)) return
    onDeleteMany(inside)
    if (currentDir === path || currentDir.startsWith(path + '/')) setCurrentDir('')
  }

  const iconBtn = { display: 'inline-flex', alignItems: 'center', justifyContent: 'center', width: 30, height: 30, borderRadius: 7, border: `1px solid ${c.border}`, background: c.card, color: c.textMuted, cursor: 'pointer' } as const

  const renderDir = (node: DirNode, depth: number): JSX.Element[] => {
    const rows: JSX.Element[] = []
    for (const dir of node.dirs) {
      const open = openDirs.has(dir.path)
      rows.push(
        <div
          key={`d:${dir.path}`}
          className="cd-file"
          onClick={() => toggleDir(dir.path)}
          style={{
            display: 'flex', alignItems: 'center', gap: 6, padding: '7px 9px', paddingLeft: 9 + depth * 14,
            borderRadius: 7, cursor: 'pointer', fontSize: 13, fontWeight: 600,
            color: currentDir === dir.path ? c.accent : c.textPrimary,
          }}
        >
          <span style={{ display: 'inline-flex', transform: open ? 'rotate(180deg)' : 'rotate(90deg)', transition: 'transform 0.15s ease' }}>
            <IcChevron size={13} />
          </span>
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" /></svg>
          <span style={{ flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{dir.name}</span>
          <button
            title="Supprimer le dossier"
            onClick={(e) => { e.stopPropagation(); removeDir(dir.path) }}
            style={{ background: 'none', border: 'none', color: c.textFaint, cursor: 'pointer', display: 'inline-flex', padding: 2 }}
            onMouseEnter={(e) => { e.currentTarget.style.color = '#e5615e' }}
            onMouseLeave={(e) => { e.currentTarget.style.color = c.textFaint }}
          >
            <IcTrash size={13} />
          </button>
        </div>
      )
      if (open) rows.push(...renderDir(dir, depth + 1))
    }
    for (const f of node.files) {
      rows.push(
        <div
          key={`f:${f.path}`}
          className="cd-file"
          onClick={() => onSelect(f.path)}
          style={{
            display: 'flex', alignItems: 'center', gap: 8, padding: '7px 9px', paddingLeft: 9 + depth * 14 + (depth > 0 ? 14 : 0),
            borderRadius: 7, cursor: 'pointer',
            background: selected === f.path ? c.activeItem : undefined,
            color: selected === f.path ? c.textPrimary : c.textMuted, fontSize: 13,
          }}
        >
          <IcFile size={14} />
          <span style={{ flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{f.name}</span>
          <button
            title="Supprimer"
            onClick={(e) => { e.stopPropagation(); onDelete(f.path) }}
            style={{ background: 'none', border: 'none', color: c.textFaint, cursor: 'pointer', display: 'inline-flex', padding: 2 }}
            onMouseEnter={(e) => { e.currentTarget.style.color = '#e5615e' }}
            onMouseLeave={(e) => { e.currentTarget.style.color = c.textFaint }}
          >
            <IcTrash size={13} />
          </button>
        </div>
      )
    }
    return rows
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', minHeight: 420, background: c.sidebar, border: `1px solid ${c.border}`, borderRadius: 12, overflow: 'hidden' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '10px 12px', borderBottom: `1px solid ${c.border}` }}>
        <span
          onClick={() => setCurrentDir('')}
          title="Revenir a la racine"
          style={{ color: c.textPrimary, fontSize: 13, fontWeight: 600, flex: 1, cursor: 'pointer', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}
        >
          Fichiers{currentDir ? ` / ${currentDir}` : ''}
        </span>
        <button className="cd-btn" style={iconBtn} title={`Nouveau fichier${currentDir ? ` dans ${currentDir}` : ''}`} onClick={() => { setCreating((v) => (v === 'file' ? null : 'file')); setNewName('') }}><IcFilePlus size={15} /></button>
        <button className="cd-btn" style={iconBtn} title={`Nouveau dossier${currentDir ? ` dans ${currentDir}` : ''}`} onClick={() => { setCreating((v) => (v === 'dir' ? null : 'dir')); setNewName('') }}>
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" /><line x1="12" y1="10" x2="12" y2="16" /><line x1="9" y1="13" x2="15" y2="13" /></svg>
        </button>
        <button className="cd-btn" style={iconBtn} title={`Téléverser${currentDir ? ` dans ${currentDir}` : ''}`} onClick={() => inputRef.current?.click()}><IcUpload size={15} /></button>
        <button className="cd-btn" style={iconBtn} title="Rafraîchir" onClick={onRefresh}><IcRefresh size={15} /></button>
        <input ref={inputRef} type="file" multiple style={{ display: 'none' }} onChange={(e) => { if (e.target.files) onUpload(Array.from(e.target.files), currentDir || undefined); e.currentTarget.value = '' }} />
      </div>

      {creating && (
        <div style={{ display: 'flex', gap: 6, padding: '8px 10px', borderBottom: `1px solid ${c.border}` }}>
          <input
            autoFocus
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') submitNew(); if (e.key === 'Escape') setCreating(null) }}
            placeholder={creating === 'dir' ? `nom du dossier${currentDir ? ` (dans ${currentDir})` : ''}` : `ex: main.py, notebook.ipynb${currentDir ? ` (dans ${currentDir})` : ''}`}
            style={{ flex: 1, padding: '6px 9px', borderRadius: 7, border: `1px solid ${c.border}`, background: c.bg, color: c.textPrimary, fontSize: 12 }}
          />
          <button className="cd-btn" style={{ ...iconBtn, width: 'auto', padding: '0 10px', color: c.textPrimary }} onClick={submitNew}>OK</button>
        </div>
      )}

      <div
        onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
        onDragLeave={(e) => { e.preventDefault(); setDrag(false) }}
        onDrop={(e) => { e.preventDefault(); setDrag(false); if (e.dataTransfer.files) onUpload(Array.from(e.dataTransfer.files), currentDir || undefined) }}
        style={{ flex: 1, overflowY: 'auto', padding: 6, background: drag ? c.hoverBg : 'transparent', transition: 'background 0.15s ease' }}
      >
        {loading && <p style={{ color: c.textMuted, fontSize: 12, padding: 8 }}>Chargement...</p>}
        {!loading && files.length === 0 && (
          <p style={{ color: c.textMuted, fontSize: 12, padding: 10, lineHeight: 1.5 }}>
            Aucun fichier. Créez un fichier ou un dossier, ou glissez vos fichiers (code, datasets...) ici.
          </p>
        )}
        {renderDir(tree, 0)}
      </div>
    </div>
  )
}
