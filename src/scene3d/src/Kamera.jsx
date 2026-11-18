import { Suspense, useEffect } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import { useProgress } from '@react-three/drei'
import Scene, { LabelCtx } from './Scene.jsx'
import { FOV, Pencahayaan, UKURAN, aturKamera } from './Citra.jsx'
import { f } from './Panel.jsx'
import { THEMES } from './theme.js'

// Kamera virtual titik ukur S (proposal §4.6): scene yang sama dirender dari pose kamera yang sama dengan citra latih
// CV (Citra.jsx), lalu dikirim tiap `selang` ms ke backend -> topic kamera perangkat -> Edge AI L2.
function Kirim({ api, lokasi, selang }) {
  const { gl, camera, invalidate } = useThree()
  useEffect(() => {
    aturKamera(camera)
    if (!api) return
    let sibuk = false
    const id = setInterval(() => {
      if (sibuk || document.hidden) return
      sibuk = true
      invalidate()
      setTimeout(() => gl.domElement.toBlob((b) => {
        if (!b) { sibuk = false; return }
        fetch(`${api}/api/kamera/${lokasi}`, { method: 'POST', body: b, headers: { 'Content-Type': 'image/png' } })
          .catch(() => {}).finally(() => { sibuk = false })
      }, 'image/png'), 120)   // beri waktu satu frame dirender (frameloop demand)
    }, selang)
    return () => clearInterval(id)
  }, [api, lokasi, selang])
  return null
}

const TAMPIL = 0.75   // ukuran tampil di panel; buffer tetap UKURAN (dpr = 1 / TAMPIL): CV dikalibrasi dalam piksel 320×240

export default function KameraVirtual({ state, api, lokasi = 'demo', selang = 1000, theme: c, hasil }) {
  // model gagal dimuat (AmanModel) -> scene tanpa model itu (mis. rambu duga): jangan kirim citra salah ke Edge AI
  const gagal = useProgress((m) => m.errors.length > 0)
  return (
    <figure style={{ margin: 0, background: c.panel, border: `1px solid ${c.wall}`, borderRadius: 8, padding: 6, color: c.text, fontSize: 12 }}>
      <figcaption style={{ fontWeight: 600, marginBottom: 4 }}>Kamera virtual titik ukur S {gagal ? '· TIDAK dikirim: model 3D gagal dimuat' : api ? '· dikirim ke Edge AI' : '· (tidak dikirim: mode rekaman)'}</figcaption>
      <Canvas dpr={1 / TAMPIL} frameloop="demand" style={{ width: UKURAN[0] * TAMPIL, height: UKURAN[1] * TAMPIL, borderRadius: 4 }} shadows="percentage"
        gl={{ preserveDrawingBuffer: true }} camera={{ fov: FOV, near: 0.05, far: 300 }}>
        <Pencahayaan />
        <Suspense fallback={null}>
          <LabelCtx.Provider value={false}><Scene state={state} theme={THEMES.light} /></LabelCtx.Provider>
          <Kirim api={gagal ? null : api} lokasi={lokasi} selang={selang} />
        </Suspense>
      </Canvas>
      <div style={{ marginTop: 4, lineHeight: 1.4 }}>
        {hasil ? (
          <>CV L2: kekeruhan <b>{f(hasil.kekeruhan_indeks, 2)}</b> · oranye <b>{f(hasil.oranye_indeks, 2)}</b>{hasil.warna_tidak_wajar ? ' (warna tidak wajar)' : ''} ·
            muka air <b>{f(hasil.muka_air_m, 2)} m</b> <span style={{ opacity: 0.75 }}>· umur {f(hasil.umur_s, 1)} s</span></>
        ) : <span style={{ opacity: 0.75 }}>CV L2: belum ada hasil</span>}
      </div>
    </figure>
  )
}
