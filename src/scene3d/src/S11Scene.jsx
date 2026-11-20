import { useContext, useMemo } from 'react'
import { AIR, Air, Model, BASE, LateHtml, opasitas } from './Scene.jsx'
import { useThree } from '@react-three/fiber'
import { TeknisCtx, pasangGrid } from './Ilustrasi.jsx'
import { f, id } from './Panel.jsx'

// Demo S11 (spesifikasi pivot §5.6, §5.11): empat bejana jar-test kapur A/B/C/D berdampingan. Scene hanya menampilkan state.
const SCALE = 0.35                  // tangki.glb (r 3 m, t 5,3 m) -> wadah demo r ±1 m
const WATER_H = 5.3 * SCALE * 0.8   // air terisi 80%
const R = 3 * SCALE * 0.98
const KEPUTUSAN = { lepas: '#2e9e4f', tahan: '#d08a00' }
const PH_BM = 6, PH_TUJU = 8.5   // batas bawah baku mutu pH (Kepmen LH 113/2003) dan target kapur jar-test
// Dosis kapur ke pH 8,5 (ditampilkan 1 desimal: interpolasi linear bisa beda pembulatan dari teks simulator): interpolasi linear kurva titrasi simulator; null = pH awal sudah ≥ batas baku mutu (kapur tidak perlu)
export function dosisKapur(titrasi = []) {
  if (!titrasi.length || titrasi[0][1] >= PH_BM) return null
  const i = titrasi.findIndex(([, ph]) => ph >= PH_TUJU)
  if (i < 1) return undefined   // kurva tidak mencapai pH 8,5
  const [[v0, p0], [v1, p1]] = [titrasi[i - 1], titrasi[i]]
  return v0 + ((PH_TUJU - p0) * (v1 - v0)) / (p1 - p0)
}

function Wadah({ x, a }) {
  // drei Html: skala ortografis = zoom × distanceFactor (zoom = piksel/m, label jadi ±1000×). Setara perspektif:
  // distanceFactor / tinggi layar (jarak setara = tinggi / (tinggi pandang × zoom), lihat zoomUntuk di Ilustrasi.jsx)
  const orto = useThree((s) => s.camera.isOrthographicCamera), tinggi = useThree((s) => s.size.height)
  return (
    <group position={[x, BASE, 0]}>
      <Model name="tangki" scale={SCALE} />
      <Model name="titik-ukur" position={[0, 0, -1.3]} />
      {/* warna dan opasitas bergerak halus ke nilai simulator (seperti air kolam); depthWrite mati: air transparan */}
      <Air pusat={[0, 0, 0]} ukuran={[1, 1]} tinggi={WATER_H} warna={a.warna ?? AIR} opasitas={opasitas(a.sensor?.tss_mg_l)}>
        <cylinderGeometry args={[R, R, 1, 48]} />
      </Air>
      <LateHtml position={[0, 3.3, 0]} center distanceFactor={orto ? 11 / tinggi : 11} zIndexRange={[5, 0]}>
        <div style={{ background: '#000c', color: '#fff', padding: '6px 8px', borderRadius: 6, fontSize: 13, width: 220, lineHeight: 1.4 }}>
          {(() => {
            const d = dosisKapur(a.titrasi)
            return (
              <div style={{ background: d === null ? '#2e9e4f' : '#1f6fd1', margin: '-6px -8px 6px', padding: '5px 8px', borderRadius: '6px 6px 0 0', fontSize: 15, fontWeight: 700 }}>
                {d === null ? 'Kapur tidak diperlukan' : d === undefined ? 'Kapur: kurva tidak mencapai pH 8,5' : `Kapur ±${f(d, 1)} g/L → pH 8,5`}
              </div>
            )
          })()}
          <b>{a.id} · {a.nama}</b><br />
          pH {f(a.sensor?.ph)} · {f(a.sensor?.turbiditas_ntu, 0)} NTU · TSS {f(a.sensor?.tss_mg_l, 0)} mg/L<br />
          <span style={{ background: KEPUTUSAN[a.keputusan], padding: '0 6px', borderRadius: 4, fontWeight: 600 }}>{a.keputusan?.toUpperCase() ?? '–'}</span>{' '}
          <span style={{ opacity: 0.85 }}>{id(a.alasan)}</span>
          {a.keterangan && <div style={{ marginTop: 4, borderTop: '1px solid #fff4', paddingTop: 4 }}>{a.keterangan}</div>}
        </div>
      </LateHtml>
    </group>
  )
}

// Lantai; gaya teknis = grid shader yang sama dengan Tanah di Scene.jsx (S11 tidak dirender kamera CV)
function Lantai({ c }) {
  const grid = useContext(TeknisCtx)
  const muat = useMemo(() => (grid ? pasangGrid(c.text) : undefined), [grid, c.text])
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, BASE - 0.01, 0]} receiveShadow>
      <planeGeometry args={[30, 20]} />
      <meshStandardMaterial key={grid ? `grid${c.text}` : 'polos'} color={c.ground} onBeforeCompile={muat}
        customProgramCacheKey={grid ? () => `grid${c.text}` : undefined} />
    </mesh>
  )
}

export default function S11Scene({ state, theme: c }) {
  return (
    <>
      <Lantai c={c} />
      {state.s11.map((a, i, all) => <Wadah key={a.id} x={(i - (all.length - 1) / 2) * 4.5} a={a} />)}
    </>
  )
}

// Panel 2D: kurva titrasi kapur tiap air (pH vs Ca(OH)₂ yang ditambahkan, dari jartest/hasil). Sumbu x mengikuti data.
const LINE = { A: '#2f7ed8', B: '#8a8f96', C: '#a347c2', D: '#d9822b' }
const PH = [2, 12]
// Judul + pengantar halaman S11 (atas tengah)
export function JudulS11({ theme: c }) {
  return (
    <div style={{ position: 'fixed', zIndex: 10, top: 'calc(var(--kepala, 46px) + 2px)', left: '50%', transform: 'translateX(-50%)', width: 'min(760px, calc(100vw - 16px))', padding: '8px 14px', borderRadius: 8, background: `${c.bg}e8`, border: `1px solid ${c.wall}`, color: c.text, textAlign: 'center', lineHeight: 1.4 }}>
      <div style={{ fontSize: 17, fontWeight: 700 }}>Jar-test virtual kapur · empat jenis air tambang</div>
      <div style={{ fontSize: 13 }}>Berapa kapur Ca(OH)₂ yang dibutuhkan tiap air agar pH masuk baku mutu (6–9)? Dosis dibaca dari kurva titrasi
        simulator sampai pH 8,5. Label TAHAN/LEPAS = keputusan aturan ambang L1 untuk air itu.</div>
    </div>
  )
}

export function TitrasiPanel({ state, theme: c }) {
  const W = 300, H = 170, P = 32
  const xmaks = Math.max(0.1, ...state.s11.flatMap((a) => (a.titrasi ?? []).map(([v]) => v)))
  const sx = (v) => P + (v / xmaks) * (W - P - 10)
  const sy = (ph) => H - P + 8 - ((ph - PH[0]) / (PH[1] - PH[0])) * (H - P - 10)
  return (
    <figure style={{ position: 'fixed', zIndex: 10, left: 8, bottom: 8, margin: 0, padding: 8, borderRadius: 8, background: c.bg, border: `1px solid ${c.wall}`, color: c.text, fontSize: 11 }}>
      <figcaption style={{ fontWeight: 600, marginBottom: 2 }}>Kurva titrasi kapur (jar-test virtual)</figcaption>
      <svg width={W} height={H + 14} role="img" aria-label="Kurva titrasi kapur: pH tiap air naik saat Ca(OH)2 ditambahkan">
        {[2, 4, 6, 8, 10, 12].map((ph) => (
          <g key={ph}><line x1={P} x2={W - 10} y1={sy(ph)} y2={sy(ph)} stroke={c.wall} strokeOpacity={0.35} />
            <text x={P - 6} y={sy(ph) + 3} textAnchor="end" fill={c.text}>{ph}</text></g>
        ))}
        {[0, 0.25, 0.5, 0.75, 1].map((q) => <text key={q} x={sx(q * xmaks)} y={H - 10} textAnchor="middle" fill={c.text}>{String(+(q * xmaks).toFixed(2)).replace('.', ',')}</text>)}
        <text x={W - 10} y={H + 10} textAnchor="end" fill={c.text}>Ca(OH)₂ ditambahkan (g/L)</text>
        <text x={4} y={12} fill={c.text}>pH</text>
        {state.s11.map((a) => {
          const pts = (a.titrasi ?? []).map(([v, ph]) => `${sx(v)},${sy(Math.min(PH[1], Math.max(PH[0], ph)))}`).join(' ')
          return <polyline key={a.id} points={pts} fill="none" stroke={LINE[a.id]} strokeWidth={2} strokeDasharray={{ B: '6 3', D: '2 3' }[a.id]} />
        })}
      </svg>
      <div style={{ display: 'flex', gap: 10, margin: '2px 0 4px' }}>
        {state.s11.map((a) => (
          <span key={a.id}><span style={{ display: 'inline-block', width: 14, height: 3, background: LINE[a.id], verticalAlign: 'middle', marginRight: 4 }} />{a.id}</span>
        ))}
      </div>
      <div style={{ opacity: 0.8, maxWidth: W }}>A = AAT keasaman laten disetel (kurva [T2]); B = air larian TSS tinggi pH 6,8; C = AAT Mn tinggi; D = air netral berendapan besi. Garis putus-putus B dan titik-titik D (berimpit: keduanya air netral) = kapur tidak diperlukan, kurva hanya pembanding. {state.catatan ?? 'Komposisi = asumsi; angka sensor = ilustrasi.'}</div>
    </figure>
  )
}
