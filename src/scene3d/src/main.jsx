import { Suspense, useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import Scene, { PRESET } from './Scene.jsx'
import { FokusCtx, KameraRig } from './Interaksi.jsx'
import { UjiAliranCtx } from './Aliran.jsx'
import S11Scene, { TitrasiPanel } from './S11Scene.jsx'
import { API, LOKASI, useSimState } from './useSimState.js'
import { useTheme } from './theme.js'
import Citra from './Citra.jsx'
import KameraVirtual from './Kamera.jsx'
import { Kendali, Log, Rekaman, Status } from './Panel.jsx'

const P = new URLSearchParams(location.search)
const S11 = P.get('demo') === 's11'
// layar sempit: kamera dijauhkan agar sump–sungai tetap di antara panel. shortcut: dihitung sekali saat muat, bukan saat resize
const JAUH = Math.max(1, 1800 / window.innerWidth)
const VIEW = S11 ? { cam: [0, 7, 13], target: [0, 1, 0] }
  : { cam: [-33, -6 + 64 * JAUH, 4 + 66 * JAUH], target: [-33, -6, 4] }

// FPS rata-rata per detik (metrik visualisasi §6.2: ≥ 30 FPS pada laptop uji)
function HitungFps({ lapor }) {
  const n = useRef(0), t0 = useRef(performance.now())
  useFrame(() => {
    n.current++
    const dt = performance.now() - t0.current
    if (dt >= 1000) { lapor(Math.round((n.current * 1000) / dt)); n.current = 0; t0.current = performance.now() }
  })
  return null
}

const kirim = (path, body) => fetch(`${API}${path}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

function App() {
  const { state, putus, live, source } = useSimState()
  const { theme, mode, next } = useTheme()
  const [panel, setPanel] = useState(true)
  const [fps, setFps] = useState(null)
  const [sibuk, setSibuk] = useState(false)
  // preset kamera: objek baru tiap klik agar preset yang sama bisa dipanggil ulang setelah kamera digeser
  const [tujuan, setTujuan] = useState(null)
  const [pos, setPos] = useState('ikhtisar')
  const [uji, setUji] = useState(false)   // Uji aliran: animasi semua jalur tangki, visual saja
  const fokus = (kunci) => { setPos(kunci); setTujuan({ ...(kunci === 'ikhtisar' ? VIEW : PRESET[kunci]) }) }
  const URUT = Object.keys(PRESET)   // urutan aliran: sump -> ... -> gerbang
  const langkah = (d) => { const i = URUT.indexOf(pos); fokus(URUT[i < 0 ? (d > 0 ? 0 : URUT.length - 1) : (i + d + URUT.length) % URUT.length]) }
  useEffect(() => { window.__fps = fps }, [fps])   // dibaca skrip pengukur FPS (scripts/ukur-fps.py)
  const c = { ...theme, panel: `${theme.bg}e8` }
  const pilih = (skenario) => { setSibuk(true); kirim(`/api/demo/${LOKASI}`, { skenario }).finally(() => setTimeout(() => setSibuk(false), 800)) }
  const kecepatan = (k) => kirim(`/api/demo/${LOKASI}`, { kecepatan: k })
  const tombol = { padding: '6px 12px', fontSize: 13, cursor: 'pointer', borderRadius: 6, border: `1px solid ${theme.wall}`, background: theme.bg, color: theme.text }
  const aktifTab = { background: theme.text, color: theme.bg, fontWeight: 700 }   // sama dengan tombol aktif di panel
  return (
    <>
      <Canvas camera={{ position: VIEW.cam, fov: 45 }} shadows>
        <color attach="background" args={[theme.bg]} />
        <ambientLight intensity={theme.light} />
        <directionalLight position={[20, 30, 10]} intensity={1.2} castShadow shadow-bias={-0.0005} shadow-mapSize={[2048, 2048]} />
        <Suspense fallback={null}>{state && (S11 ? state.s11 && <S11Scene state={state} theme={theme} /> : <FokusCtx.Provider value={fokus}><UjiAliranCtx.Provider value={uji}><Scene state={state} theme={theme} /></UjiAliranCtx.Provider></FokusCtx.Provider>)}</Suspense>
        <OrbitControls makeDefault target={VIEW.target} />
        <KameraRig tujuan={tujuan} />
        <HitungFps lapor={setFps} />
      </Canvas>

      <header style={{ position: 'fixed', zIndex: 10, top: 8, left: 8, right: 8, display: 'flex', gap: 8, alignItems: 'center', color: theme.text, fontSize: 13, pointerEvents: 'none' }}>
        <b style={{ fontSize: 15 }}>RIVER-GUARD</b>
        <span>purwarupa virtual · {source}{putus ? ' · TERPUTUS, menyambung ulang…' : ''} · t = {state?.t != null ? `${(state.t / 60).toFixed(1)} menit` : '–'} · {fps ?? '–'} FPS</span>
        <span style={{ flex: 1 }} />
        <span style={{ pointerEvents: 'auto', display: 'flex', gap: 6 }}>
          <a href={!live ? '?mock=demo-s1' : `?${P.get('ws') ? `ws=${encodeURIComponent(P.get('ws').replace(/\/ws\/.*/, '/ws/lokasi/demo'))}` : ''}`} aria-current={S11 ? undefined : 'page'} style={{ ...tombol, ...(S11 ? {} : aktifTab), textDecoration: 'none' }}>Kolam &amp; outlet (S1–S8)</a>
          <a href={!live ? '?demo=s11&mock=demo-s11' : `?demo=s11${P.get('ws') ? `&ws=${encodeURIComponent(P.get('ws').replace(/\/ws\/.*/, '/ws/s11'))}` : ''}`} aria-current={S11 ? 'page' : undefined} style={{ ...tombol, ...(S11 ? aktifTab : {}), textDecoration: 'none' }}>Empat air (S11)</a>
          <button onClick={() => setPanel(!panel)} aria-pressed={panel} style={tombol}>Panel</button>
          <button onClick={next} aria-label={`Tema: ${mode}. Klik untuk ganti`} style={tombol}>Tema: {mode}</button>
        </span>
      </header>

      {!S11 && state && (
        <nav aria-label="Preset kamera" style={{ position: 'fixed', zIndex: 10, bottom: 8, left: '50%', transform: 'translateX(-50%)', display: 'flex', gap: 6, alignItems: 'center', padding: '6px 8px', borderRadius: 8, background: c.panel, color: theme.text, fontSize: 13 }}>
          <span>Kamera:</span>
          <button onClick={() => langkah(-1)} aria-label="Komponen sebelumnya (hulu)" style={tombol}>◀</button>
          {[['ikhtisar', 'Ikhtisar'], ...Object.entries(PRESET).map(([k, v]) => [k, v.nama])].map(([k, nama]) => (
            <button key={k} onClick={() => fokus(k)} aria-pressed={pos === k} style={{ ...tombol, ...(pos === k ? aktifTab : {}) }}>{nama}</button>
          ))}
          <button onClick={() => langkah(1)} aria-label="Komponen berikutnya (hilir)" style={tombol}>▶</button>
          <span style={{ width: 8 }} />
          <button onClick={() => setUji(!uji)} aria-pressed={uji} title="Animasikan semua jalur 5 tangki dan resirkulasi untuk demo visual; status pompa dan simulator tidak berubah" style={{ ...tombol, ...(uji ? aktifTab : {}) }}>Uji aliran{uji ? ' (visual)' : ''}</button>
        </nav>
      )}

      {panel && !S11 && state && (
        <>
          <aside style={{ position: 'fixed', zIndex: 10, top: 48, left: 8, width: 330, maxHeight: 'calc(100vh - 56px)', overflow: 'auto', display: 'flex', flexDirection: 'column', gap: 6 }}>
            {live ? <Kendali c={c} demo={state.demo} pilih={pilih} kecepatan={kecepatan} sibuk={sibuk} />
              : <Rekaman c={c} demo={state.demo} />}
            <Log c={c} log={state.log} />
          </aside>
          <aside style={{ position: 'fixed', zIndex: 10, top: 48, right: 8, width: 330, maxHeight: 'calc(100vh - 56px)', overflow: 'auto', display: 'flex', flexDirection: 'column', gap: 6 }}>
            <Status c={c} s={state} />
            <KameraVirtual state={state} api={live ? API : null} lokasi={LOKASI} theme={c} hasil={state.lapis?.L2?.kamera} />
          </aside>
        </>
      )}
      {S11 && state?.s11 && <TitrasiPanel state={state} theme={theme} />}
    </>
  )
}

const CITRA = P.has('citra') // generator citra CV, lihat scripts/render-citra.mjs
createRoot(document.getElementById('root')).render(CITRA ? <Citra /> : <App />)
