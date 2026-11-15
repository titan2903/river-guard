// Skenario demo (kunci = skenario.DEMO di src/sim/riverguard_sim/skenario.py; air, gangguan, dan rencana rekam ada di sana).
// Narasi mengikuti spesifikasi pivot batubara §5.6. "amati" = perilaku yang DIRANCANG; hasil terukur ada di docs/hasil-evaluasi.md.
// Waktu = waktu simulasi. Semua komposisi air = ASUMSI berbasis data lapangan yang dirujuk di spesifikasi.
export const SKENARIO = [
  { id: 'normal', judul: 'Normal', uji: 'Air keluaran KP3: pH 7,2; TSS 60 mg/L; Fe 0,5; Mn 0,3 mg/L; 800 µS/cm.',
    amati: 'Gerbang terbuka ke sungai; L1 dan L2 tidak memberi alarm. Sampel lab Fe/Mn harian tidak menahan aliran.' },
  { id: 's1', rekam: true, judul: 'S1 · Air asam tambang (AAT) masuk', uji: 'pH 2,6; TSS 520; Fe 32,6; Mn 18,2 mg/L selama 10 menit, mulai t = 2 menit.',
    amati: 'L1 (pH < 6,3) menutup gerbang sebelum AAT mencapainya; air ditahan di KP4. pH < 6 = pemicu logam. Kapur & asam dibubuhkan ke batch KP4 lewat loop resirkulasi: kapur sampai pH 10,5 (Mn mengendap) → endap → asam turunkan pH ≤ 8,5 → verifikasi + lab Fe/Mn → lepas.' },
  { id: 's2', rekam: true, judul: 'S2 · AAT separuh ternetralkan', uji: 'pH 6,5 (dalam ambang L1 6,3–8,7); Fe 2,1; Mn 14 mg/L (baku mutu Mn 4).',
    amati: 'pH dan TSS hampir seperti air biasa; Mn tidak terukur online. Pemicu logam (lonjakan konduktivitas) → batch langsung kapur sampai pH 10,5 (Mn mengendap) → endap → asam ≤ 8,5 → verifikasi + lab Fe/Mn. Tanpa pemicu, air ini lolos: risiko yang dinyatakan (RQ1).' },
  { id: 's3', rekam: true, judul: 'S3 · Hujan deras', uji: 'Debit ×6, TSS outlet 1.067 mg/L selama 10 menit.',
    amati: 'L1 turbiditas (> 227 NTU ≈ 0,85 × 400 mg/L TSS) menutup gerbang; KP4 terisi cepat, muka air naik pada rambu duga. Sedimen pekat juga membuat kamera memberi oranye salah → pemicu kamera → batch kapur_10.5 + flokulan → endap → verifikasi + lab Fe/Mn → lepas (tanpa kamera: kapur_8.5 dulu).' },
  { id: 's4', rekam: true, judul: 'S4 · "Yellow boy" Fe(OH)₃', uji: 'pH 7, turbiditas 80 NTU (di bawah ambang L1), air oranye oleh Fe(OH)₃ koloid.',
    amati: 'Sensor celup dalam ambang. Kamera S → indeks oranye L2 di atas ambang → warna tidak wajar → tutup, dan pemicu logam (c) mewajibkan uji lab Fe.' },
  { id: 's5', rekam: true, judul: 'S5 · Drift sensor pH naik', uji: 'Bacaan pH elektroda A bergeser +1 pH/jam; air sebenarnya normal.',
    amati: 'L2 menandai drift: pH berubah tanpa perubahan konduktivitas (satu elektroda; elektroda kedua hanya diuji offline), jauh sebelum bacaan menembus ambang L1 8,7.' },
  { id: 's5b', judul: 'S5b · Drift sensor pH turun', uji: 'Bacaan pH bergeser −0,5 pH/jam; air sebenarnya normal.',
    amati: 'Seperti S5 ke arah asam: L2 menandai drift sebelum bacaan menembus ambang L1 6,3, sehingga gerbang tidak ditutup karena bacaan palsu.' },
  { id: 's6', rekam: true, judul: 'S6 · Fouling sensor turbiditas + AAT', uji: 'Respons turbiditas 10× lebih lambat, lalu AAT seperti S1.',
    amati: 'L1 tetap menutup lewat pH; respons turbiditas lambat tampak di telemetri; belum ada alarm L2 untuk fouling turbiditas.' },
  { id: 's7', rekam: true, judul: 'S7 · AAT + hujan 4 jam > kapasitas KP4', uji: 'AAT seperti S1 bersama debit hujan selama 4 jam; volume melebihi KP4 (2.000 m³).',
    amati: 'Alarm KP4 > 80 %, lalu luapan (batas fisik, dicatat sebagai luapan). Naikkan kecepatan ke 60×.' },
  { id: 's8', rekam: true, judul: 'S8 · Node sensor mati', uji: 'Mulai t = 3 menit telemetri berhenti 20 detik (jam dinding).',
    amati: 'L0 menutup gerbang (fail-safe) setelah 3 detik tanpa heartbeat, lalu pulih otomatis.' },
]
export const KECEPATAN = [1, 10, 20, 30, 60]
// rekam: true = ada public/mock/demo-<id>.json (dibuat scripts/rekam-demo.py dari skenario.DEMO[id].rekam)
export const REKAMAN = SKENARIO.filter((s) => s.rekam).map((s) => s.id)
