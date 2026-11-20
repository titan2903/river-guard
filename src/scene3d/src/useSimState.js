import { useEffect, useMemo, useState } from 'react'
import { lengkapi, momenPenting } from './frame.js'
export { lengkapi, meluap, momenPenting } from './frame.js'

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
  const [gagal, setGagal] = useState(null)   // rekaman gagal dimuat (nama ?mock salah, file hilang)
  const mock = P.get('mock') ?? (S11 ? 'demo-s11' : 'demo-s1')

  // Rekaman: putar/jeda dan lompat ke frame (mode live dijeda lewat /api/demo, lihat main.jsx)
  const [rek, setRek] = useState(null)
  const [i, setI] = useState(0)
  const [jalan, setJalan] = useState(true)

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
    fetch(`${import.meta.env.BASE_URL}mock/${mock}.json`)
      .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json() })
      .then((r) => { setRek(r); setI(0) })   // {selang_ms, frames} dari scripts/rekam-demo.py
      .catch((e) => { console.error(e); setGagal(`Rekaman "${mock}" tidak ditemukan atau rusak.`) })
  }, [mock])

  useEffect(() => {
    if (!rek || !jalan) return
    const id = setInterval(() => setI((k) => (k + 1) % rek.frames.length), rek.selang_ms ?? 500)
    return () => clearInterval(id)
  }, [rek, jalan])
  useEffect(() => { if (rek) setState(lengkapi(rek.frames[i])) }, [rek, i])
  const momen = useMemo(() => (rek ? momenPenting(rek.frames) : []), [rek])
  // ?lompat=<jenis> (tombol "Lompat ke peringatan"): mulai 2 frame sebelum peringatan pertama jenis itu, lalu putar,
  // sehingga cerita/denyut terpicu oleh langkah frame biasa
  useEffect(() => {
    // ?lompat=<jenis> atau <jenis>:<nilai> (mis. fase:lepas = batch KP4 lolos verifikasi dan dilepas)
    const [j, v] = (P.get('lompat') ?? '').split(':'), m = j && momen.find((x) => x.jenis === j && (v == null || x.nilai === v))
    if (m) { setI(Math.max(0, m.i - 2)); setJalan(true) }
  }, [momen])

  return {
    state, putus, gagal, live: !!WS, source: WS ? `live ${WS}` : `rekaman ${mock}`,
    rekaman: rek && { i, n: rek.frames.length, jalan, setJalan, lompat: setI, momen },
  }
}
