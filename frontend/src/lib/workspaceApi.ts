import api from '@/lib/api'
import type { Job } from '@/lib/types'

// Acces a l'espace de travail persistant (/api/workspace). Toutes les requetes sont
// authentifiees (jeton ajoute par le client axios) et scopees a l'utilisateur cote serveur.

export interface FileContent {
  path: string
  content: string | null
  binary: boolean
  size: number
}

export const wsListFiles = () => api.get<string[]>('/workspace/files').then((r) => r.data)

export const wsReadFile = (path: string) =>
  api.get('/workspace/file', { params: { path } }).then((r) => r.data as FileContent)

export const wsWriteFile = (path: string, content: string) =>
  api.put('/workspace/file', { path, content }).then((r) => r.data as { path: string })

export const wsDeleteFile = (path: string) =>
  api.delete('/workspace/file', { params: { path } }).then((r) => r.data)

export const wsUpload = (files: File[], subdir?: string) => {
  const fd = new FormData()
  files.forEach((f) => fd.append('files', f))
  if (subdir) fd.append('path', subdir)
  return api.post('/workspace/upload', fd).then((r) => r.data as { files: string[] })
}

export const wsRun = (entrypoint: string) =>
  api.post('/workspace/run', { entrypoint }).then((r) => r.data as Job)

export const wsDownload = async (path: string) => {
  const res = await api.get('/workspace/download', { params: { path }, responseType: 'blob' })
  const url = URL.createObjectURL(res.data as Blob)
  const a = document.createElement('a')
  a.href = url
  a.download = path.split('/').pop() || 'fichier'
  document.body.appendChild(a)
  a.click()
  a.remove()
  URL.revokeObjectURL(url)
}
