import { useEffect, useState } from 'react'
import { useTheme } from '@/context/ThemeContext'
import { DARK, LIGHT } from '@/components/palette'
import { CodeEditor } from '@/components/code/CodeEditor'
import { IcPlay, IcSave, IcTrash, IcPlus } from '@/components/icons'

// Vue notebook (.ipynb) facon Jupyter : cellules code/markdown editables, sorties
// affichees, ajout/suppression de cellules, enregistrement (reconstruit le JSON) et execution.
interface Cell {
  id: string
  cell_type: 'code' | 'markdown'
  source: string
  outputs?: any[]
}

const rid = () => Math.random().toString(36).slice(2, 9)

function parseNotebook(text: string): { cells: Cell[]; meta: any } {
  let nb: any = {}
  try { nb = JSON.parse(text) } catch { nb = {} }
  const raw = Array.isArray(nb.cells) ? nb.cells : []
  const cells: Cell[] = raw.map((cc: any) => ({
    id: rid(),
    cell_type: cc.cell_type === 'markdown' ? 'markdown' : 'code',
    source: Array.isArray(cc.source) ? cc.source.join('') : (cc.source || ''),
    outputs: cc.cell_type === 'markdown' ? undefined : (cc.outputs || []),
  }))
  return { cells, meta: { metadata: nb.metadata || {}, nbformat: nb.nbformat || 4, nbformat_minor: nb.nbformat_minor || 5 } }
}

function toSourceLines(src: string): string[] {
  const lines = src.split('\n')
  return lines.map((l, i) => (i < lines.length - 1 ? l + '\n' : l)).filter((l, i) => !(i === lines.length - 1 && l === ''))
}

function serializeNotebook(cells: Cell[], meta: any): string {
  const nbCells = cells.map((cc) =>
    cc.cell_type === 'code'
      ? { cell_type: 'code', metadata: {}, execution_count: null, outputs: cc.outputs || [], source: toSourceLines(cc.source) }
      : { cell_type: 'markdown', metadata: {}, source: toSourceLines(cc.source) }
  )
  return JSON.stringify(
    { cells: nbCells, metadata: meta.metadata || {}, nbformat: meta.nbformat || 4, nbformat_minor: meta.nbformat_minor || 5 },
    null,
    1
  )
}

function renderOutputs(outputs: any[]): { type: 'text' | 'image'; content: string }[] {
  const items: { type: 'text' | 'image'; content: string }[] = []
  for (const o of outputs || []) {
    if (o.output_type === 'stream') items.push({ type: 'text', content: Array.isArray(o.text) ? o.text.join('') : (o.text || '') })
    else if (o.output_type === 'error') items.push({ type: 'text', content: (o.traceback || []).join('\n') })
    else if (o.data) {
      if (o.data['image/png']) {
        const b64 = Array.isArray(o.data['image/png']) ? o.data['image/png'].join('') : o.data['image/png']
        items.push({ type: 'image', content: `data:image/png;base64,${b64}` })
      } else if (o.data['text/plain']) {
        items.push({ type: 'text', content: Array.isArray(o.data['text/plain']) ? o.data['text/plain'].join('') : o.data['text/plain'] })
      }
    }
  }
  return items
}

export function NotebookView({
  filename,
  initialText,
  saving,
  running,
  onSave,
  onRun,
}: {
  filename: string
  initialText: string
  saving: boolean
  running: boolean
  onSave: (text: string) => void
  onRun: (text: string) => void
}) {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const [cells, setCells] = useState<Cell[]>([])
  const [meta, setMeta] = useState<any>({})

  useEffect(() => {
    const p = parseNotebook(initialText)
    setCells(p.cells)
    setMeta(p.meta)
  }, [initialText, filename])

  const update = (id: string, source: string) => setCells((cs) => cs.map((x) => (x.id === id ? { ...x, source } : x)))
  const remove = (id: string) => setCells((cs) => cs.filter((x) => x.id !== id))
  const add = (type: 'code' | 'markdown') =>
    setCells((cs) => [...cs, { id: rid(), cell_type: type, source: '', outputs: type === 'code' ? [] : undefined }])
  const move = (id: string, dir: -1 | 1) =>
    setCells((cs) => {
      const i = cs.findIndex((x) => x.id === id)
      const j = i + dir
      if (i < 0 || j < 0 || j >= cs.length) return cs
      const copy = [...cs]
      ;[copy[i], copy[j]] = [copy[j], copy[i]]
      return copy
    })

  const toolBtn = { display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 12px', borderRadius: 8, border: `1px solid ${c.border}`, background: c.card, color: c.textPrimary, cursor: 'pointer', fontSize: 13 } as const

  return (
    <div>
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 14 }}>
        <button className="cd-btn" style={toolBtn} onClick={() => add('code')}><IcPlus size={15} /> Cellule code</button>
        <button className="cd-btn" style={toolBtn} onClick={() => add('markdown')}><IcPlus size={15} /> Cellule markdown</button>
        <div style={{ flex: 1 }} />
        <button className="cd-btn" style={toolBtn} onClick={() => onSave(serializeNotebook(cells, meta))} disabled={saving}>
          <IcSave size={15} /> {saving ? 'Enregistrement...' : 'Enregistrer'}
        </button>
        <button
          className="cd-btn"
          style={{ ...toolBtn, background: 'linear-gradient(115deg, #2e2e2e 10%, #014753 90%)', color: '#fff', border: 'none' }}
          onClick={() => onRun(serializeNotebook(cells, meta))}
          disabled={running}
        >
          <IcPlay size={15} /> {running ? 'Lancement...' : 'Exécuter'}
        </button>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
        {cells.map((cell, idx) => (
          <div key={cell.id} className="cd-anim-up" style={{ border: `1px solid ${c.border}`, borderRadius: 10, overflow: 'hidden', background: c.sidebar }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '6px 10px', borderBottom: `1px solid ${c.border}`, background: c.card }}>
              <span style={{ color: c.textMuted, fontSize: 11, fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                {cell.cell_type === 'code' ? `[${idx + 1}] code` : 'markdown'}
              </span>
              <div style={{ flex: 1 }} />
              <button style={{ background: 'none', border: 'none', color: c.textMuted, cursor: 'pointer', fontSize: 14 }} title="Monter" onClick={() => move(cell.id, -1)}>↑</button>
              <button style={{ background: 'none', border: 'none', color: c.textMuted, cursor: 'pointer', fontSize: 14 }} title="Descendre" onClick={() => move(cell.id, 1)}>↓</button>
              <button style={{ background: 'none', border: 'none', color: c.textMuted, cursor: 'pointer', display: 'inline-flex' }} title="Supprimer" onClick={() => remove(cell.id)}><IcTrash size={14} /></button>
            </div>
            <div style={{ padding: 10 }}>
              {cell.cell_type === 'code' ? (
                <>
                  <CodeEditor filename="cell.py" value={cell.source} onChange={(v) => update(cell.id, v)} minHeight={90} />
                  {(() => {
                    const outs = renderOutputs(cell.outputs || [])
                    if (outs.length === 0) return null
                    return (
                      <div style={{ marginTop: 8, borderLeft: `3px solid ${c.accent}`, paddingLeft: 10 }}>
                        {outs.map((o, i) =>
                          o.type === 'image'
                            ? <img key={i} src={o.content} alt="sortie" style={{ maxWidth: '100%', borderRadius: 6 }} />
                            : <pre key={i} style={{ margin: '4px 0', color: c.textPrimary, fontSize: 12, whiteSpace: 'pre-wrap' }}>{o.content}</pre>
                        )}
                      </div>
                    )
                  })()}
                </>
              ) : (
                <textarea
                  value={cell.source}
                  onChange={(e) => update(cell.id, e.target.value)}
                  placeholder="Texte markdown..."
                  style={{ width: '100%', minHeight: 70, resize: 'vertical', padding: 10, borderRadius: 8, border: `1px solid ${c.border}`, background: c.bg, color: c.textPrimary, fontSize: 13, fontFamily: 'inherit' }}
                />
              )}
            </div>
          </div>
        ))}
        {cells.length === 0 && (
          <p style={{ color: c.textMuted, fontSize: 13 }}>Notebook vide. Ajoutez une cellule ci-dessus.</p>
        )}
      </div>
    </div>
  )
}
