import { useEffect, useRef, useState } from 'react'
import { f, fase, Kotak, Pemutar, WARNA } from './Panel.jsx'

// Mode presentasi (investor/pemangku kepentingan): panel teknis diganti kartu ringkas, dan cerita otomatis menyorot
// tiap peristiwa (gerbang berganti, fase KP4 berganti). Semua teks diambil dari state simulator, tanpa angka tambahan.

const tutup = (g) => g.target === 'alih' || g.target === 'tahan'
const PERAN = { L0: 'pengaman fail-safe', L1: 'aturan ambang', L2: 'AI di edge' }
const peran = (sumber) => (sumber ?? '').split('+').map((x) => PERAN[x] ?? x).filter(Boolean).join(' + ') || '–'
// alasan lapisan yang meminta tutup (L1 dulu, lalu L2)
const alasanTutup = (s) => [s.lapis?.L1, s.lapis?.L2].find((l) => l && l.target && l.target !== 'lepas')?.alasan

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

export function Ringkasan({ c, s, putar }) {
  const { sensor: n = {}, gerbang: g = {}, kolam: k = {}, demo } = s
  const L1 = s.lapis?.L1 ?? {}, L2 = s.lapis?.L2 ?? {}
  const masalah = g.l0 ? 'Data sensor terputus' : L1.target && L1.target !== 'lepas' ? 'Di luar ambang' : L2.target && L2.target !== 'lepas' ? 'Tidak wajar (AI)' : 'Normal'
  const wMasalah = g.l0 ? WARNA.L0 : masalah === 'Normal' ? WARNA.lepas : WARNA.alih
  return (
    <aside aria-label="Ringkasan presentasi" style={{ position: 'fixed', zIndex: 10, top: 48, left: 8, width: 320, maxHeight: 'calc(100vh - 120px)', overflow: 'auto', display: 'flex', flexDirection: 'column', gap: 6 }}>
      <Kartu c={c} judul="1 · Air tiba di titik ukur" warna={wMasalah} besar={masalah}>
        pH <b>{f(n.ph, 1)}</b> · TSS <b>{f(n.tss_mg_l, 0)}</b> mg/L · {f(n.turbiditas_ntu, 0)} NTU
        {masalah !== 'Normal' && <div style={{ opacity: 0.85 }}>alasan: {g.l0 ? 'node/edge tidak mengirim data > 3 s' : alasanTutup(s) ?? '–'}</div>}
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
    const teks = !tutup(g) ? `Air di titik ukur kembali normal (${s.lapis?.L1?.alasan ?? '–'}) → gerbang membuka; air mengalir ke sungai.`
      : g.l0 ? 'Sensor/edge berhenti mengirim data > 3 s → pengaman L0 menutup gerbang (fail-safe). Air ditahan di KP4.'
        : `Titik ukur S: ${alasanTutup(s) ?? 'parameter di luar ambang'} → ${peran(g.sumber)} menutup gerbang. Air ditahan di KP4, tidak ke sungai.`
    out.push({ fokus: 'gerbang', teks, warna: tutup(g) ? WARNA.alih : WARNA.lepas })
  }
  const fs = s.kolam?.fase
  if (fs && fs !== p.kolam?.fase && KET_FASE[fs]) out.push({ fokus: kamFase(fs), teks: KET_FASE[fs], warna: null })
  return out
}

const TAHAN_MS = 6000   // lama keterangan tiap peristiwa
// Cerita otomatis: tiap peristiwa -> kamera ke komponen terkait + keterangan; rekaman dijeda selama keterangan tampil.
// Lompatan rekaman (penggeser/momen) tidak memicu cerita, hanya langkah frame berurutan.
export function useCerita({ state, aktif, rekaman, fokus }) {
  const [antre, setAntre] = useState([])
  const prev = useRef(null), prevI = useRef(null), kamiJeda = useRef(false)
  useEffect(() => {
    const p = prev.current, i = rekaman?.i
    const urut = rekaman == null || prevI.current == null || i === prevI.current + 1
    prev.current = state; prevI.current = i
    if (!aktif || !p || !state || !urut) return
    const baru = peristiwa(p, state)
    if (baru.length) setAntre((a) => [...a, ...baru].slice(-3))
  }, [state])   // eslint-disable-line react-hooks/exhaustive-deps
  const kini = aktif ? antre[0] : null
  useEffect(() => {
    if (!kini) {
      if (kamiJeda.current) { kamiJeda.current = false; rekaman?.setJalan(true) }
      return undefined
    }
    fokus(kini.fokus)
    if (rekaman?.jalan) { kamiJeda.current = true; rekaman.setJalan(false) }
    const id = setTimeout(() => setAntre((a) => a.slice(1)), TAHAN_MS)
    return () => clearTimeout(id)
  }, [kini])   // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (!aktif) setAntre([]) }, [aktif])
  return kini
}
