import api from '@/lib/api'
import type { Quota } from '@/lib/types'

// Acces aux operations sur les executions (quota, suppression).

export const getQuota = () => api.get<Quota>('/jobs/quota').then((r) => r.data)

export const deleteJobs = (ids: string[]) =>
  api.post('/jobs/delete', { ids }).then((r) => r.data as { deleted: string[] })
