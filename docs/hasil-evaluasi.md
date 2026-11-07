# Hasil Evaluasi RIVER-GUARD (purwarupa virtual)

Semua angka di bawah ini adalah **kinerja di bawah asumsi model simulator**, bukan kinerja lapangan. Komposisi air, sebaran batch, karakteristik sensor, dan ambang adalah asumsi yang dicatat di kode dan README tiap modul. Tidak ada perangkat fisik dan tidak ada limbah nyata. Tiap baris menyebut perintah untuk mereproduksinya (dijalankan dari folder modulnya). Kecuali disebut lain: 20 *seed*, diringkas sebagai median (rentang antarkuartil, IQR); IQR waktu deteksi sensor ada di `src/edge/README.md`.

Diukur pada laptop pengembangan: Intel Core i7-1165G7 (8 utas), Intel Iris Xe, RAM 14 GiB, Linux.

## Ringkasan per skenario (§6.1)

| No | Skenario | Hasil utama | Sumber |
| :-- | :-- | :-- | :-- |
| S1 | Lonjakan asam kuat pH 2, 10 menit | L1 mendeteksi 20/20 dalam 0,1 menit. Volume tidak memenuhi baku mutu yang lolos = **0 m³** pada L = 31 m (contoh L_min) untuk t90 × 1–5; maks 0,01 m³ pada t90 × 10. Tanpa kendali: 8,33 m³. Model anomali L2 **tidak** menandai S1 (lihat batasan) | `sim: evaluasi sensitivitas`, `edge: evaluasi_l2` |
| S2 | Asam lemah ber-penyangga, pH awal sama | Jar-test + umpan balik 20/20 tercapai, 61 menit; PID 234 menit. Basa ±6× S1 (73 vs 12 mmol/L) | `sim: evaluasi dosing`, `edge: dosis_ml` |
| S3 | Zat warna biru (MB 2 µmol/L), pH normal, ±84 Pt-Co | L1: 0/20 terdeteksi. L2 (anomali multivariat pada kanal spektral, ONNX): **20/20** dalam 0,1 menit. Kamera: ΔE ±44 (pembanding) | `edge: evaluasi_l2`, live `test_backend.py` |
| S4 | Busa deterjen | CV, 20 dataset independen (100 citra uji/seed; cahaya/sudut di luar rentang latih): deteksi busa F1 **0,90 (0,83–0,92)**, P 0,88, R 0,93, galat tutupan 0,061. Live (kamera virtual → L2 → gerbang, 5 ulangan, 1×): perintah L2 `alih` **1,26 s** median (maks 2,51 s) setelah busa muncul | `edge: cv --seeds 20`, `scripts/ukur-kamera.py` |
| S5 | Drift sensor pH | Latar air konstan: **20/20**, saat offset mencapai 0,3 pH (37 menit pada −0,5 pH/jam). Latar air bervariasi alami: hanya **3/20** (+1 pH/jam) dan **1/20** (−0,5 pH/jam); L1 akhirnya salah baca pada 75 / 155 menit | `edge: evaluasi_sensor`, `evaluasi_l2` |
| S5 | Fouling (t90 × 5) | 20/20 terdeteksi 4,3 menit setelah lonjakan asam (perlu ada perubahan air untuk mengukur respons) | `edge: evaluasi_sensor` |
| S6 | Sensor pH macet | 20/20 terdeteksi dalam 0,6 menit (latar konstan dan bervariasi); L1 0/20 | `edge: evaluasi_sensor`, `evaluasi_l2` |
| S7 | Kejadian 4 jam > tangki 150 m³ | Alarm > 80% tercatat; ±50 m³ meluap (batas fisik). Tangki 250 m³: 0 m³ | `sim: evaluasi s7` |
| S8 | Node mati / koneksi putus | L0 memaksa `alih` 3–4,5 s setelah telemetri berhenti; proses edge mati → watchdog L0 aktif | `sim: tests`, live `test_backend.py` |
| S9 | Normal bervariasi 7 hari | Alarm salah L1: 0/20 run. L2 (sensor + anomali): **4/20 run** punya ≥ 1 alarm salah, maks 0,14 per hari (median 0). Kamera: 0 alarm salah pada 1.440 citra air normal (1 hari, cahaya siklus harian 0,4–1,6×) | `edge: evaluasi_l2 s9`, `cv --deret` |
| S10 | t_sensor 1,5× dan 2×; galat sampel diperbesar | 0 m³ lolos pada L = 31 m untuk S1 dan untuk lonjakan ringan pH 5,5 (t90 × 2). Galat sampel 15%: jar-test sempat melampaui target (pH transien 10,4 pada S1) | `sim: evaluasi sensitivitas`, `evaluasi dosing` |
| S11 | Tiga air pembanding | A dan B `lepas`, C `tahan` (warna ±232 Pt-Co > 160). pH setelah 1 mmol/L HCl: A 6,8; B 3,0 | `sim: tests`, live `test_backend.py` |

## RQ1: ketepatan keputusan lepas

Dari `sim: evaluasi rq1` (4.000 batch acak di sekitar baku mutu, sebaran asumsi; tabel lengkap di `src/sim/README.md`). Pada k = 0,85, galat COD 5%, TSS 15%, lab 5%: salah lepas 2,0%, salah tahan 27,1%, 23% batch diuji lab. Tanpa lab: salah lepas 0,24%, salah tahan 85,8%. Target "salah lepas mendekati 0" hanya tercapai tanpa lab dengan k ≤ 0,8, dengan harga salah tahan > 90%.

## RQ2: kelayakan

**Tangki** (`sim: evaluasi tangki`): volume tertampung ≈ Q × t_kejadian + Q × ±65 s. Contoh 1.200 m³/hari, kejadian 60 menit: 50,9 m³ (rumus 50,0). Bila gerbang ditahan sampai hasil lab COD 3 jam: Q × 3 jam = 150 m³.

**Dosing** (`edge: dosis_ml`). Model ML diekspor ke ONNX dan dijalankan dengan ONNX Runtime. Batch acak: penyangga fosfat/asetat/karbonat, pH 2–5; set uji tambahan memakai **asam format** (jenis penyangga yang tidak ada di data latih, §4.7); komposisinya asumsi. Median (IQR).

| Kasus | Metode | Tercapai | Waktu (menit) | Bahan kimia (mmol/L) | pH maks | Langkah titrasi (median) |
| :-- | :-- | --: | --: | --: | --: | --: |
| S1 (asam kuat) | jar-test penuh + umpan balik | 20/20 | 50,5 (46,3–54,7) | 11,8 (11,8–11,9) | 7,43 (7,41–7,45) | 56 |
| S1 (asam kuat) | PID | 20/20 | 29,2 (29,2–29,3) | 13,3 (13,3–13,3) | 9,53 (9,52–9,53) | 0 |
| S1 (asam kuat) | FF linear (pH, konduktivitas) + PID | 20/20 | 58,5 (58,5–58,8) | 57,0 (56,7–57,3) | 12,29 (12,29–12,30) | 0 |
| S1 (asam kuat) | FF ML sensor + PID (ML-only) | 20/20 | 60,9 (54,1–67,1) | 60,6 (50,1–69,9) | 12,33 (12,21–12,42) | 0 |
| S1 (asam kuat) | FF ML + titrasi parsial 3 langkah + umpan balik | 20/20 | 66,6 (63,3–72,8) | 51,2 (47,8–55,0) | 12,24 (12,20–12,29) | 92 |
| S2 (asam lemah ber-penyangga) | jar-test penuh + umpan balik | 20/20 | 60,8 (60,7–61,3) | 73,3 (72,9–73,6) | 7,45 (7,44–7,47) | 327 |
| S2 (asam lemah ber-penyangga) | PID | 20/20 | 234,3 (234,2–234,6) | 69,4 (69,4–69,4) | 7,32 (7,32–7,32) | 0 |
| S2 (asam lemah ber-penyangga) | FF linear (pH, konduktivitas) + PID | 20/20 | 224,0 (223,8–224,3) | 69,4 (69,4–69,4) | 7,32 (7,32–7,32) | 0 |
| S2 (asam lemah ber-penyangga) | FF ML sensor + PID (ML-only) | 20/20 | 225,2 (224,9–226,8) | 69,4 (69,4–69,4) | 7,32 (7,32–7,32) | 0 |
| S2 (asam lemah ber-penyangga) | FF ML + titrasi parsial 3 langkah + umpan balik | 20/20 | 69,0 (68,7–69,2) | 73,5 (73,2–73,8) | 7,46 (7,45–7,48) | 184 |
| batch acak, dalam rentang latih | jar-test penuh + umpan balik | 30/30 | 34,8 (29,1–39,0) | 20,3 (9,9–29,8) | 7,47 (7,45–7,48) | 91 |
| batch acak, dalam rentang latih | PID | 30/30 | 90,6 (52,3–121,8) | 18,4 (10,0–28,9) | 7,34 (7,33–7,39) | 0 |
| batch acak, dalam rentang latih | FF linear (pH, konduktivitas) + PID | 30/30 | 45,7 (24,6–87,2) | 22,1 (17,3–33,0) | 7,35 (7,33–8,43) | 0 |
| batch acak, dalam rentang latih | FF ML sensor + PID (ML-only) | 30/30 | 44,7 (24,2–83,1) | 20,4 (16,0–33,0) | 7,35 (7,33–8,43) | 0 |
| batch acak, dalam rentang latih | FF ML + titrasi parsial 3 langkah + umpan balik | 30/30 | 38,9 (32,9–43,0) | 21,3 (14,9–30,0) | 7,48 (7,46–7,56) | 18 |
| batch acak, di luar rentang latih (konsentrasi) | jar-test penuh + umpan balik | 30/30 | 48,2 (43,5–52,6) | 49,3 (39,5–55,1) | 7,46 (7,45–7,48) | 220 |
| batch acak, di luar rentang latih (konsentrasi) | PID | 26/30 | 202,3 (176,8–229,2) | 45,1 (37,0–51,2) | 7,32 (7,32–7,32) | 0 |
| batch acak, di luar rentang latih (konsentrasi) | FF linear (pH, konduktivitas) + PID | 29/30 | 158,2 (128,8–192,3) | 45,7 (37,0–52,1) | 7,32 (7,32–7,32) | 0 |
| batch acak, di luar rentang latih (konsentrasi) | FF ML sensor + PID (ML-only) | 27/30 | 185,8 (141,0–205,0) | 45,3 (37,0–51,4) | 7,32 (7,32–7,32) | 0 |
| batch acak, di luar rentang latih (konsentrasi) | FF ML + titrasi parsial 3 langkah + umpan balik | 30/30 | 55,0 (46,9–59,6) | 49,4 (39,1–55,4) | 7,46 (7,43–7,48) | 100 |
| batch acak, penyangga jenis lain (format) | jar-test penuh + umpan balik | 30/30 | 45,5 (41,2–60,5) | 8,3 (5,4–22,7) | 7,45 (7,43–7,47) | 40 |
| batch acak, penyangga jenis lain (format) | PID | 30/30 | 31,1 (25,2–43,2) | 9,3 (6,4–23,5) | 8,79 (8,19–9,56) | 0 |
| batch acak, penyangga jenis lain (format) | FF linear (pH, konduktivitas) + PID | 30/30 | 39,0 (34,6–43,2) | 25,3 (20,4–29,1) | 11,66 (8,97–11,86) | 0 |
| batch acak, penyangga jenis lain (format) | FF ML sensor + PID (ML-only) | 30/30 | 38,8 (35,0–43,7) | 25,1 (20,5–29,8) | 11,60 (8,99–11,93) | 0 |
| batch acak, penyangga jenis lain (format) | FF ML + titrasi parsial 3 langkah + umpan balik | 30/30 | 55,8 (51,9–67,9) | 26,3 (22,0–32,2) | 11,70 (7,45–11,94) | 48 |

Galat dosis relatif median (linear / GBR sensor / GBR + titrasi parsial): dalam rentang 18,5% / 18,0% / 15,9%; di luar rentang konsentrasi 37,7% / 46,5% / 38,8%; penyangga jenis lain (asam format, tidak ada di data latih) 53,5% / 52,5% / 85,1%.

Cara membaca:
- Pada galat sampel 5%, **jar-test penuh + umpan balik adalah satu-satunya metode yang selalu tercapai tanpa melampaui target** pada semua kasus di tabel ini. Pada galat sampel 15%, jar-test juga sempat melampaui target (pH transien 10,4 pada S1, `sim: evaluasi dosing`).
- Dosis dari sensor saja (linear atau ML) **berlebihan pada S1**: pH tangki naik sampai ±12,3. Dari pH dan konduktivitas saja, asam kuat tanpa penyangga tidak dapat dibedakan dari air ber-penyangga. Ini mendukung prinsip proposal: dosis harus ditentukan dari batch yang ditahan, bukan ditebak dari pH.
- ML + titrasi parsial mengurangi langkah titrasi pada batch ber-penyangga (18 vs 91; 184 vs 327 pada S2) dengan waktu serupa. Namun pada S1 tetap berlebihan, karena tiga langkah 0,5–1,5 mmol/L belum menggeser pH sampel ber-pH 2. Dalam bentuk ini, ML **belum aman** menggantikan jar-test. Porsi feedforward yang lebih konservatif belum diuji; harus dipilih pada set validasi terpisah.
- PID gagal 4/30 pada batch di luar rentang latih (batas waktu 4 jam) dan lambat pada air ber-penyangga.
- **Hasil negatif ML pada penyangga jenis lain (format):** semua dosis dari model (linear, ML sensor, ML + titrasi parsial) berlebihan, pH tangki naik sampai ±11,7 (median), sedangkan jar-test penuh tetap 7,45. Model dosis tidak boleh dipakai pada komposisi di luar data latihnya.
- **Hasil negatif ML:** pada batch di luar rentang latih, FF linear + PID (29/30, 158 menit) lebih baik daripada FF ML sensor + PID (27/30, 186 menit). Pada S2, keduanya hampir sama dengan PID biasa (±224 menit), karena dosis feedforward dari sensor saja terlalu kecil untuk air ber-penyangga.

## RQ3: nilai tambah Edge AI (L2)

| Modul | Hasil | Baseline |
| :-- | :-- | :-- |
| CV busa (kamera virtual) | F1 0,90 (0,83–0,92), 20 seed; live: deteksi 1,26 s median; 0 alarm salah dalam 1 hari citra normal | L1 tidak punya sensor busa |
| Indeks warna kamera (ΔE*ab) | F1 0,97 (0,96–0,98) untuk "warna tidak wajar" (label ΔE, ambang asumsi) | L1 160 Pt-Co (sensor ideal): F1 0,74 (0,72–0,78). Keunggulan ini mengikuti definisi label ΔE; keputusan warna tetap dari sensor spektral |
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
8. CV: ROI dan ambang dipilih dari set latih; alarm salah kamera diukur pada satu deret 1 hari (satu seed). *Time-to-detect* kamera live dibatasi periode telemetri 1,25 s, karena keputusan L2 dievaluasi saat telemetri datang.
9. Jenis penyangga lain yang diuji untuk dosing hanya satu (asam format).
10. Versi evaluator L2 sebelumnya punya logika keputusan sendiri yang berbeda dari node live (pewaktu "normal 60 s" tidak direset saat masalah muncul lagi), sehingga alarm salah S9 terhitung berlebih (maks 0,29/hari). Kini evaluator dan node memakai `keputusan.py` yang sama.
