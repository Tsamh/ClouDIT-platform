import { createContext, useContext, useState } from 'react'
import type { ReactNode } from 'react'

// Section active du tableau de bord. La sidebar change cette valeur ; la page Home
// n'affiche que la section correspondante (une seule a la fois).
export type Section = 'new' | 'dashboard' | 'executions' | 'gpu'

interface ViewContextValue {
  section: Section
  setSection: (s: Section) => void
}

const ViewContext = createContext<ViewContextValue>({ section: 'new', setSection: () => {} })

export function ViewProvider({ children }: { children: ReactNode }) {
  // Section par defaut : "Nouveau calcul" (l'action principale de la plateforme).
  const [section, setSection] = useState<Section>('new')
  return <ViewContext.Provider value={{ section, setSection }}>{children}</ViewContext.Provider>
}

export const useView = () => useContext(ViewContext)
