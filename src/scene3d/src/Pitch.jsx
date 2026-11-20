import { useEffect, useState } from 'react'

// Materi pitching investor: layar pembuka, kartu "Nilai & bukti", dan pitch otomatis.
// SEMUA angka disalin dari dokumen repo dan sumbernya ditulis di samping angka:
//   docs/estimasi-biaya.md (harga listing 13 Nov 2026, estimasi untuk pemasangan hipotetis)
//   docs/hasil-evaluasi.md (kinerja di bawah asumsi model simulator, bukan kinerja lapangan)
// Ubah angka di sini hanya bersama dokumen sumbernya.

const kartu = (c, lebar) => ({
  position: 'fixed', zIndex: 15, left: '50%', top: 'calc(var(--kepala, 46px) + 12px)', transform: 'translateX(-50%)',
  width: `min(${lebar}px, calc(100vw - 16px))`, maxHeight: 'calc(100vh - var(--kepala, 46px) - 110px)', overflow: 'auto',
  background: c.bg, color: c.text, border: `1px solid ${c.wall}`, borderRadius: 10, padding: '14px 18px',
  boxShadow: '0 8px 30px #0005', lineHeight: 1.45, fontSize: 14,
})
const Sumber = ({ children }) => <span style={{ opacity: 0.75, fontSize: 12 }}> [{children}]</span>
const h = { fontSize: 13, textTransform: 'uppercase', letterSpacing: 0.5, opacity: 0.75, margin: '10px 0 4px' }

export function Pembuka({ c }) {
  return (
    <section aria-label="Pembuka" style={kartu(c, 760)}>
      <div style={{ fontSize: 22, fontWeight: 700 }}>RIVER-GUARD</div>
      <div style={{ fontSize: 16, marginBottom: 6 }}>Gerbang titik penaatan air tambang batubara berbasis sensor multiparameter dan Edge AI</div>
      <div style={h}>Masalah</div>
      <ul style={{ margin: 0, paddingLeft: 20 }}>
        <li>Air asam tambang (pH rendah, TSS, besi Fe, mangan Mn) dapat lolos dari outlet kolam pengendap ke sungai.</li>
        <li>SPARING yang wajib bagi tambang batubara hanya memantau pH, TSS, dan debit; <b>Fe dan Mn tidak terpantau online</b>.<Sumber>estimasi-biaya §3.1</Sumber></li>
        <li>Kepmen ESDM 1827 K/30/MEM/2018 Lampiran V huruf D angka 2 huruf g mewajibkan alat yang menghentikan aliran di titik keluar kolam pengendap bila baku mutu terlampaui.<Sumber>proposal §regulasi [R11]</Sumber></li>
        <li><b>SPARING memantau, tidak menahan:</b> saat pelanggaran tercatat, air sudah di sungai.<Sumber>deck A</Sumber></li>
        <li>Melampaui baku mutu: denda administratif sampai <b>Rp3 miliar per pelanggaran</b>, dikenakan bersama paksaan pemerintah.<Sumber>estimasi-biaya §3.1</Sumber></li>
      </ul>
      <div style={h}>Solusi</div>
      <ul style={{ margin: 0, paddingLeft: 20 }}>
        <li>Sensor dan kamera di titik ukur menutup gerbang outlet otomatis lewat tiga lapis: <b>L0</b> fail-safe bila sensor mati, <b>L1</b> aturan ambang, <b>L2</b> AI di edge.</li>
        <li>Air yang ditahan diolah per batch di kolam penaatan KP4 (kapur, flokulan, endap, asam) dan diverifikasi (sensor + lab Fe/Mn) sebelum dilepas.</li>
        <li>Melengkapi SPARING, bukan menggantikan; bukan data kepatuhan resmi.<Sumber>deck B.1</Sumber></li>
      </ul>
      <div style={{ marginTop: 10, padding: '6px 10px', borderRadius: 6, background: `${c.wall}33`, fontSize: 13 }}>
        Yang akan dilihat: <b>purwarupa virtual</b>. Semua angka di layar berasal dari simulator, bukan perangkat atau air tambang nyata.
      </div>
    </section>
  )
}

export function NilaiBukti({ c, tutup }) {
  return (
    <section aria-label="Nilai dan bukti" style={kartu(c, 980)}>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 8 }}>
        <div style={{ fontSize: 20, fontWeight: 700, flex: 1 }}>Nilai &amp; bukti</div>
        {tutup && <button onClick={tutup} aria-label="Tutup" style={{ cursor: 'pointer', border: `1px solid ${c.wall}`, background: 'transparent', color: c.text, borderRadius: 6, padding: '2px 10px' }}>✕</button>}
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '4px 24px' }}>
        <div>
          <div style={h}>Nilai bisnis (estimasi)</div>
          <ul style={{ margin: 0, paddingLeft: 20 }}>
            <li><b>CAPEX per titik penaatan:</b> opsi A perangkat marketplace ±Rp180,8–238,6 juta; opsi B merek industri ±Rp785,0–875,7 juta. Belum termasuk pekerjaan sipil, pompa slurry kapur, bak larutan, logger SPARING, flume (opsi A), gerbang industri (opsi B), dan PPN.<Sumber>estimasi-biaya §1, §1b; proposal §10.3</Sumber></li>
            <li><b>Biaya kimia hanya saat air ditahan:</b> kapur ±Rp2.700–4.700 per m³ air asam yang ditahan (skenario S1): ±Rp0,28–0,49 juta untuk kejadian 30 menit (±104 m³), sampai Rp5,5–9,4 juta bila KP4 penuh 2.000 m³; uji lab Fe + Mn Rp100 ribu per sampel.<Sumber>estimasi-biaya §2.1; proposal §10.4</Sumber></li>
            <li><b>Contoh denda yang dicegah</b> (ilustrasi hipotetis, debit 5.000 m³/hari): Fe 10 mg/L dari swapantau Rp157,5 juta; Mn 14 mg/L Rp525 juta; pH 4,5 selama 1 hari data SPARING Rp100 juta.<Sumber>estimasi-biaya §3.1</Sumber></li>
            <li><b>Pasar:</b> ±913 izin batubara tahap produksi (854 IUP OP + 59 PKP2B, Nov 2025); 580 RKAB disetujui (Mar 2026) sebagai perkiraan bawah perusahaan yang menambang; semua wajib SPARING. Unit jual per titik penaatan; jumlahnya belum ada statistik resmi, jadi nilai pasar belum dihitung. Kutipan media dari data ESDM.<Sumber>proposal §10.1 [R14, R19]</Sumber></li>
            <li><b>Masa balik modal belum dapat dihitung:</b> frekuensi pelanggaran per tambang tidak diketahui dan beberapa harga belum diverifikasi.<Sumber>estimasi-biaya §3.1, §6</Sumber></li>
          </ul>
          <div style={{ opacity: 0.75, fontSize: 12, marginTop: 4 }}>Harga listing 13 Nov 2026, bukan penawaran resmi; belum termasuk PPN dan ongkos kirim.</div>
        </div>
        <div>
          <div style={h}>Bukti simulasi</div>
          <ul style={{ margin: 0, paddingLeft: 20 }}>
            <li><b>S1 air asam:</b> L1 menutup gerbang pada 20/20 run dalam 0,1 menit; air tidak memenuhi baku mutu yang lolos ke sungai <b>0,00 m³</b> (saluran 31 m, respons sensor t90 ×1–10).<Sumber>hasil-evaluasi, ringkasan S1</Sumber></li>
            <li><b>Edge AI pada air yang lolos sensor pH</b> (S2: pH 6,5, Mn 14 mg/L): L1 0/20 run, L2 (anomali) 20/20 run dalam 0,2 menit.<Sumber>hasil-evaluasi, ringkasan S2</Sumber></li>
            <li><b>Pemicu logam (Fe/Mn):</b> komposisi yang masih tidak memenuhi Fe/Mn setelah diolah <b>36 dari 1.200 (3 %)</b> dengan pemicu, dibanding 950 dari 1.200 (79 %) tanpa pemicu.<Sumber>hasil-evaluasi RQ1</Sumber></li>
            <li><b>Drift sensor pH</b> (+1 pH/jam): dengan satu elektroda, seperti yang diperagakan, L2 menandai 8/20 run; dengan elektroda kedua (diuji offline) 20/20 run dalam 24,1 menit.<Sumber>hasil-evaluasi, ringkasan S5</Sumber></li>
            <li><b>Batasan:</b> target nol lepas palsu belum tercapai: 16,46 % pada k = 0,85, kebijakan lab terketat masih 4,96 % (227 dari 4.580), seluruhnya pelanggaran Fe/Mn. KP4 2.000 m³ meluap 2.998,5 m³ pada air asam + hujan 4 jam (S7); dengan KP4 6.000 m³: 0 m³.<Sumber>hasil-evaluasi RQ1, S7</Sumber></li>
          </ul>
          <div style={{ opacity: 0.75, fontSize: 12, marginTop: 4 }}>Kinerja di bawah asumsi model simulator, bukan kinerja lapangan. Belum diuji dengan perangkat atau air tambang nyata.</div>
        </div>
      </div>
    </section>
  )
}

// Pitch otomatis: langkah disimpan di URL (?pitch=<i>) karena tiap langkah memuat rekaman lain (halaman dimuat ulang).
// Langkah peringatan memakai ?lompat= (useSimState.js) sehingga keterangan cerita dan denyut muncul sendiri.
export const LANGKAH_PITCH = [
  { nama: 'Pembuka', q: { mock: 'demo-s1' }, detik: 15, layar: 'pembuka' },
  { nama: 'Air asam masuk → gerbang menutup', q: { mock: 'demo-s1', lompat: 'tutup' }, detik: 16 },
  { nama: 'Lolos uji lab → batch dilepas', q: { mock: 'demo-s1', lompat: 'fase:lepas' }, detik: 16 },
  { nama: 'Hujan + air asam: KP4 hampir penuh', q: { mock: 'demo-s7', lompat: 'alarm' }, detik: 16 },
  { nama: 'Batas fisik: luapan KP4', q: { mock: 'demo-s7', lompat: 'luap' }, detik: 16 },
  { nama: 'Air oranye lolos sensor → kamera AI menutup', q: { mock: 'demo-s4', lompat: 'tutup' }, detik: 16 },
  { nama: 'pH lolos, Mn tinggi → AI menahan', q: { mock: 'demo-s2', lompat: 'tutup' }, detik: 16 },
  { nama: 'Batasan: sensor turbiditas kotor, pH tetap menutup', q: { mock: 'demo-s6', lompat: 'tutup' }, detik: 16 },
  { nama: 'Sensor mati → fail-safe L0', q: { mock: 'demo-s8', lompat: 'l0' }, detik: 16 },
  { nama: 'AI edge: drift sensor pH', q: { mock: 'demo-s5', lompat: 'l2' }, detik: 16 },
  { nama: 'Jar-test: dosis kapur tiap air', q: { demo: 's11', mock: 'demo-s11' }, detik: 18 },
  { nama: 'Nilai & bukti', q: { mock: 'demo-s1' }, detik: null, layar: 'penutup' },
]
const P = () => new URLSearchParams(location.search)
const keLangkah = (i, kembali) => {
  const q = new URLSearchParams({ ...LANGKAH_PITCH[i].q, presentasi: '', pitch: String(i) })
  if (kembali != null) q.set('kembali', kembali)
  location.search = q.toString()
}
// dari live: simpan alamat live agar "Hentikan" kembali ke sana
export const mulaiPitch = (live) => keLangkah(0, live ? (location.search || '?') : P().get('kembali'))

export function PitchBar({ c, i, putar, jeda, setJeda }) {
  const l = LANGKAH_PITCH[i], kembali = P().get('kembali'), akhir = i === LANGKAH_PITCH.length - 1
  const [sisa, setSisa] = useState(l?.detik)
  useEffect(() => {
    if (!l?.detik || jeda) return undefined
    const t0 = performance.now(), awal = sisa ?? l.detik   // lanjut dari sisa waktu saat dijeda
    const id = setInterval(() => {
      const s = awal - (performance.now() - t0) / 1000
      if (s <= 0) { clearInterval(id); keLangkah(i + 1, kembali) } else setSisa(s)
    }, 250)
    return () => clearInterval(id)
  }, [i, jeda])   // eslint-disable-line react-hooks/exhaustive-deps
  // jeda menahan pewaktu langkah dan rekaman (langkah kartu pembuka/penutup: rekaman memang diam)
  const gantiJeda = () => { if (!l?.layar) putar?.setJalan(jeda); setJeda(!jeda) }
  // keyboard presenter: → langkah berikut, ← sebelumnya, spasi jeda/lanjut
  useEffect(() => {
    const tekan = (e) => {
      if (e.target.closest?.('button, input, textarea, select, a')) return
      if (e.key === 'ArrowRight' && !akhir) keLangkah(i + 1, kembali)
      else if (e.key === 'ArrowLeft' && i > 0) keLangkah(i - 1, kembali)
      else if (e.key === ' ' && l?.detik) { e.preventDefault(); gantiJeda() }
    }
    addEventListener('keydown', tekan)
    return () => removeEventListener('keydown', tekan)
  })
  if (!l) return null
  const henti = () => {
    if (kembali != null) { location.search = kembali; return }
    const q = P(); q.delete('pitch'); q.delete('lompat'); location.search = q.toString()
  }
  const tombol = { cursor: 'pointer', border: `1px solid ${c.wall}`, background: c.bg, color: c.text, borderRadius: 6, padding: '3px 10px', fontSize: 13 }
  return (
    <div role="region" aria-label="Pitch otomatis" style={{ position: 'fixed', zIndex: 16, right: 8, bottom: 66, width: 'min(300px, calc(100vw - 16px))',
      background: c.panel, color: c.text, border: `1px solid ${c.wall}`, borderRadius: 8, padding: '8px 10px', fontSize: 13 }}>
      <div style={{ opacity: 0.75 }}>Pitch otomatis · langkah {i + 1}/{LANGKAH_PITCH.length}{jeda ? ' · dijeda' : ''} <span style={{ opacity: 0.8 }}>(← → spasi)</span></div>
      <div style={{ fontWeight: 700, fontSize: 15 }}>{l.nama}</div>
      {l.detik && <div aria-hidden style={{ height: 4, background: `${c.wall}55`, borderRadius: 2, margin: '6px 0' }}>
        <div style={{ height: 4, width: `${100 * (1 - (sisa ?? l.detik) / l.detik)}%`, background: c.text, borderRadius: 2 }} />
      </div>}
      <div style={{ display: 'flex', gap: 6, marginTop: 4 }}>
        {l.detik && <button onClick={gantiJeda} aria-pressed={jeda} style={tombol}>{jeda ? '▶ Lanjut' : '⏸ Jeda'}</button>}
        {akhir ? <button onClick={() => keLangkah(0, kembali)} style={tombol}>↺ Ulangi</button>
          : <button onClick={() => keLangkah(i + 1, kembali)} style={tombol}>⏭ Lewati</button>}
        <button onClick={henti} style={tombol}>■ {akhir ? 'Selesai' : 'Hentikan'}</button>
      </div>
    </div>
  )
}
