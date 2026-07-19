import Editor from 'react-simple-code-editor'
import Prism from 'prismjs'
import 'prismjs/components/prism-python'
import 'prismjs/components/prism-json'
import 'prismjs/components/prism-markdown'
import 'prismjs/components/prism-bash'
import 'prismjs/themes/prism-tomorrow.css'

// Editeur de code avec coloration syntaxique (Prism). Leger, sans web worker ni CDN.
function grammarFor(name: string): { grammar: Prism.Grammar; lang: string } {
  if (/\.py$/i.test(name)) return { grammar: Prism.languages.python, lang: 'python' }
  if (/\.(json|ipynb)$/i.test(name)) return { grammar: Prism.languages.json, lang: 'json' }
  if (/\.(md|markdown)$/i.test(name)) return { grammar: Prism.languages.markdown, lang: 'markdown' }
  if (/\.(sh|bash)$/i.test(name)) return { grammar: Prism.languages.bash, lang: 'bash' }
  return { grammar: Prism.languages.python, lang: 'python' }
}

export function CodeEditor({
  value,
  onChange,
  filename,
  minHeight = 320,
  readOnly = false,
}: {
  value: string
  onChange?: (v: string) => void
  filename: string
  minHeight?: number
  readOnly?: boolean
}) {
  const { grammar, lang } = grammarFor(filename)
  const highlight = (code: string) => Prism.highlight(code, grammar || Prism.languages.python, lang)

  const shell = { borderRadius: 8, overflow: 'hidden', border: '1px solid #2a2d38', background: '#1e1e2a' } as const
  const font = { fontFamily: 'ui-monospace, "Fira Code", "Cascadia Code", monospace', fontSize: 13 } as const

  if (readOnly || !onChange) {
    return (
      <pre
        className={`language-${lang}`}
        style={{ ...shell, ...font, color: '#f8f8f2', margin: 0, padding: 12, minHeight, whiteSpace: 'pre-wrap', overflowX: 'auto' }}
        dangerouslySetInnerHTML={{ __html: highlight(value || '') }}
      />
    )
  }

  return (
    <div style={shell}>
      <Editor
        value={value}
        onValueChange={onChange}
        highlight={highlight}
        padding={12}
        style={{ ...font, background: '#1e1e2a', color: '#f8f8f2', minHeight }}
      />
    </div>
  )
}
