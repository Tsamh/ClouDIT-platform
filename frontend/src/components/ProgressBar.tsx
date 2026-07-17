import { useTheme } from '@/context/ThemeContext'
import { DARK, LIGHT } from '@/components/palette'

// Barre de progression reutilisable (valeur en pourcentage).
export function ProgressBar({ value }: { value: number }) {
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const pct = Math.max(0, Math.min(100, Number(value) || 0))
  return (
    <div style={{ position: 'relative', height: 16, background: c.progressTrack, borderRadius: 8, overflow: 'hidden' }}>
      <div style={{ height: '100%', width: `${pct}%`, background: 'linear-gradient(90deg, #014753, #4eb8cc)', transition: 'width 0.4s ease' }} />
      <span style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 10, color: c.progressText, fontWeight: 600 }}>
        {pct.toFixed(0)}%
      </span>
    </div>
  )
}
