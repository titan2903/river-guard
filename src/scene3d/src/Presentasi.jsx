import { useEffect, useRef, useState } from 'react'
import { f, fase, id, Kotak, Pemutar, WARNA } from './Panel.jsx'
import { meluap } from './useSimState.js'

// Mode presentasi (investor/pemangku kepentingan): panel teknis diganti kartu ringkas, dan cerita otomatis menyorot
// tiap peristiwa (gerbang berganti, fase KP4 berganti). Semua teks diambil dari state simulator, tanpa angka tambahan.

const tutup = (g) => g.target === 'alih' || g.target === 'tahan'
const PERAN = { L0: 'pengaman fail-safe', L1: 'aturan ambang', L2: 'AI di edge' }
const peran = (sumber) => (sumber ?? '').split('+').map((x) => PERAN[x] ?? x).filter(Boolean).join(' + ') || '–'
// alasan lapisan yang meminta tutup (L1 dulu, lalu L2)
const alasanTutup = (s) => id([s.lapis?.L1, s.lapis?.L2].find((l) => l && l.target && l.target !== 'lepas')?.alasan)

function Kartu({ c, judul, warna, besar, children }) {
  return (
    <section style={{ background: c.panel, border: `1px solid ${c.wall}`, borderLeft: `6px solid ${warna ?? c.wall}`, borderRadius: 8,
      padding: '10px 12px', color: c.text, lineHeight: 1.35 }}>
      <div style={{ fontSize: 12, opacity: 0.8, textTransform: 'uppercase', letterSpacing: 0.4 }}>{judul}</div>
      <div style={{ fontSize: 20, fontWeight: 700, color: warna ?? c.text, margin: '2px 0' }}>{besar}</div>
      <div style={{ fontSize: 13 }}>{children}</div>
    </section>
  )
}

export function Ringkasan({ c, s, putar, pitch }) {
  const { sensor: n = {}, gerbang: g = {}, kolam: k = {}, demo } = s
  const L1 = s.lapis?.L1 ?? {}, L2 = s.lapis?.L2 ?? {}
  const masalah = g.l0 ? 'Data sensor terputus' : L1.target && L1.target !== 'lepas' ? 'Di luar ambang' : L2.target && L2.target !== 'lepas' ? 'Tidak wajar (AI)' : 'Normal'
  const wMasalah = g.l0 ? WARNA.L0 : masalah === 'Normal' ? WARNA.lepas : WARNA.alih
  return (
    <aside aria-label="Ringkasan presentasi" style={{ position: 'fixed', zIndex: 10, top: 'calc(var(--kepala, 46px) + 2px)', left: 8, width: 'min(320px, calc(100vw - 16px))', maxHeight: 'calc(100vh - var(--kepala, 46px) - 120px)', overflow: 'auto', display: 'flex', flexDirection: 'column', gap: 6 }}>
      {!pitch && <DemoPeringatan c={c} s={s} putar={putar} />}
      <Kartu c={c} judul="1 · Air tiba di titik ukur" warna={wMasalah} besar={masalah}>
        pH <b>{f(n.ph, 1)}</b> · TSS <b>{f(n.tss_mg_l, 0)}</b> mg/L · {f(n.turbiditas_ntu, 0)} NTU
        {masalah !== 'Normal' && <div style={{ opacity: 0.85 }}>{/* alasan L1/L2 disimpan saat gerbang diputuskan (node_mqtt.py), bisa beda dari angka terkini di atas */}alasan saat keputusan: {g.l0 ? 'node/edge tidak mengirim data > 3 s' : alasanTutup(s) ?? '–'}</div>}
      </Kartu>
      <Kartu c={c} judul="2 · Keputusan gerbang outlet" warna={tutup(g) ? WARNA.alih : g.target === 'lepas' ? WARNA.lepas : WARNA.mati}
        besar={tutup(g) ? 'TUTUP · air ditahan di KP4' : g.target === 'lepas' ? 'BUKA · air ke sungai' : '–'}>
        diputuskan oleh: <b>{g.l0 ? PERAN.L0 : peran(g.sumber)}</b>
        <div style={{ opacity: 0.75, fontSize: 12 }}>L0 = tutup otomatis bila sensor mati · L1 = ambang pH/TSS · L2 = AI kamera & anomali</div>
      </Kartu>
      <Kartu c={c} judul="3 · Pengolahan di kolam KP4" besar={fase(k.fase)}>
        isi {f((k.level ?? 0) * 100, 0)}% dari {f(k.kapasitas_m3, 0)} m³{k.alarm ? ' · ALARM > 80%' : ''}
      </Kartu>
      {demo && (
        <Kartu c={c} judul="4 · Hasil untuk sungai" warna={demo.lolos_m3 > 0 ? WARNA.L0 : WARNA.lepas} besar={`${f(demo.lolos_m3, 1)} m³`}>
          air tidak memenuhi baku mutu yang lolos ke sungai{demo.luapan_m3 > 0 ? ` · luapan KP4 ${f(demo.luapan_m3, 0)} m³` : ''}
          <div style={{ opacity: 0.75, fontSize: 12 }}>dihitung simulator (nilai sebenarnya), bukan data perangkat</div>
        </Kartu>
      )}
      {putar && <Kotak c={c} judul="Rekaman simulator"><Pemutar c={c} p={putar} t={s.t} /></Kotak>}
    </aside>
  )
}

const KET_FASE = {
  menampung: 'KP4 menampung air yang ditahan gerbang.',
  'kapur_8.5': 'Kapur dibubuhkan ke batch KP4 sampai pH 8,5 untuk menetralkan asam.',
  'kapur_10.5': 'Kapur dibubuhkan ke batch KP4 sampai pH 10,5 agar mangan (Mn) mengendap.',
  endap: 'Batch KP4 diendapkan; lumpur dipisahkan.',
  'asam_8.5': 'Asam encer menurunkan pH batch KP4 ke ≤ 8,5.',
  verifikasi: 'Batch KP4 diverifikasi (sensor + uji lab Fe/Mn) sebelum boleh dilepas.',
  lepas: 'Batch KP4 lolos verifikasi dan dilepas ke sungai.',
  kembali: 'Batch KP4 gagal verifikasi dan dipompa kembali ke KP1.',
}
const kamFase = (x) => (/^(kapur|asam)/.test(x ?? '') ? 'bak' : 'kp4')

// Peristiwa dari dua state berurutan (berlaku untuk live maupun rekaman). Teks = isi state saat peristiwa.
export function peristiwa(p, s) {
  const out = [], g = s.gerbang ?? {}
  if (g.target !== p.gerbang?.target && g.target) {
    const teks = !tutup(g) ? `Air di titik ukur kembali normal (${id(s.lapis?.L1?.alasan) ?? '–'}) → gerbang membuka; air mengalir ke sungai.`
      : g.l0 ? 'Sensor/edge berhenti mengirim data > 3 s → pengaman L0 menutup gerbang (fail-safe). Air ditahan di KP4.'
        : `Titik ukur S saat keputusan: ${alasanTutup(s) ?? 'parameter di luar ambang'} → ${peran(g.sumber)} menutup gerbang. Air ditahan di KP4, tidak ke sungai.`
    // L0: penyebabnya di sensor/edge, jadi kamera ke titik ukur S (label SENSOR MATI); selain itu ke gerbang
    out.push({ fokus: g.l0 && tutup(g) ? 's' : 'gerbang', teks, warna: g.l0 && tutup(g) ? WARNA.L0 : tutup(g) ? WARNA.alih : WARNA.lepas })
  }
  else if (g.l0 && !p.gerbang?.l0) out.push({ fokus: 's', warna: WARNA.L0, teks: 'Sensor/edge berhenti mengirim data > 3 s → pengaman L0 aktif; gerbang tetap tertutup (fail-safe).' })
  if (!g.l0 && p.gerbang?.l0) out.push({ fokus: 's', warna: WARNA.lepas, teks: 'Data sensor/edge kembali → pengaman L0 lepas; keputusan kembali ke L1/L2.' })
  const fs = s.kolam?.fase
  if (fs && fs !== p.kolam?.fase && KET_FASE[fs]) out.push({ fokus: kamFase(fs), teks: KET_FASE[fs], warna: null })
  const k = s.kolam ?? {}, kp = p.kolam ?? {}
  if (k.alarm && !kp.alarm) out.push({ fokus: 'kp4', warna: WARNA.alih, teks: `KP4 terisi ${f((k.level ?? 0) * 100, 0)}% (${f(k.isi_m3, 0)} dari ${f(k.kapasitas_m3, 0)} m³) → alarm: kapasitas penampung hampir habis.` })
  if (meluap(s) && !meluap(p)) out.push({ fokus: 'gerbang', warna: WARNA.L0, teks: 'KP4 penuh dan gerbang tertutup → air meluap lewat pelimpah ke sungai (batas fisik kolam, dicatat sebagai luapan).' })
  if (k.alarm_operator && !kp.alarm_operator) out.push({ fokus: 'kp4', warna: WARNA.L0, teks: 'Batch KP4 gagal verifikasi 2 siklus → alarm operator: perlu penanganan manual.' })
  const L2 = s.lapis?.L2?.alarm ?? [], L2p = p.lapis?.L2?.alarm ?? []
  if (L2.length && L2.join() !== L2p.join()) {
    const ph = s.lapis.L2.sensor_ph ?? []
    out.push({ fokus: 's', warna: WARNA.alih, teks: `AI di edge${ph.length ? ` mendeteksi ${ph.join(', ')} pada sensor pH` : ''} → alarm: ${id(L2.join('; '))}.` })
  }
  const lab = (x) => (!x.uji_lab ? null : x.uji_lab.hasil ? 'hasil' : 'menunggu')
  if (lab(k) === 'menunggu' && lab(kp) !== 'menunggu') out.push({ fokus: 'kp4', warna: null, teks: 'Sampel batch KP4 dikirim ke lab untuk uji Fe/Mn; batch ditahan sampai hasil keluar.' })
  if (lab(k) === 'hasil' && lab(kp) !== 'hasil') out.push({ fokus: 'kp4', warna: null, teks: `Hasil lab batch KP4: Fe ${f(k.uji_lab.hasil.fe, 1)} · Mn ${f(k.uji_lab.hasil.mn, 1)} mg/L (baku mutu Fe 7, Mn 4).` })
  return out
}

const TAHAN_MS = 6000   // lama keterangan tiap peristiwa
// Cerita otomatis: tiap peristiwa -> kamera ke komponen terkait + keterangan; rekaman dijeda selama keterangan tampil.
// Lompatan rekaman (penggeser/momen) tidak memicu cerita, hanya langkah frame berurutan.
export function useCerita({ state, aktif, rekaman, fokus, tahan }) {
  const [antre, setAntre] = useState([])
  const prev = useRef(null), prevI = useRef(null), kamiJeda = useRef(false)
  useEffect(() => {
    const p = prev.current, i = rekaman?.i
    const urut = rekaman == null || prevI.current == null || i === prevI.current + 1
    prev.current = state; prevI.current = i
    if (!urut) setAntre([])   // lompatan rekaman: buang keterangan lama agar peringatan tujuan langsung tampil
    if (!aktif || !p || !state || !urut) return
    const baru = peristiwa(p, state)
    if (baru.length) setAntre((a) => [...a, ...baru].slice(-4))
  }, [state])   // eslint-disable-line react-hooks/exhaustive-deps
  const kini = aktif ? antre[0] : null
  useEffect(() => {
    if (tahan) return undefined   // presenter menjeda pitch: keterangan tetap tampil, rekaman tidak dilanjutkan
    if (!kini) {
      if (kamiJeda.current) { kamiJeda.current = false; rekaman?.setJalan(true) }
      return undefined
    }
    fokus(kini.fokus)
    if (rekaman?.jalan) { kamiJeda.current = true; rekaman.setJalan(false) }
    const id = setTimeout(() => setAntre((a) => a.slice(1)), TAHAN_MS)
    return () => clearTimeout(id)
  }, [kini, tahan])   // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (!aktif) setAntre([]) }, [aktif])
  return kini
}

// Keterangan warna & istilah (tombol di header, semua mode). Isi = definisi di repo: warna air src/sim/riverguard_sim/tampilan.py,
// baku mutu verifikasi.baku_mutu (Kepmen LH 113/2003), ambang L1 skenario.js.
const BARIS = [
  ['Warna status', [
    [WARNA.lepas, 'Hijau: normal · gerbang BUKA, air ke sungai · LEPAS'],
    [WARNA.alih, 'Oranye: TAHAN · gerbang tutup, air ditahan di KP4'],
    [WARNA.L0, 'Merah: L0 fail-safe aktif atau alarm'],
  ]],
  ['Warna air (tampilan, bukan nilai ukur)', [
    ['#3a7d6e', 'Hijau kebiruan: air jernih'],
    ['#8a6a3a', 'Coklat: sedimen (TSS tinggi); makin pekat = makin keruh'],
    ['#d9822b', 'Oranye: endapan besi Fe(OH)₃ ("yellow boy")'],
  ]],
]
const ISTILAH = [
  ['L0', 'pengaman fail-safe: gerbang tutup bila data sensor/edge berhenti > 3 s'],
  ['L1', 'aturan ambang di node: pH 6,3–8,7 dan turbiditas (≈ TSS)'],
  ['L2', 'AI di edge: kamera (kekeruhan, warna oranye, muka air), drift sensor, anomali'],
  ['KP1–KP3', 'kolam pengendap bertingkat'],
  ['KP4', 'kolam penaatan: air yang ditahan diolah per batch lalu diverifikasi'],
  ['AAT', 'air asam tambang'],
  ['TSS / NTU', 'padatan tersuspensi (mg/L) / satuan turbiditas'],
  ['Baku mutu', 'Kepmen LH 113/2003: pH 6–9, TSS 400 mg/L, Fe 7 mg/L, Mn 4 mg/L'],
]
export function Keterangan({ c, tombol }) {
  const [buka, setBuka] = useState(false)
  return (
    <span style={{ position: 'relative' }}>
      <button onClick={() => setBuka(!buka)} aria-expanded={buka} aria-controls="keterangan" style={tombol}>ⓘ Keterangan</button>
      {buka && (
        <div id="keterangan" role="dialog" aria-label="Keterangan warna dan istilah" style={{ position: 'absolute', right: 0, top: 'calc(100% + 6px)', width: 360, maxHeight: 'calc(100vh - 70px)', overflow: 'auto',
          background: c.bg, border: `1px solid ${c.wall}`, borderRadius: 8, padding: '8px 12px', color: c.text, fontSize: 12.5, lineHeight: 1.45, boxShadow: '0 4px 16px #0004', textAlign: 'left', whiteSpace: 'normal' }}>
          {BARIS.map(([judul, isi]) => (
            <div key={judul} style={{ marginBottom: 6 }}>
              <b>{judul}</b>
              {isi.map(([w, t]) => <div key={t} style={{ display: 'flex', gap: 8, alignItems: 'center' }}><span aria-hidden style={{ flex: '0 0 14px', height: 14, borderRadius: 3, background: w }} />{t}</div>)}
            </div>
          ))}
          <b>Istilah</b>
          <dl style={{ margin: 0, display: 'grid', gridTemplateColumns: 'auto 1fr', gap: '2px 8px' }}>
            {ISTILAH.flatMap(([k, v]) => [<dt key={k} style={{ fontWeight: 700 }}>{k}</dt>, <dd key={`${k}d`} style={{ margin: 0 }}>{v}</dd>])}
          </dl>
        </div>
      )}
    </span>
  )
}

// Tombol "Lompat ke peringatan" untuk demo cepat. Sumbernya rekaman keluaran simulator (public/mock), bukan alert buatan:
// rekaman skenario yang sama -> lompat ke 2 frame sebelum peringatan dan putar; selain itu (live / skenario lain) ->
// buka rekaman skenario itu dengan ?lompat=<jenis> (useSimState.js).
export const DEMO_PERINGATAN = [
  { jenis: 'tutup', sk: 's1', nama: 'Gerbang menutup (air asam)' },
  { jenis: 'alarm', sk: 's7', nama: 'KP4 hampir penuh' },
  { jenis: 'luap', sk: 's7', nama: 'Luapan ke sungai' },
  { jenis: 'l0', sk: 's8', nama: 'Sensor mati (L0)' },
  { jenis: 'l2', sk: 's5', nama: 'Alarm AI: drift sensor pH' },
  { jenis: 'lab', sk: 's7', nama: 'Uji lab Fe/Mn' },
]
export function DemoPeringatan({ c, s, putar }) {
  const kembali = new URLSearchParams(location.search).get('kembali')
  const lompat = ({ jenis, sk }) => {
    const m = putar && s.demo?.skenario === sk && putar.momen.find((x) => x.jenis === jenis)
    if (m) { putar.lompat(Math.max(0, m.i - 2)); putar.setJalan(true); return }
    const q = new URLSearchParams(location.search)
    ;['ws', 'demo'].forEach((k) => q.delete(k))
    if (!putar) q.set('kembali', location.search || '?')   // dari live: simpan alamat live untuk tautan kembali
    q.set('mock', `demo-${sk}`); q.set('lompat', jenis); q.set('presentasi', '')
    location.search = q.toString()
  }
  return (
    <Kotak c={c} judul="Lompat ke peringatan">
      <div role="group" aria-label="Lompat ke peringatan" style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
        {DEMO_PERINGATAN.map((d) => (
          <button key={d.jenis} onClick={() => lompat(d)} title={`rekaman ${d.sk.toUpperCase()}`}
            style={{ fontSize: 12, padding: '3px 8px', borderRadius: 5, cursor: 'pointer', border: `1px solid ${c.wall}`, background: 'transparent', color: c.text }}>
            {d.nama} <span style={{ opacity: 0.75 }}>· {d.sk.toUpperCase()}</span>
          </button>
        ))}
      </div>
      <div style={{ opacity: 0.7, marginTop: 4 }}>diputar dari rekaman keluaran simulator{!putar ? ' (meninggalkan mode live)' : ''}</div>
      {putar && kembali != null && <a href={kembali} style={{ display: 'inline-block', marginTop: 4, color: c.text, fontWeight: 600 }}>← Kembali ke live</a>}
    </Kotak>
  )
}
