import { createContext, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { useAuth } from '@/context/AuthContext'
import { createSocket } from '@/lib/socket'
import type { Job } from '@/lib/types'

// Etat de la section Code conserve au niveau application : naviguer vers une autre
// page pendant une execution puis revenir ne fait perdre ni le fichier ouvert, ni
// son contenu, ni le suivi de l'execution en cours (le socket vit ici, pas dans la page).
interface CodeRunContextValue {
  selected: string | null
  setSelected: (v: string | null) => void
  content: string
  setContent: (v: string) => void
  binary: boolean
  setBinary: (v: boolean) => void
  dirty: boolean
  setDirty: (v: boolean) => void
  runJob: Job | null
  setRunJob: (j: Job | null) => void
}

const CodeRunContext = createContext<CodeRunContextValue>({
  selected: null, setSelected: () => {},
  content: '', setContent: () => {},
  binary: false, setBinary: () => {},
  dirty: false, setDirty: () => {},
  runJob: null, setRunJob: () => {},
})

export function CodeRunProvider({ children }: { children: ReactNode }) {
  const { token } = useAuth()
  const [selected, setSelected] = useState<string | null>(null)
  const [content, setContent] = useState('')
  const [binary, setBinary] = useState(false)
  const [dirty, setDirty] = useState(false)
  const [runJob, setRunJob] = useState<Job | null>(null)

  // Suivi temps reel du job lance depuis l'editeur, meme quand la page Code
  // n'est pas affichee : l'etat continue d'avancer en arriere-plan.
  useEffect(() => {
    if (!token) return
    const socket = createSocket(token)
    socket.on('job:update', (event: { job?: Job }) => {
      const j = event.job
      if (!j) return
      setRunJob((prev) => (prev && prev.id === j.id ? j : prev))
    })
    return () => { socket.disconnect() }
  }, [token])

  // Deconnexion : on repart de zero.
  useEffect(() => {
    if (!token) {
      setSelected(null); setContent(''); setBinary(false); setDirty(false); setRunJob(null)
    }
  }, [token])

  return (
    <CodeRunContext.Provider value={{
      selected, setSelected, content, setContent, binary, setBinary,
      dirty, setDirty, runJob, setRunJob,
    }}>
      {children}
    </CodeRunContext.Provider>
  )
}

export const useCodeRun = () => useContext(CodeRunContext)
