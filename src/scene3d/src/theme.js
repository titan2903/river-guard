import { useEffect, useState } from 'react'

export const THEMES = {
  dark: { bg: '#1b1f24', ground: '#2a3036', text: '#cfd6dd', wall: '#6b7178', building: '#56606a', empty: '#3a4047', light: 0.5, langit: '#c8d8e8', tanah: '#4a4036' },
  light: { bg: '#eef1f4', ground: '#c9d0d6', text: '#1f2933', wall: '#8b939b', building: '#9aa3ab', empty: '#b4bcc3', light: 0.9, langit: '#e4eef8', tanah: '#8a7a66' },
}
export const MODES = ['sistem', 'terang', 'gelap']
const KEY = 'river-guard-tema'

function load() {
  try { return MODES.includes(localStorage.getItem(KEY)) ? localStorage.getItem(KEY) : 'sistem' } catch { return 'sistem' }
}

// mode 'sistem' mengikuti prefers-color-scheme (ikut berubah saat tema sistem diganti); pilihan manual disimpan di browser.
export function useTheme() {
  const q = matchMedia('(prefers-color-scheme: dark)')
  const [sysDark, setSysDark] = useState(q.matches)
  const [mode, setMode] = useState(load)
  useEffect(() => {
    const f = (e) => setSysDark(e.matches)
    q.addEventListener('change', f)
    return () => q.removeEventListener('change', f)
  }, [])
  const dark = mode === 'gelap' || (mode === 'sistem' && sysDark)
  useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light'
    try { localStorage.setItem(KEY, mode) } catch {}
  }, [dark, mode])
  const next = () => setMode(MODES[(MODES.indexOf(mode) + 1) % MODES.length])
  return { theme: THEMES[dark ? 'dark' : 'light'], mode, next }
}
