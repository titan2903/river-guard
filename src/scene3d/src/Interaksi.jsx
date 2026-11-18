import { createContext, useContext, useEffect, useMemo, useRef, useState } from 'react'
import { Box3, BoxGeometry, EdgesGeometry, Vector3 } from 'three'
import { useFrame, useThree } from '@react-three/fiber'
import { Label, LabelCtx } from './Scene.jsx'

// Interaksi kanvas utama (rekomendasi-3d §3): preset kamera dengan transisi halus dan sorotan objek saat pointer di atasnya.
// Hanya di kanvas utama (LabelCtx true): kamera virtual dan generator citra Edge AI tidak memasang event maupun sorotan.

// Klik objek tersorot -> kamera terbang ke presetnya. Diisi App (main.jsx); null = tanpa fokus.
export const FokusCtx = createContext(null)

// Transisi eksponensial menuju preset; berhenti bila sudah dekat atau pengguna mulai menggeser kamera.
export function KameraRig({ tujuan }) {
  const { camera, controls } = useThree()
  const aktif = useRef(null)
  useEffect(() => { if (tujuan) aktif.current = { cam: new Vector3(...tujuan.cam), target: new Vector3(...tujuan.target) } }, [tujuan])
  useEffect(() => {
    if (!controls) return undefined
    const batal = () => { aktif.current = null }
    controls.addEventListener('start', batal)
    return () => controls.removeEventListener('start', batal)
  }, [controls])
  useFrame((_, dt) => {
    const a = aktif.current
    if (!a || !controls) return
    const k = 1 - Math.exp(-dt * 3.5)
    camera.position.lerp(a.cam, k)
    controls.target.lerp(a.target, k)
    controls.update()
    if (camera.position.distanceTo(a.cam) < 0.05 && controls.target.distanceTo(a.target) < 0.05) aktif.current = null
  })
  return null
}

// Pembungkus objek yang dapat disorot. Grup ini sendiri tidak bertransformasi, jadi kotak dunia = kotak lokal.
export function Sorot({ nama, fokus, children }) {
  const tampil = useContext(LabelCtx)
  if (!tampil) return children
  return <SorotIsi nama={nama} fokus={fokus}>{children}</SorotIsi>
}

function SorotIsi({ nama, fokus, children }) {
  const grup = useRef()
  const pilih = useContext(FokusCtx)
  const [kotak, setKotak] = useState(null)
  const bisaFokus = Boolean(pilih && fokus)
  useEffect(() => () => { document.body.style.cursor = '' }, [])
  const masuk = (e) => {
    e.stopPropagation()
    const b = new Box3().setFromObject(grup.current)
    setKotak({ pusat: b.getCenter(new Vector3()).toArray(), ukuran: b.getSize(new Vector3()).addScalar(0.6).toArray(), atas: b.max.y })
    document.body.style.cursor = bisaFokus ? 'pointer' : ''
  }
  const keluar = () => { setKotak(null); document.body.style.cursor = '' }
  const klik = (e) => { if (bisaFokus) { e.stopPropagation(); pilih(fokus) } }
  return (
    <>
      <group ref={grup} onPointerOver={masuk} onPointerOut={keluar} onClick={klik}>{children}</group>
      {kotak && <Sorotan {...kotak} nama={nama} bisaFokus={bisaFokus} />}
    </>
  )
}

const TANPA_RAYCAST = () => null   // sorotan tidak ikut di-raycast (mencegah kedip over/out)

function Sorotan({ pusat, ukuran, atas, nama, bisaFokus }) {
  const garis = useMemo(() => new EdgesGeometry(new BoxGeometry(...ukuran)), [ukuran])
  useEffect(() => () => garis.dispose(), [garis])
  return (
    <>
      <mesh position={pusat} raycast={TANPA_RAYCAST} renderOrder={20}>
        <boxGeometry args={ukuran} />
        <meshBasicMaterial color="#58a6ff" transparent opacity={0.1} depthWrite={false} />
      </mesh>
      <lineSegments position={pusat} geometry={garis} raycast={TANPA_RAYCAST} renderOrder={21}>
        <lineBasicMaterial color="#58a6ff" />
      </lineSegments>
      <Label position={[pusat[0], atas + 1.5, pusat[2]]}>{nama}{bisaFokus ? ' · klik untuk fokus' : ''}</Label>
    </>
  )
}
