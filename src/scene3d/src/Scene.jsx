import { createContext, useContext, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { Matrix4 } from 'three'
import { useFrame } from '@react-three/fiber'
import { Html, useGLTF } from '@react-three/drei'

// Satuan scene: 1 unit = 1 m. Tata letak mengikuti diagram-tata-letak.mmd; ukuran = contoh di proposal §4.2–4.3.
const L = 31            // panjang saluran titik ukur -> gerbang (contoh L_min §4.2)
export const X_SENSOR = -L / 2 + 2
const X_GATE = L / 2
const TANK = { r: 3, h: 5.3, pos: [X_GATE, -0.3, 12] } // ±150 m³ (contoh V_tunggu §4.3)
export const BASE = -0.3       // dasar saluran = tanah; titik asal model .glb ada di dasarnya

// Model dari src/blender/buat-aset.py. Di-clone agar satu model bisa dipakai di beberapa tempat.
const url = (name) => `${import.meta.env.BASE_URL}models/${name}.glb`
export function useModel(name) {
  const { scene } = useGLTF(url(name))
  return useMemo(() => {
    const obj = scene.clone(true)
    obj.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true })
    return obj
  }, [scene])
}
// Komponen yang memuat model dipisah dari komponen ber-label: drei <Html> tidak muncul bila komponennya sendiri suspend.
export function Model({ name, ...props }) {
  return <primitive object={useModel(name)} {...props} />
}
['gerbang', 'tangki', 'titik-ukur', 'pompa'].forEach((n) => useGLTF.preload(url(n)))

// Kamera virtual dan generator citra merender Scene tanpa label HTML (label bukan bagian dunia 3D).
export const LabelCtx = createContext(true)
export function Label({ position, children }) {
  if (!useContext(LabelCtx)) return null
  return (
    <LateHtml position={position} center distanceFactor={30} zIndexRange={[5, 0]}>
      <div style={{ background: '#000a', color: '#fff', padding: '2px 6px', borderRadius: 4, fontSize: 12, whiteSpace: 'nowrap' }}>{children}</div>
    </LateHtml>
  )
}

// shortcut: drei <Html> yang ikut commit pertama scene kadang kosong (root-nya ter-unmount); dipasang satu commit kemudian.
// Hapus bila drei sudah memperbaikinya (diuji dengan drei 10.7.9 + React 19.3.1).
export function LateHtml(props) {
  const [ready, setReady] = useState(false)
  useEffect(() => setReady(true), [])
  return ready && <Html {...props} />
}

function Channel({ from, to, z = 0, color, wall }) {
  const len = to - from
  return (
    <group position={[(from + to) / 2, 0, z]}>
      <mesh receiveShadow><boxGeometry args={[len, 0.6, 1.6]} /><meshStandardMaterial color={wall} /></mesh>
      <mesh position={[0, 0.31, 0]}><boxGeometry args={[len, 0.02, 1.2]} /><meshStandardMaterial color={color} transparent opacity={0.85} /></mesh>
    </group>
  )
}

// Busa = representasi state (§4.9). Permukaan air di depan kamera S dibagi sel 0,1 m; round(busa × N) sel
// (dipilih acak dengan seed) diberi gumpalan putih, jadi fraksi sel berbusa = label busa (selisih ≤ 1/N).
export const ROI = { x0: X_SENSOR + 0.5, x1: X_SENSOR + 10.5, z0: -0.6, z1: 0.6, sel: 0.1 }  // seluruh air yang terlihat kamera S
const NX = Math.round((ROI.x1 - ROI.x0) / ROI.sel), NZ = Math.round((ROI.z1 - ROI.z0) / ROI.sel)
function acak(seed) { // mulberry32
  return () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32 }
}
function Foam({ busa, seed = 1 }) {
  const ref = useRef()
  const n = Math.round(busa * NX * NZ)
  useLayoutEffect(() => {
    if (!n) return
    const r = acak(seed), m = new Matrix4()
    const sel = [...Array(NX * NZ).keys()]
    for (let i = sel.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [sel[i], sel[j]] = [sel[j], sel[i]] }
    sel.slice(0, n).forEach((c, i) => {
      const x = ROI.x0 + (c % NX + 0.5) * ROI.sel, z = ROI.z0 + (Math.floor(c / NX) + 0.5) * ROI.sel
      const s = 0.8 + 0.5 * r()
      ref.current.setMatrixAt(i, m.makeScale(s, 0.4, s).setPosition(x + (r() - 0.5) * 0.03, 0.33, z + (r() - 0.5) * 0.03))
    })
    ref.current.instanceMatrix.needsUpdate = true
  }, [n, seed])
  return n > 0 && (
    <instancedMesh key={n} ref={ref} args={[null, null, n]}>
      <sphereGeometry args={[0.065, 10, 6]} /><meshStandardMaterial color="#f4f4f0" roughness={0.9} />
    </instancedMesh>
  )
}

function Gate({ posisi }) {
  const obj = useModel('gerbang')
  const daun = obj.getObjectByName('daun')
  // posisi 0 = lepas (daun sejajar aliran), 1 = alih (daun menutup arah sungai); lerp = visual waktu aktuasi
  useFrame((_, dt) => {
    const target = posisi * (Math.PI / 2)
    daun.rotation.y += (target - daun.rotation.y) * Math.min(1, dt * 2)
  })
  return <primitive object={obj} position={[X_GATE, BASE, 0]} />
}

function Tank({ level, warna, flok }) {
  const h = Math.max(0.01, level) * TANK.h
  return (
    <group position={TANK.pos}>
      <Model name="tangki" />
      <mesh position={[0, h / 2, 0]}>
        <cylinderGeometry args={[TANK.r * 0.98, TANK.r * 0.98, h, 48]} />
        {/* flok = representasi state simulator, bukan simulasi partikel (§4.9) */}
        <meshStandardMaterial color={warna} roughness={0.3 + 0.6 * flok} transparent opacity={0.9} />
      </mesh>
    </group>
  )
}

function PumpModel({ on }) {
  const obj = useModel('pompa')
  const lampu = useMemo(() => {
    const m = obj.getObjectByName('lampu')
    m.material = m.material.clone() // tiap pompa punya lampu sendiri
    return m.material
  }, [obj])
  useEffect(() => {
    lampu.color.set(on ? '#3fb950' : '#5a6068')
    lampu.emissive.set(on ? '#3fb950' : '#000000')
  }, [on, lampu])
  return <primitive object={obj} position={[0, BASE, 0]} />
}

function Pump({ position, on, nama }) {
  return (
    <group position={position}>
      <PumpModel on={on} />
      <Label position={[0, 1.5, 0]}>{nama}: {on ? 'ON' : 'off'}</Label>
    </group>
  )
}

export default function Scene({ state: s, theme: c }) {
  return (
    <>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.31, 6]} receiveShadow>
        <planeGeometry args={[70, 40]} /><meshStandardMaterial color={c.ground} />
      </mesh>

      {/* IPAL -> titik ukur -> saluran L -> gerbang */}
      <mesh position={[-L / 2 - 3, 1, 0]}><boxGeometry args={[4, 2.6, 4]} /><meshStandardMaterial color={c.building} /></mesh>
      <Label position={[-L / 2 - 3, 3, 0]}>IPAL pabrik</Label>
      <Channel from={-L / 2 - 1} to={X_GATE - 0.9} color={s.saluran.warna} wall={c.wall} />
      <Foam busa={s.saluran.busa} seed={s.saluran.seed} />
      <Model name="titik-ukur" position={[X_SENSOR, BASE, -1.1]} />
      <Label position={[X_SENSOR, 3, -1.1]}>
        S · pH {s.sensor.ph.toFixed(1)} · {s.sensor.turbiditas_ntu} NTU · {s.sensor.warna_ptco} Pt-Co
      </Label>

      <Gate posisi={s.gerbang.posisi} />
      <Label position={[X_GATE, 2.9, 0]}>G · {s.status.lapisan}: {s.status.keputusan}</Label>

      {/* cabang normal -> sungai, cabang alih -> tangki karantina */}
      <Channel from={X_GATE + 0.9} to={X_GATE + 9} color={s.gerbang.posisi < 0.5 ? s.saluran.warna : c.empty} wall={c.wall} />
      <mesh position={[X_GATE + 13, -0.29, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[6, 30]} /><meshStandardMaterial color="#2f6f8f" /></mesh>
      <Label position={[X_GATE + 13, 1, -6]}>Sungai</Label>
      <group position={[X_GATE, 0, 4.5]} rotation={[0, Math.PI / 2, 0]}>
        <Channel from={-3.6} to={3.6} color={s.gerbang.posisi >= 0.5 ? s.saluran.warna : c.empty} wall={c.wall} />
      </group>

      <Tank {...s.tangki} />
      <Label position={[TANK.pos[0], TANK.h + 1, TANK.pos[2]]}>T · isi {(s.tangki.level * 100).toFixed(0)}%</Label>
      <Pump position={[X_GATE - 5, 0, 12]} on={s.pompa.netralisasi} nama="Netralisasi" />
      <Pump position={[X_GATE - 5, 0, 14.5]} on={s.pompa.pac} nama="PAC" />
    </>
  )
}
