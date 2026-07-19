import api from '@/lib/api'
import type { AdminDefaults, AdminUser, RunningJob, UserLimits } from '@/lib/types'

// API d'administration (role admin requis cote serveur).

export const adminListUsers = (q = '') =>
  api.get<AdminUser[]>('/admin/users', { params: { q } }).then((r) => r.data)

export const adminSetUserLimits = (userId: string, limits: UserLimits) =>
  api.put(`/admin/users/${userId}/limits`, limits).then((r) => r.data)

export const adminSetAllLimits = (limits: UserLimits) =>
  api.put('/admin/limits/all', limits).then((r) => r.data)

export const adminResetLimits = () => api.post('/admin/limits/reset').then((r) => r.data)

export const adminRunning = () => api.get<RunningJob[]>('/admin/executions').then((r) => r.data)

export const adminDefaults = () => api.get<AdminDefaults>('/admin/defaults').then((r) => r.data)
