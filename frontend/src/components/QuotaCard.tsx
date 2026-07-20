import { useTheme } from '@/context/ThemeContext'
import { useQuota } from '@/context/QuotaContext'
import { DARK, LIGHT } from '@/components/palette'

// Carte du quota d'exécutions (fenêtre glissante de 24 h) : utilisée dans la
// sidebar ET dans le tableau de bord.
export function QuotaCard() {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const { quota } = useQuota()
  if (!quota) return null

  const ratio = quota.used / Math.max(1, quota.limit)
  return (
    <div style={{ padding: '12px 14px', background: c.card, borderRadius: 12, border: `1px solid ${c.border}` }}>
      <div style={{ display: 'flex', alignItems: 'baseline', marginBottom: 7 }}>
        <span style={{ color: c.textPrimary, fontWeight: 700, fontSize: 12, flex: 1 }}>Exécutions (24h)</span>
        <span style={{ color: quota.remaining === 0 ? '#e5615e' : c.textMuted, fontSize: 12, fontWeight: 600 }}>
          {quota.used}/{quota.limit}
        </span>
      </div>
      <div style={{ height: 6, borderRadius: 4, background: c.progressTrack, overflow: 'hidden' }}>
        <div
          style={{
            height: '100%',
            width: `${Math.min(100, ratio * 100)}%`,
            borderRadius: 4,
            transition: 'width 0.4s ease, background 0.3s ease',
            background:
              quota.remaining === 0
                ? '#e5615e'
                : ratio >= 0.75
                  ? '#f59e0b'
                  : 'linear-gradient(90deg, #014753, #4eb8cc)',
          }}
        />
      </div>
      {quota.remaining === 0 && quota.retry_at && (
        <p style={{ color: '#e5615e', fontSize: 11, margin: '7px 0 0', lineHeight: 1.4 }}>
          Limite atteinte. Réessayez vers{' '}
          {new Date(quota.retry_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}.
        </p>
      )}
    </div>
  )
}
