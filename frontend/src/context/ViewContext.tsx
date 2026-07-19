import { createContext, useContext, useState } from 'react'
import type { ReactNode } from 'react'

// Section active. La sidebar change cette valeur ; le tableau de bord n'affiche
// que la section correspondante (une seule a la fois).
export type Section = 'home' | 'new' | 'code' | 'dashboard' | 'executions' | 'gpu' | 'admin'

interface ViewContextValue {
  section: Section
  setSection: (s: Section) => void
}

const ViewContext = createContext<ViewContextValue>({ section: 'new', setSection: () => {} })

export function ViewProvider({ children }: { children: ReactNode }) {
  const [section, setSection] = useState<Section>('new')
  return <ViewContext.Provider value={{ section, setSection }}>{children}</ViewContext.Provider>
}

export const useView = () => useContext(ViewContext)
