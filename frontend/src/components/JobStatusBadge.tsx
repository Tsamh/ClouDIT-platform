// Pastille de statut coloree (couleurs stables, lisibles en clair comme en sombre).
const STATUS: Record<string, { bg: string; fg: string; label: string }> = {
  queued: { bg: 'rgba(148,163,184,0.18)', fg: '#94a3b8', label: 'En file' },
  scheduled: { bg: 'rgba(155,123,230,0.18)', fg: '#9b7be6', label: 'Planifie' },
  running: { bg: 'rgba(79,140,255,0.18)', fg: '#4f8cff', label: 'En cours' },
  succeeded: { bg: 'rgba(53,194,138,0.18)', fg: '#35c28a', label: 'Termine' },
  failed: { bg: 'rgba(229,97,94,0.18)', fg: '#e5615e', label: 'Echec' },
  canceled: { bg: 'rgba(224,162,59,0.18)', fg: '#e0a23b', label: 'Annule' },
}

export function JobStatusBadge({ status }: { status: string }) {
  const s = STATUS[status] ?? { bg: 'rgba(136,136,136,0.2)', fg: '#888', label: status }
  return (
    <span style={{ background: s.bg, color: s.fg, fontSize: 12, fontWeight: 600, borderRadius: 999, padding: '2px 10px' }}>
      {s.label}
    </span>
  )
}
