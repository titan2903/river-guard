import { createContext, useContext, useRef } from 'react'
import { BufferGeometry, Vector3 } from 'three'
import { LateHtml, LabelCtx } from './Scene.jsx'
import { FokusCtx } from './Interaksi.jsx'
import { useFrame } from '@react-three/fiber'
import { LAPIS_PRESENTASI, TINGGI_PANDANG } from './Ilustrasi.jsx'

// Penanda komponen (gaya sama dengan penanda kamera CV): pin bernomor tegak di atas tiap komponen, warna per kategori,
// tinggi agar terbaca dari Ikhtisar. Klik pin = fokus ke preset komponen. Hanya kanvas utama (LabelCtx); lapis presentasi.
export const PenandaCtx = createContext(false)

export const KATEGORI = {
  kolam: { warna: '#4fa3e0', nama: 'Kolam & aliran' },
  olah: { warna: '#3fb950', nama: 'Pengolahan' },
  ukur: { warna: '#f0883e', nama: 'Sensor & Edge AI' },
  gerbang: { warna: '#f85149', nama: 'Aktuator' },
}

const SATU = new BufferGeometry().setFromPoints([new Vector3(0, 0, 0), new Vector3(0, 1, 0)])   // tiang 1 m, diskala
const _v = new Vector3()

function Pin({ no, nama, peran, kat, posisi, tinggi, fokus }) {
  const pilih = useContext(FokusCtx)
  const { warna } = KATEGORI[kat]
  const [x, y, z] = posisi
  const tiang = useRef(), puncak = useRef()
  // tinggi pin mengikuti jarak kamera: penuh di Ikhtisar, 30 % saat dekat agar label tetap di layar dan tidak menutupi objek
  useFrame(({ camera, size }) => {
    if (!tiang.current) return
    const d = camera.isOrthographicCamera ? size.height / (TINGGI_PANDANG * camera.zoom) : camera.position.distanceTo(_v.set(x, y, z))
    const h = tinggi * Math.min(1, Math.max(0.3, d / 70))
    tiang.current.scale.y = h
    puncak.current.position.y = h
  })
  const lapis = (m) => m.layers.set(LAPIS_PRESENTASI)
  const klik = pilih && fokus ? () => pilih(fokus) : undefined
  return (
    <group>
      <group position={posisi}>
        <lineSegments ref={tiang} geometry={SATU} onUpdate={lapis}><lineBasicMaterial color={warna} /></lineSegments>
        <mesh onUpdate={lapis}><sphereGeometry args={[0.12, 12, 8]} /><meshBasicMaterial color={warna} /></mesh>
        <group ref={puncak}>
      <LateHtml center zIndexRange={[6, 0]}>
        <button type="button" onClick={klik} title={peran} disabled={!klik}
          style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '3px 8px 3px 3px', borderRadius: 999, border: `2px solid ${warna}`,
            background: '#0d1117e6', color: '#fff', font: '600 12px system-ui, sans-serif', whiteSpace: 'nowrap', cursor: klik ? 'pointer' : 'default' }}>
          <span style={{ display: 'grid', placeItems: 'center', width: 20, height: 20, borderRadius: '50%', background: warna, color: '#0d1117', fontSize: 11 }}>{no}</span>
          {nama}
        </button>
      </LateHtml>
        </group>
      </group>
    </group>
  )
}

export default function Penanda({ daftar }) {
  const aktif = useContext(PenandaCtx), utama = useContext(LabelCtx)
  if (!aktif || !utama) return null
  return daftar.map((p, i) => <Pin key={p.nama} no={i + 1} {...p} />)
}
