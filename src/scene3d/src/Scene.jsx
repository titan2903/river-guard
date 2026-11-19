import { Component, createContext, useContext, useEffect, useMemo, useRef, useState } from 'react'
import { CanvasTexture, Color, MathUtils, Object3D, RepeatWrapping, SRGBColorSpace, Shape, Vector3 } from 'three'
import { useFrame, useThree } from '@react-three/fiber'
import { Html, useGLTF } from '@react-three/drei'
import { f, fase } from './Panel.jsx'
import Aliran from './Aliran.jsx'
import { Sorot } from './Interaksi.jsx'
import { LAPIS_PRESENTASI, TeknisCtx, TINGGI_PANDANG, pasangGrid } from './Ilustrasi.jsx'
import Penanda, { PenandaCtx } from './Penanda.jsx'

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
export const KAMERA_CV = [X_SENSOR, BASE + 2.08, -0.2]   // lensa kamera CV, di bawah kotak "kamera" model titik-ukur (buat-aset.py); dipakai Citra.jsx
export const RAMBU = [KP4[1] - 5, BASE - DALAM, 0]   // rambu duga berdiri di dasar KP4 (angka 0), muka menghadap kamera S
const TERPAKAI = [KP4, ...KP, SUMP]
export const AIR = '#3a7d6e'   // air jernih kehijauan (tampilan.JERNIH di src/sim); warna sebenarnya dari simulator
const LABEL_JARAK = 80         // jarak acuan ukuran label (huruf 12 px pada 80 m), lihat ukuranLabel

// Model dari src/blender/buat-aset.py. Di-clone agar satu model bisa dipakai di beberapa tempat.
const url = (name) => `${import.meta.env.BASE_URL}models/${name}.glb`
export function useModel(name) {
  const { scene } = useGLTF(url(name))
  const gl = useThree((s) => s.gl)
  const obj = useMemo(() => {
    const o = scene.clone(true)
    o.traverse((m) => { if (m.isMesh) m.castShadow = m.receiveShadow = true })
    return o
  }, [scene])
  useEffect(() => { gl.shadowMap.needsUpdate = true }, [gl, obj])   // peta bayangan beku (main.jsx): gambar ulang saat model masuk
  return obj
}
// Komponen yang memuat model dipisah dari komponen ber-label: drei <Html> tidak muncul bila komponennya sendiri suspend.
// Pedoman threejs-loaders: kegagalan muat harus tertangkap. useGLTF melempar galat bila .glb gagal; tanpa batas ini
// seluruh Canvas jatuh. Model yang gagal tidak digambar (header menampilkan "gagal memuat …" dari useProgress).
class AmanModel extends Component {
  state = { gagal: false }
  static getDerivedStateFromError() { return { gagal: true } }
  componentDidCatch(e) { console.error('model 3D gagal dimuat:', e?.message ?? e) }
  render() { return this.state.gagal ? null : this.props.children }
}
const aman = (Isi) => function Aman(props) { return <AmanModel><Isi {...props} /></AmanModel> }

export const Model = aman(function ModelIsi({ name, ...props }) {
  return <primitive object={useModel(name)} {...props} />
})
;['gerbang', 'titik-ukur', 'pompa', 'silo-kapur', 'rambu-duga', 'tangki'].forEach((n) => useGLTF.preload(url(n)))   // ; di depan: baris sebelumnya ekspresi (aman(...)) tanpa titik koma

// Kamera virtual dan generator citra merender Scene tanpa label HTML (label bukan bagian dunia 3D).
export const LabelCtx = createContext(true)
// rinci = label sekunder (bak, pompa, rambu): disembunyikan saat kamera jauh agar label tidak menumpuk di tampilan kecil.
const RINCI_JARAK = 85   // m dari kamera; histeresis ±5 m agar tidak berkedip
export function Label({ position, children, rinci = false }) {
  if (!useContext(LabelCtx)) return null
  return <LabelIsi position={position} rinci={rinci}>{children}</LabelIsi>
}
const _v = new Vector3()
// Ukuran huruf mengecil menurut jarak (setara distanceFactor) tetapi dibatasi 9–14 px agar tidak raksasa saat kamera dekat.
const ukuranLabel = (d) => Math.min(14, Math.max(9, (12 * LABEL_JARAK) / Math.max(d, 1)))
function LabelIsi({ position, children, rinci }) {
  const grup = useRef(), kotak = useRef(), lihat = useRef(true)
  const [, setLihat] = useState(true)
  useFrame(({ camera, size }) => {
    if (!grup.current) return
    // kamera ortografis: jarak setara dari zoom (posisinya jauh dan tetap)
    const d = camera.isOrthographicCamera ? size.height / (TINGGI_PANDANG * camera.zoom) : camera.position.distanceTo(grup.current.getWorldPosition(_v))
    if (kotak.current) kotak.current.style.fontSize = `${ukuranLabel(d).toFixed(1)}px`   // langsung ke DOM, tanpa render ulang
    if (!rinci) return
    const baru = lihat.current ? d < RINCI_JARAK + 5 : d < RINCI_JARAK - 5
    if (baru !== lihat.current) { lihat.current = baru; setLihat(baru) }
  })
  return (
    <group ref={grup} position={position}>
      {lihat.current && (
        <LateHtml center zIndexRange={[5, 0]}>
          <div ref={kotak} style={{ background: '#000a', color: '#fff', padding: '2px 6px', borderRadius: 4, fontSize: 12, whiteSpace: 'nowrap' }}>{children}</div>
        </LateHtml>
      )}
    </group>
  )
}

// shortcut: drei <Html> yang ikut commit pertama scene kadang kosong (root-nya ter-unmount); dipasang satu commit kemudian.
// Hapus bila drei sudah memperbaikinya (diuji dengan drei 10.7.9 + React 19.3.1).
export function LateHtml(props) {
  const [ready, setReady] = useState(false)
  useEffect(() => setReady(true), [])
  return ready && <Html {...props} />
}

// --- Riak permukaan air (kanvas utama saja): normal muka atas digeser gelombang sinus di koordinat dunia, jadi
// kotak air tanpa subdivisi tetap beriak lewat pantulan cahaya. Warna dan opasitas (kekeruhan dari simulator) tidak diubah;
// kamera virtual dan generator citra (LabelCtx false) memakai material polos, jadi citra Edge AI tidak terpengaruh.
const WAKTU_AIR = { value: 0 }   // satu uniform dipakai bersama semua material air
const riak = (alir) => (shader) => {   // alir: kecepatan arus searah +x (m/s visual); 0 = kolam tenang
  shader.uniforms.uWaktu = WAKTU_AIR
  shader.uniforms.uAlir = { value: alir }
  shader.vertexShader = 'varying vec3 vPosDunia; varying vec3 vNormDunia;\n' + shader.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
    vPosDunia = (modelMatrix * vec4(transformed, 1.0)).xyz;
    vNormDunia = normalize(mat3(modelMatrix) * objectNormal);`)
  shader.fragmentShader = 'uniform float uWaktu; uniform float uAlir; varying vec3 vPosDunia; varying vec3 vNormDunia;\n' + shader.fragmentShader.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
    if (vNormDunia.y > 0.5) {   // hanya muka atas; sisi kotak air tetap rata
      vec2 p = vPosDunia.xz - vec2(uWaktu * uAlir, 0.0);
      float t = uWaktu;
      float a = cos(dot(p, vec2(1.3, 0.4)) + t * 1.6), b = cos(dot(p, vec2(-0.5, 1.7)) - t * 1.3), c = cos(dot(p, vec2(0.9, 0.9)) * 1.8 - t * 2.1);
      vec2 g = (vec2(1.3, 0.4) * a + vec2(-0.5, 1.7) * b + vec2(0.9, 0.9) * 1.8 * c * 0.4) * 0.06;   // gradien tinggi riak
      normal = normalize((viewMatrix * vec4(normalize(vec3(-g.x, 1.0, -g.y)), 0.0)).xyz);
    }`)
}
const RIAK_KOLAM = riak(0), RIAK_ALIR = riak(1.2)

// --- Tekstur beton prosedural (CanvasTexture, tanpa file gambar) untuk dinding/dasar kolam dan saluran, kanvas utama saja.
// Abu-abu terang (±0,8–1) dikalikan warna material, jadi warna tema tetap. Dipetakan triplanar di koordinat dunia
// (4 m per ulangan) agar dinding 60 m tidak tampak melar seperti UV kotak bawaan.
let _beton = null
function teksturBeton() {
  if (_beton) return _beton
  const n = 256, cv = document.createElement('canvas'); cv.width = cv.height = n
  const g = cv.getContext('2d'), img = g.createImageData(n, n)
  let acak = 12345   // LCG berbiji tetap: pola sama di setiap muat (citra demo konsisten)
  const r = () => ((acak = (acak * 1664525 + 1013904223) >>> 0) / 4294967296)
  for (let i = 0; i < n * n; i++) { const v = 214 + r() * 34; img.data.set([v, v, v, 255], i * 4) }
  g.putImageData(img, 0, 0)
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(90,90,90,${0.08 + r() * 0.12})`; g.beginPath(); g.arc(r() * n, r() * n, 0.6 + r() * 1.6, 0, 7); g.fill() }   // pori
  g.fillStyle = 'rgba(80,80,80,0.18)'; g.fillRect(0, 0, n, 2); g.fillRect(0, 0, 2, n)   // sambungan panel bekisting tiap 4 m
  const t = new CanvasTexture(cv)
  t.colorSpace = SRGBColorSpace; t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = 4
  return (_beton = t)
}
function beton(shader) {
  shader.uniforms.tBeton = { value: teksturBeton() }
  shader.vertexShader = 'varying vec3 vPosB; varying vec3 vNormB;\n' + shader.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
    vPosB = (modelMatrix * vec4(transformed, 1.0)).xyz;
    vNormB = normalize(mat3(modelMatrix) * objectNormal);`)
  shader.fragmentShader = 'uniform sampler2D tBeton; varying vec3 vPosB; varying vec3 vNormB;\n' + shader.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
    vec3 w = pow(abs(normalize(vNormB)), vec3(4.0)); w /= (w.x + w.y + w.z);
    vec3 p = vPosB / 4.0;
    vec3 tb = texture2D(tBeton, p.zy).rgb * w.x + texture2D(tBeton, p.xz).rgb * w.y + texture2D(tBeton, p.xy).rgb * w.z;
    diffuseColor.rgb *= tb;`)
}
// material dinding/dasar: bertekstur di kanvas utama, polos di kamera virtual dan generator citra
function MatBeton({ color }) {
  const utama = useContext(LabelCtx)
  return <meshStandardMaterial key={utama ? 'beton' : 'polos'} onBeforeCompile={utama ? beton : undefined} color={color} roughness={0.95} />
}
// semua pemakai memanggil ini; nilai sama per frame (jam root R3F yang sama), jadi penulisan ganda tidak masalah
function useJamAir(aktif) { useFrame(({ clock }) => { if (aktif) WAKTU_AIR.value = clock.elapsedTime }) }

function Channel({ from, to, z = 0, color, wall }) {
  const len = to - from
  const utama = useContext(LabelCtx)
  useJamAir(utama)
  return (
    <group position={[(from + to) / 2, 0, z]}>
      <mesh receiveShadow><boxGeometry args={[len, 0.6, 1.6]} /><MatBeton color={wall} /></mesh>
      <mesh position={[0, 0.31, 0]}><boxGeometry args={[len, 0.02, 1.2]} /><meshStandardMaterial key={utama ? 'riak' : 'polos'} onBeforeCompile={utama ? RIAK_ALIR : undefined} color={color} transparent opacity={0.85} roughness={0.25} /></mesh>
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
        <mesh key={i} position={[x, y, z]} receiveShadow><boxGeometry args={[a, DALAM, b]} /><MatBeton color={c.wall} /></mesh>
      ))}
      {[x0 - t / 2, x1 + t / 2].map((x, i) => (
        <mesh key={i} position={[x, y, 0]} receiveShadow><boxGeometry args={[t, DALAM, w]} /><MatBeton color={c.wall} /></mesh>
      ))}
      <mesh position={[cx, BASE - DALAM - 0.05, 0]} receiveShadow><boxGeometry args={[len, 0.1, w]} /><MatBeton color="#5c5247" /></mesh>
      <Air pusat={[cx, BASE - DALAM, 0]} ukuran={[len - 0.02, w - 0.02]} tinggi={h} warna={warna} opasitas={opasitas(keruh)} />
    </group>
  )
}

// Air kolam: kotak satuan diskalakan (muka air berubah -> hanya matriks, bukan geometri baru). Di kanvas utama muka air,
// warna, dan opasitas bergerak halus ke nilai simulator (MathUtils.damp, pedoman threejs-animation) alih-alih melompat
// tiap pesan. Kamera virtual/generator citra (LabelCtx false) memakai nilai persis: CV membaca muka air dan warna.
const _warna = new Color()
// children = geometri bertinggi 1 (default kotak satuan); dipakai ulang bejana S11 (silinder).
export function Air({ pusat: [x, y0, z], ukuran: [a, b], tinggi, warna, opasitas, children }) {
  const halus = useContext(LabelCtx)
  useJamAir(halus)
  const mesh = useRef(), mat = useRef()
  const [awal] = useState(() => ({ warna, opasitas }))   // prop tetap: R3F tidak menimpa nilai yang sedang dihaluskan
  const atur = (m, k, h, op) => {
    m.scale.set(a, Math.max(h, 1e-3), b); m.position.set(x, y0 + h / 2, z); m.visible = h > 0.01
    k.opacity = op
  }
  useFrame((_, dt) => {
    const m = mesh.current, k = mat.current
    if (!m || !k) return
    if (!halus) { atur(m, k, tinggi, opasitas); k.color.set(warna); return }
    atur(m, k, MathUtils.damp(m.scale.y, tinggi, 2, dt), MathUtils.damp(k.opacity, opasitas, 2, dt))
    k.color.lerp(_warna.set(warna), 1 - Math.exp(-2 * dt))   // = damp per kanal warna
  })
  return (
    <mesh ref={mesh} position={[x, y0 + tinggi / 2, z]} scale={[a, Math.max(tinggi, 1e-3), b]} visible={tinggi > 0.01}>
      {children ?? <boxGeometry />}
      {/* warna/opasitas awal saja; setelah itu diatur useFrame (prop tidak ditulis ulang tiap render) */}
      <meshStandardMaterial key={halus ? 'riak' : 'polos'} onBeforeCompile={halus ? RIAK_KOLAM : undefined} ref={mat} color={awal.warna} opacity={awal.opasitas} transparent depthWrite={false} roughness={0.25} />
    </mesh>
  )
}

// Tanah dengan lubang kolam (bidang XY diputar -90° di X: y bentuk -> -z dunia, lubang simetris di z).
function Tanah({ c }) {
  // grid shader hanya di kanvas utama saat gaya teknis; kamera virtual/generator citra tetap tanah polos
  const teknis = useContext(TeknisCtx), utama = useContext(LabelCtx)
  const grid = teknis && utama
  const muat = useMemo(() => (grid ? pasangGrid(c.text) : undefined), [grid, c.text])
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
      <shapeGeometry args={[geo]} />
      <meshStandardMaterial key={grid ? `grid${c.text}` : 'polos'} color={c.ground} onBeforeCompile={muat}
        customProgramCacheKey={grid ? () => `grid${c.text}` : undefined} />
    </mesh>
  )
}

// Sorotan peristiwa (kanvas utama saja): saat `kunci` berganti ke nilai bukan-null (target gerbang, fase KP4, alarm),
// cincin berdenyut melebar selama DENYUT_S detik dan teks melayang. tetap = peringatan berlangsung (alarm KP4, luapan,
// L0, alarm L2): teks tetap tampil selama kunci bukan null. Nilai awal saat halaman dimuat tidak memicu denyut.
const DENYUT_S = 6
function Denyut({ kunci, posisi, r = 2, warna, teks, tetap = false, naik = 1.5 }) {
  const utama = useContext(LabelCtx)
  // peringatan yang sudah aktif saat dimuat: teks langsung tampil, tanpa denyut
  const [mulai, setMulai] = useState(() => (tetap && kunci != null ? -Infinity : null))
  const awal = useRef(kunci), cincin = useRef()
  useEffect(() => {
    if (kunci === awal.current) return
    awal.current = kunci
    setMulai(kunci == null ? null : performance.now())
  }, [kunci])
  useFrame(() => {
    if (mulai == null || !cincin.current) return
    const e = (performance.now() - mulai) / 1000
    cincin.current.visible = e <= DENYUT_S
    if (e > DENYUT_S) { if (!tetap) setMulai(null); return }
    const fasa = e % 1   // satu denyut per detik
    cincin.current.scale.setScalar(1 + fasa * 3)
    cincin.current.material.opacity = (1 - fasa) * (1 - e / DENYUT_S) * 0.9
  })
  if (!utama) return null
  // Html tetap terpasang dan hanya disembunyikan: melepas drei <Html> bersamaan dengan label lain saat rekaman dilompati
  // memicu galat React "removeChild ... not a child of this node"
  const aktif = mulai != null
  return (
    <group position={posisi}>
      <mesh ref={cincin} rotation={[-Math.PI / 2, 0, 0]} renderOrder={5} visible={aktif && mulai !== -Infinity}>
        <ringGeometry args={[r, r * 1.25, 64]} />
        <meshBasicMaterial color={warna} transparent depthWrite={false} toneMapped={false} />
      </mesh>
      <Html center position={[0, naik, 3]} zIndexRange={[20, 10]} style={{ pointerEvents: 'none' }}>
        <div style={{ display: aktif ? 'block' : 'none', background: warna, color: '#fff', padding: '4px 10px', borderRadius: 6, fontSize: 15, fontWeight: 700, whiteSpace: 'nowrap', boxShadow: '0 2px 8px #0005' }}>{teks}</div>
      </Html>
    </group>
  )
}

// Pintu sorong bermotor di titik penaatan: daun gerbang.glb melintang saluran, naik (lepas) / turun (tutup, air ditahan di KP4).
const Gate = aman(function GateIsi({ posisi }) {
  const obj = useModel('gerbang')
  const daun = useMemo(() => { const d = obj.getObjectByName('daun'); d.rotation.y = Math.PI / 2; return d }, [obj])
  useFrame(({ gl }, dt) => {   // posisi 0 = terbuka (daun terangkat 1 m), 1 = tertutup; lerp = visual waktu aktuasi
    const target = 0.55 + (1 - posisi) * 1.0
    const y0 = daun.position.y
    daun.position.y = MathUtils.damp(y0, target, 2, dt)   // pedoman threejs-animation: eksponensial, bebas frame rate
    const langkah = daun.position.y - y0
    if (Math.abs(langkah) > 1e-4) gl.shadowMap.needsUpdate = true   // daun bergerak: peta bayangan beku digambar ulang
  })
  return <primitive object={obj} position={[X_GATE, BASE, 0]} />
})

const PumpModel = aman(function PumpModelIsi({ on }) {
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
})

function Pump({ position, on, nama, ly = 1.5 }) {
  return (
    <group position={position}>
      <PumpModel on={on} />
      <Label position={[0, ly, 0]} rinci>{nama}: {on ? 'ON' : 'off'}</Label>
    </group>
  )
}

// Kekasaran per jenis permukaan (kanvas utama saja; kamera virtual dan generator citra memakai bawaan roughness 1 agar
// citra Edge AI tetap seperti saat dikalibrasi). Model GLB sudah membawa nilai sendiri dari Blender (baja 0,6/0,4 dst.).
const KASAR = { pipa: 0.55, tangki: 0.6, larutan: 0.3 }   // HDPE pipa/tangki: plastik agak licin; muka larutan cair
const useKasar = (jenis) => (useContext(LabelCtx) ? KASAR[jenis] : 1)

// Pipa resirkulasi KP4 -> KP1 di belakang kolam (z negatif); hijau saat pompa resirkulasi jalan.
const Z_PIPA = -KP4[2] / 2 - 3
function Pipa({ on, c }) {
  const kasar = useKasar('pipa')
  const warna = on ? '#3fb950' : c.wall
  const ruas = [[[KP4[0] + 4, Z_PIPA], [KP[0][0] + 1, Z_PIPA]], [[KP4[0] + 4, Z_PIPA], [KP4[0] + 4, -KP4[2] / 2]], [[KP[0][0] + 1, Z_PIPA], [KP[0][0] + 1, -KP[0][2] / 2]]]
  return ruas.map(([a, b], i) => <RuasPipa key={i} a={a} b={b} r={0.125} warna={warna} emissive={on ? '#1d5a26' : '#000000'} kasar={kasar} />)
}

// Satu ruas pipa bulat lurus (sumbu x atau z) di ketinggian pipa, dengan bola sambungan di kedua ujung sebagai siku.
// Silinder bawaan bersumbu Y: diputar 90° di X agar sejajar z, lalu grup diputar 90° di Y untuk ruas sejajar x.
const SISI_PIPA = 16   // segmen keliling: cukup bulat dari jarak preset kamera
function RuasPipa({ a: [xa, za], b: [xb, zb], r, warna, emissive = '#000000', kasar }) {
  const p = { color: warna, emissive, roughness: kasar }
  return (
    <group position={[(xa + xb) / 2, BASE + 0.25, (za + zb) / 2]} rotation={[0, xa === xb ? 0 : Math.PI / 2, 0]}>
      <mesh rotation={[Math.PI / 2, 0, 0]} castShadow><cylinderGeometry args={[r, r, Math.hypot(xb - xa, zb - za), SISI_PIPA]} /><meshStandardMaterial {...p} /></mesh>
      {[-1, 1].map((k) => (
        <mesh key={k} position={[0, 0, (k * Math.hypot(xb - xa, zb - za)) / 2]}><sphereGeometry args={[r * 1.15, SISI_PIPA, 8]} /><meshStandardMaterial {...p} /></mesh>
      ))}
    </group>
  )
}

// Unit bak larutan di belakang KP4 (masukan mentor CP3): satu bak per larutan + bak air bersih + bak pencampur pada loop
// KP4. Air bersih hanya pelarut kapur/flokulan/asam, bukan pengencer air limbah (PP 22/2021 Pasal 138 ayat (2) huruf h
// angka 2). Visual saja: di model, pencampuran terjadi di KP4 (τ 120 s). Di luar bingkai kamera virtual titik ukur S.
const Z_BAK = Z_PIPA - 6
const BAK = [['Air bersih (pelarut)', -42, '#9fd3ea', 'air'], ['Slurry kapur', -35.5, '#e8e4d8', 'kapur'],
  ['Asam H₂SO₄ encer', -29, '#e9d98b', 'asam'], ['Larutan flokulan', -22.5, '#cfd6dc', 'flokulan']]
const X_MIXER = -16.5

function Bak({ x, z = Z_BAK, r = 1.4, h = 2.2, ly = 1.2, isi, on, nama, c }) {
  const kTangki = useKasar('tangki'), kLarutan = useKasar('larutan')
  return (
    <group position={[x, BASE, z]}>
      <mesh position={[0, h / 2, 0]} castShadow><cylinderGeometry args={[r, r, h, 24, 1, true]} /><meshStandardMaterial color={c.wall} side={2} roughness={kTangki} /></mesh>
      <mesh position={[0, h * 0.4, 0]}><cylinderGeometry args={[r * 0.95, r * 0.95, h * 0.8, 24]} /><meshStandardMaterial color={isi} emissive={on ? isi : '#000000'} emissiveIntensity={on ? 0.35 : 0} roughness={kLarutan} /></mesh>
      <Label position={[0, h + ly, 0]} rinci>{nama}: {on ? 'aktif' : 'siaga'}</Label>
    </group>
  )
}

function Ruas({ a, b, on, c }) {
  return <RuasPipa a={a} b={b} r={0.09} warna={on ? '#3fb950' : c.wall} kasar={useKasar('pipa')} />
}

function UnitBak({ s, warnaKP4, c }) {
  const p = s.pompa, larutan = p.kapur || p.asam || p.flokulan
  const aktif = { air: larutan, kapur: p.kapur, asam: p.asam, flokulan: p.flokulan }
  return (
    <>
      {BAK.map(([nama, x, isi, kunci], i) => <Bak key={kunci} x={x} ly={i % 2 ? 3.2 : 1.2} isi={isi} on={aktif[kunci]} nama={nama} c={c} />)}
      <Ruas a={[BAK[0][1], Z_BAK + 1.8]} b={[X_MIXER, Z_BAK + 1.8]} on={larutan} c={c} />
      {BAK.map(([, x, , kunci]) => <Ruas key={kunci} a={[x, Z_BAK + 1.4]} b={[x, Z_BAK + 1.8]} on={aktif[kunci]} c={c} />)}
      <Bak x={X_MIXER} z={Z_BAK + 1.8} r={2} h={2.6} isi={warnaKP4} on={larutan} nama="Bak pencampur (loop KP4)" c={c} />
      <Ruas a={[X_MIXER, Z_BAK + 3.8]} b={[X_MIXER, -KP4[2] / 2]} on={larutan} c={c} />
      <Model name="silo-kapur" position={[BAK[1][1], BASE, Z_BAK - 4]} />
      {BAK.slice(1).map(([, x, , kunci]) => <group key={kunci} position={[x + 1.9, 0, Z_BAK]}><PumpModel on={aktif[kunci]} /></group>)}
    </>
  )
}

const pusat = ([x0, x1]) => (x0 + x1) / 2
// Tata letak untuk lapisan aliran (Aliran.jsx): muka air saluran dan sumbu pipa larutan/resirkulasi
// Preset kamera (main.jsx): posisi kamera dan titik tuju per bagian scene, dari tata letak di atas
// Urutan = urutan aliran (tombol ◀ ▶ di main.jsx). Kamera agak ke hilir (+x) agar saluran masuk dan keluar ikut terlihat.
const dekat = (k, tinggi, mundur, geser = 3) => ({ cam: [pusat(k) + geser, tinggi, mundur], target: [pusat(k), BASE - 1, 0] })
export const PRESET = {
  sump: { nama: 'Sump pit', ket: 'Sump pit: air larian dan air asam tambang dari pit ditampung, lalu mengalir ke kolam pengendap.', ...dekat(SUMP, 7, 10, 2) },
  kp1: { nama: 'KP1', ket: 'KP1: kolam pengendap pertama; partikel kasar (TSS) mulai mengendap.', ...dekat(KP[0], 11, 15) },
  kp2: { nama: 'KP2', ket: 'KP2: kolam pengendap kedua; pengendapan berlanjut.', ...dekat(KP[1], 11, 15) },
  kp3: { nama: 'KP3', ket: 'KP3: kolam pengendap ketiga, sebelum air masuk ke kolam penaatan.', ...dekat(KP[2], 11, 15) },
  kp4: { nama: 'KP4', ket: 'KP4 kolam penaatan (2.000 m³): saat gerbang tutup, air ditahan di sini dan diolah per batch: kapur, endap + pisah lumpur, asam, verifikasi lab Fe/Mn.', ...dekat(KP4, 20, 26, 5) },
  bak: { nama: 'Unit bak', ket: 'Unit bak: slurry kapur, asam H₂SO₄ encer, dan flokulan (air bersih hanya pelarut) dicampur di bak pencampur, lalu masuk ke KP4.', cam: [pusat([BAK[0][1], X_MIXER]), 13, Z_BAK + 17], target: [pusat([BAK[0][1], X_MIXER]), 1, Z_BAK] },
  s: { nama: 'Titik ukur S', ket: 'Titik ukur S: sensor pH, turbiditas (→ TSS), konduktivitas, debit flume, dan kamera Edge AI membaca air sebelum gerbang.', cam: [X_SENSOR + 4, 5, 9], target: [X_SENSOR, 0.3, -0.5] },
  gerbang: { nama: 'Gerbang', ket: 'Gerbang outlet (Kepmen ESDM 1827): tutup bila L0, L1, atau L2 meminta; buka bila semua normal ≥ 60 s. Air yang lolos mengalir ke sungai.', cam: [X_GATE + 8, 6, 10], target: [X_GATE + 1, 0.5, 0] },
}
// Penanda komponen (Penanda.jsx), urut mengikuti aliran. Tinggi pin bertingkat agar pin di titik S tidak menumpuk.
const PENANDA = [
  { nama: 'Sump pit', peran: 'Penampung air larian dan air asam tambang dari pit', kat: 'kolam', posisi: [pusat(SUMP), BASE, 0], tinggi: 6, fokus: 'sump' },
  { nama: 'KP1', peran: 'Kolam pengendap 1: partikel kasar mengendap', kat: 'kolam', posisi: [pusat(KP[0]), BASE, 0], tinggi: 6, fokus: 'kp1' },
  { nama: 'KP2', peran: 'Kolam pengendap 2', kat: 'kolam', posisi: [pusat(KP[1]), BASE, 0], tinggi: 6, fokus: 'kp2' },
  { nama: 'KP3', peran: 'Kolam pengendap 3', kat: 'kolam', posisi: [pusat(KP[2]), BASE, 0], tinggi: 6, fokus: 'kp3' },
  { nama: 'KP4 kolam penaatan', peran: 'Batch ditahan dan diolah: kapur, endap + pisah lumpur, asam, verifikasi lab Fe/Mn', kat: 'olah', posisi: [pusat(KP4) - 8, BASE, 6], tinggi: 6, fokus: 'kp4' },
  { nama: 'Rambu duga 0–2,5 m', peran: 'Skala muka air KP4 yang dibaca kamera CV', kat: 'ukur', posisi: [RAMBU[0], BASE, RAMBU[2]], tinggi: 3, fokus: 's' },
  { nama: 'Tangki larutan', peran: 'Air bersih (pelarut), slurry kapur, asam H₂SO₄ encer, flokulan', kat: 'olah', posisi: [-32, BASE + 2.2, Z_BAK], tinggi: 5, fokus: 'bak' },
  { nama: 'Bak pencampur', peran: 'Mencampur larutan lalu mengalirkannya ke KP4 (loop KP4)', kat: 'olah', posisi: [X_MIXER, BASE + 2.6, Z_BAK + 1.8], tinggi: 4, fokus: 'bak' },
  { nama: 'Pompa resirkulasi', peran: 'Memompa batch gagal verifikasi kembali ke KP1', kat: 'olah', posisi: [KP4[0] + 4, BASE, Z_PIPA - 1.5], tinggi: 4, fokus: 'kp4' },
  { nama: 'Sensor titik ukur S', peran: 'pH, turbiditas (→ TSS), konduktivitas, debit flume', kat: 'ukur', posisi: [X_SENSOR, BASE + 1, -1.1], tinggi: 11.5, fokus: 's' },
  { nama: 'Kamera CV (Edge AI L2)', peran: 'Membaca kekeruhan, indeks oranye Fe(OH)₃, dan muka air dari rambu duga', kat: 'ukur', posisi: KAMERA_CV, tinggi: 6.5, fokus: 's' },
  { nama: 'Gerbang outlet', peran: 'Pintu sorong bermotor; tutup bila L0/L1/L2 meminta (Kepmen ESDM 1827)', kat: 'gerbang', posisi: [X_GATE, BASE + 1.5, 0], tinggi: 5, fokus: 'gerbang' },
  { nama: 'Sungai', peran: 'Badan air penerima', kat: 'kolam', posisi: [X_GATE + 13, BASE, -6], tinggi: 4 },
]
const TATA = { SUMP, KP, KP4, X_GATE, Z_PIPA, Z_BAK, BAK, X_MIXER, Y_AIR: 0.34, Y_PIPA: BASE + 0.25 }
// tanpa muka_air_m (mock lama): muka dasar 0,8 m + level × (muka penuh 2,47 − 0,8) seperti simulator
export const mukaKolam = (k) => (typeof k.muka_air_m === 'number' ? k.muka_air_m : 0.8 + (k.level ?? 0) * (2.47 - 0.8))

export default function Scene({ state: s, theme: c }) {
  const adaPin = useContext(PenandaCtx), utama = useContext(LabelCtx)
  const pin = adaPin && utama   // pin bernama menggantikan label nama polos
  const k = s.kolam, tutup = s.gerbang.posisi >= 0.5, air = s.saluran.warna
  // opasitas = TSS benar air yang tampak (simulator tampilan); sensor.tss_mg_l hanya cadangan untuk mock lama
  const keruh = s.saluran.tss ?? s.sensor.tss_mg_l, keruhKP4 = k.tss ?? keruh
  const muka = mukaKolam(k)
  const luap = tutup && (k.level ?? 0) >= 0.999   // KP4 penuh + gerbang tutup -> pelimpah ke sungai (S7)
  return (
    <>
      <Tanah c={c} />

      {/* sump -> KP1-KP3 (statis 70 %) -> KP4. ASUMSI visual: warna/opasitas sump & KP1-KP3 memakai air yang tiba di S (tidak disimulasikan, §5.1) */}
      <Sorot nama="Sump pit · penampung air tambang dari pit" fokus="sump">
        <Kolam k={SUMP} muka={0.6 * DALAM} warna={air} keruh={keruh} c={c} />
      </Sorot>
      {!pin && <Label position={[pusat(SUMP), 1.5, 0]}>Sump pit</Label>}
      <Channel from={SUMP[1] + 0.3} to={KP[0][0] - 0.3} color={air} wall={c.wall} />
      {KP.map((kp, i) => (
        <group key={i}>
          <Sorot nama={`KP${i + 1} · kolam pengendap bertingkat`} fokus={`kp${i + 1}`}>
            <Kolam k={kp} muka={0.7 * DALAM} warna={air} keruh={keruh} c={c} />
          </Sorot>
          {!pin && <Label position={[pusat(kp), 1.5, 0]}>KP{i + 1}</Label>}
          <Channel from={kp[1] + 0.3} to={(KP[i + 1] ?? KP4)[0] - 0.3} color={air} wall={c.wall} />
        </group>
      ))}
      <Sorot nama="KP4 · kolam penaatan (batch ditahan & diolah di sini)" fokus="kp4">
        <Kolam k={KP4} muka={muka} warna={k.warna} keruh={keruhKP4} c={c} />
        <Endapan aktif={k.fase === 'endap'} muka={muka} />
        <Model name="rambu-duga" position={RAMBU} />
      </Sorot>
      <Label position={[pusat(KP4), 1, -KP4[2] / 2 - 1]}>KP4 kolam penaatan · isi {f((k.level ?? 0) * 100, 0)}% · muka air {f(muka, 2)} m</Label>
      {!pin && <Label position={[RAMBU[0], 0, RAMBU[2] + 6]} rinci>Rambu duga 0–2,5 m</Label>}

      {/* unit bak larutan + bak pencampur di belakang KP4; pompa resirkulasi KP4 -> KP1 */}
      <Sorot nama="Unit bak larutan · kapur, asam, flokulan, bak pencampur" fokus="bak">
        <UnitBak s={s} warnaKP4={k.warna} c={c} />
        <Pump position={[KP4[0] + 4, 0, Z_PIPA - 1.5]} on={s.pompa.resirkulasi} nama="Resirkulasi KP4→KP1" />
      </Sorot>
      <Pipa on={s.pompa.resirkulasi} c={c} />

      {/* saluran keluar: titik ukur S -> gerbang -> sungai */}
      <Channel from={KP4[1] + 0.3} to={X_GATE - 0.9} color={air} wall={c.wall} />
      <Sorot nama="Titik ukur S · sensor pH, turbiditas, konduktivitas, debit, kamera" fokus="s">
        <Model name="titik-ukur" position={[X_SENSOR, BASE, -1.1]} />
      </Sorot>
      <Label position={[X_SENSOR, 3, -1.1]} rinci>
        S · pH {f(s.sensor.ph)} · {f(s.sensor.turbiditas_ntu, 0)} NTU · TSS {f(s.sensor.tss_mg_l, 0)} mg/L · debit {f(s.sensor.debit_m3_hari, 0)} m³/hari
      </Label>
      <Sorot nama="Gerbang outlet · pintu sorong bermotor" fokus="gerbang">
        <Gate posisi={s.gerbang.posisi} />
      </Sorot>
      <Denyut kunci={s.gerbang.target} posisi={[X_GATE, 0.4, 0]} r={2.5} warna={s.gerbang.target === 'lepas' ? '#2e9e4f' : '#c62828'}
        teks={s.gerbang.target === 'lepas' ? 'Gerbang MEMBUKA · air ke sungai' : 'Gerbang MENUTUP · air ditahan'} />
      <Denyut kunci={k.fase} posisi={[pusat(KP4), 0.4, 0]} r={6} warna="#1f6fd1" teks={`KP4: ${fase(k.fase)}`} />
      {/* peringatan berlangsung: KP4 > 80 %, luapan ke sungai, L0 fail-safe, alarm AI edge (L2) */}
      <Denyut tetap kunci={k.alarm ? 'alarm' : null} posisi={[pusat(KP4), 0.4, 0]} r={9} naik={5} warna="#d08a00"
        teks={(k.level ?? 0) >= 0.999 ? 'KP4 PENUH · isi 100%' : `KP4 hampir penuh · isi ${f((k.level ?? 0) * 100, 0)}%`} />
      <Denyut tetap kunci={luap ? 'luap' : null} posisi={[X_GATE + 5, 0.4, 0]} r={3} naik={0.2} warna="#c62828" teks="LUAPAN ke sungai (KP4 penuh)" />
      <Denyut tetap kunci={s.gerbang.l0 ? 'l0' : null} posisi={[X_SENSOR, 0.4, -1.1]} r={2} warna="#c62828" teks="SENSOR MATI → fail-safe L0" />
      <Denyut tetap kunci={s.lapis?.L2?.alarm?.length ? s.lapis.L2.alarm.join('; ') : null} posisi={[X_SENSOR, 0.4, -1.1]} r={2.5} naik={2.6}
        warna="#d08a00" teks={`AI edge: ${s.lapis?.L2?.alarm?.join('; ')}`} />
      <Label position={[X_GATE, 2.9, 0]} rinci>G · alat penghenti aliran outlet (Kepmen ESDM 1827 Lamp. V huruf g) · {tutup ? 'TUTUP' : 'buka'} · {s.status.lapisan}: {s.status.keputusan}</Label>
      <Channel from={X_GATE + 0.9} to={X_GATE + 9} color={luap ? k.warna : tutup ? c.empty : air} wall={c.wall} />
      {luap && <Label position={[X_GATE + 5, 1.5, 0]}>PELIMPAH (luapan)</Label>}
      <Sungai warna={luap ? k.warna : '#2f6f8f'} />
      {!pin && <Label position={[X_GATE + 13, 1, -6]}>Sungai</Label>}
      <Aliran s={s} tata={TATA} />
      <Penanda daftar={PENANDA} />
    </>
  )
}

// Sungai: bidang datar; arus searah +x, riak hanya di kanvas utama
function Sungai({ warna }) {
  const utama = useContext(LabelCtx)
  useJamAir(utama)
  return (
    <mesh position={[X_GATE + 13, BASE + 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[6, 30]} />
      <meshStandardMaterial key={utama ? 'riak' : 'polos'} onBeforeCompile={utama ? RIAK_ALIR : undefined} color={warna} roughness={0.3} />
    </mesh>
  )
}

// Endapan flok/lumpur di KP4 selama fase "endap" (kanvas utama saja): partikel turun dari muka air ke dasar lalu muncul
// lagi di atas, memudar masuk/keluar mengikuti fase (MathUtils.damp, pedoman threejs-animation). ILUSTRASI: kecepatan
// dan jumlah partikel bukan v_s simulator (endap 2 jam dipadatkan ke ±6 s per siklus jatuh); lumpur tercatat di metrik
// simulator. Tidak dirender kamera virtual (LabelCtx false) agar citra Edge AI KP4 tidak berubah.
const N_ENDAP = 260, JATUH_S = 6
function Endapan({ aktif, muka }) {
  const utama = useContext(LabelCtx)
  const mesh = useRef(), mat = useRef(), kuat = useRef(0)
  const [acak] = useState(() => {   // posisi xz dan fase jatuh tetap per partikel; LCG berbiji tetap
    let a = 777; const r = () => ((a = (a * 1664525 + 1013904223) >>> 0) / 4294967296)
    return Array.from({ length: N_ENDAP }, () => [KP4[0] + 1 + r() * (KP4[1] - KP4[0] - 2), -KP4[2] / 2 + 1 + r() * (KP4[2] - 2), r(), 0.6 + r() * 0.8])
  })
  const bantu = useMemo(() => new Object3D(), [])
  useFrame(({ clock }, dt) => {
    const m = mesh.current
    if (!m) return
    kuat.current = MathUtils.damp(kuat.current, aktif ? 1 : 0, 1.5, dt)
    m.visible = kuat.current > 0.01
    if (!m.visible) return
    mat.current.opacity = 0.85 * kuat.current
    const dasar = BASE - DALAM, h = Math.max(0.05, Math.min(DALAM, muka))
    for (let i = 0; i < N_ENDAP; i++) {
      const [x, z, f, v] = acak[i]
      const jatuh = ((clock.elapsedTime / JATUH_S) * v + f) % 1   // 0 = muka air, 1 = dasar
      bantu.position.set(x, dasar + h * (1 - jatuh) + 0.04, z)
      bantu.scale.setScalar(0.08 + 0.06 * jatuh)   // flok membesar saat turun (koagulasi)
      bantu.updateMatrix()
      m.setMatrixAt(i, bantu.matrix)
    }
    m.instanceMatrix.needsUpdate = true
  })
  if (!utama) return null
  return (
    // frustumCulled false: bola batas dihitung dari matriks awal (semua di titik asal) dan tidak mengikuti partikel.
    // Lapis presentasi: pass normal GarisTepi melewatinya, jadi flok kecil tidak diberi garis tepi putih.
    <instancedMesh ref={mesh} args={[undefined, undefined, N_ENDAP]} frustumCulled={false} visible={false} onUpdate={(m) => m.layers.set(LAPIS_PRESENTASI)}>
      <icosahedronGeometry args={[1, 0]} />
      <meshStandardMaterial ref={mat} color="#8a5a2b" roughness={0.9} transparent opacity={0} depthWrite={false} />
    </instancedMesh>
  )
}

