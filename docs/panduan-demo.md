# Panduan Demo RIVER-GUARD

Demo ini adalah **purwarupa virtual**: simulator fisika-kimia, node sensor IoT virtual (MQTT), Edge AI L2 di container, backend, dan scene 3D. Tidak ada perangkat fisik dan tidak ada limbah nyata. Semua komposisi air dan karakteristik sensor adalah asumsi. Angka terukur ada di [hasil-evaluasi.md](hasil-evaluasi.md). Skenarionya air tambang batubara: outlet kolam pengendap (KP1-KP3), kolam penaatan KP4 (2.000 m³), titik ukur S, dan gerbang ke sungai.

## 1. Persiapan (sekali, sebelum hari presentasi)

```bash
cd src/sim && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt -r ../backend/requirements.txt
cd ../edge && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cd ../scene3d && npm install && npm run build
docker pull eclipse-mosquitto:2.0.22 && (cd ../edge && docker compose build)   # butuh internet sekali saja
```

Bila backend sudah pernah dijalankan sebelum pivot batubara, **matikan dan jalankan ulang** (`./scripts/stop-demo.sh` lalu `./scripts/demo.sh`): backend lama masih memakai nama payload sebelum pivot dan tidak akan menampilkan KP4.

Uji cepat: `./scripts/demo.sh`, lalu buka `http://localhost:8000/scene/` dan klik **S1**.

## 2. Menjalankan

```bash
./scripts/demo.sh            # broker, backend, node sensor + L1, edge L2 (container 1 CPU / 1 GiB), simulator
./scripts/stop-demo.sh       # matikan demo (proses, container edge, broker MQTT); KEEP_BROKER=1 = broker tetap jalan
```

| Halaman | Isi |
| :-- | :-- |
| `http://localhost:8000/scene/` | Scene 3D + panel kendali skenario, status L0/L1/L2, KP4 (fase, kapur, flokulan, Fe/Mn lab), log, kamera virtual |
| `http://localhost:8000/scene/?demo=s11` | Tiga air pembanding (S11: bejana jar-test kapur) + kurva titrasi (tab **Tiga air (S11)** di header) |
| `http://localhost:8000/` | Dashboard 2D (Command Center) |

Biarkan tab scene terbuka. Kamera virtual di panel kanan bawah mengirim citra tiap 1 detik ke Edge AI; tanpa tab ini, L2 tidak punya citra kamera (S4). Dua tab di kanan atas memilih tampilan: **Saluran (S1–S8)** (saluran, gerbang, KP4, panel skenario) dan **Tiga air (S11)**; tab yang aktif berlatar gelap. Tombol **Panel** menyembunyikan panel untuk menampilkan 3D penuh. Tombol **Tema** mengganti terang/gelap.

## 3. Alur presentasi yang disarankan (±10 menit)

| Urutan | Klik | Kecepatan | Yang ditunjukkan | Kalimat yang aman diucapkan |
| :-- | :-- | :-- | :-- | :-- |
| 1 | Normal | 20× | Gerbang terbuka (`lepas`), L1/L2 normal; sampel lab Fe/Mn harian tidak menahan aliran | "Air normal keluaran KP3 dilepas ke sungai; ketiga lapis proteksi aktif." |
| 2 | S1 | 20× → 60× | Mulai t = 2 menit: pH jatuh, L1 menutup gerbang; KP4 terisi (muka air naik di rambu duga). Fase kapur lewat resirkulasi KP4 → KP1 (pompa kapur menyala), endap, verifikasi + lab Fe/Mn, lalu lepas. Metrik simulator: 0 m³ lolos | "Di bawah asumsi model, gerbang diharapkan menutup sebelum air asam mencapainya (ASUMSI model; hasil terukur di hasil-evaluasi.md); air ditahan, dikapur dua tahap, diverifikasi, baru dilepas." |
| 3 | S2 | 20× | pH 6,5 lolos L1 dan TSS hampir normal, tetapi pemicu logam (lonjakan konduktivitas) menahan batch; uji lab Fe/Mn; Mn melanggar → kapur sampai pH 10,5 → endap → kembali ke 8,5 → verifikasi | "Mn tidak terukur online; pemicu logam dan lab yang menangkapnya. Tanpa pemicu, kasus semacam ini berisiko lolos (lihat RQ1 `rq1-fe-mn` di hasil-evaluasi.md)." |
| 4 | S3 | 20× | Hujan: debit ×6, TSS ±1.000 mg/L. L1 turbiditas menutup gerbang; KP4 cepat terisi. Sedimen pekat juga membuat kamera memberi oranye salah → pemicu `kamera` → fase `kapur_10.5` + flokulan → endap → verifikasi + lab Fe/Mn → lepas (tanpa kamera: `kapur_8.5` dulu). L2 anomali tidak mendeteksinya (L1 yang menangkap) | "Lonjakan TSS saat hujan ditangkap ambang turbiditas L1; KP4 menampung dan mengendapkannya." |
| 5 | S4 | 20× | "Yellow boy": pH 7, 80 NTU (di bawah ambang L1) tetapi air oranye. Kamera virtual: indeks oranye naik (rekaman 14 Nov: > 0,188 ±2 s setelah air oranye tiba di S, median 0,34, maks 0,43) → L2 menutup lewat `kamera_oranye`; pemicu logam `kamera` sampai ke KP4 (panel KP4: "pemicu logam: kamera", fase `kapur_10.5` = tahap logam + lab Fe/Mn) | "Sensor celup dalam ambang; hanya kamera yang melihat Fe(OH)₃." |
| 6 | S5 / S5b | 60× | Drift elektroda pH (+1 atau −0,5 pH/jam, air normal). L2 menandai drift: pH berubah tanpa perubahan konduktivitas (satu elektroda; elektroda kedua hanya diuji offline), sebelum bacaan menembus ambang L1; perlu ±1 menit pada 60× | "Drift sensor ditandai sebelum menyebabkan penutupan atau pelepasan karena bacaan palsu." |
| 7 | S6 | 20× | Fouling sensor turbiditas ×10 lalu AAT: L1 tetap menutup lewat pH; L2 memberi alarm perawatan karena respons turbiditas lambat | "Sensor yang kotor tidak membuat proteksi buta, karena pH tetap menutup gerbang." |
| 8 | S7 | 60× | AAT + hujan 4 jam melebihi KP4: alarm > 80 %, lalu luapan (dicatat sebagai luapan) | "Kapasitas KP4 adalah batas fisik; ukurannya dihitung dari debit dan durasi kejadian." |
| 9 | S8 | 20× | t = 3 menit: telemetri node berhenti 20 s; L0 menutup gerbang ±3 s; pulih otomatis | "Fail-safe: bila komunikasi putus, gerbang default ke tutup." |
| 10 | Tab **Tiga air (S11)** | - | Tiga bejana jar-test kapur: AAT keasaman laten, air larian TSS tinggi, AAT Mn tinggi; kurva titrasi berbeda jauh | "pH awal yang mirip tidak berarti dosis kapur sama: inilah alasan jar-test." |

Rekaman keluaran simulator untuk mode `?mock=demo-sX` (s1, s3, s4, s5, s6, s7, s8, s11): direkam ulang 14 Nov 2026 dari stack live (`scripts/rekam-demo.py`) setelah KP4 diberi muka dasar 0,8 m dan pemicu kamera dihubungkan ke siklus KP4 (kolam selalu berair; kamera melihat air yang mengalir lewat KP4). Kamera membaca muka air 0,81–0,89 m (benar 0,80–0,89 m); air normal: `warna_tidak_wajar` 0 dan indeks oranye ≤ 0,03. S4: indeks oranye > 0,188 pada 204 dari 241 pesan L2 selama air oranye, L2 menutup lewat `kamera_oranye`, dan `kolam/status.pemicu_logam` = `["kamera"]` (siklus KP4 memulai `kapur_10.5`); tetap 0,47 m³ lolos karena kamera hanya 1 citra/detik jam dinding (30 detik simulasi pada kecepatan rekam 30×). S3 (sedimen pekat) juga menaikkan indeks oranye (maks 0,49) sehingga pemicu `kamera` ikut aktif di KP4: alarm oranye salah (arah aman; lihat RQ3 di hasil-evaluasi.md). Saat ganti skenario, simulator dan L2 membuang bacaan kamera skenario sebelumnya (perbaikan setelah rekaman ini); sisa paling banyak ±1 citra yang sedang diproses masih bisa terbaca sesaat. Angka evaluasi di slide: lihat [hasil-evaluasi.md](hasil-evaluasi.md).

Catatan: pakai kecepatan seperti pada tabel; pada kecepatan sangat rendah (< 0,42×) L0 bisa aktif terus karena jeda antar-pesan > 3 s.

## 4. Yang **tidak** boleh diklaim

- Kinerja lapangan, akurasi pada air tambang nyata, atau kesetaraan dengan perangkat industri tertentu.
- Komposisi air S1-S11 dan kecepatan endap adalah asumsi berbasis data lapangan yang dirujuk; kurva kapur hanya cocok dengan satu titik uji lapangan, bukan seluruh kurva.
- "AI lebih baik dari L1" secara umum. L2 melengkapi L1 pada kasus tertentu (S5, S6); S4 hanya terdeteksi lewat kamera; S2 lewat pemicu konduktivitas (bukan kamera); S3 ditangkap L1, bukan L2.
- Alarm salah L2 dan deteksi drift pada konduktivitas yang bervariasi: lihat RQ3 di hasil-evaluasi.md.
- Hasil siklus S1/S2 ("lepas siklus pertama", "0 m³ lolos") bergantung pada v_s hidroksida yang diasumsikan: pada v_s ×0,5, lepas siklus pertama S1 turun 100 % → 0 % (`evaluasi hidroksida`).
- Bahwa Fe dan Mn terukur online: keduanya hanya lewat uji laboratorium; pemicu logam adalah proksi.
- Angka cakupan pemicu logam sebagai statistik lapangan: itu sifat populasi batch yang diasumsikan.
- Bahwa ML dosis lebih cepat dari jar-test; ia menurunkan galat dosis, bukan waktu siklus.
- Angka dari versi sebelum pivot batubara (komoditas air limbah lain).

## 5. Bila ada masalah

| Gejala | Tindakan |
| :-- | :-- |
| Header "TERPUTUS, menyambung ulang…" | Backend mati: lihat `build/demo-log/backend.log`, jalankan `./scripts/stop-demo.sh` lalu `./scripts/demo.sh` |
| `demo.sh` gagal karena port 8000 atau 1883 sudah dipakai | Sisa demo sebelumnya masih jalan (mis. terminal ditutup tanpa Ctrl+C): `./scripts/stop-demo.sh`, lalu jalankan ulang |
| L0 terus aktif ("heartbeat node/edge hilang") | Edge tidak jalan: `docker compose -f src/edge/docker-compose.yml logs`; atau `EDGE=venv ./scripts/demo.sh` |
| Kamera "belum ada hasil" | Tab scene harus terbuka dan terlihat (kamera berhenti saat tab tersembunyi) |
| Tidak ada Docker / internet | **Mode rekaman** tanpa backend: `cd src/scene3d && npx vite preview`, buka `http://localhost:4173/?mock=demo-s1` (rekaman keluaran simulator, bukan ilustrasi) |
| FPS rendah | Tutup aplikasi lain; sembunyikan panel; ukur dengan `src/sim/.venv/bin/python scripts/ukur-fps.py` |

Hentikan demo dengan **Ctrl+C** di terminal `demo.sh`. Bila terminal itu sudah tertutup atau ada proses yang tertinggal, jalankan `./scripts/stop-demo.sh` dari folder repo. Script ini menghentikan backend, node sensor, simulator, edge L2, container edge, dan broker MQTT (`KEEP_BROKER=1 ./scripts/stop-demo.sh` membiarkan broker jalan). Proses lain yang kebetulan bernama `uvicorn app:app` juga ikut dihentikan.
