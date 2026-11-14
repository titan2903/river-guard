import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { Shape } from 'three'
import { useFrame } from '@react-three/fiber'
import { Html, useGLTF } from '@react-three/drei'
import { f } from './Panel.jsx'

// Satuan scene: 1 unit = 1 m. Tata letak = spesifikasi pivot §5.1/§5.11: sump -> KP1-KP3 -> KP4 (kolam penaatan)
// -> saluran keluar (titik ukur S, rambu duga, kamera) -> gerbang -> sungai.
const L = 31            // panjang saluran keluar KP4 -> gerbang (contoh L_min §4.2)
export const X_SENSOR = -L / 2 + 2
const X_GATE = L / 2
export const BASE = -0.3       // muka tanah = dasar saluran; titik asal model .glb ada di dasarnya
export const DALAM = 2.5       // kedalaman kolam = rentang rambu duga 0-2,5 m
// Kolam galian [x0, x1, lebar z]. KP4 visual 28 × 28 m, tidak berskala terhadap luas model 1.200 m²; KP1-KP3 & sump = ukuran visual saja.
// Batasan tata letak (review I-1): pintu inlet/bypass KP3→S tidak digambar; batch KP4 diolah terisolasi dari outlet.
const KP4 = [-L / 2 - 28, -L / 2, 28]
const KP = [[-87, -75, 12], [-72.5, -60.5, 12], [-58, -46, 12]]
const SUMP = [-94, -89.5, 5]
export const RAMBU = [KP4[1] - 5, BASE - DALAM, 0]   // rambu duga berdiri di dasar KP4 (angka 0), muka menghadap kamera S
const TERPAKAI = [KP4, ...KP, SUMP]
export const AIR = '#3a7d6e'   // air jernih kehijauan (tampilan.JERNIH di src/sim); warna sebenarnya dari simulator
const LABEL_JARAK = 80         // distanceFactor label: scene ±125 m dilihat dari ±130 m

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
['gerbang', 'titik-ukur', 'pompa', 'silo-kapur', 'rambu-duga'].forEach((n) => useGLTF.preload(url(n)))

// Kamera virtual dan generator citra merender Scene tanpa label HTML (label bukan bagian dunia 3D).
export const LabelCtx = createContext(true)
export function Label({ position, children }) {
  if (!useContext(LabelCtx)) return null
  return (
    <LateHtml position={position} center distanceFactor={LABEL_JARAK} zIndexRange={[5, 0]}>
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

// Opasitas air = representasi kekeruhan (ASUMSI visual): makin tinggi TSS makin tersembunyi bagian rambu duga yang terendam.
export const opasitas = (tss) => 0.45 + 0.52 * (1 - Math.exp(-Math.max(0, tss ?? 0) / 150))

// Kolam galian: dinding + dasar di bawah muka tanah, air = kotak dari dasar sampai muka air (m dari dasar).
function Kolam({ k: [x0, x1, w], muka, warna, keruh, c }) {
  const len = x1 - x0, cx = (x0 + x1) / 2, t = 0.3, y = BASE - DALAM / 2
  const h = Math.min(DALAM, Math.max(0, muka))
  return (
    <group>
      {[[cx, -w / 2 - t / 2, len + 2 * t, t], [cx, w / 2 + t / 2, len + 2 * t, t]].map(([x, z, a, b], i) => (
        <mesh key={i} position={[x, y, z]} receiveShadow><boxGeometry args={[a, DALAM, b]} /><meshStandardMaterial color={c.wall} /></mesh>
      ))}
      {[x0 - t / 2, x1 + t / 2].map((x, i) => (
        <mesh key={i} position={[x, y, 0]} receiveShadow><boxGeometry args={[t, DALAM, w]} /><meshStandardMaterial color={c.wall} /></mesh>
      ))}
      <mesh position={[cx, BASE - DALAM - 0.05, 0]} receiveShadow><boxGeometry args={[len, 0.1, w]} /><meshStandardMaterial color="#5c5247" /></mesh>
      {h > 0.01 && (
        <mesh position={[cx, BASE - DALAM + h / 2, 0]}>
          <boxGeometry args={[len - 0.02, h, w - 0.02]} />
          <meshStandardMaterial color={warna} transparent opacity={opasitas(keruh)} depthWrite={false} roughness={0.25} />
        </mesh>
      )}
    </group>
  )
}

// Tanah dengan lubang kolam (bidang XY diputar -90° di X: y bentuk -> -z dunia, lubang simetris di z).
function Tanah({ c }) {
  const geo = useMemo(() => {
    const s = new Shape().moveTo(-140, -70).lineTo(80, -70).lineTo(80, 70).lineTo(-140, 70).lineTo(-140, -70)
    for (const [x0, x1, w] of TERPAKAI) {
      const t = 0.3, h = new Shape().moveTo(x0 - t, -w / 2 - t).lineTo(x1 + t, -w / 2 - t).lineTo(x1 + t, w / 2 + t).lineTo(x0 - t, w / 2 + t)
      s.holes.push(h)
    }
    return s
  }, [])
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, BASE - 0.01, 0]} receiveShadow>
      <shapeGeometry args={[geo]} /><meshStandardMaterial color={c.ground} />
    </mesh>
  )
}

// Pintu sorong bermotor di titik penaatan: daun gerbang.glb melintang saluran, naik (lepas) / turun (tutup, air ditahan di KP4).
function Gate({ posisi }) {
  const obj = useModel('gerbang')
  const daun = useMemo(() => { const d = obj.getObjectByName('daun'); d.rotation.y = Math.PI / 2; return d }, [obj])
  useFrame((_, dt) => {   // posisi 0 = terbuka (daun terangkat 1 m), 1 = tertutup; lerp = visual waktu aktuasi
    const target = 0.55 + (1 - posisi) * 1.0
    daun.position.y += (target - daun.position.y) * Math.min(1, dt * 2)
  })
  return <primitive object={obj} position={[X_GATE, BASE, 0]} />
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

function Pump({ position, on, nama, ly = 1.5 }) {
  return (
    <group position={position}>
      <PumpModel on={on} />
      <Label position={[0, ly, 0]}>{nama}: {on ? 'ON' : 'off'}</Label>
    </group>
  )
}

// Pipa resirkulasi KP4 -> KP1 di belakang kolam (z negatif); hijau saat pompa resirkulasi jalan.
const Z_PIPA = -KP4[2] / 2 - 3
function Pipa({ on, c }) {
  const warna = on ? '#3fb950' : c.wall
  const ruas = [[[KP4[0] + 4, Z_PIPA], [KP[0][0] + 1, Z_PIPA]], [[KP4[0] + 4, Z_PIPA], [KP4[0] + 4, -KP4[2] / 2]], [[KP[0][0] + 1, Z_PIPA], [KP[0][0] + 1, -KP[0][2] / 2]]]
  return ruas.map(([[xa, za], [xb, zb]], i) => (
    <mesh key={i} position={[(xa + xb) / 2, BASE + 0.25, (za + zb) / 2]} rotation={[0, xa === xb ? 0 : Math.PI / 2, 0]}>
      <boxGeometry args={[0.25, 0.25, Math.hypot(xb - xa, zb - za) + 0.25]} /><meshStandardMaterial color={warna} emissive={on ? '#1d5a26' : '#000000'} />
    </mesh>
  ))
}

const pusat = ([x0, x1]) => (x0 + x1) / 2
// tanpa muka_air_m (mock lama): muka dasar 0,8 m + level × (muka penuh 2,47 − 0,8) seperti simulator
export const mukaKolam = (k) => (typeof k.muka_air_m === 'number' ? k.muka_air_m : 0.8 + (k.level ?? 0) * (2.47 - 0.8))

export default function Scene({ state: s, theme: c }) {
  const k = s.kolam, tutup = s.gerbang.posisi >= 0.5, air = s.saluran.warna
  // opasitas = TSS benar air yang tampak (simulator tampilan); sensor.tss_mg_l hanya cadangan untuk mock lama
  const keruh = s.saluran.tss ?? s.sensor.tss_mg_l, keruhKP4 = k.tss ?? keruh
  const muka = mukaKolam(k)
  const luap = tutup && (k.level ?? 0) >= 0.999   // KP4 penuh + gerbang tutup -> pelimpah ke sungai (S7)
  return (
    <>
      <Tanah c={c} />

      {/* sump -> KP1-KP3 (statis 70 %) -> KP4. ASUMSI visual: warna/opasitas sump & KP1-KP3 memakai air yang tiba di S (tidak disimulasikan, §5.1) */}
      <Kolam k={SUMP} muka={0.6 * DALAM} warna={air} keruh={keruh} c={c} />
      <Label position={[pusat(SUMP), 1.5, 0]}>Sump pit</Label>
      <Channel from={SUMP[1] + 0.3} to={KP[0][0] - 0.3} color={air} wall={c.wall} />
      {KP.map((kp, i) => (
        <group key={i}>
          <Kolam k={kp} muka={0.7 * DALAM} warna={air} keruh={keruh} c={c} />
          <Label position={[pusat(kp), 1.5, 0]}>KP{i + 1}</Label>
          <Channel from={kp[1] + 0.3} to={(KP[i + 1] ?? KP4)[0] - 0.3} color={air} wall={c.wall} />
        </group>
      ))}
      <Kolam k={KP4} muka={muka} warna={k.warna} keruh={keruhKP4} c={c} />
      <Label position={[pusat(KP4), 1, -KP4[2] / 2 - 1]}>KP4 kolam penaatan · isi {f((k.level ?? 0) * 100, 0)}% · muka air {f(muka, 2)} m</Label>
      <Model name="rambu-duga" position={RAMBU} />
      <Label position={[RAMBU[0], 0, RAMBU[2] + 6]}>Rambu duga 0–2,5 m</Label>

      {/* unit kapur + flokulan di KP1, pompa resirkulasi KP4 -> KP1 */}
      <Model name="silo-kapur" position={[pusat(KP[0]) - 1.5, BASE, -KP[0][2] / 2 - 4]} />
      <Label position={[pusat(KP[0]) - 1.5, 7.5, -KP[0][2] / 2 - 4]}>Silo kapur Ca(OH)₂</Label>
      <Pump position={[pusat(KP[0]) + 2.5, 0, -KP[0][2] / 2 - 3.5]} on={s.pompa.kapur} nama="Kapur" />
      <Pump position={[pusat(KP[0]) + 5.5, 0, -KP[0][2] / 2 - 3.5]} on={s.pompa.flokulan} nama="Flokulan" ly={4} />
      <Pump position={[KP4[0] + 4, 0, Z_PIPA - 1.5]} on={s.pompa.resirkulasi} nama="Resirkulasi KP4→KP1" />
      <Pump position={[KP4[0] + 8, 0, Z_PIPA - 1.5]} on={s.pompa.asam} nama="Asam (KP4)" ly={4} />
      <Pipa on={s.pompa.resirkulasi} c={c} />

      {/* saluran keluar: titik ukur S -> gerbang -> sungai */}
      <Channel from={KP4[1] + 0.3} to={X_GATE - 0.9} color={air} wall={c.wall} />
      <Model name="titik-ukur" position={[X_SENSOR, BASE, -1.1]} />
      <Label position={[X_SENSOR, 3, -1.1]}>
        S · pH {f(s.sensor.ph)} · {f(s.sensor.turbiditas_ntu, 0)} NTU · TSS {f(s.sensor.tss_mg_l, 0)} mg/L · debit {f(s.sensor.debit_m3_hari, 0)} m³/hari
      </Label>
      <Gate posisi={s.gerbang.posisi} />
      <Label position={[X_GATE, 2.9, 0]}>G · alat penghenti aliran outlet (Kepmen ESDM 1827 Lamp. V huruf g) · {tutup ? 'TUTUP' : 'buka'} · {s.status.lapisan}: {s.status.keputusan}</Label>
      <Channel from={X_GATE + 0.9} to={X_GATE + 9} color={luap ? k.warna : tutup ? c.empty : air} wall={c.wall} />
      {luap && <Label position={[X_GATE + 5, 1.5, 0]}>PELIMPAH (luapan)</Label>}
      <mesh position={[X_GATE + 13, BASE + 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[6, 30]} /><meshStandardMaterial color={luap ? k.warna : '#2f6f8f'} /></mesh>
      <Label position={[X_GATE + 13, 1, -6]}>Sungai</Label>
    </>
  )
}
