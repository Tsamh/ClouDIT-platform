// Palettes clair / sombre reprises du template ref (DualTierSidebar).
// Utilisees en styles inline pour coller exactement au design d'origine.
export const DARK = {
  bg: '#0c0d11',
  sidebar: '#0c0d11',
  border: '#1c1e26',
  card: '#13151c',
  activeItem: '#1c1e26',
  textPrimary: '#ffffff',
  textMuted: '#717784',
  textFaint: '#4b5563',
  badge: '#1c1e26',
  badgeBorder: '#2e3140',
  badgeText: '#9ca3af',
  hoverBg: '#15171e',
  hoverText: '#c9cdd8',
  menuBg: '#13151c',
  divider: '#1c1e26',
  progressTrack: '#2a2d38',
  progressText: '#fff',
  userBorder: '#344054',
  accent: '#4eb8cc',
}

export const LIGHT = {
  bg: '#f3f4f6',
  sidebar: '#ffffff',
  border: '#e5e7eb',
  card: '#f9fafb',
  activeItem: '#e0f2fe',
  textPrimary: '#111827',
  textMuted: '#6b7280',
  textFaint: '#9ca3af',
  badge: '#f3f4f6',
  badgeBorder: '#d1d5db',
  badgeText: '#374151',
  hoverBg: '#f0f9ff',
  hoverText: '#014753',
  menuBg: '#ffffff',
  divider: '#e5e7eb',
  progressTrack: '#d1d5db',
  progressText: '#111827',
  userBorder: '#d1d5db',
  accent: '#014753',
}

export type Palette = typeof DARK
