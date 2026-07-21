import Editor from 'react-simple-code-editor'
import Prism from 'prismjs'
import 'prismjs/components/prism-python'
import 'prismjs/components/prism-json'
import 'prismjs/components/prism-markdown'
import 'prismjs/components/prism-bash'
import 'prismjs/themes/prism-tomorrow.css'

// Éditeur de code avec coloration syntaxique (Prism), léger et sans CDN.
// L'éditeur superpose un textarea transparent à un calque colorisé : pour que la
// frappe reste parfaitement alignée (pas de texte invisible ni de caractères
// décalés), les deux couches doivent avoir des métriques STRICTEMENT identiques.
// D'où : police sans ligatures, tokens sans gras/italique (voir .cd-editor dans
// index.css) et désactivation de l'autocorrection/du correcteur orthographique.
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

  if (readOnly || !onChange) {
    return (
      <pre
        className={`cd-editor language-${lang}`}
        style={{ ...shell, color: '#f8f8f2', margin: 0, padding: 12, minHeight, whiteSpace: 'pre-wrap', overflowX: 'auto' }}
        dangerouslySetInnerHTML={{ __html: highlight(value || '') }}
      />
    )
  }

  return (
    <div style={shell} className="cd-editor">
      <Editor
        value={value}
        onValueChange={onChange}
        highlight={highlight}
        padding={12}
        textareaClassName="cd-editor-layer"
        preClassName="cd-editor-layer"
        spellCheck={false}
        autoCapitalize="off"
        style={{ background: '#1e1e2a', color: '#f8f8f2', minHeight }}
      />
    </div>
  )
}
