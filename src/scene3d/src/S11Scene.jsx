import { Model, BASE, LateHtml } from './Scene.jsx'

// Demo S11 (proposal §4.9, §6.1): tiga tangki pembanding berdampingan. Scene hanya menampilkan state.
const SCALE = 0.35                  // tangki.glb (r 3 m, t 5,3 m) -> wadah demo r ±1 m
const WATER_H = 5.3 * SCALE * 0.8   // air terisi 80%
const R = 3 * SCALE * 0.98
const KEPUTUSAN = { lepas: '#2e9e4f', tahan: '#d08a00' }

function Wadah({ x, a }) {
  return (
    <group position={[x, BASE, 0]}>
      <Model name="tangki" scale={SCALE} />
      <Model name="titik-ukur" position={[0, 0, -1.3]} />
      <mesh position={[0, WATER_H / 2, 0]}>
        <cylinderGeometry args={[R, R, WATER_H, 48]} />
        <meshStandardMaterial color={a.warna} transparent opacity={0.95} />
      </mesh>
      {a.busa > 0 && (
        <mesh position={[0, WATER_H + 0.04, 0]}>
          <cylinderGeometry args={[R, R, 0.08, 48]} />
          <meshStandardMaterial color="#ffffff" transparent opacity={a.busa} roughness={1} />
        </mesh>
      )}
      <LateHtml position={[0, 3.3, 0]} center distanceFactor={9} zIndexRange={[5, 0]}>
        <div style={{ background: '#000c', color: '#fff', padding: '6px 8px', borderRadius: 6, fontSize: 12, width: 190, lineHeight: 1.4 }}>
          <b>{a.id} · {a.nama}</b><br />
          pH {a.sensor.ph.toFixed(1)} · {a.sensor.turbiditas_ntu} NTU · {a.sensor.warna_ptco} Pt-Co<br />
          <span style={{ background: KEPUTUSAN[a.keputusan], padding: '0 6px', borderRadius: 4, fontWeight: 600 }}>{a.keputusan.toUpperCase()}</span>{' '}
          <span style={{ opacity: 0.85 }}>{a.alasan}</span>
        </div>
      </LateHtml>
    </group>
  )
}

export default function S11Scene({ state, theme: c }) {
  return (
    <>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, BASE - 0.01, 0]} receiveShadow>
        <planeGeometry args={[30, 20]} /><meshStandardMaterial color={c.ground} />
      </mesh>
      {state.s11.map((a, i) => <Wadah key={a.id} x={(i - 1) * 4} a={a} />)}
    </>
  )
}

// Panel 2D: kurva titrasi tiga air (pH vs asam kuat yang ditambahkan).
const LINE = { A: '#2f7ed8', B: '#8a8f96', C: '#a347c2' }
export function TitrasiPanel({ state, theme: c }) {
  const W = 300, H = 170, P = 32
  const sx = (v) => P + (v / 5) * (W - P - 10)
  const sy = (ph) => H - P + 8 - ((ph - 2) / 6) * (H - P - 10)
  return (
    <figure style={{ position: 'fixed', zIndex: 10, left: 8, bottom: 8, margin: 0, padding: 8, borderRadius: 8, background: c.bg, border: `1px solid ${c.wall}`, color: c.text, fontSize: 11 }}>
      <figcaption style={{ fontWeight: 600, marginBottom: 2 }}>Kurva titrasi (jar-test virtual)</figcaption>
      <svg width={W} height={H + 14} role="img" aria-label="Kurva titrasi: pH air A turun paling lambat saat ditambah asam">
        {[2, 4, 6, 8].map((ph) => (
          <g key={ph}><line x1={P} x2={W - 10} y1={sy(ph)} y2={sy(ph)} stroke={c.wall} strokeOpacity={0.35} />
            <text x={P - 6} y={sy(ph) + 3} textAnchor="end" fill={c.text}>{ph}</text></g>
        ))}
        {[0, 1, 2, 3, 4, 5].map((v) => <text key={v} x={sx(v)} y={H - 10} textAnchor="middle" fill={c.text}>{v}</text>)}
        <text x={W - 10} y={H + 10} textAnchor="end" fill={c.text}>HCl ditambahkan (mmol/L)</text>
        <text x={4} y={12} fill={c.text}>pH</text>
        {state.s11.map((a) => {
          const pts = a.titrasi.map(([v, ph]) => `${sx(v)},${sy(ph)}`).join(' ')
          return <polyline key={a.id} points={pts} fill="none" stroke={LINE[a.id]} strokeWidth={2} strokeDasharray={a.id === 'B' ? '4 3' : undefined} />
        })}
      </svg>
      <div style={{ display: 'flex', gap: 10, margin: '2px 0 4px' }}>
        {state.s11.map((a) => (
          <span key={a.id}><span style={{ display: 'inline-block', width: 14, height: 3, background: LINE[a.id], verticalAlign: 'middle', marginRight: 4 }} />{a.id}</span>
        ))}
      </div>
      <div style={{ opacity: 0.8, maxWidth: W }}>{state.catatan ?? 'Kesetimbangan muatan, fosfat (pKa 7,2) dengan konsentrasi asumsi: A 10, B 0, C 1 mmol/L. Angka sensor = ilustrasi.'}</div>
    </figure>
  )
}
