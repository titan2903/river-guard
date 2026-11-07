import { Suspense, useEffect, useRef, useState } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import Scene, { BASE, LabelCtx, X_SENSOR } from './Scene.jsx'
import { THEMES } from './theme.js'

// Mode generator citra (?citra=1), dijalankan oleh scripts/render-citra.mjs: tiap sampel dari /__citra/sampel.json
// (riverguard_sim.dataset_citra) dirender dari kamera titik ukur S, lalu PNG dikirim ke /__citra/img/<id>.png.
export const UKURAN = [320, 240]
const KAMERA = [X_SENSOR, BASE + 2.08, -0.2]   // di bawah kotak "kamera" model titik-ukur (src/blender/buat-aset.py)
const PUSAT_ROI = [X_SENSOR + 2, 0.31, 0]        // titik bidik dasar kamera
const RAD = Math.PI / 180

export function aturKamera(camera, geser_m = 0, arah_deg = 0) {
  const a = arah_deg * RAD
  camera.position.set(...KAMERA)
  camera.lookAt(PUSAT_ROI[0] + geser_m * Math.cos(a), PUSAT_ROI[1], PUSAT_ROI[2] + geser_m * Math.sin(a))
}

// Cahaya render citra. Default = tengah rentang latih (dataset_citra.py: intensitas 0,7–1,3, rona 0,3–0,7).
export function Pencahayaan({ intensitas = 1, cahaya = '#e4d7d0', matahari_deg = 52 }) {
  const el = matahari_deg * RAD
  return (
    <>
      <color attach="background" args={['#9fb4c4']} />
      <ambientLight intensity={0.6 * intensitas} color={cahaya} />
      <directionalLight position={[20 * Math.cos(el), 30 * Math.sin(el), 10]} intensity={1.2 * intensitas} color={cahaya}
        castShadow shadow-bias={-0.0005} shadow-mapSize={[2048, 2048]} />
    </>
  )
}

const state = (s) => ({
  t: 0, sensor: { ph: 7, turbiditas_ntu: 0, warna_ptco: s.ptco_acuan },
  saluran: { warna: s.warna, busa: s.busa, seed: s.seed },   // warna sudah termasuk albedo dasar (tampilan.py)
  gerbang: { posisi: 0 }, tangki: { level: 0, warna: s.warna, flok: 0 },
  pompa: { netralisasi: false, pac: false }, status: { lapisan: '-', keputusan: '-' },
})

const kirim = (path, body) => fetch(`/__citra/${path}`, { method: 'POST', body })

function Rekam({ s, next }) {
  const { gl, camera } = useThree()
  const frame = useRef(0)
  useEffect(() => {
    frame.current = 0
    aturKamera(camera, s.geser_m, s.geser_arah_deg)
  }, [s])
  useFrame(() => {
    if (++frame.current !== 3) return   // 2 frame setelah state berganti: peta bayangan & instanced mesh sudah ter-update
    gl.domElement.toBlob((b) => kirim(`img/${s.id}.png`, b).then(next), 'image/png')
  })
  return null
}

export default function Citra() {
  const [daftar, setDaftar] = useState(null)
  const [i, setI] = useState(0)
  useEffect(() => {
    fetch('/__citra/sampel.json').then((r) => r.json()).then(setDaftar)
      .catch((e) => kirim('galat', String(e)))
    addEventListener('error', (e) => kirim('galat', e.message))
  }, [])
  useEffect(() => { if (daftar && i === daftar.length) kirim('selesai', String(i)) }, [daftar, i])
  const s = daftar?.[i]
  if (!s) return null
  return (
    <Canvas dpr={1} style={{ width: UKURAN[0], height: UKURAN[1] }} shadows
      gl={{ preserveDrawingBuffer: true }} camera={{ fov: 60, near: 0.05, far: 200 }}>
      <Pencahayaan {...s} />
      <Suspense fallback={null}>
        <LabelCtx.Provider value={false}><Scene state={state(s)} theme={THEMES.light} /></LabelCtx.Provider>
        <Rekam s={s} next={() => setI(i + 1)} />
      </Suspense>
    </Canvas>
  )
}
