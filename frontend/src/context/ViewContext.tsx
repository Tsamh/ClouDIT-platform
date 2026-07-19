import { createContext, useContext, useState } from 'react'
import type { ReactNode } from 'react'

<<<<<<< HEAD
// Section active. La sidebar change cette valeur ; le tableau de bord n'affiche
// que la section correspondante (une seule a la fois).
export type Section = 'new' | 'code' | 'dashboard' | 'executions' | 'gpu'
=======
// Section active du tableau de bord. La sidebar change cette valeur ; la page Home
// n'affiche que la section correspondante (une seule a la fois).
export type Section = 'new' | 'dashboard' | 'executions' | 'gpu'
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

interface ViewContextValue {
  section: Section
  setSection: (s: Section) => void
}

const ViewContext = createContext<ViewContextValue>({ section: 'new', setSection: () => {} })

export function ViewProvider({ children }: { children: ReactNode }) {
<<<<<<< HEAD
=======
  // Section par defaut : "Nouveau calcul" (l'action principale de la plateforme).
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
  const [section, setSection] = useState<Section>('new')
  return <ViewContext.Provider value={{ section, setSection }}>{children}</ViewContext.Provider>
}

export const useView = () => useContext(ViewContext)
