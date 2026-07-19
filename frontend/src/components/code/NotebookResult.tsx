import { useTheme } from '@/context/ThemeContext'
import { DARK, LIGHT } from '@/components/palette'

// Rendu en lecture seule d'un notebook EXECUTE : chaque cellule de code est
// affichee avec ses sorties (textes, resultats, images, erreurs), comme dans Jupyter.

function outputsOf(cell: any): { type: 'text' | 'image' | 'error'; content: string }[] {
  const items: { type: 'text' | 'image' | 'error'; content: string }[] = []
  for (const o of cell.outputs || []) {
    if (o.output_type === 'stream') {
      items.push({ type: 'text', content: Array.isArray(o.text) ? o.text.join('') : (o.text || '') })
    } else if (o.output_type === 'error') {
      items.push({ type: 'error', content: (o.traceback || []).join('\n').replace(/\[[0-9;]*m/g, '') })
    } else if (o.data) {
      if (o.data['image/png']) {
        const b64 = Array.isArray(o.data['image/png']) ? o.data['image/png'].join('') : o.data['image/png']
        items.push({ type: 'image', content: `data:image/png;base64,${b64}` })
      } else if (o.data['text/html'] && o.data['text/plain']) {
        items.push({ type: 'text', content: Array.isArray(o.data['text/plain']) ? o.data['text/plain'].join('') : o.data['text/plain'] })
      } else if (o.data['text/plain']) {
        items.push({ type: 'text', content: Array.isArray(o.data['text/plain']) ? o.data['text/plain'].join('') : o.data['text/plain'] })
      }
    }
  }
  return items
}

export function NotebookResult({ notebookText }: { notebookText: string }) {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT

  let nb: any = null
  try { nb = JSON.parse(notebookText) } catch { nb = null }
  if (!nb || !Array.isArray(nb.cells)) {
    return <p style={{ color: c.textMuted, fontSize: 13 }}>Notebook exécuté illisible.</p>
  }

  let codeIndex = 0
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      {nb.cells.map((cell: any, i: number) => {
        const source = Array.isArray(cell.source) ? cell.source.join('') : (cell.source || '')
        if (cell.cell_type === 'markdown') {
          return (
            <div key={i} style={{ padding: '8px 12px', color: c.textMuted, fontSize: 13, whiteSpace: 'pre-wrap', borderLeft: `3px solid ${c.border}` }}>
              {source}
            </div>
          )
        }
        if (cell.cell_type !== 'code') return null
        codeIndex += 1
        const outs = outputsOf(cell)
        return (
          <div key={i} style={{ border: `1px solid ${c.border}`, borderRadius: 10, overflow: 'hidden' }}>
            <div style={{ padding: '6px 10px', background: c.card, borderBottom: `1px solid ${c.border}`, color: c.textMuted, fontSize: 11, fontWeight: 600 }}>
              Entrée [{cell.execution_count ?? codeIndex}]
            </div>
            <pre style={{ margin: 0, padding: 10, fontSize: 12.5, color: c.textPrimary, whiteSpace: 'pre-wrap', background: c.bg }}>{source}</pre>
            {outs.length > 0 && (
              <div style={{ borderTop: `1px dashed ${c.border}`, padding: 10, background: c.sidebar }}>
                {outs.map((o, j) =>
                  o.type === 'image' ? (
                    <img key={j} src={o.content} alt="sortie" style={{ maxWidth: '100%', borderRadius: 6, margin: '4px 0' }} />
                  ) : (
                    <pre
                      key={j}
                      style={{ margin: '4px 0', fontSize: 12, whiteSpace: 'pre-wrap', color: o.type === 'error' ? '#e5615e' : c.textPrimary }}
                    >
                      {o.content}
                    </pre>
                  )
                )}
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
