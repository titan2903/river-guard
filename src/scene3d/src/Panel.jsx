import { KECEPATAN, REKAMAN, SKENARIO } from './skenario.js'

export const WARNA = { alih: '#d08a00', tahan: '#d08a00', lepas: '#2e9e4f', L0: '#c62828', mati: '#6b7178' }
export const f = (v, d = 1) => (typeof v === 'number' ? v.toFixed(d).replace('.', ',') : '–')   // koma desimal (Bahasa Indonesia)
// Teks alasan dari simulator/edge (titik desimal) -> koma desimal untuk tampilan.
// shortcut: rekaman lama menulis ambang kamera 2 desimal (0.19); diganti 0,188 (= ORANYE_AMBANG) sampai public/mock direkam ulang.
export const id = (t) => (t == null ? t : String(t).replace(/(indeks \d+\.\d+ > )0\.19\b/g, '$10.188').replace(/(\d)\.(\d)/g, '$1,$2'))
const FASE = { menampung: 'Menampung', 'kapur_8.5': 'Kapur → pH 8,5', 'kapur_10.5': 'Kapur → pH 10,5 (endapkan Mn)',
  endap: 'Endap', 'asam_8.5': 'Asam → pH 8,5', verifikasi: 'Verifikasi', lepas: 'Lepas ke sungai', kembali: 'Pompa kembali ke KP1' }
export const fase = (x) => FASE[x] ?? x ?? '–'

export function Kotak({ c, judul, children, style }) {
  return (
    <section style={{ background: c.panel, border: `1px solid ${c.wall}`, borderRadius: 8, padding: '8px 10px', color: c.text,
      fontSize: 12, lineHeight: 1.45, ...style }}>
      {judul && <h2 style={{ fontSize: 12, margin: '0 0 4px', fontWeight: 700, letterSpacing: 0.2 }}>{judul}</h2>}
      {children}
    </section>
  )
}

function Chip({ teks, warna }) {
  return <span style={{ background: warna, color: '#fff', padding: '0 6px', borderRadius: 4, fontWeight: 600, whiteSpace: 'nowrap' }}>{teks}</span>
}

function Narasi({ id }) {
  const sk = SKENARIO.find((s) => s.id === id)
  return sk && (
    <div style={{ marginTop: 6 }}>
      <b>{sk.judul}</b><br />
      <span style={{ opacity: 0.85 }}>Diuji:</span> {sk.uji}<br />
      <span style={{ opacity: 0.85 }}>Perilaku yang dirancang:</span> {sk.amati}
    </div>
  )
}

export function Kendali({ c, demo, pilih, kecepatan, sibuk, jeda }) {
  const aktif = demo?.skenario
  return (
    <Kotak c={c} judul="Skenario uji (simulasi live)">
      <div role="group" aria-label="Pilih skenario" style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
        {SKENARIO.map((s) => (
          <button key={s.id} onClick={() => pilih(s.id)} aria-pressed={aktif === s.id} disabled={sibuk} title={s.uji}
            style={{ fontSize: 11, padding: '3px 7px', borderRadius: 5, cursor: 'pointer', border: `1px solid ${c.wall}`,
              background: aktif === s.id ? c.text : 'transparent', color: aktif === s.id ? c.bg : c.text }}>
            {s.id === 'normal' ? 'Normal' : s.id.toUpperCase()}
          </button>
        ))}
      </div>
      <div role="group" aria-label="Kecepatan simulasi" style={{ display: 'flex', gap: 4, marginTop: 6, alignItems: 'center' }}>
        {/* jeda membekukan waktu simulasi; watchdog L0 tidak menganggap node mati selama jeda (sim_mqtt.py) */}
        <button onClick={() => jeda(!demo?.jeda)} aria-pressed={!!demo?.jeda} style={{ ...tombolKecil(c), fontWeight: 600 }}>
          {demo?.jeda ? '▶ Lanjut' : '⏸ Jeda'}
        </button>
        <span>Kecepatan:</span>
        {KECEPATAN.map((k) => (
          <button key={k} onClick={() => kecepatan(k)} aria-pressed={demo?.kecepatan === k}
            style={{ fontSize: 11, padding: '2px 6px', borderRadius: 5, cursor: 'pointer', border: `1px solid ${c.wall}`,
              background: demo?.kecepatan === k ? c.text : 'transparent', color: demo?.kecepatan === k ? c.bg : c.text }}>
            {k}×
          </button>
        ))}
      </div>
      <div style={{ marginTop: 6, opacity: 0.8 }}>S11 (jar-test kapur empat air) ada di tab <b>Empat air (S11)</b> di atas.</div>
      <Narasi id={aktif} />
    </Kotak>
  )
}

const tombolKecil = (c, aktif) => ({ fontSize: 11, padding: '2px 6px', borderRadius: 5, cursor: 'pointer', border: `1px solid ${c.wall}`,
  background: aktif ? c.text : 'transparent', color: aktif ? c.bg : c.text })
const menit = (t) => `${f((t ?? 0) / 60, 1)} mnt`
const NAMA_PERINGATAN = { alarm: '⚠ KP4 > 80 %', luap: '⚠ Luapan ke sungai', l0: '⚠ Sensor mati (L0)', l2: '⚠ Alarm AI (L2)', lab: 'Sampel lab Fe/Mn' }
const namaMomen = (m) => (m.jenis === 'gerbang' ? (m.nilai === 'alih' || m.nilai === 'tahan' ? 'Gerbang menutup' : 'Gerbang membuka')
  : m.jenis === 'fase' ? fase(m.nilai) : NAMA_PERINGATAN[m.jenis])

// Putar/jeda, penggeser waktu, dan lompat ke momen penting (gerbang berganti, fase kolam berganti): untuk pitching offline.
export function Pemutar({ c, p, t }) {
  return (
    <div style={{ marginTop: 6 }}>
      <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
        <button onClick={() => p.setJalan(!p.jalan)} aria-label={p.jalan ? 'Jeda rekaman' : 'Putar rekaman'} style={{ ...tombolKecil(c), fontWeight: 600 }}>
          {p.jalan ? '⏸ Jeda' : '▶ Putar'}
        </button>
        <input type="range" min={0} max={p.n - 1} value={p.i} onChange={(e) => p.lompat(Number(e.target.value))}
          aria-label="Posisi rekaman" style={{ flex: 1 }} />
        <span style={{ whiteSpace: 'nowrap' }}>{menit(t)}</span>
      </div>
      {p.momen.length > 0 && (
        <div role="group" aria-label="Lompat ke momen" style={{ display: 'flex', flexWrap: 'wrap', gap: 4, marginTop: 4, maxHeight: 96, overflow: 'auto' }}>
          {p.momen.filter((m) => m.jenis !== 'tutup').map((m) => (
            <button key={`${m.i}${m.jenis}`} onClick={() => p.lompat(m.i)} title={`frame ${m.i}`}
              style={{ ...tombolKecil(c, m.i === p.i), borderColor: m.jenis === 'gerbang' ? WARNA[m.nilai] : c.wall }}>
              {menit(m.t)} · {namaMomen(m)}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}

export function Rekaman({ c, demo, putar, t }) {
  return (
    <Kotak c={c} judul="Mode rekaman (tanpa backend)">
      Memutar rekaman keluaran simulator live. Untuk demo live: <code>scripts/demo.sh</code>, lalu buka <code>http://localhost:8000/scene/</code>.
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4, marginTop: 6 }}>
        {REKAMAN.map((id) => (
          <a key={id} href={`?mock=demo-${id}`} aria-current={demo?.skenario === id}
            style={{ fontSize: 11, padding: '3px 7px', borderRadius: 5, border: `1px solid ${c.wall}`, textDecoration: 'none',
              background: demo?.skenario === id ? c.text : 'transparent', color: demo?.skenario === id ? c.bg : c.text }}>{id.toUpperCase()}</a>
        ))}
      </div>
      {putar && <Pemutar c={c} p={putar} t={t} />}
      <div style={{ marginTop: 6, opacity: 0.8 }}>S11 (jar-test kapur empat air) ada di tab <b>Empat air (S11)</b> di atas.</div>
      <Narasi id={demo?.skenario} />
    </Kotak>
  )
}

function Lapis({ nama, target, aktif, alasan, c }) {
  const w = aktif ? WARNA.L0 : WARNA[target] ?? WARNA.mati
  return (
    <div style={{ display: 'flex', gap: 6, alignItems: 'baseline', marginBottom: 2 }}>
      <Chip teks={nama} warna={w} />
      <span><b>{aktif ? 'AKTIF: paksa tutup' : target ?? 'belum ada keputusan'}</b>{alasan ? ` · ${id(alasan)}` : ''}</span>
    </div>
  )
}

// Pemicu logam (§5.3): daftar dari kolam/status; teks/bool tetap diterima untuk rekaman lama.
const teks = (v) => (Array.isArray(v) ? (v.length ? v.join(', ') : null) : typeof v === 'string' ? v : v ? 'aktif' : null)

export function Status({ c, s }) {
  const { sensor: n = {}, gerbang: g = {}, lapis = {}, perangkat: p = {}, kolam: k = {}, demo } = s
  const L2 = lapis.L2 ?? {}
  const umur = p.node?.umur_telemetri_s
  // hasil Fe/Mn batch ini bila sudah keluar, selain itu hasil lab Fe/Mn terakhir (§5.11)
  const lab = k.uji_lab?.hasil?.fe != null ? k.uji_lab.hasil : k.lab_terakhir?.hasil, pemicu = teks(k.pemicu_logam)
  const tahan = g.target === 'alih' || g.target === 'tahan'
  return (
    <>
      <Kotak c={c} judul="Gerbang titik penaatan (outlet KP4)">
        <div style={{ fontSize: 14, marginBottom: 4 }}>
          <Chip teks={tahan ? 'TUTUP → tahan di KP4' : g.target === 'lepas' ? 'BUKA → sungai' : '–'}
            warna={g.l0 ? WARNA.L0 : WARNA[g.target] ?? WARNA.mati} /> <span>sumber: <b>{g.l0 ? 'L0' : g.sumber ?? '–'}</b> · tertutup {f(g.posisi * 100, 0)}%</span>
        </div>
        <Lapis c={c} nama="L0" aktif={lapis.L0?.aktif} target={lapis.L0?.aktif ? 'alih' : 'lepas'} alasan={lapis.L0?.aktif ? 'heartbeat node/edge hilang atau gerbang putus' : 'heartbeat normal'} />
        <Lapis c={c} nama="L1" target={lapis.L1?.target} alasan={lapis.L1?.alasan} />
        <Lapis c={c} nama="L2" target={L2.target} alasan={L2.alasan} />
        {L2.alarm?.length > 0 && <div style={{ color: WARNA.alih, fontWeight: 600 }}>⚠ {id(L2.alarm.join('; '))}</div>}
      </Kotak>
      {/* selama jeda node memang tidak mengirim telemetri (sim_mqtt.py): bukan terputus */}
      <Kotak c={c} judul={`Telemetri node sensor ${demo?.jeda ? '· DIJEDA' : umur != null && umur > 3 ? `· TERPUTUS ${f(umur, 0)} s` : ''}`}>
        <div style={{ display: 'grid', gridTemplateColumns: 'auto auto', columnGap: 10 }}>
          <span>pH</span><b>{f(n.ph, 2)}{n.ph_b != null && ` · elektroda B ${f(n.ph_b, 2)}`}</b>
          <span>Turbiditas</span><b>{f(n.turbiditas_ntu, 1)} NTU</b>
          <span>TSS (estimasi dari turbiditas)</span><b>{f(n.tss_mg_l, 0)} mg/L</b>
          <span>Konduktivitas</span><b>{f(n.konduktivitas_us_cm, 0)} µS/cm</b>
          <span>Debit (flume)</span><b>{f(n.debit_m3_hari, 0)} m³/hari</b>
          <span>Muka air KP4 (node)</span><b>{f(n.muka_air_m, 2)} m</b>
        </div>
        <div style={{ marginTop: 4, opacity: 0.85 }}>
          Sensor pH (L2): {L2.sensor_ph?.length ? <b style={{ color: WARNA.alih }}>{L2.sensor_ph.join(', ')}</b> : 'sehat'}
          {L2.t90_ph_s != null && ` · t90 terukur ${f(L2.t90_ph_s, 0)} s`}
          {L2.anomali && ` · skor anomali ${f(L2.anomali.skor, 3)} (ambang ${f(L2.anomali.ambang, 3)})`}
        </div>
        <div style={{ opacity: 0.75 }}>
          node {p.node?.online ? 'online' : 'offline'} · edge {p.edge?.online && (p.edge.umur_s ?? 0) < 3 ? 'online' : 'offline'}
          {L2.latensi_ms?.telemetri_p95 != null && ` · latensi L2 p95 ${f(L2.latensi_ms.telemetri_p95, 1)} ms`}
        </div>
      </Kotak>
      <Kotak c={c} judul="Kolam penaatan KP4 (batch)">
        <div>Isi <b>{f(k.isi_m3, 0)}</b> / {f(k.kapasitas_m3, 0)} m³ ({f((k.level ?? 0) * 100, 0)}%) · muka air {f(k.muka_air_m, 2)} m {k.alarm && <Chip teks="ALARM > 80%" warna={WARNA.L0} />}
          {k.alarm_operator && <> <Chip teks="ALARM OPERATOR: gagal 2 siklus" warna={WARNA.L0} /></>}</div>
        <div>Fase <b>{fase(k.fase)}</b>{k.fase !== 'menampung' && k.sisa_fase_s ? ` · sisa ${f(k.sisa_fase_s / 60, 0)} menit` : ''}</div>
        <div>Dosis jar-test: kapur <b>{f(k.kapur_g_l, 2)}</b> g/L Ca(OH)₂ · flokulan <b>{f(k.flokulan_mg_l, 1)}</b> mg/L
          {k.keputusan && <> · verifikasi <b>{k.keputusan}</b></>}</div>
        <div>Fe/Mn (lab terakhir): {k.uji_lab && !k.uji_lab.hasil ? <b>menunggu hasil lab</b> : lab ? <b>Fe {f(lab.fe, 1)} · Mn {f(lab.mn, 1)} mg/L</b> : '–'}
          {' '}· pemicu logam: {pemicu ? <b style={{ color: WARNA.alih }}>{pemicu}</b> : 'tidak ada'}</div>
      </Kotak>
      {demo && (
        <Kotak c={c} judul="Metrik simulator (nilai sebenarnya, bukan data perangkat)">
          Air tidak memenuhi baku mutu yang lolos ke sungai: <b>{f(demo.lolos_m3, 2)} m³</b> · luapan KP4 {f(demo.luapan_m3, 1)} m³ · lumpur {f(demo.lumpur_kg, 0)} kg
        </Kotak>
      )}
    </>
  )
}

const JENIS = { perintah: 'perintah', gerbang: 'gerbang', kolam: 'kolam', alarm: 'ALARM', l2: 'L2', node: 'node', edge: 'edge', demo: 'demo' }
function ringkas(e) {
  const d = e.detail
  switch (e.jenis) {
    case 'perintah': return `${d.sumber} → ${d.target}${d.alasan ? `: ${id(d.alasan)}` : ''}`
    case 'gerbang': return `target ${d.target} (${d.sumber})${d.l0 ? ' · L0 aktif' : ''}`
    case 'kolam': return `fase ${fase(d.fase)}${d.keputusan ? ` · ${d.keputusan}` : ''}`
    case 'l2': return `${d.keputusan ?? '–'}${d.sensor_ph?.length ? ` · sensor pH: ${d.sensor_ph.join(', ')}` : ''}${d.alarm?.length ? ` · ${id(d.alarm.join('; '))}` : ''}`
    case 'node': case 'edge': return d.online ? 'online' : 'OFFLINE'
    case 'demo': return `skenario ${d.skenario ?? '–'}${d.kecepatan ? ` · ${d.kecepatan}×` : ''}`
    default: return d.pesan ?? JSON.stringify(d)
  }
}

export function Log({ c, log = [] }) {
  return (
    <Kotak c={c} judul="Log kejadian skenario ini (backend; t = menit simulasi)" style={{ maxHeight: 190, overflow: 'auto' }}>
      {log.length === 0 && <span style={{ opacity: 0.75 }}>belum ada</span>}
      <ol style={{ listStyle: 'none', margin: 0, padding: 0 }}>
        {log.map((e, i) => (
          <li key={i} style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
            <span style={{ opacity: 0.7, display: 'inline-block', minWidth: 52 }}>{e.t != null ? `t=${f(e.t / 60, 1)}′` : ''}</span>
            <b>{JENIS[e.jenis] ?? e.jenis}</b> {ringkas(e)}
          </li>
        ))}
      </ol>
    </Kotak>
  )
}
