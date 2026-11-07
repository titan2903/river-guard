import { Suspense, useEffect } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import Scene, { LabelCtx } from './Scene.jsx'
import { Pencahayaan, UKURAN, aturKamera } from './Citra.jsx'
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

export default function KameraVirtual({ state, api, lokasi = 'demo', selang = 1000, theme: c, hasil }) {
  return (
    <figure style={{ margin: 0, background: c.panel, border: `1px solid ${c.wall}`, borderRadius: 8, padding: 6, color: c.text, fontSize: 12 }}>
      <figcaption style={{ fontWeight: 600, marginBottom: 4 }}>Kamera virtual titik ukur S {api ? '· dikirim ke Edge AI' : '· (tidak dikirim: mode rekaman)'}</figcaption>
      <Canvas dpr={1} frameloop="demand" style={{ width: UKURAN[0] * 0.75, height: UKURAN[1] * 0.75, borderRadius: 4 }} shadows
        gl={{ preserveDrawingBuffer: true }} camera={{ fov: 60, near: 0.05, far: 200 }}>
        <Pencahayaan />
        <Suspense fallback={null}>
          <LabelCtx.Provider value={false}><Scene state={state} theme={THEMES.light} /></LabelCtx.Provider>
          <Kirim api={api} lokasi={lokasi} selang={selang} />
        </Suspense>
      </Canvas>
      <div style={{ marginTop: 4, lineHeight: 1.4 }}>
        {hasil ? (
          <>CV L2: busa <b>{(hasil.busa * 100).toFixed(0)}%</b>{hasil.ada_busa ? ' (terdeteksi)' : ''} ·
            ΔE warna <b>{hasil.delta_e.toFixed(0)}</b>{hasil.warna_tidak_wajar ? ' (tidak wajar)' : ''} <span style={{ opacity: 0.75 }}>· ΔE = pembanding, bukan dasar keputusan</span></>
        ) : <span style={{ opacity: 0.75 }}>CV L2: belum ada hasil</span>}
      </div>
    </figure>
  )
}
