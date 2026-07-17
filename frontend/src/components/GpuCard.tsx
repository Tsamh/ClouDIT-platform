import { useTheme } from '@/context/ThemeContext'
import { DARK, LIGHT } from '@/components/palette'
import { ProgressBar } from '@/components/ProgressBar'
import type { GpuDevice } from '@/lib/types'

const gb = (mb: number) => (Number(mb) / 1024).toFixed(1)

// Carte d'un GPU : nom, noeud, utilisation, VRAM, temperature, capacite de calcul.
<<<<<<< HEAD
// Effet de survol (soulevement + ombre) et apparition en fondu (cd-hover / cd-anim-up).
export function GpuCard({ device, delay = 0 }: { device: GpuDevice; delay?: number }) {
=======
export function GpuCard({ device }: { device: GpuDevice }) {
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT
  const usedPct = device.total_memory_mb ? (device.used_memory_mb / device.total_memory_mb) * 100 : 0

  const row = { display: 'flex', justifyContent: 'space-between', fontSize: 13, color: c.textMuted } as const

  return (
<<<<<<< HEAD
    <div
      className="cd-hover cd-anim-up"
      style={{ animationDelay: `${delay}s`, background: c.card, border: `1px solid ${c.border}`, borderRadius: 12, padding: 16 }}
    >
=======
    <div style={{ background: c.card, border: `1px solid ${c.border}`, borderRadius: 12, padding: 16 }}>
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 10 }}>
        <strong style={{ color: c.textPrimary, fontSize: 14 }}>{device.name}</strong>
        <span style={{ color: c.textMuted, fontSize: 12 }}>#{device.index} · {device.node_id}</span>
      </div>
      <div style={{ ...row, marginBottom: 8 }}><span>Utilisation</span><span>{device.utilization_percent}%</span></div>
      <ProgressBar value={usedPct} />
      <div style={{ ...row, marginTop: 8 }}><span>VRAM</span><span>{gb(device.used_memory_mb)} / {gb(device.total_memory_mb)} Go</span></div>
      <div style={{ ...row, marginTop: 4 }}>
        <span>Temp · Compute</span>
        <span>{device.temperature_c != null ? `${device.temperature_c} C` : 'n/a'} · {device.compute_capability ?? 'n/a'}</span>
      </div>
    </div>
  )
}
