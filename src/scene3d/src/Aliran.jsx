import { createContext, useContext, useEffect, useMemo, useRef } from 'react'
import { AdditiveBlending, CatmullRomCurve3, Color, MathUtils, ShaderMaterial, Vector3 } from 'three'
import { useFrame } from '@react-three/fiber'
import { LabelCtx } from './Scene.jsx'
import { LAPIS_PRESENTASI } from './Ilustrasi.jsx'

// Lapisan presentasi: pulsa aliran bergerak di sepanjang saluran dan pipa (rekomendasi-3d §1). Hanya di kanvas utama
// (LabelCtx true); kamera virtual dan generator citra Edge AI tidak merendernya, jadi warna/opasitas air yang dibaca
// CV tidak berubah. Kecepatan pulsa = visual relatif (bukan skala m/s sebenarnya).

const VERT = /* glsl */ `
varying vec2 vUv;
void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`

// uv.x berjalan 0 -> 1 di sepanjang tabung; pulsa = pita terang yang bergeser searah aliran
const FRAG = /* glsl */ `
uniform float uFase;
uniform float uUlang;
uniform float uKuat;
uniform vec3 uWarna;
varying vec2 vUv;
void main() {
  float p = fract(vUv.x * uUlang - uFase);
  float pita = smoothstep(0.0, 0.35, p) * (1.0 - smoothstep(0.35, 0.55, p));
  float a = (0.12 + 0.88 * pita) * uKuat;
  if (a < 0.01) discard;
  gl_FragColor = vec4(uWarna * (0.6 + 0.8 * pita), a);
  // pedoman threejs-shaders: uWarna linear; tanpa dua include ini gaya standar (render ke layar) tidak di-tone-map dan
  // tidak dikodekan ke sRGB, jadi pulsa lebih gelap daripada di gaya teknis (render target linear + komposit)
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`

export function Tabung({ titik, r = 0.12, warna = '#7fdcff', laju = 0, jarakPulsa = 3 }) {
  const kunci = JSON.stringify(titik)
  const { geo, mat } = useMemo(() => {
    const kurva = new CatmullRomCurve3(titik.map((p) => new Vector3(...p)), false, 'catmullrom', 0)
    const panjang = kurva.getLength()
    const m = new ShaderMaterial({
      vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, blending: AdditiveBlending,
      uniforms: { uFase: { value: 0 }, uUlang: { value: panjang / jarakPulsa }, uKuat: { value: 0 }, uWarna: { value: new Color(warna) } },
    })
    // ±2 segmen per meter agar belokan pipa tetap tajam (tension 0 ≈ garis lurus antar titik)
    return { geo: [kurva, Math.max(8, Math.round(panjang * 2)), r, 8, false], mat: m }
  }, [kunci, r, warna, jarakPulsa])   // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => () => mat.dispose(), [mat])   // material lewat prop: fiber tidak men-dispose-nya (pedoman threejs-fundamentals)
  const kuat = useRef(0)
  useFrame((_, dt) => {
    const u = mat.uniforms
    u.uFase.value = (u.uFase.value + dt * laju) % 1000   // fase diakumulasi: perubahan laju tidak membuat pulsa melompat
    kuat.current = MathUtils.damp(kuat.current, laju > 0.01 ? 1 : 0, 3, dt)   // pudar halus saat aliran berhenti (bebas frame rate)
    u.uKuat.value = kuat.current
  })
  // lapis presentasi: tidak ikut pass normal outline (Ilustrasi.jsx)
  return <mesh material={mat} renderOrder={10} onUpdate={(m) => m.layers.set(LAPIS_PRESENTASI)}><tubeGeometry args={geo} /></mesh>
}

// Mode "Uji aliran" (tombol di main.jsx): semua jalur larutan dan resirkulasi dianimasikan untuk demo visual. Hanya
// lapisan ini yang terpengaruh: status pompa, lampu, label, dan simulator tetap mengikuti data sebenarnya.
export const UjiAliranCtx = createContext(false)

// Aliran utama: laju relatif terhadap debit rancangan 5.000 m³/hari; outlet setelah gerbang ikut bukaan (1 − posisi).
export default function Aliran({ s, tata }) {
  const tampil = useContext(LabelCtx)
  const uji = useContext(UjiAliranCtx)
  // flume di titik ukur S membaca 0 saat gerbang tutup, padahal air tetap masuk ke KP4 (isi naik). Saluran masuk memakai
  // debit terakhir yang terbaca saat gerbang terbuka; shortcut: ASUMSI debit masuk tetap, sebelum data pertama = rancangan.
  const masuk = useRef(5000)
  if (!tampil) return null
  const { SUMP, KP, KP4, X_GATE, Z_PIPA, Z_BAK, BAK, X_MIXER, Y_AIR, Y_PIPA } = tata
  const buka = 1 - Math.min(1, Math.max(0, s.gerbang?.posisi ?? 0))
  const terukur = s.sensor?.debit_m3_hari ?? 0
  if (buka > 0.99 && terukur > 0) masuk.current = terukur
  const laju = (q) => 0.6 * Math.min(3, Math.max(0, q / 5000))   // pulsa per detik, relatif debit rancangan
  const p = uji ? { kapur: true, asam: true, flokulan: true, resirkulasi: true } : (s.pompa ?? {})
  const larutan = p.kapur || p.asam || p.flokulan
  const warnaLarutan = { kapur: '#f4f1e6', asam: '#ffe066', flokulan: '#c9e3ff' }
  const zKP4 = -KP4[2] / 2, zKolektor = Z_BAK + 1.8
  return (
    <>
      {/* sump -> KP1 -> KP2 -> KP3 -> KP4: air masuk terus selama ada debit */}
      {[[SUMP[1], KP[0][0]], [KP[0][1], KP[1][0]], [KP[1][1], KP[2][0]], [KP[2][1], KP4[0]]].map(([a, b], i) => (
        <Tabung key={i} titik={[[a, Y_AIR, 0], [b, Y_AIR, 0]]} laju={laju(masuk.current)} />
      ))}
      {/* KP4 -> titik ukur S -> gerbang -> sungai: debit flume (0 saat tutup; termasuk pengurasan KP4 saat lepas) */}
      <Tabung titik={[[KP4[1], Y_AIR, 0], [X_GATE - 0.9, Y_AIR, 0]]} laju={laju(terukur)} />
      <Tabung titik={[[X_GATE + 0.9, Y_AIR, 0], [X_GATE + 8.8, Y_AIR, 0]]} laju={laju(terukur) * buka} r={0.16} />
      {/* resirkulasi KP4 -> KP1 lewat pipa belakang */}
      <Tabung titik={[[KP4[0] + 4, Y_PIPA, -KP4[2] / 2], [KP4[0] + 4, Y_PIPA, Z_PIPA], [KP[0][0] + 1, Y_PIPA, Z_PIPA], [KP[0][0] + 1, Y_PIPA, -KP[0][2] / 2]]}
        laju={p.resirkulasi ? 0.8 : 0} r={0.17} warna="#6ee787" jarakPulsa={4} />
      {/* lima tangki: air bersih (pelarut) + slurry kapur, asam, flokulan -> pipa kolektor -> bak pencampur; warna = isi.
          Air bersih jalan bila ada larutan yang dibuat (pelarut, bukan pengencer air limbah). */}
      <Tabung titik={[[BAK[0][1], Y_PIPA, Z_BAK + 1.4], [BAK[0][1], Y_PIPA, zKolektor], [X_MIXER, Y_PIPA, zKolektor]]}
        laju={larutan ? 0.9 : 0} r={0.1} warna="#9fd3ea" jarakPulsa={2} />
      {BAK.slice(1).map(([, x, , kunci]) => (
        <Tabung key={kunci} titik={[[x, Y_PIPA, Z_BAK + 1.4], [x, Y_PIPA, zKolektor], [X_MIXER, Y_PIPA, zKolektor]]}
          laju={p[kunci] ? 0.9 : 0} r={0.11} warna={warnaLarutan[kunci]} jarakPulsa={2} />
      ))}
      {/* loop KP4: bak pencampur -> KP4 (dosis masuk) dan KP4 -> bak pencampur (air KP4 diambil sebagai pembawa) */}
      <Tabung titik={[[X_MIXER, Y_PIPA, Z_BAK + 3.8], [X_MIXER, Y_PIPA, zKP4]]}
        laju={larutan ? 0.9 : 0} r={0.12} warna="#9ef0c0" jarakPulsa={2} />
      <Tabung titik={[[X_MIXER + 0.8, Y_PIPA, zKP4], [X_MIXER + 0.8, Y_PIPA, Z_BAK + 3.6]]}
        laju={larutan ? 0.9 : 0} r={0.09} warna="#5fb8a0" jarakPulsa={2} />
    </>
  )
}
