import { useEffect, useState } from 'react'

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
        sock.onmessage = (e) => setState(JSON.parse(e.data))
        sock.onclose = () => { setPutus(true); if (hidup) ulang = setTimeout(buka, 1500) }
      }
      buka()
      return () => { hidup = false; clearTimeout(ulang); sock.close() }
    }
    let i = 0, timer
    fetch(`${import.meta.env.BASE_URL}mock/${mock}.json`)
      .then((r) => r.json())
      .then((r) => {   // {selang_ms, frames} dari scripts/rekam-demo.py
        setState(r.frames[0])
        timer = setInterval(() => setState(r.frames[++i % r.frames.length]), r.selang_ms ?? 500)
      })
    return () => clearInterval(timer)
  }, [mock])

  return { state, putus, live: !!WS, source: WS ? `live ${WS}` : `rekaman ${mock}` }
}
