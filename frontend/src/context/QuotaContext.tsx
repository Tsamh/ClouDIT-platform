import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { useAuth } from '@/context/AuthContext'
import { createSocket } from '@/lib/socket'
import { getQuota } from '@/lib/jobsApi'
import type { Job, Quota } from '@/lib/types'

// Quota d'executions (fenetre glissante 24h) partage dans toute l'application :
// la sidebar affiche la barre, les pages qui soumettent rafraichissent.
interface QuotaContextValue {
  quota: Quota | null
  refresh: () => void
}

const QuotaContext = createContext<QuotaContextValue>({ quota: null, refresh: () => {} })

export function QuotaProvider({ children }: { children: ReactNode }) {
  const { token, user } = useAuth()
  const [quota, setQuota] = useState<Quota | null>(null)

  const refresh = useCallback(() => {
    if (!token) return
    getQuota().then(setQuota).catch(() => {})
  }, [token])

  // Chargement initial + rafraichissement periodique (le quota se libere avec le temps).
  useEffect(() => {
    if (!token) { setQuota(null); return }
    refresh()
    const interval = setInterval(refresh, 30000)
    return () => clearInterval(interval)
  }, [token, refresh])

  // Une nouvelle execution de CET utilisateur vient d'etre mise en file -> maj immediate.
  useEffect(() => {
    if (!token) return
    const socket = createSocket(token)
    socket.on('job:update', (event: { job?: Job }) => {
      const j = event.job
      if (j && j.status === 'queued' && (!user || j.owner_id === user.id)) refresh()
    })
    return () => { socket.disconnect() }
  }, [token, user, refresh])

  return <QuotaContext.Provider value={{ quota, refresh }}>{children}</QuotaContext.Provider>
}

export const useQuota = () => useContext(QuotaContext)
