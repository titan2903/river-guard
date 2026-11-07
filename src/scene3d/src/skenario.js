// Skenario demo (kunci = skenario.DEMO di src/sim/riverguard_sim/skenario.py; air, gangguan, dan rencana rekam ada di sana). "amati" = perilaku yang DIRANCANG;
// hasil terukur ada di docs/hasil-evaluasi.md. Waktu = waktu simulasi.
export const SKENARIO = [
  { id: 'normal', judul: 'Normal', uji: 'Air keluaran IPAL memenuhi baku mutu (komposisi asumsi).',
    amati: 'Gerbang "lepas" ke sungai; L1 dan L2 tidak memberi alarm.' },
  { id: 's1', rekam: true, judul: 'S1 · Lonjakan asam kuat', uji: 'pH 2 selama 10 menit, mulai t = 2 menit.',
    amati: 'L1 mengalihkan ke karantina sebelum air asam mencapai gerbang. Setelah normal, tangki diolah: netralisasi (jar-test) → koagulasi PAC → endap → verifikasi → kuras.' },
  { id: 's2', judul: 'S2 · Asam lemah ber-penyangga', uji: 'pH awal sama dengan S1 (2), tetapi ada penyangga fosfat 50 mmol/L.',
    amati: 'Deteksi sama dengan S1; dosis basa dari jar-test jauh lebih besar. Inilah alasan dosis tidak boleh ditebak dari pH saja.' },
  { id: 's3', rekam: true, judul: 'S3 · Zat warna biru, pH normal', uji: 'Metilen biru 2 µmol/L selama 10 menit; Pt-Co tetap ±84 (< 160).',
    amati: 'L1 (pH, Pt-Co) tidak bereaksi. L2 (anomali multivariat pada kanal spektral, ONNX) mengalihkan. Kamera menunjukkan ΔE tinggi sebagai pembanding.' },
  { id: 's4', rekam: true, judul: 'S4 · Busa deterjen', uji: 'Tutupan busa 50% selama 10 menit; sensor celup normal.',
    amati: 'Kamera virtual → CV L2 mendeteksi busa → alih. Busa bukan parameter baku mutu; pengalihan ini pilihan desain.' },
  { id: 's5', rekam: true, judul: 'S5 · Drift sensor pH', uji: 'Bacaan pH bergeser +1 pH/jam; air sebenarnya normal.',
    amati: 'L2 menandai drift (pH berubah tanpa perubahan konduktivitas) saat bacaan bergeser > 0,3 pH dari acuan, jauh sebelum bacaan menembus ambang L1 (8,7). Batasan: demo memakai air latar konstan; pada latar yang konduktivitasnya bervariasi alami, deteksi ini hanya 3/20 (docs/hasil-evaluasi.md).' },
  { id: 's5b', judul: 'S5 · Fouling + lonjakan asam', uji: 'Respons sensor pH 10× lebih lambat, lalu lonjakan asam seperti S1.',
    amati: 'L1 bereaksi lebih lambat. Pada L = 31 m volume lolos tetap ±0 (maks 0,01 m³ pada t90 × 10, evaluasi sensitivitas); pada saluran lebih pendek atau lonjakan ringan sebagian air bisa lolos. L2 mengukur t90 respons dan memberi alarm perawatan.' },
  { id: 's6', rekam: true, judul: 'S6 · Sensor pH macet', uji: 'Mulai t = 3 menit nilai pH membeku.',
    amati: 'L2 menandai "macet" (bacaan tidak berderau) dan mengalihkan, karena bacaan tidak dapat dipercaya.' },
  { id: 's7', rekam: true, judul: 'S7 · Kejadian > kapasitas tangki', uji: 'Asam kuat 4 jam (200 m³) pada tangki 150 m³.',
    amati: 'Alarm tangki > 80%, lalu luapan (batas fisik). Naikkan kecepatan ke 60×.' },
  { id: 's8', rekam: true, judul: 'S8 · Node sensor mati', uji: 'Mulai t = 3 menit telemetri berhenti 20 detik (jam dinding).',
    amati: 'L0 memaksa gerbang ke karantina setelah 3 detik tanpa heartbeat, lalu pulih otomatis.' },
]
export const KECEPATAN = [1, 10, 20, 30, 60]
// rekam: true = ada public/mock/demo-<id>.json (dibuat scripts/rekam-demo.py dari skenario.DEMO[id].rekam)
export const REKAMAN = SKENARIO.filter((s) => s.rekam).map((s) => s.id)
