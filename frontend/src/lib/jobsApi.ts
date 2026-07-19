import api from '@/lib/api'
import type { Quota } from '@/lib/types'

// Acces aux operations sur les executions (quota, suppression).

export const getQuota = () => api.get<Quota>('/jobs/quota').then((r) => r.data)

export const deleteJobs = (ids: string[]) =>
  api.post('/jobs/delete', { ids }).then((r) => r.data as { deleted: string[] })

export const getJobOutputs = (jobId: string) =>
  api.get<string[]>(`/jobs/${jobId}/outputs`).then((r) => r.data)

export const fetchJobOutputText = (jobId: string, name: string) =>
  api
    .get(`/jobs/${jobId}/outputs/${name}`, { params: { raw: 1 }, responseType: 'text', transformResponse: [(d) => d] })
    .then((r) => r.data as string)

export const downloadJobOutput = async (jobId: string, name: string) => {
  const res = await api.get(`/jobs/${jobId}/outputs/${name}`, { responseType: 'blob' })
  const url = URL.createObjectURL(res.data as Blob)
  const a = document.createElement('a')
  a.href = url
  a.download = name.split('/').pop() || 'fichier'
  document.body.appendChild(a)
  a.click()
  a.remove()
  URL.revokeObjectURL(url)
}
