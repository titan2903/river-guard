import { useEffect, useMemo, useState } from 'react'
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
export function lengkapi(s) {
  const p = s.pompa ?? {}, k = s.kolam ?? {}
  return {
    ...s,
    sensor: s.sensor ?? {},
    saluran: { ...s.saluran, warna: s.saluran?.warna ?? AIR },
    kolam: { ...k, level: k.level ?? 0, warna: k.warna ?? AIR },
    gerbang: { ...s.gerbang, posisi: s.gerbang?.posisi ?? 1 },   // default = tertutup (fail-safe L0)
    pompa: { kapur: !!p.kapur, flokulan: !!p.flokulan, resirkulasi: !!p.resirkulasi, asam: !!p.asam },
    status: { lapisan: '-', keputusan: '-', ...s.status },
  }
}

export function useSimState() {
  const [state, setState] = useState(null)
  const [putus, setPutus] = useState(false)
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
      .then((r) => r.json())
      .then((r) => { setRek(r); setI(0) })   // {selang_ms, frames} dari scripts/rekam-demo.py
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
    state, putus, live: !!WS, source: WS ? `live ${WS}` : `rekaman ${mock}`,
    rekaman: rek && { i, n: rek.frames.length, jalan, setJalan, lompat: setI, momen },
  }
}

// KP4 penuh + gerbang tertutup -> pelimpah ke sungai (sama dengan `luap` di Scene.jsx)
export const meluap = (x) => (x.gerbang?.posisi ?? 0) >= 0.5 && (x.kolam?.level ?? 0) >= 0.999
const tutup = (x) => x.gerbang?.target === 'alih' || x.gerbang?.target === 'tahan'
// Peringatan (awal kondisi, false -> true): jenis = kunci tombol "Lompat ke peringatan" (Presentasi.jsx)
const PERINGATAN = {
  tutup: (f, p) => tutup(f) && !tutup(p) && !f.gerbang?.l0,
  alarm: (f, p) => !!f.kolam?.alarm && !p.kolam?.alarm,
  luap: (f, p) => meluap(f) && !meluap(p),
  l0: (f, p) => !!f.gerbang?.l0 && !p.gerbang?.l0,
  l2: (f, p) => !!f.lapis?.L2?.alarm?.length && !p.lapis?.L2?.alarm?.length,
  lab: (f, p) => !!f.kolam?.uji_lab && !f.kolam.uji_lab.hasil && !(p.kolam?.uji_lab && !p.kolam.uji_lab.hasil),
}
// Momen untuk lompat cepat di rekaman: gerbang berganti target, fase kolam KP4 berganti, dan awal tiap peringatan.
export function momenPenting(frames) {
  const out = []
  frames.forEach((f, i) => {
    const p = frames[i - 1]
    if (!p) return
    if (f.gerbang?.target !== p.gerbang?.target) out.push({ i, t: f.t, jenis: 'gerbang', nilai: f.gerbang?.target })
    if (f.kolam?.fase !== p.kolam?.fase) out.push({ i, t: f.t, jenis: 'fase', nilai: f.kolam?.fase })
    for (const [jenis, cek] of Object.entries(PERINGATAN)) if (cek(f, p)) out.push({ i, t: f.t, jenis })
  })
  return out
}
