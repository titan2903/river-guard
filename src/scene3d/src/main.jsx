import { Suspense, useEffect, useRef, useState } from 'react'
import { Object3D } from 'three'
import { createRoot } from 'react-dom/client'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { OrbitControls, PerformanceMonitor, useProgress } from '@react-three/drei'
import Scene, { PRESET } from './Scene.jsx'
import { FokusCtx, KameraRig } from './Interaksi.jsx'
import { UjiAliranCtx } from './Aliran.jsx'
import { KATEGORI, PenandaCtx } from './Penanda.jsx'
import { GarisTepi, Lingkungan, ProyeksiKamera, TeknisCtx } from './Ilustrasi.jsx'
import S11Scene, { JudulS11, TitrasiPanel } from './S11Scene.jsx'
import { API, LOKASI, useSimState } from './useSimState.js'
import { useTheme } from './theme.js'
import Citra from './Citra.jsx'
import KameraVirtual, { PenandaKamera } from './Kamera.jsx'
import { f, Kendali, Log, Rekaman, Status } from './Panel.jsx'
import { DemoPeringatan, Keterangan, Ringkasan, useCerita } from './Presentasi.jsx'
import { LANGKAH_PITCH, NilaiBukti, Pembuka, PitchBar, mulaiPitch } from './Pitch.jsx'

const P = new URLSearchParams(location.search)
const S11 = P.get('demo') === 's11'
const PITCH = P.has('pitch') ? Number(P.get('pitch')) : null   // langkah pitch otomatis (Pitch.jsx)
const LANGKAH = PITCH != null ? LANGKAH_PITCH[PITCH] : null
// layar sempit: kamera dijauhkan agar sump–sungai tetap di antara panel. shortcut: dihitung sekali saat muat, bukan saat resize
const JAUH = Math.max(1, 1800 / window.innerWidth)
// S11: lebar setengah ±8,5 m (bejana + label) harus masuk sudut pandang horizontal fov 45°; jarak bawaan ±14,8 m
const JAUH_S11 = Math.max(1, 8.5 / (Math.tan(Math.PI / 8) * (window.innerWidth / window.innerHeight)) / 14.8)
const VIEW = S11 ? { cam: [0, 1 + 6 * JAUH_S11, 13 * JAUH_S11], target: [0, 1, 0] }
  : { cam: [-33, -6 + 64 * JAUH, 4 + 66 * JAUH], target: [-33, -6, 4] }

// FPS rata-rata per detik (metrik visualisasi §6.2: ≥ 30 FPS pada laptop uji). Juga window.__info = renderer.info
// satu frame utuh (pedoman threejs-performance "Measure First"): GarisTepi me-render 3× per frame, jadi autoReset
// dimatikan dan penghitung dibaca + direset sekali di awal frame (prioritas 0 jalan sebelum render prioritas 1)
function HitungFps({ lapor }) {
  const n = useRef(0), t0 = useRef(performance.now())
  useFrame(({ gl }) => {
    const i = gl.info
    i.autoReset = false
    window.__info = { calls: i.render.calls, triangles: i.render.triangles, geometries: i.memory.geometries,
      textures: i.memory.textures, programs: i.programs?.length }
    i.reset()
    n.current++
    const dt = performance.now() - t0.current
    if (dt >= 1000) { lapor(Math.round((n.current * 1000) / dt)); n.current = 0; t0.current = performance.now() }
  })
  return null
}

// Cahaya utama. Pedoman threejs-lighting: frustum bayangan dipaskan ke area pabrik (sump x ≈ −94 s.d. sungai x ≈ +25,
// unit bak z ≈ −23 s.d. KP4 z ≈ +14). Kamera bayangan bawaan hanya ±5 m di sekitar titik asal, jadi hampir semua objek
// tanpa bayangan. Arah cahaya tetap (20, 30, 10) seperti sebelumnya; target ikut digeser ke pusat pabrik.
const PUSAT_PABRIK = [-35, 0, -4], ARAH_MATAHARI = [20, 30, 10]
function Matahari() {
  const [target] = useState(() => new Object3D())
  return (
    <>
      <primitive object={target} position={PUSAT_PABRIK} />
      <directionalLight target={target} position={PUSAT_PABRIK.map((p, i) => p + ARAH_MATAHARI[i])} intensity={1.2}
        castShadow shadow-bias={-0.0005} shadow-normalBias={0.05} shadow-mapSize={[2048, 2048]}>
        {/* ±75 m dalam ruang cahaya menutup seluruh pabrik; 2048 px → ±7 cm per texel */}
        <orthographicCamera attach="shadow-camera" args={[-75, 75, 75, -75, 0.5, 200]} />
      </directionalLight>
    </>
  )
}

// Pedoman threejs-performance: cahaya utama diam, jadi peta bayangan dibekukan dan hanya digambar ulang saat ada yang
// berubah: render ulang React (state simulator baru), model GLB masuk (useModel), daun gerbang bergerak (Gate).
function BayanganBeku() {
  const gl = useThree((s) => s.gl)
  useEffect(() => { gl.shadowMap.autoUpdate = false; return () => { gl.shadowMap.autoUpdate = true } }, [gl])
  useEffect(() => { gl.shadowMap.needsUpdate = true })
  return null
}

const LEBAR_PANEL = 'min(330px, calc(50vw - 12px))'
// tinggi header (bisa 2 baris di layar sempit) -> --kepala, dipakai semua panel yang diletakkan di bawahnya
function ukurKepala(el) {
  if (!el) return undefined
  const ro = new ResizeObserver(() => document.documentElement.style.setProperty('--kepala', `${el.offsetHeight}px`))
  ro.observe(el)
  return () => ro.disconnect()
}

const kirim = (path, body) => fetch(`${API}${path}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

function App() {
  const { state, putus, gagal, live, source, rekaman } = useSimState()
  const { theme, mode, next } = useTheme()
  // pedoman threejs-loaders: tunjukkan progres selama model GLB dimuat (Suspense fallback kosong)
  const muat = useProgress()
  const [panel, setPanel] = useState(window.innerWidth >= 1400)   // < 1400 (mis. proyektor 1280×720): panel tertutup dulu agar gerbang dan sungai terlihat
  const [fps, setFps] = useState(null)
  // pedoman threejs-react-three-fiber/performance: scene dibatasi fill rate (gaya teknis = 2 pass layar penuh + MSAA);
  // dpr diturunkan ke 1 bila frame rate menurun (diukur: Iris Xe, dpr 2, 1440×900: 40 → 150 FPS)
  const [dpr, setDpr] = useState([1, 2])
  const [sibuk, setSibuk] = useState(false)
  // preset kamera: objek baru tiap klik agar preset yang sama bisa dipanggil ulang setelah kamera digeser
  const [tujuan, setTujuan] = useState(null)
  const [pos, setPos] = useState('ikhtisar')
  const [uji, setUji] = useState(false)   // Uji aliran: animasi semua jalur tangki, visual saja
  // gaya ilustrasi teknis (outline, grid, cahaya lingkungan) dan proyeksi isometrik; ?gaya=standar mematikan gaya teknis
  const [teknis, setTeknis] = useState(P.get('gaya') !== 'standar')
  const [iso, setIso] = useState(false)
  const [pin, setPin] = useState(window.innerWidth >= 600 && window.innerHeight >= 500)   // penanda komponen bernomor; HP: mati dulu, label 3D saling tumpuk
  // mode presentasi (?presentasi): kartu ringkas + cerita otomatis menggantikan panel teknis (Presentasi.jsx)
  const [pres, setPres] = useState(P.has('presentasi'))
  const [nilai, setNilai] = useState(false)   // kartu Nilai & bukti
  const gantiIso = () => { setIso(!iso); setTujuan({ ...(pos === 'ikhtisar' ? VIEW : PRESET[pos]) }) }
  const fokus = (kunci) => { setPos(kunci); setTujuan({ ...(kunci === 'ikhtisar' ? VIEW : PRESET[kunci]) }) }
  const URUT = Object.keys(PRESET)   // urutan aliran: sump -> ... -> gerbang
  // tur otomatis (presentasi): Ikhtisar -> Sump pit -> ... -> Gerbang -> Ikhtisar, berulang; klik kamera manual menghentikannya
  const [tur, setTur] = useState(false)
  const TUR = ['ikhtisar', ...URUT]
  const TUR_S = 7   // detik per komponen
  useEffect(() => {
    if (!tur) return undefined
    const id = setInterval(() => setPos((p) => { const k = TUR[(TUR.indexOf(p) + 1) % TUR.length]; setTujuan({ ...(k === 'ikhtisar' ? VIEW : PRESET[k]) }); return k }), TUR_S * 1000)
    return () => clearInterval(id)
  }, [tur])   // eslint-disable-line react-hooks/exhaustive-deps
  const mulaiTur = () => { if (!tur) fokus('ikhtisar'); setTur(!tur) }
  const manual = (f) => (...a) => { setTur(false); f(...a) }
  const [jedaPitch, setJedaPitch] = useState(false)   // dipegang di sini agar useCerita ikut tertahan saat pitch dijeda
  const cerita = useCerita({ state, aktif: pres && !S11, rekaman, fokus: manual(fokus), tahan: jedaPitch })
  // langkah pembuka/penutup pitch: rekaman diam di belakang kartu agar tidak ada keterangan cerita yang menyela
  useEffect(() => { if (LANGKAH?.layar && rekaman) rekaman.setJalan(false) }, [rekaman?.n])   // eslint-disable-line react-hooks/exhaustive-deps
  const langkah = (d) => { const i = URUT.indexOf(pos); fokus(URUT[i < 0 ? (d > 0 ? 0 : URUT.length - 1) : (i + d + URUT.length) % URUT.length]) }
  // pintasan presenter (live/presentasi, bukan pitch yang punya ← → sendiri, bukan S11): ← → komponen hulu/hilir,
  // 0/Home = Ikhtisar, Esc = hentikan tur. Diabaikan saat mengetik atau menggeser slider; tombol yang sedang fokus tidak
  // menghalangi (setelah klik preset, fokus tertinggal di tombol itu).
  useEffect(() => {
    if (LANGKAH || S11) return undefined
    const tekan = (e) => {
      if (e.altKey || e.ctrlKey || e.metaKey || e.target.closest?.('input, textarea, select, [contenteditable]')) return
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); manual(langkah)(e.key === 'ArrowRight' ? 1 : -1) }
      else if (e.key === '0' || e.key === 'Home') manual(fokus)('ikhtisar')
      else if (e.key === 'Escape') setTur(false)
    }
    addEventListener('keydown', tekan)
    return () => removeEventListener('keydown', tekan)
  })
  useEffect(() => { window.__fps = fps }, [fps])   // dibaca skrip pengukur FPS (scripts/ukur-fps.py)
  const c = { ...theme, panel: `${theme.bg}e8` }
  // S1 mulai 10×: pada 20× gerbang menutup hanya ±6 s jam dinding, terlalu cepat untuk diikuti penonton
  const pilih = (skenario) => { setSibuk(true); kirim(`/api/demo/${LOKASI}`, { skenario, ...(skenario === 's1' ? { kecepatan: 10 } : {}) }).finally(() => setTimeout(() => setSibuk(false), 800)) }
  const kecepatan = (k) => kirim(`/api/demo/${LOKASI}`, { kecepatan: k })
  const jeda = (v) => kirim(`/api/demo/${LOKASI}`, { jeda: v })
  const tombol = { padding: '6px 12px', fontSize: 13, whiteSpace: 'nowrap', cursor: 'pointer', borderRadius: 6, border: `1px solid ${theme.wall}`, background: theme.bg, color: theme.text }
  const aktifTab = { background: theme.text, color: theme.bg, fontWeight: 700 }   // sama dengan tombol aktif di panel
  return (
    <>
      <Canvas camera={{ position: VIEW.cam, fov: 45 }} shadows="percentage" dpr={dpr} role="region"
        aria-label={S11 ? 'Visualisasi 3D empat bejana air (data simulator)' : 'Visualisasi 3D kolam pengendap KP1–KP4, titik ukur S, gerbang, dan sungai (data simulator)'}>
        <PerformanceMonitor onDecline={() => setDpr(1)} onIncline={() => setDpr([1, 2])} flipflops={3} onFallback={() => setDpr(1)} />
        <color attach="background" args={[theme.bg]} />
        {/* langit/tanah menggantikan ambient rata: muka atas (air, atap) lebih terang dari sisi bawah, jadi bentuk kolam dan
            dinding lebih terbaca. Hanya kanvas utama; kamera virtual Edge AI punya pencahayaan sendiri (Kamera.jsx). */}
        <hemisphereLight args={[theme.langit, theme.tanah, theme.light * 1.3]} />
        <Matahari />
        <BayanganBeku />
        <Suspense fallback={null}>{state && (S11 ? state.s11 && <TeknisCtx.Provider value={teknis}><S11Scene state={state} theme={theme} /></TeknisCtx.Provider> : <FokusCtx.Provider value={manual(fokus)}><UjiAliranCtx.Provider value={uji}><TeknisCtx.Provider value={teknis}><PenandaCtx.Provider value={pin}><Scene state={state} theme={theme} /></PenandaCtx.Provider></TeknisCtx.Provider></UjiAliranCtx.Provider></FokusCtx.Provider>)}</Suspense>
        {/* pedoman threejs-interaction: kamera tidak menembus tanah (polar < 90°); jarak 3–600 m mencakup semua preset
            (terjauh: ikhtisar di layar sempit ±460 m) */}
        <OrbitControls makeDefault target={VIEW.target} maxPolarAngle={Math.PI / 2 - 0.05} minDistance={3} maxDistance={600} />
        <KameraRig tujuan={tujuan} />
        {!S11 && state && <PenandaCtx.Provider value={pin}><PenandaKamera /></PenandaCtx.Provider>}
        <ProyeksiKamera iso={iso} awalTarget={VIEW.target} />
        {teknis && <Lingkungan />}
        {teknis && <GarisTepi fokus={pos} warna={theme.text} kuat={theme.bg === '#1b1f24' ? 0.45 : 0.6} />}
        <HitungFps lapor={setFps} />
      </Canvas>

      <header ref={ukurKepala} className="rg-kepala" style={{ position: 'fixed', zIndex: 12, top: 0, left: 0, right: 0, padding: '6px 8px', display: 'flex', gap: 8, alignItems: 'center', color: theme.text, fontSize: 13, pointerEvents: 'none', background: theme.bg }}>{/* opak: label 3D tidak tembus samar di belakang header */}
        <b style={{ fontSize: 15, whiteSpace: 'nowrap' }}>RIVER-GUARD</b>
        {/* label kejujuran dan status putus tidak boleh terpotong ellipsis di layar sempit */}
        <span title="Purwarupa virtual: data dari simulator, bukan perangkat atau air tambang nyata" style={{ flex: 'none', padding: '1px 8px', borderRadius: 999, border: `1px solid ${theme.text}`, fontSize: 11, fontWeight: 700, letterSpacing: 0.5, whiteSpace: 'nowrap' }}>SIMULASI</span>
        {putus && <span role="alert" style={{ flex: 'none', padding: '1px 8px', borderRadius: 999, background: '#b42318', color: '#fff', fontSize: 12, fontWeight: 700, whiteSpace: 'nowrap' }}>TERPUTUS · menyambung ulang…</span>}
        {/* waktu simulasi tidak boleh ikut terpotong; yang dipotong ellipsis hanya keterangan sumber data */}
        <span style={{ flex: '1 1 0', minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{pres ? 'purwarupa virtual' : `purwarupa virtual · ${source}`}</span>
        <span style={{ flex: 'none', whiteSpace: 'nowrap' }}>t = {state?.t != null ? `${f(state.t / 60, 1)} menit` : '–'}{!pres && ` · ${fps ?? '–'} FPS`}</span>
        <span role="status">{muat.active ? `memuat model ${muat.progress.toFixed(0)} %` : muat.errors.length ? `gagal memuat ${muat.errors.join(', ')}` : ''}</span>
        <span style={{ flex: 1 }} />
        <span className="rg-tombol" style={{ pointerEvents: 'auto', display: 'flex', flexWrap: 'wrap', justifyContent: 'flex-end', gap: 6, minWidth: 0, flex: '0 1 auto' }}>
          <a href={!live ? '?mock=demo-s1' : `?${P.get('ws') ? `ws=${encodeURIComponent(P.get('ws').replace(/\/ws\/.*/, '/ws/lokasi/demo'))}` : ''}`} aria-current={S11 ? undefined : 'page'} style={{ ...tombol, ...(S11 ? {} : aktifTab), textDecoration: 'none' }}>Kolam &amp; outlet (S1–S8)</a>
          <a href={!live ? '?demo=s11&mock=demo-s11' : `?demo=s11${P.get('ws') ? `&ws=${encodeURIComponent(P.get('ws').replace(/\/ws\/.*/, '/ws/s11'))}` : ''}`} aria-current={S11 ? 'page' : undefined} style={{ ...tombol, ...(S11 ? aktifTab : {}), textDecoration: 'none' }}>Empat air (S11)</a>
          <button onClick={() => setPres(!pres)} aria-pressed={pres} title="Mode presentasi: ringkasan besar dan cerita otomatis tiap peristiwa; panel teknis disembunyikan" style={{ ...tombol, ...(pres ? aktifTab : {}) }}>Presentasi</button>
          {/* dashboard 2D Command Center disajikan backend di "/" (app.py); mode rekaman tanpa backend -> tombol nonaktif */}
          {API ? <a href={`${API}/`} style={{ ...tombol, textDecoration: 'none' }} title="Kembali ke dashboard Command Center">← Command Center</a>
            : <span title="Dashboard Command Center hanya tersedia saat stack demo berjalan (scripts/demo.sh)" style={{ ...tombol, opacity: 0.5, cursor: 'not-allowed' }}>← Command Center</span>}
          {!S11 && <>
            <button onClick={() => setPin(!pin)} aria-pressed={pin} title="Penanda bernomor tiap komponen; klik penanda untuk fokus" style={{ ...tombol, ...(pin ? aktifTab : {}) }}>Penanda</button>
          </>}
          {!pres && <>
          <button onClick={() => setTeknis(!teknis)} aria-pressed={teknis} title="Gaya ilustrasi teknis: garis tepi, grid lantai, cahaya lingkungan" style={{ ...tombol, ...(teknis ? aktifTab : {}) }}>Gaya teknis</button>
          <button onClick={gantiIso} aria-pressed={iso} title="Proyeksi ortografis isometrik" style={{ ...tombol, ...(iso ? aktifTab : {}) }}>Isometrik</button>
          {!S11 && <button onClick={() => setUji(!uji)} aria-pressed={uji} title="Animasikan semua jalur 5 tangki dan resirkulasi untuk demo visual; status pompa dan simulator tidak berubah" style={{ ...tombol, ...(uji ? aktifTab : {}) }}>Uji aliran{uji ? ' (visual)' : ''}</button>}
          <button onClick={() => setPanel(!panel)} aria-pressed={panel} style={tombol}>Panel</button>
          </>}
          <button onClick={() => mulaiPitch(live)} title="Pitch otomatis ±3,3 menit: pembuka, 9 momen dari rekaman simulator (termasuk batch lolos lab dilepas, kamera air oranye, Mn tinggi, batasan fouling), jar-test, lalu Nilai & bukti" style={tombol}>▶ Pitch otomatis</button>
          <button onClick={() => setNilai(!nilai)} aria-pressed={nilai} title="Estimasi biaya, risiko denda, dan bukti simulasi (dengan sumber dokumen)" style={{ ...tombol, ...(nilai ? aktifTab : {}) }}>Nilai &amp; bukti</button>
          <Keterangan c={c} tombol={tombol} />
          <button onClick={next} aria-label={`Tema: ${mode}. Klik untuk ganti`} style={tombol}>Tema: {mode}</button>
        </span>
      </header>

      {/* sebelum frame pertama tiba scene kosong; beri tahu penonton alih-alih layar polos */}
      {!state && <div role="status" style={{ position: 'fixed', inset: 0, display: 'grid', placeItems: 'center', color: theme.text, fontSize: 16, pointerEvents: 'none' }}>
        {gagal ? <span>{gagal} <a href="?mock=demo-s1" style={{ color: theme.text, pointerEvents: 'auto' }}>Buka rekaman S1</a></span>
          : live ? 'Menunggu data simulator…' : 'Memuat rekaman simulator…'}</div>}
      {!S11 && state && pin && (
        <ul aria-label="Legenda penanda" className="rg-legenda" style={{ position: 'fixed', zIndex: 10, top: 'calc(var(--kepala, 46px) + 2px)', left: '50%', transform: 'translateX(-50%)', margin: 0, padding: '5px 10px', listStyle: 'none', display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '4px 14px', maxWidth: 'calc(100vw - 700px)', minWidth: 200, borderRadius: 8, background: c.panel, color: theme.text, fontSize: 12 }}>
          {Object.values(KATEGORI).map(({ warna, nama }) => (
            <li key={nama} style={{ display: 'flex', alignItems: 'center', gap: 6, whiteSpace: 'nowrap' }}>
              <span aria-hidden style={{ width: 12, height: 12, borderRadius: '50%', background: warna }} />{nama}
            </li>
          ))}
        </ul>
      )}
      {!S11 && state && (cerita || tur) && (
        <div role="status" aria-live="polite" className="rg-cerita" style={{ borderTop: cerita ? `4px solid ${cerita.warna ?? theme.text}` : undefined, position: 'fixed', zIndex: 10, bottom: 64, left: '50%', transform: 'translateX(-50%)', width: 'min(760px, calc(100vw - 16px))', padding: '10px 14px', borderRadius: 8, background: c.panel, color: theme.text, fontSize: 15, lineHeight: 1.45, textAlign: 'center' }}>
          {cerita ? cerita.teks : pos === 'ikhtisar' ? 'Ikhtisar: air mengalir dari sump → KP1–KP3 → KP4 → titik ukur S → gerbang → sungai.' : PRESET[pos].ket}
        </div>
      )}
      {!S11 && state && (
        <nav aria-label="Preset kamera" className="rg-kamera" style={{ position: 'fixed', zIndex: 10, bottom: 8, left: '50%', transform: 'translateX(-50%)', display: 'flex', whiteSpace: 'nowrap', overflowX: 'auto',
          // panel samping terbuka: bar kamera dipersempit (bisa digulir) agar tidak tertutup panel
          maxWidth: panel && !pres ? `max(240px, calc(100vw - 2 * ${LEBAR_PANEL} - 48px))` : 'calc(100vw - 16px)', gap: 6, alignItems: 'center', padding: '6px 8px', borderRadius: 8, background: c.panel, color: theme.text, fontSize: 13 }}>
          <span title="Keyboard: ← → komponen hulu/hilir · 0 Ikhtisar · Esc hentikan tur">Kamera <span style={{ opacity: 0.75 }}>(← → 0)</span>:</span>
          <button onClick={mulaiTur} aria-pressed={tur} title={`Tur otomatis: ${TUR_S} s per komponen, mengikuti aliran`} style={{ ...tombol, ...(tur ? aktifTab : {}) }}>{tur ? '■ Hentikan tur' : '▶ Tur aliran'}</button>
          <button onClick={() => manual(langkah)(-1)} aria-label="Komponen sebelumnya (hulu)" style={tombol}>◀</button>
          {[['ikhtisar', 'Ikhtisar'], ...Object.entries(PRESET).map(([k, v]) => [k, v.nama])].map(([k, nama]) => (
            <button key={k} onClick={() => manual(fokus)(k)} aria-pressed={pos === k} style={{ ...tombol, ...(pos === k ? aktifTab : {}) }}>{nama}</button>
          ))}
          <button onClick={() => manual(langkah)(1)} aria-label="Komponen berikutnya (hilir)" style={tombol}>▶</button>

        </nav>
      )}

      {pres && !S11 && state && <Ringkasan c={c} s={state} putar={rekaman} pitch={!!LANGKAH} />}
      {panel && !pres && !S11 && state && (
        <div className="rg-panel">
          <aside style={{ position: 'fixed', zIndex: 10, top: 'calc(var(--kepala, 46px) + 2px)', left: 8, width: LEBAR_PANEL, maxHeight: 'calc(100vh - var(--kepala, 46px) - 10px)', overflow: 'auto', display: 'flex', flexDirection: 'column', gap: 6 }}>
            {live ? <Kendali c={c} demo={state.demo} pilih={pilih} kecepatan={kecepatan} sibuk={sibuk} jeda={jeda} />
              : <Rekaman c={c} demo={state.demo} putar={rekaman} t={state.t} />}
            <DemoPeringatan c={c} s={state} putar={rekaman} />
            <Log c={c} log={state.log} />
          </aside>
          <aside style={{ position: 'fixed', zIndex: 10, top: 'calc(var(--kepala, 46px) + 2px)', right: 8, width: LEBAR_PANEL, maxHeight: 'calc(100vh - var(--kepala, 46px) - 10px)', overflow: 'auto', display: 'flex', flexDirection: 'column', gap: 6 }}>
            <Status c={c} s={state} />
            <KameraVirtual state={state} api={live ? API : null} lokasi={LOKASI} theme={c} hasil={state.lapis?.L2?.kamera} />
          </aside>
        </div>
      )}
      {(panel || pres) && S11 && state?.s11 && <TitrasiPanel state={state} theme={theme} />}
      {S11 && state?.s11 && <JudulS11 theme={theme} />}
      {LANGKAH?.layar === 'pembuka' && <Pembuka c={c} />}
      {(nilai || LANGKAH?.layar === 'penutup') && <NilaiBukti c={c} tutup={nilai ? () => setNilai(false) : undefined} />}
      {LANGKAH && <PitchBar c={c} i={PITCH} putar={rekaman} jeda={jedaPitch} setJeda={setJedaPitch} />}
    </>
  )
}

// three r187 butuh WebGL 2; tanpa itu Canvas R3F gagal diam-diam (layar kosong), jadi tampilkan alternatif
function TanpaWebGL() {
  return (
    <main style={{ maxWidth: 560, margin: '12vh auto', padding: '0 16px', lineHeight: 1.5 }}>
      <h1 style={{ fontSize: 20 }}>Scene 3D RIVER-GUARD tidak dapat dibuka</h1>
      <p>Browser atau GPU perangkat ini tidak mendukung WebGL 2. Coba Chrome, Edge, atau Firefox versi terbaru, atau aktifkan akselerasi perangkat keras di pengaturan browser.</p>
      {API ? <p><a href={`${API}/`}>Buka dashboard 2D Command Center</a> (data yang sama, tanpa 3D).</p>
        : <p>Dashboard 2D Command Center tersedia saat stack demo berjalan (<code>scripts/demo.sh</code>).</p>}
    </main>
  )
}
const WEBGL = !!document.createElement('canvas').getContext('webgl2')
const CITRA = P.has('citra') // generator citra CV, lihat scripts/render-citra.mjs
createRoot(document.getElementById('root')).render(!WEBGL ? <TanpaWebGL /> : CITRA ? <Citra /> : <App />)
