import { createContext, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { useAuth } from '@/context/AuthContext'

// Section active. La sidebar change cette valeur ; le tableau de bord n'affiche
// que la section correspondante (une seule a la fois).
export type Section = 'home' | 'new' | 'code' | 'dashboard' | 'executions' | 'gpu' | 'admin'

interface ViewContextValue {
  section: Section
  setSection: (s: Section) => void
}

const ViewContext = createContext<ViewContextValue>({ section: 'home', setSection: () => {} })

export function ViewProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth()
  const [section, setSection] = useState<Section>('home')

  // Securite : a chaque changement d'utilisateur (connexion / deconnexion), on
  // revient a l'accueil. Aucune section du compte precedent (ex: Administration)
  // ne peut apparaitre, meme un instant, pour le nouvel utilisateur.
  useEffect(() => {
    setSection('home')
  }, [user?.id])

  return <ViewContext.Provider value={{ section, setSection }}>{children}</ViewContext.Provider>
}

export const useView = () => useContext(ViewContext)
