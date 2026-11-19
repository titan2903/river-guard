# Hasil Evaluasi RIVER-GUARD (purwarupa virtual, air tambang batubara)

Semua angka di dokumen ini adalah **kinerja di bawah asumsi model simulator**, bukan kinerja lapangan. Komposisi air, sebaran batch, karakteristik sensor, kecepatan endap, dan ambang adalah asumsi yang dicatat di kode dan README tiap modul. Tidak ada perangkat fisik dan tidak ada air tambang nyata. Setiap tabel menyebut perintah yang menghasilkannya (dijalankan dari folder modulnya: `src/sim` dengan `.venv/bin/python`, `src/edge` dengan `.venv/bin/python`) dan *seed*-nya. Angka disalin dari keluaran perintah yang dijalankan ulang pada 13 Nov 2026 (HEAD `57a6e04`; kode evaluasi sama dengan `9a918fc`). Angka RQ3 L2/sensor/S9 dan latensi L2 dijalankan ulang pada 14 Nov 2026 (Task 6c) setelah KP4 diberi muka dasar 0,8 m dan model anomali dilatih ulang; angka simulator (RQ1, RQ2, sensitivitas, kolam, s7, s10) tidak berubah karena tidak memakai muka air, luas KP4, atau model anomali. Rekaman live direkam ulang 14 Nov 2026 setelah perbaikan scene 3D (opasitas dari TSS benar air yang tampak, aturan kamera-gerbang L2); angkanya dari `scripts/ringkas_live.py`. Kecuali disebut lain: N = 20 *seed*, diringkas sebagai median (rentang antarkuartil, IQR). Desimal di tabel salinan keluaran memakai titik, seperti keluaran program.

Diukur pada laptop pengembangan: Intel Core i7-1165G7 (8 utas), RAM 14 GiB, Linux. Dua perintah evaluasi berjalan bersamaan, jadi waktu jalan lebih lama daripada di mesin kosong (tabel waktu di akhir).

## Empat lapis pengujian

Validasi tidak memakai air tambang nyata. Hasilnya hanya menunjukkan **logika sistem di bawah asumsi model**.
Perintah: tabel ini tidak memuat angka hasil; perintah tiap lapis disebut di bagiannya · Seed: -.

| Lapis | Isi | Di dokumen ini |
| :-- | :-- | :-- |
| 1. Parameter dari literatur | Baku mutu [R1], komposisi AAT lapangan [T1]–[T3], kurva kapur [T2], data pengendapan [T8], Λ⁰ konduktivitas; asumsi ditandai | Proposal §4.7, `src/sim/README.md` |
| 2. Simulasi kondisi realistis | Derau, *drift*, fouling, macet, hujan, air normal bervariasi, galat sampel KP4 | Ringkasan per skenario, RQ3 |
| 3. Sampel buatan bernilai diketahui (virtual) | 20 sampel per parameter online, dibaca model sensor | "Sampel bernilai diketahui" |
| 4. Keputusan tahan/lepas | Lepas palsu dan tahan palsu terhadap nilai sebenarnya simulator; target lepas palsu = 0 | RQ1 |

## Ringkasan per skenario

Perintah: kolom Sumber (rincian, perintah lengkap, dan seed di bagian RQ1–RQ3) · Seed: 0–19 untuk `evaluasi_l2`, `sensitivitas`, `siklus`, `dosing`, `cv --seeds 20`; 1 untuk `s7`, `s10`; deret kamera seed 2.

| No | Skenario | Hasil utama | Sumber |
| :-- | :-- | :-- | :-- |
| S1 | AAT SP-34 [T3]: pH 2,57, TSS 520, Fe 32,6, Mn 18,2 mg/L | L1 20/20 dalam 0,1 mnt; L2 (anomali) 20/20 dalam 0,2 mnt. Air tidak memenuhi yang lolos ke sungai: 0,00 m³ pada L = 31 m untuk t90 × 1–10 (median 0,35 m³ pada t90 × 20). Siklus olah: lepas siklus pertama 20/20 (100 %) | `evaluasi_l2`, `evaluasi sensitivitas`, `evaluasi siklus` |
| S2 | AAT separuh ternetral pH 6,5, Fe 2,1, Mn 14 mg/L | L1 0/20 (pH dalam 6,3–8,7); L2 anomali 20/20 dalam 0,2 mnt. Siklus dua tahap: lepas siklus pertama 100 %, Mn keluar 0,07 mg/L | `evaluasi_l2`, `evaluasi siklus` |
| S3 | Hujan: debit ×6, TSS 1.067 mg/L [T1] | L1 (turbiditas) 20/20 dalam 0,1 mnt; **L2 0/20** (L1 yang menangkap) | `evaluasi_l2` |
| S4 | "Yellow boy": pH 7, 80 NTU, Fe partikulat 7,39 mg/L | Tanpa kamera: L1 0/20; L2 dua elektroda 0/20 (satu elektroda: 1/20, lewat aturan *drift*, bukan karena Fe). Kamera (20 dataset citra): deteksi Fe ≥ 7 mg/L 0,974 (0,961–1,000). Live (dengan tahan kamera 300 s): indeks oranye > 0,188 pada 202/241 pesan selama air oranye, pemicu `kamera` sampai ke siklus KP4 (`kapur_10.5`); 30×: satu penutupan, 0,01–0,03 m³ lolos (rekaman 14 dan 17 Nov); 1×: dibuka sekali di tengah kejadian, 0,55 m³ lolos | `evaluasi_l2`, `cv --seeds 20`, rekaman live (`ringkas_live.py`) |
| S5 / S5b | Drift pH +1 / −0,5 pH/jam | Satu elektroda: L2 8/20 dan 6/20; L1 akhirnya salah baca pada 92,4 / 110,6 mnt. Dua elektroda: 20/20 dalam 24,1 / 41,9 mnt | `evaluasi_l2`, `evaluasi_l2 ganda` |
| S6 / S10 | Fouling sensor pH & turbiditas (t90 × 1–20) + S1 | 0,0 m³ lolos sampai t90 × 10; 0,3 m³ pada t90 × 20 (L = 31 m, galat sampel 5 % dan 15 %) | `evaluasi s10` |
| S7 | S1 + hujan 4 jam (±5.000 m³) | KP4 2.000 m³: alarm isi tercatat, luapan 2.998,5 m³ (batas fisik). KP4 6.000 m³: 0 m³ | `evaluasi s7` |
| S8 | Node diam 20 s | Tidak ada perintah evaluasi; perilaku L0 diuji di `src/sim/tests` dan demo live (tidak diukur ulang di sini) | - |
| S9 | Normal bervariasi 7 hari | L1: 0/20 run dengan alarm salah. L2: **6/20 run** (maks 1,43 per hari; dua elektroda 6/20, maks 1,29). Kamera, deret 1 hari seed 2: 0 alarm oranye salah, 6 acara `warna_tidak_wajar` salah | `evaluasi_l2 s9`, `cv --deret` |
| S11 | Empat air jar-test (D = komposisi S4, demo saja) | Kapur sampai pH 8,5: S11-a 0,528 kg/m³, S11-c 0,122 kg/m³ (jar-test, galat sampel 5 %); siklus olah 100 % lepas siklus pertama | `evaluasi dosing`, `evaluasi siklus` |

## RQ1: ketepatan keputusan lepas

**Populasi.** `batch_acak` membangkitkan AAT masuk KP4 dari kimia simulator (sulfat 1–30 mM, Fe 0–1 mM, Mn 0–0,5 mM, TSS 100–2.000 mg/L, pH U(2,5–8,0), fraksi Fe teroksidasi U(0–1); semua ASUMSI). Tiap komposisi diolah sekali dengan `olah_batch` (dengan atau tanpa pemicu logam), lalu air keluarnya diverifikasi 20 kali dengan galat sensor dan lab independen: 200 komposisi × 20 ulangan = 4.000 batch per seed. Pemicu konduktivitas dibandingkan dengan median κ 1 jam berlatar acak dua rezim (peluang 0,5 lonjakan dari air normal, selain itu AAT menerus; ASUMSI). "Lepas palsu" = dilepas padahal nilai sebenarnya tidak memenuhi baku mutu (pH, TSS, Fe, atau Mn), dibagi batch yang tidak memenuhi. "Tahan palsu" = ditahan padahal memenuhi, dibagi batch yang memenuhi. "Tanpa lab" = zona abu-abu dan batch berpemicu yang menahan langsung ditolak.

> **Sifat populasi (wajib dibaca bersama semua tabel RQ1).** Cakupan pemicu dan angka Fe/Mn adalah sifat sebaran masuk ASUMSI `batch_acak` (pH U(2,5–8,0), f_oks U(0–1)), **bukan statistik lapangan**. `menahan_%` bukan laju deteksi. Pembilang Fe/Mn = jumlah komposisi gagal Fe/Mn × 20 ulangan galat yang **tidak independen** (komposisi yang sama diverifikasi ulang), sehingga pecahan seperti 81/120 berasal dari 6 komposisi, bukan 120 kejadian bebas.

**Pertukaran k** (lepas langsung bila semua parameter online ≤ k × baku mutu). Dengan pemicu logam.
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi rq1` · Seed: 7 (200 komposisi × 20 ulangan = 4.000 batch; 3.040 memenuhi, 960 tidak).

| Galat | k | Lepas palsu (semua) | Lepas palsu pH/TSS | Lepas palsu Fe/Mn | Tahan palsu | Batch ke lab | Uji lab per batch | Tanpa lab: lepas palsu | Tanpa lab: tahan palsu |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: |
| TSS σ 15 %, lab σ 5 % | 0,7 | 10,94 % | 3,93 % | 72/120 | 8,8 % | 78,0 % | 0,78 | 5,1 % | 100,0 % |
| TSS σ 15 %, lab σ 5 % | 0,8 | 13,44 % | 6,55 % | 74/120 | 9,0 % | 77,7 % | 0,78 | 6,88 % | 100,0 % |
| TSS σ 15 %, lab σ 5 % | **0,85** | **16,46 %** | **9,17 %** | **81/120** | 9,0 % | 77,6 % | 0,78 | 8,02 % | 100,0 % |
| TSS σ 15 %, lab σ 5 % | 0,9 | 19,48 % | 12,5 % | 82/120 | 8,0 % | 77,5 % | 0,78 | 8,75 % | 100,0 % |
| TSS σ 15 %, lab σ 5 % | 1,0 | 31,15 % | 25,12 % | 88/120 | 7,4 % | 77,3 % | 0,77 | 10,42 % | 100,0 % |
| TSS σ 15 %, lab σ 2 % | 0,85 | 14,9 % | 7,5 % | 80/120 | 7,8 % | 77,6 % | 0,78 | 8,02 % | 100,0 % |
| TSS σ 25 %, lab σ 5 % | 0,85 | 23,23 % | 18,21 % | 70/120 | 11,4 % | 76,4 % | 0,76 | 7,92 % | 100,0 % |

Baris lain (lab σ 2 % dan TSS σ 25 % untuk k 0,7–1,0) ada di keluaran perintah yang sama. Pembanding tanpa pemicu logam (`evaluasi rq1-tanpa-pemicu`, seed 7, k = 0,85, galat dasar): lepas palsu 69,71 % (pH/TSS 9,67 %), tahan palsu 5,9 %, batch memenuhi hanya 14,5 % karena tanpa pemicu air diolah sampai pH 8,5 saja dan Mn tidak tersisihkan.

**Confusion matrix** (jumlah batch).
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi matriks` · Seed: 7 · galat TSS σ 15 %, lab σ 5 %, dengan pemicu.

| k | Kebijakan | Lepas & memenuhi | **Lepas palsu** | (di antaranya Fe/Mn) | Tahan palsu | Tahan & tidak memenuhi | Lepas palsu % | Tahan palsu % |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: |
| 0,8 | dengan lab | 2.767 | 129 | 74 | 273 | 831 | 13,44 % | 9,0 % |
| 0,8 | tanpa lab (abu-abu & berpemicu ditolak) | 0 | 66 | 63 | 3.040 | 894 | 6,88 % | 100,0 % |
| 0,85 | dengan lab | 2.765 | 158 | 81 | 275 | 802 | 16,46 % | 9,0 % |
| 0,85 | tanpa lab (abu-abu & berpemicu ditolak) | 0 | 77 | 73 | 3.040 | 883 | 8,02 % | 100,0 % |
| 0,9 | dengan lab | 2.798 | 187 | 82 | 242 | 773 | 19,48 % | 8,0 % |
| 0,9 | tanpa lab (abu-abu & berpemicu ditolak) | 0 | 84 | 77 | 3.040 | 876 | 8,75 % | 100,0 % |

Cara membaca:
- **Target "nol lepas palsu" tidak tercapai** pada kebijakan mana pun. Pada k = 0,85 dengan lab, 158 dari 960 batch yang tidak memenuhi dilepas (16,46 %); 81 di antaranya karena Fe/Mn, sisanya pH/TSS.
- "Tanpa lab" menolak semua batch berpemicu yang menahan, dan pada populasi ini ±96–98 % komposisi berpemicu (tabel cakupan di bawah), sehingga **semua** batch yang memenuhi ikut ditahan (tahan palsu 100 %). Lepas palsunya tetap 77 batch, 73 di antaranya Fe/Mn: batch ini tidak punya pemicu yang menahan, jadi diputuskan dari pH/TSS saja.
- Lepas palsu pH/TSS seluruhnya berasal dari TSS (lihat pemeriksaan asal sisa di bagian Fe/Mn): estimasi TSS dari turbiditas (σ 15 %) membaca batch di atas 400 mg/L sebagai ≤ 0,85 × BM atau batch lolos uji lab bergalat.
- Populasi sengaja mencakup air yang sangat asam dan bermuatan logam tinggi; 24 % batch keluar olah tidak memenuhi baku mutu. Persentase ini tidak boleh dibaca sebagai laju kejadian di tambang.

**Kebijakan lab untuk menekan lepas palsu.** Kebijakan dipilih dengan melihat seed 7; angka "uji" dihitung pada lima seed lain yang tidak dipakai saat memilih. Margin lab berlaku juga untuk Fe/Mn. Pembanding tanpa lab memakai label **"abu-abu & berpemicu ditolak"**.
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi lab` · Seed desain: 7 (960 batch tidak memenuhi) · Seed uji: 101–105 (5 × 4.000 batch, 4.580 tidak memenuhi) · k = 0,85, TSS σ 15 %, lab σ 5 %.

| Kebijakan | Lepas palsu (seed 7) | Lepas palsu (seed uji) | Di antaranya Fe/Mn (uji) | Lewat lab (uji) | Tahan palsu (uji) | Uji lab per batch |
| :-- | --: | --: | --: | --: | --: | --: |
| Dasar: lab tunggal, hasil ≤ BM | 158/960 | 774/4.580 (16,9 %) | 344 | 637 | 12,2 % | 0,76 |
| Lab tunggal ≤ 0,9 × BM | 136/960 | 631/4.580 (13,78 %) | 326 | 494 | 18,8 % | 0,76 |
| Duplo ≤ 0,9 × BM | 136/960 | 631/4.580 (13,78 %) | 334 | 494 | 19,1 % | 1,53 |
| Duplo ≤ 0,9 × BM + k TSS 0,7 | 73/960 | 295/4.580 (6,44 %) | 254 | 208 | 23,2 % | 1,53 |
| Duplo ≤ 0,9 × BM + k TSS 0,7 + lab semua parameter | 67/960 | 254/4.580 (5,55 %) | 254 | 167 | 24,0 % | 1,53 |
| Lab tunggal ≤ 0,9 × BM + k TSS 0,7 + lab semua parameter | 65/960 | 256/4.580 (5,59 %) | 252 | 169 | 23,7 % | 0,77 |
| Duplo ≤ 0,85 × BM + k TSS 0,7 + lab semua parameter | **55/960** | **227/4.580 (4,96 %)** | 227 | 140 | 30,0 % | 1,53 |
| Pembanding: tanpa lab, abu-abu & berpemicu ditolak, k = 0,8 | 66/960 | 268/4.580 (5,85 %) | 267 | 0 | 99,5 % | 0 |

Cara membaca:
- Pada kebijakan dasar, 637 dari 774 lepas palsu (seed uji) **lolos lewat uji lab**: hasil lab bergalat 5 % dibandingkan langsung dengan baku mutu. Margin 0,9 × BM dan k TSS 0,7 menurunkannya ke 6,44 %. Uji duplo tidak menambah perbaikan pada galat lab 5 % (sama 631/4.580).
- Pada kebijakan paling ketat, **semua 227 lepas palsu yang tersisa melanggar Fe/Mn**; tidak ada lagi lepas palsu yang hanya karena pH/TSS. Menolak semua batch berpemicu tanpa lab (pembanding) tidak lebih baik (268, 267 Fe/Mn) dan menahan 99,5 % batch yang memenuhi.
- Harga kebijakan ketat: tahan palsu naik dari 12,2 % ke 30,0 %, dan duplo menggandakan uji lab (1,53 per batch). Kebijakan tunggal ≤ 0,9 × BM + k TSS 0,7 + lab semua parameter memberi lepas palsu hampir sama (256 vs 254) dengan separuh uji lab (0,77).
- Margin lab dan k TSS 0,7 adalah asumsi desain; galat lab 5 % dan TSS 15 % juga asumsi.

**Fe/Mn: tiga mode pemicu.** (1) olah + verifikasi dengan pemicu; (2) olah dengan pemicu, verifikasi tanpa pemicu (efek lab saja); (3) olah + verifikasi tanpa pemicu. Kolom = lepas palsu Fe/Mn ÷ batch tidak memenuhi Fe/Mn. Selisih (1) vs (3) didominasi mode perlakuan (pH 10,5 dua tahap vs pH 8,5), bukan oleh lab; efek lab = (1) vs (2).
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi rq1` (baris k) dan `… evaluasi rq1-fe-mn` (baris gabungan) · Seed: 7 untuk baris k; 7 + 101–105 untuk gabungan · TSS σ 15 %, lab σ 5 %.

| Populasi | k | (1) dengan pemicu | (2) olah pemicu, verifikasi tanpa | (3) tanpa pemicu | Komposisi gagal Fe/Mn: (1, 2); (3) | Batch memenuhi: (1); (2); (3) |
| :-- | :-- | --: | --: | --: | :-- | :-- |
| seed 7 (4.000 batch) | 0,7 | 72/120 | 108/120 | 2.309/3.060 | 6/200; 153/200 | 76,0 %; 76,0 %; 14,5 % |
| seed 7 | 0,8 | 74/120 | 108/120 | 2.325/3.060 | 6/200; 153/200 | 76,0 %; 76,0 %; 14,5 % |
| seed 7 | 0,85 | 81/120 | 108/120 | 2.342/3.060 | 6/200; 153/200 | 76,0 %; 76,0 %; 14,5 % |
| seed 7 | 0,9 | 82/120 | 108/120 | 2.369/3.060 | 6/200; 153/200 | 76,0 %; 76,0 %; 14,5 % |
| seed 7 | 1,0 | 88/120 | 108/120 | 2.477/3.060 | 6/200; 153/200 | 76,0 %; 76,0 %; 14,5 % |
| **Gabungan seed 7, 101–105 (24.000 batch)** | 0,85 | **425/720** | **612/720** | **14.063/19.000** | **36/1.200; 950/1.200** | 76,9 %; 76,9 %; 15,2 % |

**Cakupan pemicu logam per seed** (% dari 200 komposisi masuk; satu komposisi bisa punya beberapa pemicu; "harian" = lab Fe/Mn > 24 jam, hanya menjadwalkan sampel).
Perintah: dicetak oleh `… evaluasi rq1`, `rq1-fe-mn`, `matriks`, `lab` (sama) · Seed: 7, 101–105.

| Seed | Menahan | pH < 6,0 | κ > 1,5 × median 1 jam | Kamera oranye | Harian | Tanpa pemicu | Latar air normal |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| 7 | 96,0 % | 64,0 % | 48,5 % | 71,5 % | 44,5 % | 2,0 % | 51,5 % |
| 101 | 98,0 % | 60,5 % | 53,5 % | 72,0 % | 43,0 % | 0,5 % | 56,5 % |
| 102 | 97,0 % | 57,5 % | 48,0 % | 73,5 % | 53,0 % | 2,0 % | 53,5 % |
| 103 | 96,5 % | 68,5 % | 35,5 % | 70,5 % | 52,0 % | 2,0 % | 39,5 % |
| 104 | 96,5 % | 59,5 % | 39,5 % | 72,0 % | 53,5 % | 1,5 % | 43,5 % |
| 105 | 97,0 % | 61,0 % | 49,5 % | 68,5 % | 44,0 % | 1,0 % | 53,0 % |

Cara membaca:
- Ringkasan 24.000 batch: dengan pemicu, 36 dari 1.200 komposisi (3 %) masih tidak memenuhi Fe/Mn setelah olah, dan 425 dari 720 batch-ulangan itu dilepas. Tanpa pemicu, 950 dari 1.200 komposisi tidak memenuhi Fe/Mn dan 14.063 dari 19.000 batch dilepas. Efek lab saja (mode 1 vs 2): 612 → 425.
- **Lepas palsu Fe/Mn yang tersisa berasal dari komposisi Mn tinggi tanpa pemicu yang menahan** (risiko yang dinyatakan di proposal §4.4). Dari 425 lepas palsu Fe/Mn (24.000 batch), **417** berasal dari 27 komposisi tanpa pemicu yang menahan (12 tanpa pemicu sama sekali, 15 hanya pemicu harian): pH masuk 6,02–7,99, Mn masuk 8,0–26,4 mg/L, Mn keluar setelah olah pH 8,5 4,39–19,66 mg/L. Hanya 8 berasal dari 9 komposisi berpemicu yang tetap gagal setelah tahap logam. Dari 36 komposisi gagal Fe/Mn, 33 gagal karena Mn dan 3 karena Fe. (Pemeriksaan per komposisi: `src/sim/.venv/bin/python scripts/cek_sisa_fe_mn.py`, keluaran di [hasil/cek-sisa-fe-mn.md](hasil/cek-sisa-fe-mn.md); memanggil `_rq1_hitung` apa adanya (rng, lab, seed sama) dan mencatat lepas per komposisi; seed 7 + 101–105, k 0,85, TSS σ 15 %, lab σ 5 %; totalnya 425, sama dengan `rq1-fe-mn`; ±11 mnt.)
- Pada pemeriksaan yang sama, lepas palsu pH/TSS **seluruhnya TSS**: 243 dari 1.200 komposisi keluar olah masih melampaui TSS 400 mg/L, dan tidak ada yang gagal pH.
- Kembali ke kalimat sifat populasi di atas: cakupan 96–98 % adalah akibat sebaran pH dan Fe(OH)₃ yang diasumsikan, bukan perkiraan cakupan di tambang.

## Sampel bernilai diketahui (lapis 3, virtual)

20 sampel per parameter dengan nilai sebenarnya diketahui, merata pada rentang yang memotong ambang lolos/abu/gagal, dibaca sekali oleh model sensor KP4 yang sama dengan verifikasi batch. Galatnya hanya mengulang derau yang diasumsikan model (pH ±0,05; TSS dari turbiditas σ 15 %). Fe/Mn tidak diukur online, jadi tidak ada baris Fe/Mn.
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi sampel` · Seed: 11 · k = 0,85.

| Parameter | n | Bias median | Galat absolut maks | Galat relatif median | Kelas sama | Sensor "lolos" padahal "gagal" |
| :-- | --: | --: | --: | --: | --: | --: |
| pH 5,5–9,5 | 20 | −0,0 | 0,13 | 0,5 % | 19/20 | 0 |
| TSS 0,5–1,2 × 400 mg/L (penambangan) | 20 | 1,49 mg/L | 215,74 mg/L | 7,8 % | 15/20 | 0 |
| TSS 0,5–1,2 × 200 mg/L (pengolahan) | 20 | 3,47 mg/L | 44,63 mg/L | 9,2 % | 18/20 | 0 |

Tidak ada sampel "gagal" yang terbaca "lolos". Galat TSS absolut besar pada kelas penambangan berasal dari galat relatif 15 % pada nilai sampai 480 mg/L. **Uji bench fisik (larutan standar TSS, buffer pH, n ≥ 20) belum dilakukan.**

## Uji ulang 7 kali (masukan mentor Checkpoint 3)

Mentor Checkpoint 3 meminta pengujian 7 kali dengan simpangan tidak lebih dari 10 %. Di purwarupa virtual, tiap metrik kunci diulang 7 kali (seed 0–6) dengan derau dan galat model yang sama, lalu dihitung simpangan terbesar terhadap rata-rata. Mn keluar mendekati nol, jadi simpangannya dibandingkan dengan baku mutu 4 mg/L. Semua galat sensor dan sampel adalah ASUMSI model, jadi lolos di sini bukan bukti presisi alat nyata; uji fisik 7 kali belum dilakukan.
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi ulang` · Seed: 0–6 (`random.Random(7)` untuk bacaan sensor).

| Metrik | Rata-rata | Min–maks | Simpangan maks | ≤ 10 % |
| :-- | --: | :-- | --: | :-- |
| Bacaan pH, sampel pH 6,3 (ambang L1) | 6,30 | 6,25–6,36 | 0,9 % | ya |
| Bacaan TSS dari turbiditas, sampel 340 mg/L | 350,8 mg/L | 255,0–392,9 | **27,3 %** | **tidak** |
| Dosis kapur jar-test S1 | 0,2435 g/L | 0,2433–0,2438 | 0,1 % | ya |
| Dosis kapur jar-test S2 | 0,0390 g/L | 0,0384–0,0398 | 2,2 % | ya |
| Dosis kapur jar-test S11-a | 0,5280 g/L | 0,5274–0,5284 | 0,1 % | ya |
| Dosis kapur jar-test S11-c | 0,1222 g/L | 0,1218–0,1224 | 0,3 % | ya |
| Siklus olah S1: jam siklus | 7,70 jam | 7,13–8,26 | 7,3 % | ya |
| Siklus olah S1: kapur siklus | 0,3135 kg/m³ | 0,3099–0,3168 | 1,2 % | ya |
| Siklus olah S1: lumpur | 0,4627 kg/m³ | 0,4621–0,4631 | 0,1 % | ya |
| Siklus olah S1: Mn keluar (simpangan ÷ baku mutu) | 0,30 mg/L | 0,02–0,63 | 8,2 % | ya |

- Bacaan TSS dari turbiditas tidak memenuhi syarat 10 %: galat estimasi diasumsikan σ 15 % (K_NTU belum dikalibrasi). Angka 10 % sama dengan akurasi TSS dan debit alat SPARING ±10 % [R4]. Kalibrasi lokal TSS–turbiditas (proposal §4.11) adalah syarat sebelum ambang L1 turbiditas dipakai.
- Rekaman live tidak termasuk tabel ini: dua rekaman S4 30× memberi 0,01 dan 0,03 m³ lolos (lihat RQ3 "Rekaman 17 Nov"); nilainya terlalu kecil untuk simpangan relatif yang bermakna, dan hanya ada dua ulangan.

## RQ2: kelayakan

**Netralisasi kapur: jar-test vs PID.** Waktu jar-test sudah memuat satu seri titrasi teraerasi 30 menit (ASUMSI); PID tanpa jar-test. Target pH 8,5.
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi dosing` · Seed: 0–19 (N = 20).

| Air | Metode | Tercapai | Menit | Kapur (kg/m³ Ca(OH)₂) | Asam (mmol/L) | pH maks transien | pH akhir |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| S1 AAT pH 2,57 [T3] | jar-test + umpan balik (galat sampel 5 %) | 20/20 | 64 (64–64) | 0.244 (0.243–0.244) | 0.00 (0.00–0.00) | 8.55 | 8.48 |
| S1 AAT pH 2,57 [T3] | jar-test + umpan balik (galat sampel 15 %) | 20/20 | 64 (64–66) | 0.245 (0.243–0.249) | 0.00 (0.00–0.03) | 9.78 | 8.51 |
| S1 AAT pH 2,57 [T3] | PID (disetel pada S1) | 20/20 | 30 (30–30) | 0.248 (0.248–0.248) | 0.02 (0.02–0.02) | 8.74 | 8.5 |
| S2 AAT separuh ternetral pH 6,5 | jar-test + umpan balik (galat sampel 5 %) | 20/20 | 54 (54–54) | 0.039 (0.039–0.039) | 0.00 (0.00–0.00) | 8.55 | 8.47 |
| S2 AAT separuh ternetral pH 6,5 | jar-test + umpan balik (galat sampel 15 %) | 20/20 | 54 (54–63) | 0.040 (0.039–0.040) | 0.00 (0.00–0.00) | 8.88 | 8.52 |
| S2 AAT separuh ternetral pH 6,5 | PID (disetel pada S1) | 20/20 | 20 (19–22) | 0.046 (0.046–0.046) | 0.05 (0.05–0.05) | 8.96 | 8.48 |
| S11-a AAT keasaman laten disetel (kurva [T2]) | jar-test + umpan balik (galat sampel 5 %) | 20/20 | 66 (66–74) | 0.528 (0.528–0.528) | 0.00 (0.00–0.00) | 8.51 | 8.47 |
| S11-a AAT keasaman laten disetel (kurva [T2]) | jar-test + umpan balik (galat sampel 15 %) | 20/20 | 74 (66–74) | 0.530 (0.528–0.540) | 0.01 (0.00–0.07) | 10.78 | 8.51 |
| S11-a AAT keasaman laten disetel (kurva [T2]) | PID (disetel pada S1) | 20/20 | 74 (74–74) | 0.533 (0.533–0.533) | 0.03 (0.03–0.03) | 8.88 | 8.51 |
| S11-c AAT Mn tinggi [T2] | jar-test + umpan balik (galat sampel 5 %) | 20/20 | 63 (55–63) | 0.122 (0.122–0.122) | 0.00 (0.00–0.00) | 8.53 | 8.47 |
| S11-c AAT Mn tinggi [T2] | jar-test + umpan balik (galat sampel 15 %) | 20/20 | 63 (55–63) | 0.123 (0.122–0.125) | 0.00 (0.00–0.01) | 9.42 | 8.51 |
| S11-c AAT Mn tinggi [T2] | PID (disetel pada S1) | 20/20 | 25 (25–25) | 0.133 (0.133–0.133) | 0.08 (0.08–0.08) | 9.15 | 8.51 |

- Bila waktu titrasi 30 menit dihitung, **PID lebih cepat** dari jar-test pada S1 (30 vs 64 mnt), S2 (20 vs 54) dan S11-c (25 vs 63); pada S11-a (keasaman laten) PID sedikit lebih lambat (74 vs 66). PID memakai sedikit lebih banyak kapur (S1 0,248 vs 0,244 kg/m³) dan melampaui target lebih jauh (pH maks 8,74–9,15 vs 8,51–8,55). Angka PID diperbarui setelah kurva Mn [T17] Fig. 1 dipakai di bawah pH 8,2 (15 Nov 2026): PID melintasi pH 3,5–8,2 secara bertahap, dan pengendapan Mn di rentang itu melepas H⁺ (S1 26 → 30 mnt).
- Galat sampel 15 % membuat jar-test sendiri melampaui target (pH transien sampai 10,78 pada S11-a), lalu dikoreksi asam.
- Label S11-a = AAT keasaman laten dengan komposisi yang disetel agar cocok dengan satu titik kurva [T2]; bukan data SP-39.

**Siklus olah lengkap: kapur, flokulan, lumpur, waktu, lepas siklus pertama.** Satu siklus = netralisasi → jar flokulan → endap 2 jam → (tahap logam: asam kembali ke 8,5) → verifikasi + lab. Jam siklus = netralisasi + endap + jeda lab + jar-test flokulan 30 mnt per endap (**untuk kedua metode**) + (jar-test kapur) titrasi 30 mnt per tahap netralisasi. Flokulan: median dan IQR 1,0 mg/L pada semua air; fallback 4 mg/L tidak terlihat dalam IQR.
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi siklus` · Seed: 0–19 (N = 20) · debit 5.000 m³/hari, kelas penambangan.

| Air | Metode | Lepas siklus pertama | Kembali ke KP1 | Kapur (kg/m³) | Asam (mmol/L) | Flokulan (mg/L) | Lumpur (kg/m³) | Jam siklus | Fe keluar (mg/L) | Mn keluar (mg/L) | TSS keluar (mg/L) |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| S1 AAT pH 2,57 [T3] | jar-test + umpan balik | 100 % | 0 | 0.314 (0.313–0.315) | 0.71 (0.70–0.72) | 1.0 (1.0–1.0) | 0.463 (0.463–0.463) | 7.68 (7.40–8.01) | 0.00 (0.00–0.00) | 0.22 (0.17–0.33) | 148 (148–148) |
| S1 AAT pH 2,57 [T3] | PID | 100 % | 0 | 0.317 (0.317–0.317) | 0.75 (0.74–0.75) | 1.0 (1.0–1.0) | 0.462 (0.462–0.462) | 6.56 (6.27–6.82) | 0.00 (0.00–0.00) | 0.55 (0.54–0.55) | 148 (148–148) |
| S2 AAT separuh ternetral pH 6,5 | jar-test + umpan balik | 100 % | 0 | 0.107 (0.107–0.108) | 0.73 (0.73–0.74) | 1.0 (1.0–1.0) | 0.106 (0.106–0.106) | 7.66 (7.37–7.98) | 0.00 (0.00–0.00) | 0.07 (0.01–0.10) | 32 (32–32) |
| S2 AAT separuh ternetral pH 6,5 | PID | 100 % | 0 | 0.109 (0.109–0.109) | 0.75 (0.75–0.76) | 1.0 (1.0–1.0) | 0.106 (0.106–0.106) | 6.44 (6.15–6.70) | 0.00 (0.00–0.00) | 0.39 (0.38–0.39) | 32 (32–32) |
| S11-a AAT keasaman laten disetel (kurva [T2]) | jar-test + umpan balik | 100 % | 0 | 0.575 (0.574–0.576) | 0.44 (0.43–0.45) | 1.0 (1.0–1.0) | 0.676 (0.676–0.676) | 7.77 (7.49–8.16) | 0.00 (0.00–0.00) | 0.05 (0.00–0.12) | 32 (32–32) |
| S11-a AAT keasaman laten disetel (kurva [T2]) | PID | 100 % | 0 | 0.584 (0.583–0.584) | 0.56 (0.56–0.56) | 1.0 (1.0–1.0) | 0.676 (0.676–0.676) | 6.76 (6.48–7.02) | 0.00 (0.00–0.00) | 0.03 (0.03–0.04) | 32 (32–32) |
| S11-c AAT Mn tinggi [T2] | jar-test + umpan balik | 100 % | 0 | 0.189 (0.188–0.190) | 0.71 (0.70–0.73) | 1.0 (1.0–1.0) | 0.106 (0.106–0.106) | 7.67 (7.38–7.99) | 0.00 (0.00–0.00) | 0.17 (0.07–0.23) | 32 (32–32) |
| S11-c AAT Mn tinggi [T2] | PID | 100 % | 0 | 0.194 (0.194–0.194) | 0.78 (0.78–0.78) | 1.0 (1.0–1.0) | 0.106 (0.106–0.106) | 6.42 (6.13–6.68) | 0.00 (0.00–0.00) | 0.25 (0.24–0.25) | 32 (32–32) |

- Kapur siklus (dua tahap sampai pH 10,5) lebih besar dari kapur netralisasi saja (S1 0,314 vs 0,244 kg/m³).
- **Kapur** siklus semua air (0,107–0,584 kg/m³) berada di dalam rentang konsumsi kapur lapangan MEND [T14] (0,05–2,7 kg/m³). **Lumpur** S1 0,463 kg/m³ dan S11-a 0,676 kg/m³ berada di antara dua nilai produksi lumpur MEND [T14] (0,4 dan 0,72 kg/m³); S2 dan S11-c 0,106 kg/m³ di bawahnya.
- Siklus PID ±1,1 jam lebih singkat (S1 6,56 vs 7,68 jam) karena tidak menunggu titrasi; Mn keluar lebih tinggi (0,55 vs 0,22 mg/L) tetapi tetap di bawah baku mutu 4 mg/L.

**Sensitivitas v_s hidroksida (tebing).** v_s Fe(OH)₃/endapan Mn tanpa flokulan (2,0e-5 m/s) dan dengan flokulan (3,0e-4 m/s) keduanya ASUMSI, dan keduanya dikali faktor.
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi hidroksida` · Seed: 0–19 (N = 20) · jar-test + umpan balik.

| Air | v_s hidroksida | Lepas siklus pertama | Kembali ke KP1 | Fe keluar (mg/L) | Mn keluar (mg/L) | TSS keluar (mg/L) | Lumpur (kg/m³) | Jam siklus |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: |
| S1 AAT pH 2,57 [T3] | × 1 | 100 % | 0 | 0.00 (0.00–0.00) | 0.22 (0.17–0.33) | 148 (148–148) | 0.463 (0.463–0.463) | 7.68 (7.40–8.01) |
| S2 AAT separuh ternetral pH 6,5 | × 1 | 100 % | 0 | 0.00 (0.00–0.00) | 0.07 (0.01–0.10) | 32 (32–32) | 0.106 (0.106–0.106) | 7.66 (7.37–7.98) |
| S1 AAT pH 2,57 [T3] | × 0,5 | **0 %** | 10 | 6.90 (6.90–6.90) | 3.94 (3.92–3.98) | 119 (119–119) | 0.486 (0.486–0.486) | 14.89 (14.44–15.19) |
| S2 AAT separuh ternetral pH 6,5 | × 0,5 | **0 %** | 0 | 0.45 (0.45–0.45) | 2.99 (2.96–3.01) | 24 (24–24) | 0.110 (0.110–0.110) | 14.86 (14.42–15.16) |

**Seluruh hasil siklus di atas (lepas siklus pertama 100 %, Fe/Mn keluar, jam siklus) bergantung pada asumsi v_s hidroksida.** Pada v_s × 0,5 hasilnya jatuh seperti tebing: lepas siklus pertama S1 dan S2 turun 100 % → 0 % dan jam siklus hampir dua kali lipat (±14,9 jam). Semua batch S2 baru dilepas setelah siklus kedua; pada S1, 10 dari 20 batch tetap gagal setelah dua siklus dan dikembalikan ke KP1. Air akhir S1 berisi Fe 6,90 mg/L dan Mn 3,94 mg/L (median), dekat baku mutu 7 dan 4 mg/L. ('Lepas siklus pertama' = dilepas setelah satu siklus; 'kembali ke KP1' = dikembalikan setelah dua siklus.) Nilai v_s harus diukur dengan jar-test pengendapan air tambang sebelum angka siklus dipakai.

**Sensitivitas pH Mn tersisih lengkap.** Kurva Mn model: Fig. 1 [T17] (titrasi NaOH tanpa oksidan, didigitasi pH 3,5–8,2; 15,9 % pada pH 8,2), lalu interpolasi linear sampai lengkap pada pH 10,5. Angka 10,5 adalah kutipan sekunder di [T17] ("kadang" perlu; biasanya pH 9,0–9,5), jadi diuji juga lengkap pada pH 9,5.
Perintah: `cd src/sim && RIVERGUARD_MN_LENGKAP_PH=9.5 .venv/bin/python -m riverguard_sim.evaluasi siklus` dan `… rq1-fe-mn` · Seed: siklus 0–19; rq1-fe-mn 7, 101–105.

| Besaran | Lengkap pada pH 10,5 (dipakai) | Lengkap pada pH 9,5 |
| :-- | --: | --: |
| Mn tersisih pada pH 8,5 (kurva) | 27 % | 35 % |
| Mn keluar siklus S1 / S2 / S11-c, jar-test (mg/L) | 0,22 / 0,07 / 0,17 | 0,00 / 0,00 / 0,00 |
| Jam siklus S1 jar-test / PID | 7,68 / 6,56 | 7,68 / 6,55 |
| Lepas palsu Fe/Mn mode 1 dengan pemicu (24.000 batch) | 425/720 | 420/680 |
| Lepas palsu Fe/Mn mode 3 tanpa pemicu | 14.063/19.000 | 13.693/18.460 |
| Komposisi gagal Fe/Mn (mode 1,2; mode 3) | 36/1.200; 950/1.200 | 34/1.200; 923/1.200 |

Angka utama RQ1 hampir tidak bergantung pada pH "Mn lengkap": lepas palsu Fe/Mn yang tersisa berasal dari batch tanpa pemicu yang diolah satu tahap ke pH 8,5, tempat kurva hanya menyisihkan 27–35 % Mn. Pilihan pH 10,5 vs 9,5 hanya mengubah Mn keluar dari olah dua tahap (sudah di bawah baku mutu 4 mg/L pada keduanya).

**KP4 terhadap debit** (satu kejadian S1 berdurasi D; KP4 tak terbatas untuk mengukur volume; rumus §4.3 V = Q × t).
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi kolam` · Seed: 1.

| Debit | 10 mnt: simulasi / rumus (m³) | 30 mnt | 60 mnt | 240 mnt | Tahan sampai lab TSS 3 jam (m³) | Tahan sampai lab Fe/Mn 4 jam (m³) |
| :-- | --: | --: | --: | --: | --: | --: |
| 1.000 m³/hari | 7.7 / 6.9 | 21.6 / 20.8 | 42.4 / 41.7 | 167.4 / 166.7 | 125.0 | 166.7 |
| 2.000 m³/hari | 15.4 / 13.9 | 43.2 / 41.7 | 84.8 / 83.3 | 334.8 / 333.3 | 250.0 | 333.3 |
| 5.000 m³/hari | 38.5 / 34.7 | 107.9 / 104.2 | 212.1 / 208.3 | 837.1 / 833.3 | 625.0 | 833.3 |
| 10.000 m³/hari | 77.0 / 69.4 | 215.9 / 208.3 | 424.2 / 416.7 | 1674.2 / 1666.7 | 1250.0 | 1666.7 |
| 30.000 m³/hari | 230.9 / 208.3 | 647.6 / 625.0 | 1272.6 / 1250.0 | 5022.6 / 5000.0 | 3750.0 | 5000.0 |

Simulasi sedikit di atas rumus (jeda deteksi, konfirmasi L1 3 s, aktuasi, dan masa tahan 60 s). Kejadian S7 (4 jam hujan, ±5.000 m³) melebihi KP4 2.000 m³: luapan 2.998,5 m³; dengan KP4 6.000 m³, 0 m³ (`evaluasi s7`, seed 1).

**KP4 untuk sensor online vs lab** (V = Q × waktu sampai keputusan, tanpa cadangan). (a) gerbang hanya mengalihkan saat kejadian 30 mnt; (b) setiap batch ditahan sampai keputusan.
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi keputusan` · Seed: 1 untuk kolom (a); kolom (b) = rumus.

| Debit | (a) kejadian 30 mnt | (b) pH/TSS sensor online ±3 mnt | (b) lab TSS lokasi 3 jam | (b) lab Fe/Mn lokasi 4 jam | (b) lab luar 2 hari |
| :-- | --: | --: | --: | --: | --: |
| 1.000 m³/hari | 21.6 | 2.1 | 125.0 | 166.7 | 2000.0 |
| 2.000 m³/hari | 43.2 | 4.2 | 250.0 | 333.3 | 4000.0 |
| 5.000 m³/hari | 107.9 | 10.4 | 625.0 | 833.3 | 10000.0 |
| 10.000 m³/hari | 215.9 | 20.8 | 1250.0 | 1666.7 | 20000.0 |

Fe/Mn tidak punya sensor online: setiap batch berpemicu menunggu lab Fe/Mn (4 jam di lokasi, ASUMSI). Pada 5.000 m³/hari, menahan aliran sampai lab luar 2 hari butuh 10.000 m³, lima kali KP4 rancangan. Waktu lab 3 jam (TSS) dan 4 jam (Fe/Mn, batas atas 2–4 jam ASUMSI) mengasumsikan lab internal tambang; tarif lab komersial yang ditemukan menyebut waktu analisa hari kerja (lihat estimasi biaya).

**ML usulan dosis kapur.** Model dilatih ulang 15 Nov 2026 setelah kurva Mn [T17] Fig. 1 dipakai di simulator (fitur titrasi parsial ikut berubah); angka dari berkas JSON yang ditulis perintah itu. Target = dosis yang membawa air teraerasi ke pH 8,5. Fitur "sensor" = pH, κ, turbiditas; "parsial" = sensor + pH setelah 3 langkah kapur teraerasi.
Perintah: `cd src/edge && .venv/bin/python -m riverguard_edge.dosis_ml` (→ `model/dosis_hasil.json`) dan `… dosis_ml berpasangan` (→ `model/dosis_berpasangan.json`) · Seed: latih n = 2.000 (seed 1); galat dosis n = 400 per uji (seed 777–779); S1/S2 seed 0–19; batch acak 30 per uji (seed 900–902).

| Uji | Linear (sensor) | GBR (sensor) | GBR + 3 titik parsial |
| :-- | --: | --: | --: |
| Dalam rentang latih: galat absolut median (p90), g/L | 0,0199 (0,0526) | 0,013 (0,0288) | **0,0042** (0,0115) |
| Di luar rentang (sulfat 30–60 mM, Fe 1–2 mM) | 0,0345 (0,1617) | 0,0459 (0,1301) | 0,0073 (0,0389) |
| Penyangga lain (bikarbonat 5–20 mM) | 0,2403 (0,5619) | 0,2464 (0,5574) | 0,0783 (0,3521) |

Perintah: sama dengan tabel di atas (`dosis_hasil.json` kolom kiri, `dosis_berpasangan.json` kolom Wilcoxon) · Seed: S1/S2 0–19, batch acak 900–902.

| Kasus | Metode | Menit | Kapur (g/L) | pH maks | Langkah titrasi | Wilcoxon waktu vs jar-test: selisih median, p |
| :-- | :-- | --: | --: | --: | --: | :-- |
| S1 | jar-test penuh + umpan balik | 64.0 (63.8–64.0) | 0.244 | 8.48 | 15 | - |
| S1 | PID | 29.8 (29.7–29.8) | 0.248 | 8.73 | 0 | −34,2 mnt, p < 0,001 |
| S1 | FF ML sensor + PID | 23.0 (22.8–23.0) | 0.261 | 9.36 | 0 | −41,0 mnt, p < 0,001 |
| S1 | FF ML + 3 titik parsial + umpan balik | 64.0 (63.8–64.0) | 0.243 | 8.48 | 6 | 0,0 mnt, p = 0,620 |
| S2 | jar-test penuh + umpan balik | 54.5 (54.5–54.5) | 0.039 | 8.47 | 3 | - |
| S2 | FF ML sensor + PID | 22.2 (20.2–24.7) | 0.068 | **9.72** | 0 | −34,2 mnt, p < 0,001 |
| S2 | FF ML + 3 titik parsial + umpan balik | 54.5 (54.5–54.5) | 0.039 | 8.51 | 4 | 0,0 mnt, p = 0,040 |
| Dalam rentang | FF ML + 3 titik parsial + umpan balik | 55.1 (54.5–62.9) | 0.082 | 8.49 | 4 | 0,0 mnt, p = 0,497 |
| Di luar rentang | FF ML + 3 titik parsial + umpan balik | 63.0 (54.8–63.3) | 0.116 | 8.48 | 5 | 0,0 mnt, p = 0,969 |
| Bikarbonat | jar-test penuh + umpan balik | 63.9 (54.8–65.5) | 0.334 | 8.48 | 20 | - |
| Bikarbonat | PID | 44.2 (25.0–58.1) | 0.335 | 8.53 | 0 | −20,4 mnt, p < 0,001 |
| Bikarbonat | FF ML + 3 titik parsial + umpan balik | 64.6 (62.8–65.5) | 0.334 | 8.48 | 9 | +0,1 mnt, p = 0,015 |

Kapur dan pH maks = median; tabel lengkap (5 metode × 5 kasus, 40 uji Wilcoxon) di `src/edge/README.md` dan kedua berkas JSON. Batas Bonferroni p < 0,00125.
- GBR + 3 titik parsial menurunkan galat dosis menjadi ±0,21× linear dalam rentang latih (0,0042 vs 0,0199 g/L) dan tetap jauh lebih baik di luar rentang dan pada bikarbonat. Model sensor saja tidak lebih baik dari linear di luar rentang (0,0459 vs 0,0345) dan meleset ±0,24 g/L pada bikarbonat.
- **ML + parsial tidak berbeda bermakna dalam waktu dari jar-test penuh** pada kelima kasus (p 0,015–0,969, semua di atas batas Bonferroni): keduanya menunggu aerasi 30 menit. Keuntungannya = langkah titrasi lebih sedikit (S1 6 vs 15; bikarbonat 9 vs 20), bukan waktu.
- PID dan FF sensor + PID ±35 menit lebih cepat, tetapi **melampaui target sampai pH 9,7** (FF ML sensor pada S2) lalu perlu asam. Pengecualian: pada penyangga bikarbonat selisihnya 20–26 menit dan pH maks median hanya 8,53.

## RQ3: nilai tambah Edge AI (L2)

**Deteksi kejadian: L1 vs L2.** Latar = air normal bervariasi (ASUMSI); kejadian disisipkan t = 30 mnt selama 10 mnt; gangguan sensor mulai t = 30 mnt. Model anomali dilatih pada seed 1000–1009, ambang dari 2000–2004 (dilatih ulang 14 Nov 2026 setelah muka dasar KP4 0,8 m; ambang −0,1457, sebelumnya −0,1477). Kamera tidak dievaluasi di sini (butuh render; lihat bagian kamera).
Perintah: `cd src/edge && .venv/bin/python -m riverguard_edge.evaluasi_l2` (satu elektroda) dan `… evaluasi_l2 ganda` (elektroda pH kedua) · Seed uji: 0–19 (N = 20). Format sel: terdeteksi · menit (IQR) · sebab.

| Skenario | L1 | L2, satu elektroda | L2, dua elektroda | Run dengan alarm salah L1 / L2 (satu; dua) |
| :-- | :-- | :-- | :-- | :-- |
| Normal bervariasi 6 jam | - | - | - | 0/20 / 0/20; 0/20 / 0/20 |
| S1 AAT pH 2,6 | 20/20 · 0.1 (0.1–0.1) | 20/20 · 0.2 (0.2–0.2) · anomali | 20/20 · 0.2 (0.2–0.2) · anomali | 0/20 / 0/20; 0/20 / 0/20 |
| S2 pH 6,5 lolos L1, Mn 14 mg/L | 0/20 | **20/20 · 0.2 (0.2–0.2) · anomali** | 20/20 · 0.2 (0.2–0.2) · anomali | 0/20 / 0/20; 0/20 / 0/20 |
| S3 hujan TSS 1.067 mg/L, debit ×6 | **20/20 · 0.1 (0.1–0.1)** | 0/20 | 0/20 | 0/20 / 0/20; 0/20 / 0/20 |
| S4 yellow boy (tanpa kamera) | 0/20 | 1/20 · 1.7 · drift | 0/20 | 0/20 / 1/20; 0/20 / 0/20 |
| S5 drift pH +1/jam | 20/20 · 92.4 (81.3–97.7) | 8/20 · 74.8 (39.7–111.9) · anomali, drift | **20/20 · 24.1 (23.9–24.2) · drift** | 0/20 / 0/20; 0/20 / 0/20 |
| S5b drift pH −0,5/jam | 20/20 · 110.6 (89.8–121.6) | 6/20 · 131.0 (62.6–154.3) · anomali | **20/20 · 41.9 (41.8–42.4) · anomali, drift** | 0/20 / 0/20; 0/20 / 0/20 |
| pH macet | 0/20 | 20/20 · 0.6 (0.6–0.6) · macet | 20/20 · 0.6 (0.6–0.6) · macet | 0/20 / 0/20; 0/20 / 0/20 |

- **S1 dan S2 tertangkap L2** (anomali multivariat, 0,2 mnt). S2 lolos ambang pH L1 tetapi konduktivitasnya tinggi; inilah kasus yang tidak dilihat L1.
- **S3 tidak tertangkap L2**; **L1 turbiditas** (≤ 227 NTU) yang menangkapnya. Dugaan (belum diuji terpisah): data latih anomali memuat debit 0 dan muka air KP4 0,8–2,47 m (jadwal gerbang acak, ASUMSI), sehingga debit ×6 tidak cukup menyimpang.
- **S4 tidak terlihat tanpa kamera**: L1 dan L2 0/20 (satu run dengan satu elektroda ditandai karena aturan *drift*, dihitung juga sebagai alarm salah; itu bukan deteksi Fe).
- Pada drift, "deteksi" L1 92,4 / 110,6 mnt berarti bacaan pH yang sudah bergeser menembus ambang L1, yaitu penutupan karena bacaan palsu.

**Kesehatan sensor pH (drift, fouling, macet) pada latar konstan.**
Perintah: `cd src/edge && .venv/bin/python -m riverguard_edge.evaluasi_sensor` dan `… evaluasi_sensor ganda` · Seed: 0–19 · waktu = menit sejak kesalahan mulai.

| Skenario | Status benar | Satu elektroda: terdeteksi · menit | Dua elektroda: terdeteksi · menit | Alarm salah L2 (satu; dua) | Baseline rentang + laju |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Normal 6 jam | sehat | - | - | 0/20; 0/20 | 0/20 |
| S1 lonjakan AAT (nyata) | sehat | - | - | 0/20; 0/20 | 0/20 |
| S2 AAT pH 6,5 (nyata) | sehat | - | - | 0/20; 0/20 | 0/20 |
| Asam naik lambat 2 jam (nyata) | sehat | - | - | 0/20; 0/20 | 0/20 |
| S5b drift pH −0,5/jam | drift | 20/20 · 37.0 (36.8–37.2) | 20/20 · 42.0 (41.9–42.4) | 0/20; 0/20 | 0/20 |
| Drift pH −0,1/jam | drift | 20/20 · 180.6 (179.3–181.1) | 20/20 · 186.4 (185.5–187.2) | 0/20; 0/20 | 0/20 |
| Fouling pH t90 × 5 + S1 | fouling | 20/20 · 4.4 (4.4–4.4) | 20/20 · 4.4 (4.4–4.4) | 0/20; 0/20 | 0/20 |
| pH macet | macet | 20/20 · 0.6 (0.6–0.6) | 20/20 · 0.6 (0.6–0.6) | 0/20; 0/20 | 0/20 |

Pada latar konstan, aturan konsistensi pH–konduktivitas (satu elektroda) menangkap drift 20/20. Pada latar bervariasi (tabel sebelumnya) hanya 8/20 dan 6/20, sedangkan dua elektroda tetap 20/20. Baseline rentang + laju perubahan tidak menangkap satu pun.

**Alarm salah S9 (normal bervariasi 7 hari).**
Perintah: `cd src/edge && .venv/bin/python -m riverguard_edge.evaluasi_l2 s9` dan `… evaluasi_l2 s9 ganda` · Seed: 0–19 (7 hari × 20 seed).

| Konfigurasi | L1 per hari: median (maks) | L2 per hari: median (maks) | Run dengan ≥ 1 alarm salah: L1 / L2 |
| :-- | :-- | :-- | :-- |
| Satu elektroda pH | 0.00 (0.00) | 0.00 (1.43) | 0/20 / **6/20** |
| Dua elektroda pH | 0.00 (0.00) | 0.00 (1.29) | 0/20 / **6/20** |

Alarm salah L2 muncul pada 6 dari 20 run (sebelum model dilatih ulang: 5/20). Jumlah run tidak berubah dengan elektroda kedua, jadi aturan drift bukan sebab utama; sebab tidak dicatat evaluator (dugaan model anomali **belum diverifikasi**). Alarm salah kamera dihitung terpisah (bagian berikut).

**Sensitivitas fouling pH & turbiditas (S6/S10) dan jarak L.** Volume air tidak memenuhi yang lolos ke sungai per kejadian (median, maks), hanya proteksi.
Perintah: `cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi sensitivitas` · Seed: 0–19.

| Air | L | t90 × 1 | t90 × 2 | t90 × 5 | t90 × 10 | t90 × 20 |
| :-- | :-- | --: | --: | --: | --: | --: |
| S1 pH 2,57 | 10 m | 0.35 (maks 0.35) | 0.41 (maks 0.41) | 0.61 (maks 0.61) | 1.05 (maks 1.05) | 1.84 (maks 1.92) |
| S1 pH 2,57 | 20 m | 0.01 (maks 0.01) | 0.03 (maks 0.03) | 0.09 (maks 0.09) | 0.35 (maks 0.35) | 1.12 (maks 1.19) |
| S1 pH 2,57 | 31 m | 0.00 (maks 0.00) | 0.00 (maks 0.00) | 0.00 (maks 0.00) | 0.00 (maks 0.00) | 0.35 (maks 0.41) |
| S1 pH 2,57 | 45 m | 0.00 (maks 0.00) | 0.00 (maks 0.00) | 0.00 (maks 0.00) | 0.00 (maks 0.00) | 0.00 (maks 0.00) |
| lonjakan pH 5,5 | 10 m | 0.47 (maks 0.54) | 0.76 (maks 0.83) | 1.63 (maks 1.77) | 3.07 (maks 3.22) | 6.04 (maks 6.26) |
| lonjakan pH 5,5 | 20 m | 0.05 (maks 0.07) | 0.16 (maks 0.20) | 0.90 (maks 1.05) | 2.35 (maks 2.50) | 5.32 (maks 5.53) |
| lonjakan pH 5,5 | 31 m | 0.00 (maks 0.00) | 0.00 (maks 0.00) | 0.20 (maks 0.30) | 1.56 (maks 1.70) | 4.52 (maks 4.74) |
| lonjakan pH 5,5 | 45 m | 0.00 (maks 0.00) | 0.00 (maks 0.00) | 0.00 (maks 0.00) | 0.54 (maks 0.69) | 3.51 (maks 3.73) |

Dengan siklus olah lengkap (`evaluasi s10`, seed 1, L = 31 m, S1): 0,0 m³ lolos sampai t90 × 10 dan 0,3 m³ pada t90 × 20, baik galat sampel 5 % maupun 15 %. Lonjakan ringan dekat ambang L1 lebih peka terhadap fouling daripada AAT kuat.

**Kamera (CV klasik: muka air, kekeruhan, oranye).** 20 dataset citra render independen (400 citra per seed, 100 uji dengan cahaya/pose di luar rentang latih); tiap seed dilatih dan diuji sendiri.
Perintah: `cd src/edge && .venv/bin/python -m riverguard_edge.cv --seeds 20` · Seed: 0–19 (seed 1 = seed pengembangan, tempat hyperparameter dipilih).

| Metrik (set uji) | 20 seed | Tanpa seed 1 (19 seed) |
| :-- | :-- | :-- |
| MAE muka air | **0,019 m** (0,018–0,020) | 0,019 (0,017–0,020) |
| MAE indeks kekeruhan | 0,024 (0,022–0,026) | 0,024 (0,022–0,026) |
| Spearman indeks kekeruhan vs TSS | **0,982** (0,980–0,985) | 0,982 (0,980–0,985) |
| MAE indeks oranye | 0,097 (0,088–0,101) | 0,097 (0,088–0,102) |
| AUC indeks oranye (Fe(OH)₃ > 0 vs 0) | **0,925** (0,914–0,940) | 0,925 (0,914–0,938) |
| Ambang oranye (p99 citra latih tanpa Fe) | 0,252 (0,244–0,264) | 0,252 (0,246–0,266) |
| Deteksi oranye Fe ≥ 7 mg/L | 0,974 (0,961–1,000) | 0,974 (0,960–1,000) |
| Alarm oranye salah (Fe = 0) | 0,020 (0,017–0,043) | 0,019 (0,017–0,043) |
| Alarm `warna_tidak_wajar` salah (air normal) | 0,089 (0,056–0,155) | 0,091 (0,056–0,158) |
| Deteksi `warna_tidak_wajar` (air tidak normal) | 0,835 (0,809–0,867) | 0,835 (0,814–0,868) |
| `warna_tidak_dinilai` (air terlalu gelap) | 0,035 (0,020–0,048) | 0,040 (0,020–0,050) |

**Sebaran ambang oranye per seed** (`cv.json` tiap seed yang ditulis perintah di atas): min 0,188, maks 0,287. `ORANYE_AMBANG` yang terpasang (0,188) berasal dari seed 1 dan merupakan **nilai terendah** dari 20 seed. Alarm salah dan deteksi di tabel memakai ambang masing-masing seed; pada ambang terpasang, alarm oranye salah di seed lain kemungkinan lebih tinggi dari 2 % (tidak diukur).

**Alarm salah kamera pada deret 1 hari air normal** (1.440 citra, selang 60 s, cahaya siklus harian, di luar rentang latih).
Perintah: `cd src/edge && .venv/bin/python -m riverguard_edge.cv --deret` (seed 2) dan `python -c "…evaluasi_deret(Path('riverguard_edge/model/cv.json'), seed=1)"` (seed 1, pembanding) · Seed: deret 2 (evaluasi) dan 1 (pembanding); model `model/cv.json` dari dataset seed 1.

| Deret | Citra oranye salah | Indeks oranye maks | Citra `warna_tidak_wajar` salah | Acara warna salah per hari | Warna tidak dinilai | MAE muka air |
| :-- | --: | --: | --: | --: | --: | --: |
| Seed 2 (evaluasi) | **0** | 0,111 | **151** | **6** | 57,5 % | 1,46 cm |
| Seed 1 (seed pengembangan, optimistis) | 0 | 0,14 | 162 | 5 | 57,2 % | 1,43 cm |

Indeks oranye tidak pernah melewati ambang pada air normal: ambang 0,188 (dikalibrasi dari citra latih tanpa Fe(OH)₃) berada di atas indeks maksimum air normal S9 yang membawa Fe(OH)₃ 0,5 mg/L (0,111 seed 2; 0,14 seed 1), jadi juga di atas persentil 99-nya. Namun `warna_tidak_wajar` memberi 6 acara alarm salah per hari (sekitar tengah hari, cahaya terkuat). Lebih dari separuh citra (malam, matahari rendah) terlalu gelap sehingga warna tidak dinilai; S4 pada malam hari kemungkinan besar terlewat.

**Rekaman live (stack demo, 14 Nov 2026, diulang setelah perbaikan scene 3D).** Perbaikan yang berlaku pada rekaman ini: opasitas air di scene (dan citra kamera virtual) diambil dari TSS benar air yang tampak (`kebenaran.tampilan.tss_saluran`/`tss_kolam`), bukan dari bacaan sensor TSS; saat gerbang tertutup, masalah kamera tidak memperpanjang keputusan `alih` L2 (kamera menilai isi KP4 = air yang ditahan) tetapi tetap masuk `pemicu_logam`; citra yang tiba < 2 s jam dinding setelah gerbang terbuka diabaikan (`KAMERA_SEGAR_S`, ASUMSI). Baris S3, S4, dan S7 tabel ini serta butir S4 dan alarm oranye salah S3/S7 di bawahnya adalah ronde 1 (sebelum tahan kamera 300 s; digantikan Ronde 2/4); hasil yang berlaku ada di "Ronde 2" (S3, S4) dan "Ronde 4" (S7) di bawah. KP4 selalu berair sampai muka dasar 0,8 m (ASUMSI; luas 1.200 m², ASUMSI); tanpa batch, air di KP4 = air yang mengalir lewat. Perintah: `./scripts/demo.sh` (edge di container, image dibangun ulang), lalu `REKAM_LOG=docs/hasil/live-2026-11-14 src/sim/.venv/bin/python scripts/rekam-demo.py` (scene di Chrome headless dengan render perangkat lunak; satu citra per detik jam dinding; kecepatan rekam 30×, S1/S2/S5/S7 60×; S1 dan S2 direkam 480 s = 8 jam simulasi agar siklus batch sampai `lepas`), ringkasan: `python3 scripts/ringkas_live.py` (log MQTT `l2/status`, `kolam/status`, `gerbang/status` + kebenaran di `docs/hasil/live-2026-11-14/mqtt.jsonl.gz`; pesan L2 ≤ 2 s setelah ganti skenario tidak dihitung) · Seed: - (rekaman live).

| Skenario | Pesan L2 | Oranye > 0,188 (saat gerbang tutup) | `warna_tidak_wajar` (saat tutup) | Lolos m³ | Luapan m³ | Gerbang (menit simulasi) |
| :-- | --: | --: | --: | --: | --: | :-- |
| Normal | 47 | 0 (0) | 0 (0) | 0,00 | 0,0 | buka 4,4′ |
| S1 | 10.899 | 0 (0) | 178 (178) | 0,00 | 0,0 | L1 tutup 2,1′, buka 13,2′ dan tetap buka |
| S2 | 10.876 | 0 (0) | 0 (0) | 0,00 | 0,0 | L2 tutup 2,2′, buka 13,2′ |
| S3 | 629 | 174 (164) | 267 (257) | 0,00 | 0,0 | L1 tutup 2,1′, buka 13,1′ dan tetap buka |
| S4 | 624 | 249 (102) | 249 (102) | 18,39 | 0,0 | L2 tutup 2,4′; dibuka lagi 5× selama kejadian (3,4′ … 12,9′) |
| S5 | 1.283 | 0 (0) | 0 (0) | 0,00 | 0,0 | L2 (drift) tutup 24,9′ |
| S6 | 430 | 0 (0) | 195 (184) | 0,00 | 0,0 | L1 tutup 2,2′, buka 13,4′ |
| S7 | 5.964 | 3.726 (3.712) | 5.884 (5.770) | 3.000,11 | 3.009,6 | L1 tutup 2,1′, buka 243,2′; L2 menutup lagi 2× (KP4 masih penuh, muka 2,47 m). Berlaku (Ronde 4): luapan 3.002,3 m³, gerbang tetap terbuka setelah 243,2′ |
| S8 | 332 | 0 (0) | 0 (0) | 0,00 | 0,0 | L0 tutup 4,0′, buka 9,5′ |

- **Air normal** (normal, S5, S8; 1.661 pesan dengan kamera): indeks oranye > 0,188 pada 0 pesan (maks 0,022), `warna_tidak_wajar` 0.
- **S4**: selama air oranye di titik ukur (Fe(OH)₃ > 1 mg/L; 246 pesan) indeks oranye > 0,188 pada 215 pesan (median 0,32, maks 0,43), pertama 2,4 s jam dinding setelah air tiba; L2 menutup lewat `kamera_oranye` dan `warna air tidak wajar`, dan `kolam/status.pemicu_logam` = `["kamera"]` (batch mulai `kapur_10.5`). **Gerbang terbuka lagi selama kejadian**: setelah tertutup, kamera melihat isi KP4 (air yang ditahan) sehingga tidak lagi menahan gerbang; L2 kembali `lepas` setelah 60 s simulasi, air oranye yang masih datang lolos sampai kamera melihatnya lagi. Lima siklus buka-tutup ±1–1,4 menit simulasi memberi 18,39 m³ lolos pada 30× (rekaman sebelumnya, ketika kamera ikut menahan gerbang: 0,47 m³). Sebagian besar jeda buka berasal dari kecepatan rekam (1 citra/detik dan jendela 2 s jam dinding = 30 dan 60 s simulasi pada 30×).
- **Alarm oranye salah pada sedimen pekat** turun pada air yang mengalir: S1 0 (sebelumnya 12/910) dan S6 0 (sebelumnya 35/486), karena opasitas kini mengikuti TSS benar, bukan bacaan sensor. Pada S3 dan S7 hampir semuanya muncul saat gerbang tertutup, yaitu saat kamera melihat endapan pekat yang ditahan di KP4 (S3 164 dari 174; S7 3.712 dari 3.726); alarm itu tidak lagi menahan gerbang, tetapi tetap masuk pemicu logam KP4 (S3: `pemicu_logam` = `["kamera"]`, batch `kapur_10.5`). S1 dan S6 memberi `warna_tidak_wajar` hanya saat gerbang tertutup (AAT yang ditahan).
- **Gerbang terbuka kembali** setelah S1, S2, S3, dan S6 (L1+L2) dan tetap terbuka; S4 lihat di atas; S7 dibuka 243,2′ lalu ditutup L2 karena `warna_tidak_wajar` saat KP4 masih penuh (muka 2,47 m, di luar rentang latih kamera); berlaku: Ronde 4 (kamera diabaikan di atas 2,0 m, gerbang tetap terbuka).
- **Siklus batch penuh pada S1 dan S2** (60×): S1 `kapur_10.5` 15′ → `endap` 44′ → `asam_8.5` 164′ → `verifikasi` (lab Fe/Mn) 193′ → `lepas` 416′; S2 `kapur_10.5` 15′ → `endap` 43′ → `asam_8.5` 163′ → `verifikasi` 192′ → `lepas` 402′ (pemicu konduktivitas). Lab: S1 Fe 0,0, Mn 0,0 mg/L; S2 Fe 0,0, Mn 0,04 mg/L; keduanya `lepas`.
- **Muka air kamera vs benar**: muka benar ≤ 2,0 m (26.784 pesan, 0,80–2,00 m): selisih mutlak median 0,006 m, maks 0,07 m. Muka benar > 2,0 m (4.256 pesan, 2,00–2,47 m; S7): median 0,586 m, maks 3,02 m (kamera membaca muka negatif): di luar rentang latih 0,5–2,0 m.

**Ronde 2: tahan minimum penutupan oleh kamera (14 Nov 2026).** Setelah ronde 1, alih L2 yang disebabkan masalah kamera (`kamera_oranye`/`warna_tidak_wajar`) ditahan paling sedikit `TAHAN_KAMERA_S` = 300 s jam dinding (ASUMSI; saat gerbang tertutup kamera hanya melihat air yang ditahan, bukan air masuk), sesudah itu aturan biasa (60 s normal) berlaku; penutupan oleh masalah lain tetap 60 s. S3 dan S4 direkam ulang (stack tunggal yang dimulai bersih; rekaman ronde 2 pertama dibuang karena dua set proses simulator berjalan bersamaan). Perintah: `REKAM_LOG=docs/hasil/live-2026-11-14/ronde2-30x src/sim/.venv/bin/python scripts/rekam-demo.py s3 s4` (30×, 360 s jam dinding) dan `REKAM_LOG=docs/hasil/live-2026-11-14/ronde2-s4-1x REKAM_KEC=1 REKAM_DURASI=720 … rekam-demo.py s4` (1×, 720 s, hanya log); ringkasan `python3 scripts/ringkas_live.py <folder>/mqtt.jsonl.gz` · Seed: - (rekaman live).

| Rekaman | Oranye > 0,188 selama air oranye | Penutupan / dibuka lagi | Lama tutup (jam dinding / simulasi) | Lolos m³ | Isi KP4 maks (di atas muka dasar) |
| :-- | --: | :-- | :-- | --: | --: |
| S4 30× | 202/241 (median 0,33, maks 0,43) | L2 2,4′; buka 141,9′ (1×) | 300 s / 139,5′ | 0,01 | 488 m³ (muka 1,21 m) |
| S4 1× | 200/242 (median 0,30, maks 0,43), pertama 1,3 s | L2 2,1′; buka 7,1′; L2 tutup lagi 7,3′ sampai akhir log (12,0′) | 302 s / 5,0′, lalu ≥ 4,7′ | 0,55 | 37 m³ |
| S3 30× | – (oranye salah 149 pesan, 134 saat gerbang tutup) | L1 2,1′; buka 13,1′ | 23 s / 11,0′ | 0,00 | 210 m³ (muka 0,97 m) |

- **S4 @30×**: satu penutupan sepanjang kejadian (ronde 1: 5× buka-tutup, 18,39 m³). Tahan 300 s jam dinding = 2,5 jam simulasi pada 30×, jadi KP4 menampung 488 m³ air normal setelah kejadian lewat.
- **S4 @1×**: tahan 300 s = 5 menit simulasi, lebih pendek dari kejadian 10 menit; gerbang dibuka 7,1′ selagi air oranye masih datang, ±12 s kemudian kamera melihatnya lagi dan L2 menutup (0,55 m³ lolos). Rekaman berakhir 12,0′ saat air oranye masih di titik ukur, jadi pembukaan setelah kejadian tidak teramati.
- **Dampak tahan kamera pada S3 (trade-off)**: tidak terukur pada rekaman ini. Oranye salah S3 hampir semuanya muncul saat gerbang sudah ditutup L1, ketika masalah kamera diabaikan, sehingga tidak ada penutupan oleh kamera; gerbang dibuka 13,1′ seperti ronde 1 dan isi KP4 maks 210 m³ (ronde 1: 208 m³). Pemicu `kamera` tetap memaksa batch S3 ke `kapur_10.5`. Bila oranye salah muncul saat gerbang terbuka (sedimen pekat di air yang mengalir), penutupan akan ditahan ≥ 300 s dan KP4 terisi lebih cepat (S4 30× di atas: 488 m³ selama tahan); S7 (penutupan lagi oleh `warna_tidak_wajar` saat KP4 penuh) tidak direkam ulang (kemudian direkam ulang, lihat Ronde 4).

**Ronde 3 (USANG, digantikan Ronde 4): S7 dengan tahan kamera 300 s (14 Nov 2026).** Stack tunggal yang dimulai bersih (satu backend, node, simulator, edge; diperiksa sebelum mulai). Rekaman S7 diperpanjang ke 600 s jam dinding (60×, selang 2 s) agar penutupan setelah kejadian dan tahannya terekam (rekaman 270 s pertama berakhir tepat saat L2 menutup lagi pada 244,6′ dan dibuang). Perintah: `REKAM_LOG=docs/hasil/live-2026-11-14/ronde3-s7 src/sim/.venv/bin/python scripts/rekam-demo.py s7`; `python3 scripts/ringkas_live.py docs/hasil/live-2026-11-14/ronde3-s7/mqtt.jsonl.gz` · Seed: - (rekaman live).

| S7 @60× | Ronde 1 (tanpa tahan) | Ronde 3 (tahan kamera 300 s) |
| :-- | :-- | :-- |
| Gerbang | L1 tutup 2,1′, buka 243,2′; L2 menutup lagi 2× (244,6′ dan 248,3′, masing-masing ±1 menit) | L1 tutup 2,2′, buka 243,2′; L2 (`warna_tidak_wajar`) tutup 244,6′ selama 300 s jam dinding = 277,1′ simulasi, buka 521,8′, tutup lagi 524,0′ sampai akhir log (546,5′) |
| Luapan | 3.009,6 m³ | 3.000,6 m³ saat kejadian (sampai buka 243,2′) + 1.041,1 m³ setelah kejadian = **4.041,7 m³** pada akhir log |
| Lolos (air tidak memenuhi baku mutu) | 3.000,11 m³ | 2.999,24 m³ (luapan setelah kejadian = air yang memenuhi baku mutu, tidak menambah lolos) |
| Kamera saat KP4 penuh (muka ≥ 2,46 m) | – | 10.777 pesan: `warna_tidak_wajar` 10.777, oranye > 0,188 7.814 |
| Muka kamera > 2,0 m | median 0,586 m, maks 3,02 m | 11.358 pesan: median 0,586 m, maks 3,02 m |

Setelah kejadian, KP4 masih penuh (2,47 m) dan di luar rentang kamera, sehingga setiap pembukaan gerbang segera ditutup lagi oleh `warna_tidak_wajar` dan ditahan ≥ 300 s; selama itu air masuk yang sudah normal melimpas lewat pelimpah. Siklus batch tetap berjalan (`kapur_10.5` 245′ → `endap` 274′ → `asam_8.5` 394′ → `verifikasi` 424′), tetapi KP4 baru dikosongkan setelah verifikasi, jadi siklus tutup–luapan berulang selama KP4 penuh.

**Ronde 4 (berlaku): kamera diabaikan di atas rentang latih (14 Nov 2026).** Bila muka air telemetri node > 2,0 m (`MUKA_KAMERA_MAKS_M` = batas atas rentang latih citra `dataset_citra.MUKA_AIR_M`, ASUMSI), masalah kamera tidak ikut keputusan L2 dan kamera tidak menambah `pemicu_logam`; `l2/status.kamera` tetap diterbitkan dengan `di_luar_rentang: true`, dan simulator membaca indeks oranye bertanda itu sebagai 0. Image edge dibangun ulang; satu stack bersih (diperiksa satu backend, node, simulator, edge) untuk S7, lalu satu stack bersih lagi setelah perbaikan simulator. Perintah: `REKAM_LOG=docs/hasil/live-2026-11-14/ronde4-s7 … rekam-demo.py s7` (60×, 600 s) dan `REKAM_LOG=docs/hasil/live-2026-11-14/ronde4-s4-30x … rekam-demo.py s4` (30×, 360 s; cek regresi); `python3 scripts/ringkas_live.py <folder>/mqtt.jsonl.gz` · Seed: - (rekaman live).

| S7 @60× | Berlaku (Ronde 4) |
| :-- | :-- |
| Gerbang | L1 tutup 2,2′, buka 243,2′ dan **tetap terbuka** sampai akhir log (544,0′); tidak ada penutupan ulang |
| Luapan | **3.002,3 m³** (3.002,25 sampai gerbang dibuka; +0,06 setelahnya) |
| Lolos (air tidak memenuhi baku mutu) | 2.999,67 m³ |
| Kamera pada muka > 2,0 m | 11.310 pesan: `warna_tidak_wajar` 11.310 dan oranye > 0,188 3.677, semuanya diabaikan (pemicu `kamera` 0); selisih muka kamera median 3,02 m |
| Siklus KP4 | `kapur_10.5` 245′ → `endap` 274′ → `asam_8.5` 394′ → `verifikasi` 424′; pemicu `konduktivitas`, `ph` (tanpa `kamera`) |

Cek regresi S4 @30× (muka < 2,0 m, aturan baru tidak aktif): oranye > 0,188 pada 203/241 pesan selama air oranye (median 0,32, maks 0,43); satu penutupan L2 2,4′, tahan 300 s / 140,3′, buka 142,7′; 0,01 m³ lolos; isi KP4 maks 491 m³; pemicu `kamera`, batch `kapur_10.5`. Sama dengan Ronde 2.

**Rekaman 17 Nov 2026 (berlaku untuk mock scene `?mock=demo-sX`).** Semua skenario direkam ulang dari satu stack bersih (satu backend, node, simulator, edge container; diperiksa sebelum mulai) agar mock memuat `kolam/status.lab_terakhir` dan `alarm_operator` (tindak lanjut lab harian dan alarm operator, commit 524a4ac–40d6033) serta kurva Mn Fig. 1 [T17] (cb4e4e4). Aturan kamera sama dengan Ronde 4. Rekaman live tidak deterministik (jeda MQTT, jam dinding, render kamera), jadi angkanya bergeser sedikit dari rekaman 14 Nov.
Perintah: `REKAM_LOG=docs/hasil/live-2026-11-17 src/sim/.venv/bin/python scripts/rekam-demo.py`; `python3 scripts/ringkas_live.py docs/hasil/live-2026-11-17/mqtt.jsonl.gz` · Seed: - (rekaman live).

| Skenario | Kecepatan | Gerbang (menit simulasi) | Siklus KP4 | Lolos m³ | Luapan m³ | Pembanding 14 Nov |
| :-- | :-- | :-- | :-- | --: | --: | :-- |
| S1 | 60× | L1 tutup 2,2′, buka 13,2′ | `kapur_10.5` 15′ → `endap` 36′ → `asam_8.5` 156′ → `verifikasi` 177′ → `lepas` 355′; lab Fe 0,0, Mn 0,04 mg/L | 0,00 | 0,0 | `lepas` 416′ |
| S2 | 60× | L2 tutup 2,2′, buka 13,1′ | `kapur_10.5` 14′ → `endap` 43′ → `asam_8.5` 163′ → `verifikasi` 192′ → `lepas` 429′; lab Fe 0,0, Mn 0,0 mg/L | 0,00 | 0,0 | `lepas` 402′ |
| S3 | 30× | L1 tutup 2,1′, buka 13,1′; isi KP4 maks 210 m³ | pemicu `kamera` → `kapur_10.5` | 0,00 | 0,0 | oranye salah 125/4.147 pesan (124 saat tutup) vs 149/4.105 |
| S4 | 30× | L2 tutup 2,4′, tahan 300 s / 142,7′, buka 145,1′; isi KP4 maks 499 m³ | pemicu `kamera` → `kapur_10.5` 146′ | **0,03** | 0,0 | 0,01 m³, 488 m³ (Ronde 2) |
| S5 | 60× | L2 (drift) tutup 25,4′ | – | 0,00 | 0,0 | sama |
| S6 | 30× | L1 tutup 2,2′, buka 13,4′ | pemicu `konduktivitas`, `ph` → `kapur_10.5` | 0,00 | 0,0 | sama |
| S7 | 60× | L1 tutup 2,2′, buka 243,2′, tetap terbuka | `kapur_10.5` 245′ → … → `verifikasi` 424′ → `lepas` 552′ | 2.999,60 | 3.002,2 | 3.002,3 m³ (Ronde 4) |
| S8 | 20× | L0 tutup 4,0′, buka 9,5′ | – | 0,00 | 0,0 | sama |

- S4 @30×: indeks oranye > 0,188 pada 224 dari 240 pesan selama air oranye (median 0,33, maks 0,43), deteksi pertama 5,2 s jam dinding setelah air tiba (Ronde 2: 2,4 s). Lolos 0,03 m³ (14 Nov: 0,01 m³); dugaan (belum diperiksa per pesan): deteksi pertama yang lebih lambat membuat lebih banyak air oranye lewat sebelum gerbang menutup. Kedua rekaman berada di orde 0,01 m³.
- S4 sempat memulai batch `kapur_8.5` pada menit 2 dari ±5 m³ air yang tertampung saat gerbang di posisi awal `alih` (reset skenario); batch itu dibatalkan saat kamera menutup gerbang (air baru masuk) dan tidak tampak di panel karena fase segera kembali ke `menampung`. Artefak pergantian skenario, bukan perilaku saat kejadian.
- Air normal (normal, S5, S8; 1.647 pesan dengan kamera): indeks oranye > 0,188 pada 0 pesan (maks 0,022). Muka kamera vs benar pada muka ≤ 2,0 m: selisih median 0,006 m, maks 0,07 m.
- Rekaman S4 1× (0,55 m³) tidak diulang; angkanya tetap dari Ronde 2.

**Latensi L2 per pesan** (masukan sintetis, jalur kode sama dengan node L2; container dibangun ulang dari kode saat ini).
Perintah: `cd src/edge && .venv/bin/python -m riverguard_edge.bench`; `docker compose run --rm --entrypoint python edge -m riverguard_edge.bench`; `docker run --rm --cpus 0.5 --memory 256m --entrypoint python edge-edge -m riverguard_edge.bench` · Seed: 0 (`random.Random(0)` di `bench.py`).

| Lingkungan | Telemetri p50 / p95 | Citra 320×240 p50 / p95 | Memori puncak |
| :-- | :-- | :-- | :-- |
| Laptop, tanpa batas | 1,31 / 1,84 ms | 3,85 / 4,51 ms | 100,5 MiB |
| Container 1 CPU, 1 GiB | 1,37 / 1,95 ms | 4,01 / 4,52 ms | 98,7 MiB |
| Container 0,5 CPU, 256 MiB | 3,62 / 53,41 ms | 9,25 / 59,53 ms | 100,3 MiB |

Diukur ulang 14 Nov 2026 (model anomali baru), segera setelah evaluasi 20 seed selesai; dua ulangan laptop berikutnya memberi telemetri 1,26 / 1,36–1,38 ms dan citra 3,69–3,70 / 3,92–4,06 ms, jadi angka ±30 % di atas run 13 Nov mencerminkan keadaan mesin, bukan model. Pada 0,5 CPU, p95 telemetri dan citra naik ke ±53–60 ms (kuota CPU habis). Latensi `l2/status` lebih tinggi saat demo live (tidak dicatat ke log), karena CPU dipakai bersama simulator, broker, backend, dan browser. Tidak ada klaim kesetaraan dengan perangkat edge industri tertentu.

**FPS scene 3D** (`scripts/ukur-fps.py`, Chrome headless dengan GPU, 30 s setelah pemanasan 10 s; rekaman S4 lewat `vite preview`; renderer ANGLE / Mesa Intel Iris Xe).
Perintah: `src/sim/.venv/bin/python scripts/ukur-fps.py "http://127.0.0.1:4173/?mock=demo-s4" 1920 1080` (dan dengan `TANPA_BATAS=1`) · Seed: - (rekaman).

| Ukuran | Mode | FPS median | FPS minimum |
| :-- | :-- | --: | --: |
| 1920×1080 | dibatasi 60 per detik | 60 | 60 |
| 1920×1080 | tanpa batas (kapasitas render) | 515,5 | 489 |
| 1920×1080 | dibatasi 60, stack live `/scene/`, gaya teknis + pulsa aliran + penanda aktif (19 Nov 2026) | 60 | 59 |

Baris terakhir: `src/sim/.venv/bin/python scripts/ukur-fps.py http://127.0.0.1:8000/scene/` (Chrome headless + GPU, Intel Iris Xe), setelah fitur presentasi scene 3D (pulsa aliran, garis tepi 2 pass, grid, penanda). Target ≥ 30 FPS terpenuhi pada laptop ini; laptop presentasi belum diukur.

## Batasan yang harus disebut saat presentasi

1. **Tanpa validasi fisik.** Tidak ada perangkat, sensor, kamera, atau air tambang nyata; semua angka adalah kinerja di bawah asumsi simulator.
2. **Populasi RQ1 adalah ASUMSI** (`batch_acak`: sebaran pH, Fe, Mn, sulfat, TSS, fraksi Fe teroksidasi). Cakupan pemicu 96–98 % dan angka Fe/Mn adalah sifat populasi itu, bukan statistik lapangan; ulangan galat tidak independen.
3. **Target nol lepas palsu tidak tercapai.** Kebijakan lab paling ketat masih melepas 227/4.580 (4,96 %) batch tidak memenuhi pada seed uji, seluruhnya Fe/Mn dari komposisi Mn tinggi tanpa pemicu yang menahan; harga tahan palsu 30 %.
4. **v_s hidroksida ASUMSI dengan tebing**: pada v_s × 0,5, lepas siklus pertama S1/S2 turun 100 % → 0 %. Seluruh hasil siklus bergantung pada nilai ini.
5. **K_NTU 1,5 mg/L per NTU** (TSS dari turbiditas) adalah ASUMSI; lepas palsu pH/TSS seluruhnya berasal dari TSS.
6. **Data pengendapan [T8] berasal dari air bauksit**, bukan air tambang batubara.
7. **Kurva kapur [T2] hanya cocok pada satu titik** (pH 3 → 6,32 pada CaO 0,30 g/L) dengan komposisi yang disetel (S11-a); titik lain kurva tidak cocok (model 6,0–6,2 vs lapangan 3,35–5,01).
8. **Konstanta Singer–Stumm semi-terverifikasi** (via PHREEQC); konduktivitas tanpa koreksi kekuatan ion.
9. **CV hanya pada citra render** (*domain gap*: tanpa pantulan, derau kamera, atau air nyata). Hyperparameter dipilih pada seed 1; `ORANYE_AMBANG` 0,188 = ambang seed 1 = nilai terendah dari 20 seed (0,188–0,287). Warna tidak dinilai pada ±57 % citra deret (malam, matahari rendah); `warna_tidak_wajar` memberi 6 acara alarm salah per hari di sekitar tengah hari. Pada rekaman live (muka dasar KP4 0,8 m; tahan kamera 300 s) S4 terdeteksi lewat indeks oranye: 202/241 pesan selama air oranye pada 30× dan 200/242 pada 1× (Ronde 2; cek Ronde 4: 203/241).
10. **Data latih anomali memuat jadwal gerbang acak** (debit 0, muka air 0,8–2,47 m; ASUMSI). Akibatnya S3 (debit ×6) tidak terdeteksi L2. Model anomali dilatih ulang 14 Nov 2026 setelah muka dasar KP4 berubah (0 → 0,8 m); angka RQ3 L2/S9 di atas berasal dari model baru.
11. **Alarm salah L2 pada S9: 6/20 run** (maks 1,43 per hari), dengan atau tanpa elektroda kedua; jumlah run tidak berubah dengan elektroda kedua, jadi aturan drift bukan sebab utama; sebab tidak dicatat evaluator.
12. **Pemicu konduktivitas memakai baseline dua rezim ASUMSI** (0,5 lonjakan dari air normal, 0,5 AAT menerus).
13. **Waktu jar-test ASUMSI** (titrasi teraerasi 30 mnt + jar flokulan 30 mnt); waktu lab Fe/Mn 4 jam mengasumsikan lab internal tambang. Efek flokulan biner di model.
14. **Fe/Mn tanpa sensor online**: hanya lewat lab; pemicu logam adalah proksi.
15. Elektroda pH kedua hanya diuji offline (node virtual belum mengirim `ph_b`); dua elektroda hanya menunjukkan ketidakcocokan, bukan elektroda mana yang salah, dan drift identik pada keduanya tidak terdeteksi.
16. ML dosis tidak mempercepat siklus (aerasi 30 mnt dominan); hanya satu jenis penyangga lain (bikarbonat) yang diuji.
17. **Sedimen pekat yang ditahan di KP4 memicu alarm oranye salah pada scene live**: S3 149/4.105 pesan L2 di atas ambang oranye (134 saat gerbang tertutup; Ronde 2, 30×); S7 3.677/13.024 (Ronde 4), semuanya pada muka > 2,0 m dan diabaikan. Alarm itu tidak menahan gerbang, tetapi pemicu `kamera` memaksa batch ke tahap pH 10,5 dan lab Fe/Mn (biaya kapur, asam, dan uji lab bertambah). Pada S7 alarm itu kini diabaikan karena muka air > 2,0 m (Ronde 4); pada S3 (muka maks 0,97 m) tetap berlaku.
18. **Muka dasar KP4 0,8 m dan luas KP4 1.200 m² adalah ASUMSI** (volume mati di bawah ambang outlet; muka maks ≈ 2,47 m pada rambu 0–2,5 m). Model anomali L2 dilatih ulang setelah perubahan muka dasar; angka RQ3 L2/S9 di atas berasal dari model baru.
19. **Kamera membidik KP4, bukan air yang masuk**: setelah gerbang tertutup kamera hanya melihat air yang ditahan. Tanpa penanganan, S4 membuka-tutup 5× (18,39 m³ lolos @30×, ronde 1). Dengan tahan kamera 300 s jam dinding (`TAHAN_KAMERA_S`, ASUMSI): @30× 0,01–0,03 m³ lolos (rekaman 14 dan 17 Nov), tetapi gerbang tertutup 2,5 jam simulasi dan KP4 menampung 488 m³ air yang sebenarnya sudah normal; @1× tahan 5 menit lebih pendek dari kejadian 10 menit, gerbang dibuka sekali di tengah kejadian (0,55 m³ lolos). Oranye salah dari sedimen pekat yang mengalir lewat gerbang terbuka akan menahan gerbang ≥ 300 s juga (tidak muncul pada rekaman S3).
20. **Tata letak 3D**: Batch KP4 diolah terisolasi dari outlet (pintu inlet/bypass KP3→S tidak digambar di 3D); pengenceran pulsa oleh volume mati KP4 (±960 m³) tidak dimodelkan — pulsa tiba di S tanpa pengenceran (konservatif untuk deteksi).
21. **Kamera muka air**: valid pada rentang latih 0,5–2,0 m; di atas 2,0 m (zona alarm 80 % ≈ 2,13 m dan penuh 2,47 m) pembacaan tidak andal — muka air untuk kendali tetap dari sensor level node, kamera hanya pembanding. Edge L2 kini mengabaikan kamera (keputusan dan pemicu logam) bila muka air node > 2,0 m dan menandainya `kamera.di_luar_rentang`; rekaman S7 (Ronde 4): 11.310 pesan di atas 2,0 m (semuanya `warna_tidak_wajar`, selisih muka median 3,02 m) diabaikan, gerbang tetap terbuka setelah kejadian dan luapan 3.002,3 m³. Akibatnya, air Fe(OH)₃ yang tiba saat KP4 > 2,0 m tidak dapat dideteksi kamera. Keputusan 'di luar rentang' memakai satu sensor muka air node; bila sensor itu macet di atas 2,0 m, deteksi Fe(OH)₃ oleh kamera mati tanpa alarm.
22. **Kurva Mn** = Fig. 1 [T17] (pH 3,5–8,2, didigitasi ±1 %; AAT ber-Fe 280 mg/L, penyisihan di bawah pH 8,2 kemungkinan ko-presipitasi pada Fe(OH)₃, dipakai untuk semua air) + lengkap pada pH 10,5 (kutipan sekunder). Sensitivitas lengkap pada pH 9,5: lepas palsu Fe/Mn 425/720 → 420/680. Endapan Mn satu arah (tidak larut kembali saat pH diturunkan) tetap ASUMSI.
23. **Tanpa pengenceran; laju pelepasan KP4 dibatasi (18 Nov 2026).** Bak air bersih di scene hanya pelarut bahan kimia; mengencerkan air limbah untuk memenuhi baku mutu dilarang (PP 22/2021 Pasal 138 ayat (2) huruf h angka 2). Karena pelepasan dadakan dilarang (huruf h angka 1), pelepasan KP4 lewat gerbang kini dibatasi `q_lepas_m3_jam` ±208 m³/jam (setara debit rancangan, ASUMSI; batas sebenarnya dari persetujuan teknis), sehingga debit di gerbang ≤ 2 × debit rancangan (sebelumnya 500 m³/jam, ±3,4 ×). Pompa kembali ke KP1 tetap 500 m³/jam. Jendela `evaluasi s7` diperpanjang dari 18 ke 36 jam agar pengurasan 5.000 m³ selesai; hasil S7 (KP4 2.000 dan 6.000 m³) dan S10 identik dengan sebelumnya. Rekaman demo scene 3D dibuat sebelum perubahan ini, jadi durasi fase lepas di rekaman masih memakai 500 m³/jam.
24. **Uji ulang 7 kali**: bacaan TSS dari turbiditas menyimpang 27,3 % (> 10 %); metrik lain ≤ 8,2 % (bagian "Uji ulang 7 kali").

## Waktu jalan evaluasi

Perintah: masing-masing perintah di atas, dibungkus pencatat waktu · Seed: seperti di atas.
Waktu dinding per perintah (13 Nov 2026, dua perintah berjalan bersamaan kecuali bench dan FPS; beban mesin 13–26). Perintah edge yang diulang 14 Nov 2026 (Task 6c, juga dua bersamaan) memakai waktu baru.

| Perintah | Waktu | Perintah | Waktu |
| :-- | --: | :-- | --: |
| `evaluasi rq1-fe-mn` | 1.315 s | `cv --seeds 20` | 2.306 s |
| `evaluasi lab` | 738 s | `cv --deret` (seed 2) | 336 s |
| `evaluasi rq1` | 230 s | `cv` deret seed 1 | 173 s |
| `evaluasi rq1-tanpa-pemicu` | 234 s | `evaluasi_l2` | 358 s |
| `evaluasi matriks` | 120 s | `evaluasi_l2 ganda` | 299 s |
| `evaluasi dosing` | 212 s | `evaluasi_l2 s9` | 661 s |
| `evaluasi siklus` | 199 s | `evaluasi_l2 s9 ganda` | 422 s |
| `evaluasi sensitivitas` | 217 s | `evaluasi_sensor` | 328 s |
| `evaluasi hidroksida` | 112 s | `evaluasi_sensor ganda` | 161 s |
| `evaluasi s10` | 38 s | `bench` (laptop / 1 CPU / 0,5 CPU) | 12 / 14 / 61 s |
| `evaluasi kolam` | 31 s | `scripts/rekam-demo.py` (14 Nov, S1/S2 480 s; ronde 2: S3+S4 30× ±13 mnt, S4 1× 12 mnt; ronde 3: S7 600 s; ronde 4: S7 600 s ×2, S4 30× 360 s) | 1.536 s (rentang log MQTT, tanpa start Chrome dan S11) |
| `evaluasi s7` | 16 s | `ukur-fps.py` (× 2) | 42 / 41 s |
| | | `anomali` (latih ulang) | 163 s |
| `evaluasi sampel`, `keputusan` | < 1 s | `dosis_ml` | tidak dijalankan ulang (Task 10) |
