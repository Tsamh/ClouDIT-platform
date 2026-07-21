// Formatage des dates et durees pour l'interface.

// Date au format jour/mois/annee + heure (24h). Ex: 07/03/2026 14:05
export function formatDate(iso?: string | null): string {
  if (!iso) return '—'
  const d = new Date(iso)
  if (isNaN(d.getTime())) return '—'
  const p = (n: number) => String(n).padStart(2, '0')
  return `${p(d.getDate())}/${p(d.getMonth() + 1)}/${d.getFullYear()} ${p(d.getHours())}:${p(d.getMinutes())}`
}

// Durée d'exécution : de started_at a finished_at ; si le job tourne encore
// (pas de finished_at), on mesure le temps ecoule jusqu'a maintenant.
export function formatDuration(startedAt?: string | null, finishedAt?: string | null): string {
  if (!startedAt) return '—'
  const start = new Date(startedAt).getTime()
  if (isNaN(start)) return '—'
  const end = finishedAt ? new Date(finishedAt).getTime() : Date.now()
  let s = Math.max(0, Math.round((end - start) / 1000))
  const h = Math.floor(s / 3600)
  s -= h * 3600
  const m = Math.floor(s / 60)
  const sec = s - m * 60
  const p = (n: number) => String(n).padStart(2, '0')
  if (h) return `${h} h ${p(m)} m`
  if (m) return `${m} m ${p(sec)} s`
  return `${sec} s`
}
