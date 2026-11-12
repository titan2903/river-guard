# Hasil Evaluasi RIVER-GUARD (purwarupa virtual)

Semua angka di bawah ini adalah **kinerja di bawah asumsi model simulator**, bukan kinerja lapangan. Komposisi air, sebaran batch, karakteristik sensor, dan ambang adalah asumsi yang dicatat di kode dan README tiap modul. Tidak ada perangkat fisik dan tidak ada limbah nyata. Tiap baris menyebut perintah untuk mereproduksinya (dijalankan dari folder modulnya). Kecuali disebut lain: 20 *seed*, diringkas sebagai median (rentang antarkuartil, IQR); IQR waktu deteksi sensor ada di `src/edge/README.md`.

Diukur pada laptop pengembangan: Intel Core i7-1165G7 (8 utas), Intel Iris Xe, RAM 14 GiB, Linux.

## Empat lapis pengujian (masukan mentor Checkpoint 2)

Validasi tidak memakai limbah nyata. Hasilnya hanya membuktikan **logika sistem di bawah asumsi model**, bukan kinerja lapangan.

| Lapis | Isi | Di dokumen ini |
| :-- | :-- | :-- |
| 1. Parameter dari literatur | Baku mutu [R2], kurva absorpsi zat warna [R22], kanal AS7341 [R21], koagulasi PAC [R4, R5], Λ⁰ konduktivitas, waktu respons SPARING [R19]; asumsi ditandai | Tabel parameter simulator, proposal §4.7 |
| 2. Simulasi kondisi realistis | Derau, *drift*, fouling, macet, variasi debit dan air normal, galat sampel–tangki | Ringkasan S1–S10, RQ3 |
| 3. Sampel buatan bernilai diketahui (virtual) | 20 sampel per parameter, dibaca model sensor | Bagian "Sampel bernilai diketahui" |
| 4. Keputusan tahan/lepas | Confusion matrix terhadap nilai sebenarnya simulator; target lepas palsu = 0 | RQ1 |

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
| S11 | Tiga air pembanding | A dan B `lepas`, C `tahan` (warna ±232 Pt-Co > 160). pH setelah 1 mmol/L HCl: A 6,8; B 3,0. Bila C diolah: 16/20 kembali ke IPAL, **4/20 dilepas setelah uji lab padahal COD sebenarnya 115,0–115,4 mg/L** (baku mutu 115; lepas palsu akibat galat lab 5%, lihat RQ1) | `sim: tests`, `evaluasi siklus`, live `test_backend.py` |

## RQ1: ketepatan keputusan lepas

Dari `sim: evaluasi rq1` (4.000 batch acak di sekitar baku mutu, sebaran asumsi; tabel lengkap di `src/sim/README.md`). Pada k = 0,85, galat COD 5%, TSS 15%, lab 5%: salah lepas 2,0%, salah tahan 27,1%, 23% batch diuji lab. Tanpa lab: salah lepas 0,24%, salah tahan 85,8%. Target "salah lepas mendekati 0" hanya tercapai tanpa lab dengan k ≤ 0,8, dengan harga salah tahan > 90%.

**Confusion matrix keputusan** (`sim: evaluasi matriks`, 4.000 batch yang sama untuk semua baris, galat COD 5%, TSS 15%, lab 5%; debit 1.200 m³/hari). "Lepas palsu" = dilepas padahal sebenarnya tidak memenuhi baku mutu; "tahan palsu" = ditahan padahal memenuhi. Dari 4.000 batch, 1.083 sebenarnya memenuhi dan 2.917 tidak (sebaran sengaja ditaruh di sekitar baku mutu).

| k | Zona abu-abu | Lepas & memenuhi | **Lepas palsu** | Tahan palsu | Tahan & tidak memenuhi | Lepas palsu (% dari yang tidak memenuhi) | Tahan palsu (% dari yang memenuhi) |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| 0,8 | uji lab | 779 | 51 | 304 | 2.866 | 1,75% | 28,1% |
| 0,8 | langsung ditolak | 60 | 2 | 1.023 | 2.915 | 0,07% | 94,5% |
| 0,85 | uji lab | 789 | 59 | 294 | 2.858 | 2,02% | 27,1% |
| 0,85 | langsung ditolak | 154 | 7 | 929 | 2.910 | 0,24% | 85,8% |
| 0,9 | uji lab | 778 | 74 | 305 | 2.843 | 2,54% | 28,2% |
| 0,9 | langsung ditolak | 291 | 19 | 792 | 2.898 | 0,65% | 73,1% |

Cara membaca:
- **Target mentor "nol lepas palsu" belum tercapai** pada kebijakan mana pun di tabel ini. Yang paling dekat (2 dari 2.917) menahan 94,5% batch yang sebenarnya memenuhi.
- Sebagian besar lepas palsu berasal dari **uji lab**: lab virtual bergalat 5% dan hasilnya dibandingkan langsung dengan baku mutu tanpa margin. Contoh nyata di simulator: S11-C (COD sebenarnya 115,0–115,4 mg/L) lolos lab pada 4 dari 20 batch. Mengurangi galat lab ke 2% hanya sedikit menurunkannya (2,02% → 1,75% pada k = 0,85; `evaluasi rq1`, tabel lengkap di `src/sim/README.md`). Margin pada hasil lab dan uji duplo diuji di bagian berikut.
- Sebaran batch adalah asumsi dan sengaja padat di sekitar baku mutu, sehingga persentase ini lebih tinggi daripada yang diharapkan pada IPAL yang biasanya jauh di bawah baku mutu. Angka ini tidak boleh dibaca sebagai laju kejadian di lapangan.

**Kebijakan untuk menekan lepas palsu** (`sim: evaluasi lab`). Galat sama (COD σ 5%, TSS σ 15%, lab σ 5%), k = 0,85. Kebijakan dipilih dengan melihat seed 7 (batch yang sama dengan tabel di atas). Angka "uji" dihitung pada lima seed lain (101–105, 5 × 4.000 batch, 14.490 tidak memenuhi) yang tidak dipakai saat memilih, supaya hasilnya tidak terlalu optimistis.

| Kebijakan | Lepas palsu (seed 7) | Lepas palsu (seed uji) | Tahan palsu (seed uji) | Uji lab per batch |
| :-- | --: | --: | --: | --: |
| Dasar: lab tunggal, hasil lab ≤ baku mutu | 59/2.917 | 282/14.490 (1,95%) | 27,7% | 0,24 |
| Lab tunggal ≤ 0,9 × BM | 17/2.917 | 60/14.490 (0,41%) | 64,0% | 0,24 |
| Duplo (rata-rata) ≤ 0,9 × BM | 15/2.917 | 58/14.490 (0,40%) | 64,9% | 0,47 |
| Duplo ≤ 0,9 × BM + k TSS 0,7 | 3/2.917 | 6/14.490 (0,04%) | 66,8% | 0,51 |
| Duplo ≤ 0,9 × BM + k TSS 0,7 + lab menguji semua parameter | **0/2.917** | **1/14.490 (0,01%)** | 66,7% | 0,51 |
| Lab tunggal ≤ 0,9 × BM + k TSS 0,7 + lab semua parameter | 2/2.917 | 2/14.490 (0,01%) | 66,3% | 0,25 |
| Duplo ≤ 0,85 × BM + k TSS 0,7 + lab semua parameter | 0/2.917 | 1/14.490 (0,01%) | 81,4% | 0,51 |
| Pembanding: tanpa lab, zona abu-abu ditolak, k = 0,8 | 2/2.917 | 2/14.490 (0,01%) | 93,6% | 0 |

Cara membaca:
- Lepas palsu pada kebijakan dasar punya dua sumber. Sebagian besar (52 dari 59 pada seed 7) lolos uji lab karena hasil lab bergalat dibandingkan langsung dengan baku mutu. Sisanya (7) dilepas langsung dari bacaan sensor, dan **semuanya berasal dari TSS**: estimasi TSS dari turbiditas (σ 15%) membaca batch ber-TSS di atas baku mutu sebagai ≤ 0,85 × BM. Sumber ini tidak terpengaruh margin lab.
- **Margin pada hasil lab** (lepas hanya bila hasil lab ≤ 0,9 × BM) menurunkan lepas palsu dari 1,95% ke 0,41%. **Uji duplo** hampir tidak menambah perbaikan pada galat lab 5%.
- **k khusus TSS = 0,7** (batas lepas langsung lebih ketat untuk parameter yang estimasinya paling bergalat) menghilangkan lepas palsu dari bacaan sensor langsung.
- **Lab menguji semua parameter** (bukan hanya yang di zona abu-abu) menangkap batch yang masuk lab karena pH atau suhu, padahal TSS-nya yang sebenarnya melanggar.
- Gabungan ketiganya: **0 dari 2.917 pada seed desain dan 1 dari 14.490 pada seed uji**. Target "nol lepas palsu" tercapai pada seed desain, tetapi **belum mutlak** pada seed uji. Satu batch yang lolos dilepas langsung dari bacaan sensor TSS.
- Harganya: tahan palsu naik dari 27,7% ke ±66%, artinya dua dari tiga batch yang sebenarnya memenuhi ikut ditahan atau diolah ulang. Untuk lepas palsu yang setara (0,01%), harga ini lebih rendah daripada menolak semua batch zona abu-abu tanpa lab (93,6%).
- Biaya: kebijakan duplo memakai ±0,5 uji lab per batch, dua kali kebijakan dasar. "Lab semua parameter" juga menambah uji TSS dan warna, yang tarifnya belum dihitung (hanya tarif COD yang ada, R34). Kebijakan tunggal dengan margin + k TSS + lab semua parameter memberi lepas palsu yang sama (2/14.490) dengan separuh uji lab.
- Margin 0,9 × BM untuk hasil lab dan k TSS 0,7 adalah asumsi desain. Galat lab 5% dan TSS 15% juga asumsi; presisi metode lab yang sebenarnya perlu dari laboratorium terakreditasi.

## Sampel bernilai diketahui (lapis 3, virtual)

`sim: evaluasi sampel`. 20 sampel per parameter dengan nilai sebenarnya diketahui, merata pada rentang yang memotong ambang lolos/abu/gagal, dibaca sekali oleh model sensor tangki yang sama dengan verifikasi batch. Setara uji bench larutan standar (KHP untuk COD, larutan zat warna untuk warna), tetapi **virtual**: untuk pH, suhu, TSS, dan COD, galatnya hanya mengulang derau yang diasumsikan model. Untuk warna, galat juga memuat efek lebar pita kanal sensor per zat warna. Kelas = lolos (≤ 0,85 × baku mutu) / abu-abu / gagal (> baku mutu), debit 1.200 m³/hari.

| Parameter | n | Bias median | Galat absolut maks | Galat relatif median | Kelas sama dengan nilai sebenarnya | Sensor "lolos" padahal "gagal" |
| :-- | --: | --: | --: | --: | --: | --: |
| pH 5,5–9,5 | 20 | 0,00 | 0,13 | 0,5% | 19/20 | 0 |
| Suhu 30–42 °C | 20 | 0,01 °C | 0,66 °C | 0,3% | 20/20 | 0 |
| TSS 15–36 mg/L | 20 | 0,52 mg/L | 6,69 mg/L | 9,2% | 18/20 | 0 |
| COD 57,5–138 mg/L, tanpa warna (setara KHP) | 20 | 0,84 mg/L | 11,2 mg/L | 2,5% | 17/20 | 0 |
| COD 57,5–138 mg/L + warna 150 Pt-Co | 20 | 2,82 mg/L | 11,2 mg/L | 2,7% | 19/20 | 0 |
| Warna MO 40–300 Pt-Co | 20 | −4,6 Pt-Co | 13,3 Pt-Co | 2,9% | 19/20 | 0 |
| Warna RB5 40–300 Pt-Co | 20 | 3,1 Pt-Co | 5,6 Pt-Co | 1,8% | 20/20 | 0 |
| Warna MB 40–300 Pt-Co | 20 | 7,5 Pt-Co | 14,4 Pt-Co | 4,6% | 20/20 | 0 |

Tidak ada sampel "gagal" yang terbaca "lolos". Satu sampel TSS "lolos" terbaca "gagal" (tahan palsu; galat TSS 15%); kelas lain yang berbeda hanya bergeser satu tingkat di sekitar batas. Bias warna berbeda tanda per zat warna (MO negatif, MB positif) karena Pt-Co diestimasi dari interpolasi kanal 445 dan 480 nm. Ini alasan kalibrasi harus per zat warna. **Uji bench fisik dengan KHP dan larutan zat warna belum dilakukan.**

## RQ2: kelayakan

**Tangki** (`sim: evaluasi tangki`): volume tertampung ≈ Q × t_kejadian + Q × ±65 s. Contoh 1.200 m³/hari, kejadian 60 menit: 50,9 m³ (rumus 50,0). Bila gerbang ditahan sampai hasil lab COD 3 jam: Q × 3 jam = 150 m³.

**Tangki untuk dua sumber hasil COD** (`sim: evaluasi keputusan`; rumus V = Q × t, tanpa cadangan). (a) Gerbang hanya mengalihkan saat kejadian: verifikasi isi tangki memperpanjang siklus, bukan volume. (b) Setiap batch ditahan sampai keputusan: volume = debit × waktu sampai keputusan. Waktu COD sensor online ±3 menit = waktu respons ≤ 60 s + selang data 2 menit menurut standar SPARING [R19] (pembulatan = asumsi). Lab luar 2 hari = asumsi ("hitungan hari").

| Debit | (a) Kejadian 30 menit | (b) COD sensor online ±3 menit | (b) COD lab di lokasi 3 jam | (b) COD lab luar 2 hari |
| :-- | --: | --: | --: | --: |
| 100 m³/hari | 2,2 m³ | 0,2 m³ | 12,5 m³ | 200 m³ |
| 500 m³/hari | 10,8 m³ | 1,0 m³ | 62,5 m³ | 1.000 m³ |
| 1.000 m³/hari | 21,6 m³ | 2,1 m³ | 125 m³ | 2.000 m³ |
| 1.200 m³/hari | 25,9 m³ | 2,5 m³ | 150 m³ | 2.400 m³ |

Pada cara (b), aliran tidak berhenti selama uji, jadi tangki pengisian dan tangki uji harus terpisah; jumlah dan ukuran tangki ganda belum dihitung. Sensor online membuat tangki per batch kecil, tetapi hasilnya hanya estimasi (galat dan bias warna, §4.7 proposal), sehingga batch zona abu-abu tetap perlu lab.

**Siklus olah: lolos siklus pertama dan waktu sampai lepas** (`sim: evaluasi siklus`, 20 seed per air, debit 1.200 m³/hari). Satu siklus = netralisasi → jar-test PAC → koagulasi → endap → verifikasi (+ lab bila zona abu-abu). Tidak ada olah ulang: batch yang gagal kembali ke inlet IPAL.

| Air | Netralisasi | Lolos siklus pertama | Lewat uji lab | Kembali ke IPAL | Menit sampai lepas (median) |
| :-- | :-- | --: | --: | --: | --: |
| S1 asam kuat | jar-test + umpan balik | 20/20 | 0 | 0 | 71,7 |
| S1 asam kuat | PID | 20/20 | 0 | 0 | 54,5 |
| S2 asam lemah ber-penyangga | jar-test + umpan balik | 20/20 | 0 | 0 | 86,0 |
| S2 asam lemah ber-penyangga | PID | 20/20 | 0 | 0 | 259,6 |
| S3 zat warna biru | jar-test + umpan balik | 20/20 | 0 | 0 | 41,5 |
| S3 zat warna biru | PID | 20/20 | 0 | 0 | 35,5 |
| S11-C surfaktan + zat warna | jar-test + umpan balik | 4/20 | 7 | 16 | 205,1 |
| S11-C surfaktan + zat warna | PID | 4/20 | 7 | 16 | 199,1 |

Keempat batch S11-C yang "lolos" adalah lepas palsu (lihat RQ1). Komposisi air hanya empat jenis dan semuanya asumsi; persentase lolos siklus pertama untuk sebaran air pabrik belum bisa dihitung tanpa data pabrik.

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

**Uji berpasangan** (`edge: dosis_ml berpasangan`). Semua metode dijalankan pada batch dan *seed* yang sama, sehingga dibandingkan per batch dengan uji Wilcoxon signed-rank dua sisi terhadap jar-test penuh. Selisih = metode − jar-test (positif = lebih lama atau lebih boros). Batch yang tidak tercapai dihitung dengan waktu = batas 4 jam. Ada 40 uji; dengan koreksi Bonferroni batas p menjadi 0,00125.

| Kasus | Metode | Selisih waktu (menit), p | Selisih bahan kimia (mmol/L), p |
| :-- | :-- | :-- | :-- |
| S1 | PID | −19,6, p < 0,001 | +1,4, p < 0,001 |
| S1 | FF linear + PID | +8,4, p < 0,001 | +45,1, p < 0,001 |
| S1 | FF ML sensor + PID | +11,2, p < 0,001 | +48,7, p < 0,001 |
| S1 | FF ML + titrasi parsial | +20,2, p < 0,001 | +39,3, p < 0,001 |
| S2 | PID | +173,5, p < 0,001 | −3,8, p < 0,001 |
| S2 | FF linear + PID | +163,2, p < 0,001 | −3,8, p < 0,001 |
| S2 | FF ML sensor + PID | +164,4, p < 0,001 | −3,8, p < 0,001 |
| S2 | FF ML + titrasi parsial | +8,1, p < 0,001 | +0,2, p = 0,231 |
| Dalam rentang latih | PID | +57,0, p < 0,001 | −1,3, p < 0,001 |
| Dalam rentang latih | FF linear + PID | +11,7, p = 0,005* | −1,3, p = 0,855 |
| Dalam rentang latih | FF ML sensor + PID | +11,9, p = 0,010* | −1,1, p = 0,855 |
| Dalam rentang latih | FF ML + titrasi parsial | +0,2, p = 0,007* | +0,2, p = 0,019* |
| Di luar rentang latih | PID | +153,2, p < 0,001 | −3,4, p < 0,001 |
| Di luar rentang latih | FF linear + PID | +108,1, p < 0,001 | −3,4, p < 0,001 |
| Di luar rentang latih | FF ML sensor + PID | +128,2, p < 0,001 | −3,4, p < 0,001 |
| Di luar rentang latih | FF ML + titrasi parsial | +7,8, p = 0,002* | 0,0, p = 0,318 |
| Penyangga format | PID | −13,4, p < 0,001 | +0,6, p < 0,001 |
| Penyangga format | FF linear + PID | −10,3, p < 0,001 | +13,5, p < 0,001 |
| Penyangga format | FF ML sensor + PID | −7,1, p = 0,001 | +14,4, p < 0,001 |
| Penyangga format | FF ML + titrasi parsial | +10,7, p < 0,001 | +14,4, p < 0,001 |

\* tidak bermakna setelah koreksi Bonferroni. Tabel lengkap (n, jumlah batch dengan metode lebih kecil) di `src/edge/README.md`.

- Jar-test penuh **lebih cepat** daripada PID pada air ber-penyangga fosfat/asetat (S2 dan batch acak fosfat/asetat, 57–174 menit per batch, bermakna). PID lebih cepat pada asam kuat tanpa penyangga (S1) dan pada penyangga format, tetapi melampaui target (pH maks median 9,5 dan 8,8, tabel di atas).
- Selisih bahan kimia jar-test vs PID kecil (1–4 mmol/L). Pada air ber-penyangga fosfat/asetat jar-test sedikit lebih boros; kemungkinan karena jar-test mencapai pH 7,45 sedangkan PID berhenti di pH ±7,32 (masih dalam toleransi ±0,2 dari target 7,5).
- Pada batch dalam rentang latih, perbedaan jar-test vs FF + PID dan vs ML + titrasi parsial **tidak bermakna** setelah koreksi.

## RQ3: nilai tambah Edge AI (L2)

| Modul | Hasil | Baseline |
| :-- | :-- | :-- |
| CV busa (kamera virtual) | F1 0,90 (0,83–0,92), 20 seed; live: deteksi 1,26 s median; 0 alarm salah dalam 1 hari citra normal | L1 tidak punya sensor busa |
| Indeks warna kamera (ΔE*ab) | F1 0,97 (0,96–0,98) untuk "warna tidak wajar" (label ΔE, ambang asumsi) | L1 160 Pt-Co (sensor ideal): F1 0,74 (0,72–0,78). Keunggulan ini mengikuti definisi label ΔE; keputusan warna tetap dari sensor spektral |
| Anomali multivariat (Isolation Forest, ONNX) | S3 20/20 | L1: S3 0/20 |
| Alarm salah L2, S9 normal bervariasi 7 hari | Satu elektroda: 4/20 run (maks 0,14 per hari), **seluruhnya dari aturan drift**, bukan dari model anomali. Dua elektroda: **0/20 run** | L1: 0/20 |
| Drift / macet / fouling | Macet 20/20 (0,6 menit); fouling 20/20; drift 20/20 pada latar konstan tetapi 1–3/20 pada latar bervariasi | Rentang + laju perubahan: 0/20 untuk semua |
| Drift dengan **elektroda pH kedua** (selisih rata-rata 2 menit A–B > 0,3 pH selama ≥ 5 menit) | Latar bervariasi: +1 pH/jam 20/20 (24,1 menit), −0,5 pH/jam 20/20 (42,0 menit); latar konstan −0,5 / −0,1 pH/jam 20/20 (42,0 / 186,4 menit); 0/20 alarm salah pada air normal, lonjakan S1, asam naik lambat, dan fouling + S1 | Satu elektroda (konsistensi pH–konduktivitas): 3/20 dan 1/20 pada latar bervariasi |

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
3. Deteksi drift berbasis konsistensi pH–konduktivitas gagal bila konduktivitas air bervariasi alami (3/20). Dengan elektroda pH kedua, drift terdeteksi 20/20 pada latar yang sama, tetapi ini hanya diuji di simulator offline (node live dan skema MQTT belum memakai `ph_b`). Dua elektroda hanya menunjukkan bacaan tidak cocok, tidak menunjukkan elektroda mana yang salah, dan drift yang sama pada kedua elektroda (mis. larutan kalibrasi yang sama-sama keliru) tidak terdeteksi. Biaya satu sensor pH tambahan belum dimasukkan ke estimasi biaya.
4. Alarm salah L2: dengan satu elektroda, 4 dari 20 run 7 hari memiliki alarm salah, semuanya dari aturan drift. Dengan dua elektroda, 0 dari 20. Ambang drift (0,3 pH) tidak diubah; aturan baru menambah syarat bertahan 5 menit, yang dipilih sebelum evaluasi pada latar bervariasi.
5. Indeks bergaya ADMI belum dihitung: tabel bobot dan acuan putih tidak ditemukan di sumber terbuka. Warna memakai Pt-Co 455 nm dan kanal spektral.
6. Pt-Co acuan memakai skala absorbansi asumsi (Hach 8025, panjang sel belum terverifikasi). Konduktivitas tanpa koreksi kekuatan ion. Garam latar 10 mmol/L adalah asumsi.
7. Soft-sensor COD (P2), YOLO, dan WebGIS multi-titik tidak dikerjakan.
8. CV: ROI dan ambang dipilih dari set latih; alarm salah kamera diukur pada satu deret 1 hari (satu seed). *Time-to-detect* kamera live dibatasi periode telemetri 1,25 s, karena keputusan L2 dievaluasi saat telemetri datang.
9. Jenis penyangga lain yang diuji untuk dosing hanya satu (asam format).
10. Versi evaluator L2 sebelumnya punya logika keputusan sendiri yang berbeda dari node live (pewaktu "normal 60 s" tidak direset saat masalah muncul lagi), sehingga alarm salah S9 terhitung berlebih (maks 0,29/hari). Kini evaluator dan node memakai `keputusan.py` yang sama.
11. Lepas palsu RQ1 pada kebijakan dasar 2,0% (k = 0,85 dengan lab). Dengan margin hasil lab 0,9 × BM, uji duplo, k TSS 0,7, dan lab menguji semua parameter, lepas palsu turun ke 0/2.917 (seed desain) dan 1/14.490 (seed uji), dengan harga tahan palsu ±66%. Belum mutlak nol, dan semua angka bergantung pada galat sensor dan lab yang diasumsikan.
12. "Sampel bernilai diketahui" adalah sampel virtual. Uji bench fisik (KHP, larutan zat warna, n ≥ 20) dan validasi warna dengan sampel nyata belum dilakukan.
