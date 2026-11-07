# Hasil Evaluasi RIVER-GUARD (purwarupa virtual)

Semua angka di bawah ini adalah **kinerja di bawah asumsi model simulator**, bukan kinerja lapangan. Komposisi air, sebaran batch, karakteristik sensor, dan ambang adalah asumsi yang dicatat di kode dan README tiap modul. Tidak ada perangkat fisik dan tidak ada limbah nyata. Tiap baris menyebut perintah untuk mereproduksinya (dijalankan dari folder modulnya). Kecuali disebut lain: 20 *seed*, diringkas sebagai median; rentang antarkuartil (IQR) waktu deteksi ada di README modul (`src/edge/README.md`). **Pengecualian: CV (S4, kamera) dievaluasi pada satu seed (100 citra uji)**, belum 20 seed.

Diukur pada laptop pengembangan: Intel Core i7-1165G7 (8 utas), Intel Iris Xe, RAM 14 GiB, Linux.

## Ringkasan per skenario (§6.1)

| No | Skenario | Hasil utama | Sumber |
| :-- | :-- | :-- | :-- |
| S1 | Lonjakan asam kuat pH 2, 10 menit | L1 mendeteksi 20/20 dalam 0,1 menit. Volume tidak memenuhi baku mutu yang lolos = **0 m³** pada L = 31 m (contoh L_min) untuk t90 × 1–5; maks 0,01 m³ pada t90 × 10. Tanpa kendali: 8,33 m³. Model anomali L2 **tidak** menandai S1 (lihat batasan) | `sim: evaluasi sensitivitas`, `edge: evaluasi_l2` |
| S2 | Asam lemah ber-penyangga, pH awal sama | Jar-test + umpan balik 20/20 tercapai, 61 menit; PID 234 menit. Basa ±6× S1 (73 vs 12 mmol/L) | `sim: evaluasi dosing`, `edge: dosis_ml` |
| S3 | Zat warna biru (MB 2 µmol/L), pH normal, ±84 Pt-Co | L1: 0/20 terdeteksi. L2 (anomali multivariat pada kanal spektral, ONNX): **20/20** dalam 0,1 menit. Kamera: ΔE ±44 (pembanding) | `edge: evaluasi_l2`, live `test_backend.py` |
| S4 | Busa deterjen | CV pada citra uji (1 seed, 100 citra; cahaya/sudut di luar rentang latih): deteksi busa P 0,95 / R 0,90 / F1 **0,92**, galat tutupan 0,049. Live: kamera virtual → L2 → gerbang `alih` | `edge: cv`, live `test_backend.py` |
| S5 | Drift sensor pH | Latar air konstan: **20/20**, saat offset mencapai 0,3 pH (37 menit pada −0,5 pH/jam). Latar air bervariasi alami: hanya **3/20** (+1 pH/jam) dan **1/20** (−0,5 pH/jam); L1 akhirnya salah baca pada 75 / 155 menit | `edge: evaluasi_sensor`, `evaluasi_l2` |
| S5 | Fouling (t90 × 5) | 20/20 terdeteksi 4,3 menit setelah lonjakan asam (perlu ada perubahan air untuk mengukur respons) | `edge: evaluasi_sensor` |
| S6 | Sensor pH macet | 20/20 terdeteksi dalam 0,6 menit (latar konstan dan bervariasi); L1 0/20 | `edge: evaluasi_sensor`, `evaluasi_l2` |
| S7 | Kejadian 4 jam > tangki 150 m³ | Alarm > 80% tercatat; ±50 m³ meluap (batas fisik). Tangki 250 m³: 0 m³ | `sim: evaluasi s7` |
| S8 | Node mati / koneksi putus | L0 memaksa `alih` 3–4,5 s setelah telemetri berhenti; proses edge mati → watchdog L0 aktif | `sim: tests`, live `test_backend.py` |
| S9 | Normal bervariasi 7 hari | Alarm salah L1: 0/20 run. L2: **4/20 run** punya ≥ 1 alarm salah, maks 0,29 per hari (median 0) | `edge: evaluasi_l2 s9` |
| S10 | t_sensor 1,5× dan 2×; galat sampel diperbesar | 0 m³ lolos pada L = 31 m untuk S1 dan untuk lonjakan ringan pH 5,5 (t90 × 2). Galat sampel 15%: jar-test sempat melampaui target (pH transien 10,4 pada S1) | `sim: evaluasi sensitivitas`, `evaluasi dosing` |
| S11 | Tiga air pembanding | A dan B `lepas`, C `tahan` (warna ±232 Pt-Co > 160). pH setelah 1 mmol/L HCl: A 6,8; B 3,0 | `sim: tests`, live `test_backend.py` |

## RQ1: ketepatan keputusan lepas

Dari `sim: evaluasi rq1` (4.000 batch acak di sekitar baku mutu, sebaran asumsi; tabel lengkap di `src/sim/README.md`). Pada k = 0,85, galat COD 5%, TSS 15%, lab 5%: salah lepas 2,0%, salah tahan 27,1%, 23% batch diuji lab. Tanpa lab: salah lepas 0,24%, salah tahan 85,8%. Target "salah lepas mendekati 0" hanya tercapai tanpa lab dengan k ≤ 0,8, dengan harga salah tahan > 90%.

## RQ2: kelayakan

**Tangki** (`sim: evaluasi tangki`): volume tertampung ≈ Q × t_kejadian + Q × ±65 s. Contoh 1.200 m³/hari, kejadian 60 menit: 50,9 m³ (rumus 50,0). Bila gerbang ditahan sampai hasil lab COD 3 jam: Q × 3 jam = 150 m³.

**Dosing** (`edge: dosis_ml`). Model ML diekspor ke ONNX dan dijalankan dengan ONNX Runtime. Batch acak: penyangga fosfat/asetat/karbonat, pH 2–5; komposisinya asumsi.

| Kasus | Metode | Tercapai | Waktu median (menit) | Bahan kimia rata-rata (mmol/L) | pH maks median | Langkah titrasi median |
| :-- | :-- | --: | --: | --: | --: | --: |
| S1 (asam kuat) | jar-test penuh + umpan balik | 20/20 | 50,5 | 11,8 | 7,43 | 56 |
| S1 (asam kuat) | PID | 20/20 | 29,2 | 13,3 | 9,53 | 0 |
| S1 (asam kuat) | FF linear (pH, konduktivitas) + PID | 20/20 | 58,5 | 57,0 | 12,29 | 0 |
| S1 (asam kuat) | FF ML sensor + PID (ML-only) | 20/20 | 60,9 | 58,9 | 12,33 | 0 |
| S1 (asam kuat) | FF ML + titrasi parsial 3 langkah + umpan balik | 20/20 | 66,6 | 50,8 | 12,24 | 92 |
| S2 (asam lemah ber-penyangga) | jar-test penuh + umpan balik | 20/20 | 60,8 | 73,3 | 7,45 | 327 |
| S2 (asam lemah ber-penyangga) | PID | 20/20 | 234,3 | 69,4 | 7,32 | 0 |
| S2 (asam lemah ber-penyangga) | FF linear (pH, konduktivitas) + PID | 20/20 | 224,0 | 69,4 | 7,32 | 0 |
| S2 (asam lemah ber-penyangga) | FF ML sensor + PID (ML-only) | 20/20 | 225,2 | 69,4 | 7,32 | 0 |
| S2 (asam lemah ber-penyangga) | FF ML + titrasi parsial 3 langkah + umpan balik | 20/20 | 69,0 | 73,5 | 7,46 | 184 |
| batch acak, dalam rentang latih | jar-test penuh + umpan balik | 30/30 | 34,8 | 21,5 | 7,47 | 91 |
| batch acak, dalam rentang latih | PID | 30/30 | 90,6 | 20,4 | 7,34 | 0 |
| batch acak, dalam rentang latih | FF linear (pH, konduktivitas) + PID | 30/30 | 45,7 | 23,5 | 7,35 | 0 |
| batch acak, dalam rentang latih | FF ML sensor + PID (ML-only) | 30/30 | 44,7 | 23,3 | 7,35 | 0 |
| batch acak, dalam rentang latih | FF ML + titrasi parsial 3 langkah + umpan balik | 30/30 | 38,9 | 22,9 | 7,48 | 18 |
| batch acak, di luar rentang latih | jar-test penuh + umpan balik | 30/30 | 48,2 | 49,8 | 7,46 | 220 |
| batch acak, di luar rentang latih | PID | 26/30 | 202,3 | 46,0 | 7,32 | 0 |
| batch acak, di luar rentang latih | FF linear (pH, konduktivitas) + PID | 29/30 | 158,2 | 46,2 | 7,32 | 0 |
| batch acak, di luar rentang latih | FF ML sensor + PID (ML-only) | 27/30 | 185,8 | 46,1 | 7,32 | 0 |
| batch acak, di luar rentang latih | FF ML + titrasi parsial 3 langkah + umpan balik | 30/30 | 55,0 | 49,5 | 7,46 | 100 |

Galat dosis relatif median: linear 18,5% / GBR sensor 18,0% / GBR + titrasi parsial 15,9% (dalam rentang); di luar rentang 37,7% / 46,5% / 38,8%.

Cara membaca:
- Pada galat sampel 5%, **jar-test penuh + umpan balik adalah satu-satunya metode yang selalu tercapai tanpa melampaui target** pada semua kasus di tabel ini. Pada galat sampel 15%, jar-test juga sempat melampaui target (pH transien 10,4 pada S1, `sim: evaluasi dosing`).
- Dosis dari sensor saja (linear atau ML) **berlebihan pada S1**: pH tangki naik sampai ±12,3. Dari pH dan konduktivitas saja, asam kuat tanpa penyangga tidak dapat dibedakan dari air ber-penyangga. Ini mendukung prinsip proposal: dosis harus ditentukan dari batch yang ditahan, bukan ditebak dari pH.
- ML + titrasi parsial mengurangi langkah titrasi pada batch ber-penyangga (18 vs 91; 184 vs 327 pada S2) dengan waktu serupa. Namun pada S1 tetap berlebihan, karena tiga langkah 0,5–1,5 mmol/L belum menggeser pH sampel ber-pH 2. Dalam bentuk ini, ML **belum aman** menggantikan jar-test. Porsi feedforward yang lebih konservatif belum diuji; harus dipilih pada set validasi terpisah.
- PID gagal 4/30 pada batch di luar rentang latih (batas waktu 4 jam) dan lambat pada air ber-penyangga.
- **Hasil negatif ML:** pada batch di luar rentang latih, FF linear + PID (29/30, 158 menit) lebih baik daripada FF ML sensor + PID (27/30, 186 menit). Pada S2, keduanya hampir sama dengan PID biasa (±224 menit), karena dosis feedforward dari sensor saja terlalu kecil untuk air ber-penyangga.

## RQ3: nilai tambah Edge AI (L2)

| Modul | Hasil | Baseline |
| :-- | :-- | :-- |
| CV busa (kamera virtual) | F1 0,92 (set uji citra; cahaya/sudut di luar rentang latih) | L1 tidak punya sensor busa |
| Indeks warna kamera (ΔE*ab) | F1 0,97 untuk "warna tidak wajar" (label ΔE, ambang asumsi) | L1 160 Pt-Co (sensor ideal): F1 0,71. Keunggulan ini mengikuti definisi label ΔE; keputusan warna tetap dari sensor spektral |
| Anomali multivariat (Isolation Forest, ONNX) | S3 20/20; alarm salah 4/20 run dalam 7 hari | L1: S3 0/20 |
| Drift / macet / fouling | Macet 20/20 (0,6 menit); fouling 20/20; drift 20/20 pada latar konstan tetapi 1–3/20 pada latar bervariasi | Rentang + laju perubahan: 0/20 untuk semua |

Latensi L2 per pesan (`edge: bench`, masukan sintetis, jalur kode sama dengan node L2):

| Lingkungan | Telemetri p50 / p95 | Citra 320×240 p50 / p95 | Memori puncak |
| :-- | :-- | :-- | :-- |
| Laptop, tanpa batas | 0,97 / 1,52 ms | 2,38 / 2,88 ms | 138 MiB |
| Container `--cpus 1 --memory 1g` | 1,07 / 1,89 ms | 2,50 / 3,08 ms | 124 MiB |
| Container `--cpus 0.5 --memory 256m` | 1,01 / 3,99 ms | 2,43 / 53,15 ms | 122 MiB |

Tidak ada klaim kesetaraan dengan perangkat edge industri tertentu.

## Visualisasi

`scripts/ukur-fps.py` memakai Chrome headless dengan GPU, mengukur selama 30 detik setelah pemanasan 10 detik. Yang diukur adalah scene live S4 dengan panel dan kamera virtual aktif, sementara seluruh stack demo berjalan di laptop yang sama. Renderer: ANGLE / Mesa Intel Iris Xe (TGL GT2).

| Ukuran | Mode | FPS median | FPS minimum |
| :-- | :-- | --: | --: |
| 1920×1080 | dibatasi 60 per detik (seperti layar 60 Hz) | 60 | 60 |
| 1920×1080 | tanpa batas (`TANPA_BATAS=1`, kapasitas render) | 534 | 242 |
| 1366×768 | tanpa batas | 1.072 | 611 |

Target §6.2 (≥ 30 FPS pada laptop uji) terpenuhi pada laptop ini. Laptop lain (GPU lebih lemah, proyektor) belum diukur: jalankan skrip yang sama di laptop presentasi.

## Batasan yang harus disebut saat presentasi

1. Tidak ada validasi dengan perangkat atau limbah nyata. Citra CV adalah render tanpa hamburan turbiditas, pantulan, atau derau kamera (*domain gap*).
2. Isolation Forest tidak menandai nilai yang jauh di luar rentang latih (S1 pH 2) lebih ekstrem daripada titik tepi data latih. Kejadian besar ditangani L1; L2 melengkapi, bukan menggantikan.
3. Deteksi drift berbasis konsistensi pH–konduktivitas gagal bila konduktivitas air bervariasi alami (3/20). Perlu metode lain (mis. sensor pH redundan atau kalibrasi berkala) sebelum diklaim.
4. Alarm salah L2: 4 dari 20 run 7 hari memiliki alarm salah. Ambangnya ditetapkan sebelum pengujian dan tidak disetel ulang setelah melihat hasil.
5. Indeks bergaya ADMI belum dihitung: tabel bobot dan acuan putih tidak ditemukan di sumber terbuka. Warna memakai Pt-Co 455 nm dan kanal spektral.
6. Pt-Co acuan memakai skala absorbansi asumsi (Hach 8025, panjang sel belum terverifikasi). Konduktivitas tanpa koreksi kekuatan ion. Garam latar 10 mmol/L adalah asumsi.
7. Soft-sensor COD (P2), YOLO, dan WebGIS multi-titik tidak dikerjakan.
8. CV: hanya satu seed; *time-to-detect* dan alarm salah per hari untuk kamera belum dihitung (S9 hanya mencakup L1 dan L2 sensor/anomali). ROI kamera dipilih dengan melihat rentang geser kamera set uji.
9. Set uji dosing "di luar rentang latih" hanya memperlebar konsentrasi penyangga yang sama (fosfat, asetat); jenis penyangga lain (§4.7: "komposisi kimia yang tidak dipakai saat merancang pengendali") belum diuji.
