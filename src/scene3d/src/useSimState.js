import { useEffect, useState } from 'react'
import { AIR } from './Scene.jsx'

// Sumber state:
// - ?ws=ws://host:8000/ws/lokasi/demo  -> live dari backend
// - ?mock=<nama>                       -> putar ulang public/mock/<nama>.json (rekaman keluaran simulator)
// - tanpa parameter: build yang disajikan backend (/scene/) = live same-origin; `npm run dev` = rekaman S1.
// Rekaman = keluaran simulator live yang direkam (scripts/rekam-demo.py), bukan angka ilustrasi.
const P = new URLSearchParams(location.search)
const S11 = P.get('demo') === 's11'
const WS = P.get('ws') ?? (!import.meta.env.DEV && !P.has('mock')
  ? `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}${S11 ? '/ws/s11' : '/ws/lokasi/demo'}` : null)
export const API = WS ? new URL(WS).origin.replace(/^ws/, 'http') : null   // basis HTTP backend untuk kendali/kamera
export const LOKASI = WS?.match(/\/ws\/lokasi\/([a-z0-9-]+)/)?.[1] ?? 'demo'

// Isi field yang dibaca scene dengan default agar frame tak lengkap tetap dirender tanpa galat (kontrak §5.10).
// shortcut: nama sebelum pivot (tangki, pompa.netralisasi/pac) dipetakan ke nama baru; hapus setelah public/mock direkam ulang.
export function lengkapi(s) {
  const p = s.pompa ?? {}, k = s.kolam ?? s.tangki ?? {}
  return {
    ...s,
    sensor: s.sensor ?? {},
    saluran: { ...s.saluran, warna: s.saluran?.warna ?? AIR },
    kolam: { ...k, level: k.level ?? 0, warna: k.warna ?? AIR },
    gerbang: { ...s.gerbang, posisi: s.gerbang?.posisi ?? 1 },   // default = tertutup (fail-safe L0)
    pompa: { kapur: !!(p.kapur ?? p.netralisasi), flokulan: !!(p.flokulan ?? p.pac), resirkulasi: !!p.resirkulasi },
    status: { lapisan: '-', keputusan: '-', ...s.status },
  }
}

export function useSimState() {
  const [state, setState] = useState(null)
  const [putus, setPutus] = useState(false)
  const mock = P.get('mock') ?? (S11 ? 'demo-s11' : 'demo-s1')

  useEffect(() => {
    if (WS) {
      let sock, ulang, hidup = true
      const buka = () => {                     // sambung ulang otomatis (backend dimulai ulang saat demo)
        sock = new WebSocket(WS)
        sock.onopen = () => setPutus(false)
        sock.onmessage = (e) => setState(lengkapi(JSON.parse(e.data)))
        sock.onclose = () => { setPutus(true); if (hidup) ulang = setTimeout(buka, 1500) }
      }
      buka()
      return () => { hidup = false; clearTimeout(ulang); sock.close() }
    }
    let i = 0, timer
    fetch(`${import.meta.env.BASE_URL}mock/${mock}.json`)
      .then((r) => r.json())
      .then((r) => {   // {selang_ms, frames} dari scripts/rekam-demo.py
        setState(lengkapi(r.frames[0]))
        timer = setInterval(() => setState(lengkapi(r.frames[++i % r.frames.length])), r.selang_ms ?? 500)
      })
    return () => clearInterval(timer)
  }, [mock])

  return { state, putus, live: !!WS, source: WS ? `live ${WS}` : `rekaman ${mock}` }
}
