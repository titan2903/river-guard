# Edge AI RIVER-GUARD (L2)

Lapis L2 (proposal §4.4–4.6) untuk air tambang batubara di titik penaatan KP4. `node_l2.py` berlangganan telemetri dan citra kamera lewat MQTT, lalu menerbitkan `l2/status`, perintah gerbang `sumber: "L2"`, dan heartbeat untuk watchdog L0 (topic: `docs/skema-mqtt.md`). Telemetri yang diproses cukup berisi `ph`, `konduktivitas_us_cm`, `turbiditas_ntu`, `debit_m3_hari`, `muka_air_m` (`tss_mg_l`, `ph_b`, dan kamera opsional); telemetri tanpa field itu diabaikan dan dicatat sekali di log (level debug). Tanpa citra kamera atau tanpa `model/cv.json`, `l2/status.kamera` = `null` dan node tetap berjalan. Di dalamnya ada tiga modul:

| Modul | Isi | Keputusan |
| :-- | :-- | :-- |
| `cv.py` | Indeks kekeruhan, indeks oranye (Fe(OH)₃ "yellow boy"), dan muka air dari citra kamera rambu duga KP4 (OpenCV, metode klasik; Task 9) | Oranye (indeks > `ORANYE_AMBANG`) → `alih` + `pemicu_logam: ["kamera"]` di `l2/status`; warna tidak wajar → `alih`. Saat gerbang tertutup (`gerbang/status`), kamera menilai air yang ditahan di KP4: tidak memperpanjang `alih` (tetap di `pemicu_logam`); citra yang tiba < 2 s setelah gerbang terbuka diabaikan (`KAMERA_SEGAR_S`, ASUMSI). Alih karena kamera ditahan ≥ 300 s jam dinding (`TAHAN_KAMERA_S`, ASUMSI: saat tertutup kamera tidak melihat air masuk). Muka air telemetri > 2,0 m (`MUKA_KAMERA_MAKS_M` = batas atas rentang latih citra): kamera diabaikan untuk keputusan dan `pemicu_logam`, ditandai `kamera.di_luar_rentang` |
| `anomali.py` | Isolation Forest pada pH, konduktivitas, turbiditas, debit, dan muka air KP4, **diekspor ke ONNX** dan dijalankan dengan ONNX Runtime | Anomali (8 pesan berturut) → `alih` |
| `drift.py` | Kesehatan sensor pH: macet, drift (konsistensi pH–konduktivitas), fouling (t90 respons) | Macet/drift → `alih` + alarm kalibrasi; fouling → alarm perawatan |
| `keputusan.py` | Aturan keputusan L2, dipakai **bersama** oleh `node_l2` (live) dan `evaluasi_l2` (offline) | Kembali `lepas` setelah tidak ada masalah selama 60 s; alih karena kamera paling sedikit 300 s jam dinding |

Gerbang menggabungkan L1 dan L2: `alih` bila salah satu meminta.

```bash
cd src/edge
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q tests
.venv/bin/python -m riverguard_edge.node_l2 --lokasi demo          # node L2 (biasanya lewat scripts/demo.sh)

# latih ulang model (hasil disimpan di riverguard_edge/model/)
.venv/bin/python -m riverguard_edge.cv --data ../../data/citra      # CV; citra dari src/sim + src/scene3d
.venv/bin/python -m riverguard_edge.anomali                         # Isolation Forest -> anomali.onnx (±5 menit)
.venv/bin/python -m riverguard_edge.dosis_ml                        # ML dosis kapur -> dosis_*.onnx + evaluasi RQ2 (±10–20 menit, paralel)
.venv/bin/python -m riverguard_edge.dosis_ml berpasangan            # uji Wilcoxon berpasangan vs jar-test, perlu dosis_*.onnx (±6 menit, paralel)

# evaluasi
.venv/bin/python -m riverguard_edge.evaluasi_sensor                 # drift/fouling/macet pH pada latar konstan, 20 seed
.venv/bin/python -m riverguard_edge.evaluasi_l2                     # L1 vs L1+L2 (S1–S4, S5, S5b, pH macet), latar bervariasi
.venv/bin/python -m riverguard_edge.evaluasi_l2 s9                  # S9: 7 hari × 20 seed (±10 menit, paralel)
.venv/bin/python -m riverguard_edge.evaluasi_l2 ganda               # sama, dengan elektroda pH kedua (juga: s9 ganda, evaluasi_sensor ganda)
.venv/bin/python -m riverguard_edge.bench                           # latensi p50/p95
```

Modul pelatihan dan evaluasi mengimpor simulator dari `src/sim` (`offline.py`: `Simulator` + `sensor_default`, nilai sama dengan `node_mqtt`). Container hanya berisi runtime: ONNX Runtime, OpenCV, paho, tanpa scikit-learn.

## Container dengan batas sumber daya (§4.6 "Deployment edge")

```bash
docker compose up -d --build                                                    # node L2, 1 CPU / 1 GiB, network host
docker compose run --rm --entrypoint python edge -m riverguard_edge.bench       # latensi di dalam batas tersebut
docker run --rm --cpus 0.5 --memory 256m --entrypoint python edge-edge -m riverguard_edge.bench
```

| Lingkungan | Telemetri p50 / p95 | Citra 320×240 p50 / p95 | Memori puncak |
| :-- | :-- | :-- | :-- |
| Laptop, tanpa batas | 1,31 / 1,84 ms | 3,85 / 4,51 ms | 100,5 MiB |
| Container 1 CPU, 1 GiB | 1,37 / 1,95 ms | 4,01 / 4,52 ms | 98,7 MiB |
| Container 0,5 CPU, 256 MiB | 3,62 / 53,41 ms | 9,25 / 59,53 ms | 100,3 MiB |

Run 14 Nov 2026 (model anomali dilatih ulang), segera setelah evaluasi 20 seed; ulangan laptop berikutnya: telemetri 1,26 / 1,36–1,38 ms, citra 3,69–3,70 / 3,92–4,06 ms.

Masukan bench sintetis (biaya komputasi tidak bergantung pada nilainya). Saat live, latensi p95 yang dilaporkan `l2/status` lebih tinggi karena CPU dipakai bersama simulator, broker, backend, dan browser. ONNX Runtime mencetak peringatan "Failed to persist telemetry device ID" di container (pengguna `nobody` tanpa folder rumah). Telemetri ORT dimatikan lewat `disable_telemetry_events()`.

## Anomali multivariat (ONNX)

Fitur (`NAMA_FITUR`): pH, konduktivitas, turbiditas, debit, muka air KP4. Konduktivitas membuat air asam tambang yang lolos ambang pH L1 (S2: pH 6,5 dengan sulfat dan Mn tinggi) tetap dapat tampak sebagai anomali. Dilatih pada air normal bervariasi (`skenario.normal_bervariasi`, ASUMSI) lewat simulator dan sensor virtual, seed latih 1000–1009. Data latih memakai jadwal gerbang acak (`anomali._gerbang`, berganti tiap 0,5–3 jam; ASUMSI), sehingga debit 0 (gerbang tertutup) dan muka air KP4 0,8–2,47 m (muka dasar 0,8 m + isi; ASUMSI) termasuk keadaan normal: di live gerbang tertutup saat mulai (fail-safe L0) dan setelah kejadian, dan tanpa itu L2 akan menahan `alih` terus. Akibatnya debit dan muka air hanya menandai nilai di luar rentang operasi (mis. debit ×6 saat hujan S3). Ambang = skor minimum pada validasi (seed 2000–2004) − 0,01, ditetapkan sebelum pengujian. Dilatih ulang 14 Nov 2026 setelah KP4 diberi muka dasar 0,8 m (ambang −0,1457; sebelumnya −0,1477).

Hasil pada seed uji 0–19 (run 14 Nov 2026, model dilatih ulang; tabel di `docs/hasil-evaluasi.md` RQ3): S1 dan S2 20/20 lewat anomali dalam 0,2 menit (S2 lolos L1); S3 0/20 (L1 turbiditas yang menangkap); macet 20/20 dalam 0,6 menit; drift pada latar bervariasi satu elektroda 8/20 (+1 pH/jam) dan 6/20 (−0,5 pH/jam), dua elektroda 20/20 (24,1 / 41,9 menit). S9 (7 hari × 20 seed): L2 punya ≥ 1 alarm salah pada 6/20 run (maks 1,43 per hari; dua elektroda juga 6/20, maks 1,29); sebab per alarm belum dicatat evaluator. S4 ("yellow boy") di `evaluasi_l2` tidak terdeteksi tanpa kamera (dua elektroda 0/20; satu elektroda 1/20 lewat aturan drift, bukan Fe); dengan kamera, indeks oranye render air S4 berada di atas `ORANYE_AMBANG` (bagian CV).

## ML usulan dosis kapur (RQ2)

`dosis_ml.py` mengusulkan dosis kapur Ca(OH)₂ (g/L) untuk batch air asam tambang di KP4, membandingkan regresi linear dengan Gradient Boosting (ONNX). Target = dosis yang membawa air **teraerasi** 30 menit (Fe²⁺ teroksidasi, keasaman laten hidrolisis ikut terhitung; sama dengan titik jar-test di `riverguard_sim.dosing`, ASUMSI §5.8) ke pH 8,5, dicari dengan bisection pada kimia simulator. Fitur:
- **sensor**: pH, konduktivitas, turbiditas batch (derau pH 0,03; κ 1 %; turbiditas 5 %, ASUMSI);
- **parsial**: sensor + pH sub-sampel teraerasi setelah 3 langkah kapur 0,1 / 0,2 / 0,3 g/L, dengan galat sampel 5 % dan derau pH seperti jar-test.

Data = AAT acak, sebaran sama dengan `riverguard_sim.evaluasi.batch_acak` (ASUMSI, bukan data tambang). Latih: sulfat 1–30 mM, Fe 0–1 mM, Mn 0–0,5 mM, TSS 100–2.000 mg/L, pH 2,5–8,0, karbonat 2 mM. Uji: *dalam rentang* (rentang sama, seed lain), *di luar rentang* (sulfat 30–60 mM, Fe 1–2 mM), *penyangga lain* (alkalinitas bikarbonat 5–20 mM, kapasitas penyangga yang tidak ada di data latih). Model dosis hanya dipakai untuk evaluasi, tidak di demo live; `dosis_*.onnx` di-commit agar `dosis_ml berpasangan` dapat dijalankan tanpa melatih ulang.

Evaluasi di KP4 (batch) memakai `jartest_umpan_balik` dan `pid` dari simulator: usulan ML menjadi dosis feedforward (90 %), lalu PID atau umpan balik titrasi ulang mengoreksi. Jar-test penuh dan ML + parsial ditambah 30 menit (satu seri titik teraerasi sebelum feedforward); titrasi ulang umpan balik tidak ditambahkan (ASUMSI). Run 13 Nov 2026: latih n = 2.000 (seed 1); galat dosis n = 400 per uji (seed 777–779); KP4 S1/S2 20 seed (0–19), batch acak 30 per uji (seed 900–902). Tabel lengkap di `model/dosis_hasil.json`; angka ringkas di `docs/hasil-evaluasi.md` (RQ2), disalin dari kedua JSON tanpa melatih ulang.

Ringkas: galat dosis absolut median dalam rentang linear 0,020 g/L, GBR sensor 0,013, GBR parsial 0,0042 (dosis median ±0,08 g/L). Di luar rentang GBR sensor tidak lebih baik dari linear (0,046 vs 0,035), GBR parsial 0,0073; pada penyangga bikarbonat model sensor meleset ±0,24 g/L dan GBR parsial 0,078. Di KP4 semua batch berakhir pada pH 8,5 ± 0,2 (kolom `tercapai` = pH akhir, setelah koreksi asam bila perlu); overshoot terjadi di antaranya. PID dan FF sensor + PID ±35 menit lebih cepat dari jar-test penuh (yang menunggu 30 menit aerasi) tetapi memakai sedikit lebih banyak kapur dan melampaui target (pH maks median 8,7–9,7, lalu asam). Pengecualian: pada penyangga bikarbonat selisihnya hanya 20–26 menit dan overshoot kecil (pH maks median 8,53), karena penyangga meredam kurva titrasi. Selisih itu sebagian besar 30 menit aerasi jar-test. ML + 3 titik parsial tidak berbeda bermakna (Bonferroni) dari jar-test penuh dalam waktu, dan kapurnya juga tidak berbeda bermakna pada kelima kasus (p 0,009–0,622); langkah titrasinya lebih sedikit (S1: 6 vs 15; bikarbonat: 9 vs 20). Model dilatih ulang 15 Nov 2026 setelah kurva Mn [T17] Fig. 1 dipakai di simulator.

**Uji berpasangan** (`dosis_ml berpasangan`, hasil di `model/dosis_berpasangan.json`). Semua metode memakai batch, fitur, dan *seed* yang sama, sehingga tiap metode dibandingkan per batch dengan jar-test penuh memakai uji Wilcoxon signed-rank dua sisi (scipy). Selisih = metode − jar-test. Batch yang tidak tercapai memakai waktu = batas 4 jam. 40 uji; batas Bonferroni p < 0,00125.

| Kasus | Metode (vs jar-test penuh) | Besaran | n | Selisih median | Metode lebih kecil | p (Wilcoxon) |
| :-- | :-- | :-- | --: | --: | --: | --: |
| S1 AAT pH 2,57 (skenario.py) | PID | waktu (menit) | 20 | -34,167 | 20/20 | < 0,001 |
| S1 AAT pH 2,57 (skenario.py) | PID | kapur (g/L) | 20 | 0,004 | 0/20 | < 0,001 |
| S1 AAT pH 2,57 (skenario.py) | FF linear (sensor) + PID | waktu (menit) | 20 | -42,333 | 20/20 | < 0,001 |
| S1 AAT pH 2,57 (skenario.py) | FF linear (sensor) + PID | kapur (g/L) | 20 | 0,006 | 0/20 | < 0,001 |
| S1 AAT pH 2,57 (skenario.py) | FF ML sensor + PID (ML-only) | waktu (menit) | 20 | -41,0 | 20/20 | < 0,001 |
| S1 AAT pH 2,57 (skenario.py) | FF ML sensor + PID (ML-only) | kapur (g/L) | 20 | 0,018 | 0/20 | < 0,001 |
| S1 AAT pH 2,57 (skenario.py) | FF ML + 3 titik kapur teraerasi + umpan balik | waktu (menit) | 20 | 0,0 | 9/20 | 0,620 |
| S1 AAT pH 2,57 (skenario.py) | FF ML + 3 titik kapur teraerasi + umpan balik | kapur (g/L) | 20 | -0,0 | 10/20 | 0,622 |
| S2 AAT separuh ternetral pH 6,5 | PID | waktu (menit) | 20 | -35,0 | 20/20 | < 0,001 |
| S2 AAT separuh ternetral pH 6,5 | PID | kapur (g/L) | 20 | 0,007 | 0/20 | < 0,001 |
| S2 AAT separuh ternetral pH 6,5 | FF linear (sensor) + PID | waktu (menit) | 20 | -34,667 | 20/20 | < 0,001 |
| S2 AAT separuh ternetral pH 6,5 | FF linear (sensor) + PID | kapur (g/L) | 20 | 0,017 | 0/20 | < 0,001 |
| S2 AAT separuh ternetral pH 6,5 | FF ML sensor + PID (ML-only) | waktu (menit) | 20 | -34,167 | 20/20 | < 0,001 |
| S2 AAT separuh ternetral pH 6,5 | FF ML sensor + PID (ML-only) | kapur (g/L) | 20 | 0,029 | 0/20 | < 0,001 |
| S2 AAT separuh ternetral pH 6,5 | FF ML + 3 titik kapur teraerasi + umpan balik | waktu (menit) | 20 | 0,0 | 7/20 | 0,040 |
| S2 AAT separuh ternetral pH 6,5 | FF ML + 3 titik kapur teraerasi + umpan balik | kapur (g/L) | 20 | 0,0 | 6/20 | 0,009 |
| batch acak, dalam rentang latih | PID | waktu (menit) | 30 | -35,583 | 30/30 | < 0,001 |
| batch acak, dalam rentang latih | PID | kapur (g/L) | 30 | 0,005 | 0/30 | < 0,001 |
| batch acak, dalam rentang latih | FF linear (sensor) + PID | waktu (menit) | 30 | -36,25 | 30/30 | < 0,001 |
| batch acak, dalam rentang latih | FF linear (sensor) + PID | kapur (g/L) | 30 | 0,025 | 0/30 | < 0,001 |
| batch acak, dalam rentang latih | FF ML sensor + PID (ML-only) | waktu (menit) | 30 | -36,25 | 30/30 | < 0,001 |
| batch acak, dalam rentang latih | FF ML sensor + PID (ML-only) | kapur (g/L) | 30 | 0,017 | 0/30 | < 0,001 |
| batch acak, dalam rentang latih | FF ML + 3 titik kapur teraerasi + umpan balik | waktu (menit) | 30 | 0,0 | 7/30 | 0,497 |
| batch acak, dalam rentang latih | FF ML + 3 titik kapur teraerasi + umpan balik | kapur (g/L) | 30 | 0,0 | 13/30 | 0,152 |
| batch acak, di luar rentang latih (sulfat, Fe) | PID | waktu (menit) | 30 | -32,083 | 30/30 | < 0,001 |
| batch acak, di luar rentang latih (sulfat, Fe) | PID | kapur (g/L) | 30 | 0,004 | 0/30 | < 0,001 |
| batch acak, di luar rentang latih (sulfat, Fe) | FF linear (sensor) + PID | waktu (menit) | 30 | -35,917 | 30/30 | < 0,001 |
| batch acak, di luar rentang latih (sulfat, Fe) | FF linear (sensor) + PID | kapur (g/L) | 30 | 0,007 | 0/30 | < 0,001 |
| batch acak, di luar rentang latih (sulfat, Fe) | FF ML sensor + PID (ML-only) | waktu (menit) | 30 | -37,417 | 30/30 | < 0,001 |
| batch acak, di luar rentang latih (sulfat, Fe) | FF ML sensor + PID (ML-only) | kapur (g/L) | 30 | 0,005 | 0/30 | < 0,001 |
| batch acak, di luar rentang latih (sulfat, Fe) | FF ML + 3 titik kapur teraerasi + umpan balik | waktu (menit) | 30 | 0,0 | 5/30 | 0,969 |
| batch acak, di luar rentang latih (sulfat, Fe) | FF ML + 3 titik kapur teraerasi + umpan balik | kapur (g/L) | 30 | -0,0 | 16/30 | 0,570 |
| batch acak, penyangga lain (bikarbonat 5–20 mM) | PID | waktu (menit) | 30 | -20,417 | 25/30 | < 0,001 |
| batch acak, penyangga lain (bikarbonat 5–20 mM) | PID | kapur (g/L) | 30 | 0,001 | 2/30 | < 0,001 |
| batch acak, penyangga lain (bikarbonat 5–20 mM) | FF linear (sensor) + PID | waktu (menit) | 30 | -25,667 | 27/30 | < 0,001 |
| batch acak, penyangga lain (bikarbonat 5–20 mM) | FF linear (sensor) + PID | kapur (g/L) | 30 | 0,001 | 2/30 | < 0,001 |
| batch acak, penyangga lain (bikarbonat 5–20 mM) | FF ML sensor + PID (ML-only) | waktu (menit) | 30 | -25,25 | 27/30 | < 0,001 |
| batch acak, penyangga lain (bikarbonat 5–20 mM) | FF ML sensor + PID (ML-only) | kapur (g/L) | 30 | 0,001 | 2/30 | < 0,001 |
| batch acak, penyangga lain (bikarbonat 5–20 mM) | FF ML + 3 titik kapur teraerasi + umpan balik | waktu (menit) | 30 | 0,083 | 7/30 | 0,015 |
| batch acak, penyangga lain (bikarbonat 5–20 mM) | FF ML + 3 titik kapur teraerasi + umpan balik | kapur (g/L) | 30 | -0,0 | 15/30 | 0,516 |

## CV kamera (kekeruhan, oranye, muka air)

Metode klasik OpenCV, tanpa jaringan saraf (Task 9): kamera S membidik rambu duga 0–2,5 m dan permukaan air KP4. Keluaran `analisis(img, m)` = `{kekeruhan_indeks, oranye_indeks, muka_air_m, warna_tidak_wajar}` (kontrak `l2/status.kamera`, spek §5.10; `umur_s` ditambah `node_l2`). Detail di docstring `cv.py`:

1. **Rambu duga**: kolom dengan tepi horizontal terbanyak; pada pita kolom itu baris panel putih (> 0,85 × persentil 95 "keputihan" min(R,G,B)). Baris terang pertama = tepi atas rambu, terakhir (subpiksel) = garis air.
2. **White balance** dari panel putih rambu di atas air (white patch). Gray-world tidak dipakai lagi: air mengisi hampir seluruh bingkai, sehingga gray-world menghapus warna air.
3. **`muka_air_m`** = regresi linear jarak piksel tepi atas → garis air.
4. **`kekeruhan_indeks`** = regresi linear rasio kontras (rambu terendam vs air di sampingnya, dibagi kontras panel di atas air) ke 1 − e^(−TSS/150) (ASUMSI: bobot keruh opasitas air scene 3D; 0 jernih, ±1 pada TSS ≥ 500 mg/L).
5. **`oranye_indeks`** = sisa (Δa\*, Δb\*) warna air CIELAB terhadap "lokus sedimen" (a\*, b\* air tanpa Fe(OH)₃ pada kontras yang sama, polinom derajat 3), diproyeksikan ke arah oranye dan diskala 0–1 dengan regresi linear ke Fe(OH)₃/20 mg Fe/L. Tanpa lokus ini air coklat sedimen pekat (TSS > 600) dan air oranye hampir searah di bidang a\*b\*, sehingga ambang persentil 99 citra tanpa Fe berada di atas air S4.
6. **`warna_tidak_wajar`** = ΔE terhadap rerata citra latih air normal (tanpa Fe(OH)₃, TSS ≤ 100 mg/L) > persentil 99 ΔE citra latih air normal. ΔE = ΔE\*ab dengan bobot lightness ½ (kL = 2, seperti CMC 2:1), karena kecerahan air relatif terhadap panel rambu masih bergantung pada elevasi matahari. Air lebih gelap dari citra latih tergelap (L\* < `l_min`: malam, matahari rendah) = warna tidak dinilai (`false`).

**Pengungkapan tuning:** ambang rambu 0,85, derajat lokus sedimen 3, bobot lightness kL = 2, dan penjaga gelap `l_min` dipilih setelah melihat dataset seed 1, deret seed 1, dan pasangan render S4/normal. Seed 1 = **seed pengembangan**: angka seed 1 di bawah (terutama alarm salah) bias optimistis. Evaluasi akhir (Task 13): `--seeds 20` (seed 0–19; `ringkasan.json` juga memuat `tanpa_seed_pengembangan`) dan `--deret` (default seed 2). "Air normal" berbeda definisi: di set latih/uji = tanpa Fe(OH)₃ dan TSS ≤ 100 mg/L (label `air_normal`, acuan `warna_tidak_wajar`); di deret = `normal_bervariasi` (TSS 10–90, Fe(OH)₃ 0,5 mg Fe/L). `ORANYE_AMBANG` dihitung dari citra latih dengan Fe = 0 saja.

`model/cv.json` menyimpan semua kalibrasi dan ambang, termasuk `kontras_rentang` (rentang kontras set latih; kontras di-clip ke rentang ini sebelum lokus sedimen agar polinom tidak diekstrapolasi). `ORANYE_AMBANG` = persentil 99 `oranye_indeks` 153 citra latih tanpa Fe(OH)₃ = **0,188** (`cv.json` `oranye_ambang`, ditulis ke `riverguard_sim.verifikasi` dan cadangan `keputusan.py`). `node_l2` memakai indeks oranye > `ORANYE_AMBANG` sebagai masalah `kamera_oranye` → `alih`, dan menerbitkan `pemicu_logam: ["kamera"]` di `l2/status` (pemicu logam (c), §5.3). Bila `model/cv.json` tidak ada atau `analisis` gagal, kamera = `null`.

**Hasil 20 seed** (`--seeds 20`, seed 0–19, 100 citra uji per seed, run 13 Nov 2026; median (IQR)): MAE muka air 0,019 m (0,018–0,020), Spearman indeks kekeruhan–TSS 0,982 (0,980–0,985), AUC oranye 0,925 (0,914–0,940), deteksi Fe ≥ 7 mg/L 0,974 (0,961–1,000), alarm oranye salah Fe = 0 0,020 (0,017–0,043), alarm `warna_tidak_wajar` salah pada air normal 0,089 (0,056–0,155), warna tidak dinilai 0,035; tanpa seed 1 median muka air, kekeruhan, AUC, dan deteksi sama; alarm oranye salah 0,019, alarm warna salah 0,091. Ambang oranye per seed 0,252 (0,244–0,264), min 0,188 (= seed 1, nilai terpasang), maks 0,287: `ORANYE_AMBANG` terpasang adalah ambang terendah dari 20 seed. `--deret` seed 2 (1.440 citra): 0 citra oranye salah (maks 0,111), 151 citra / 6 acara per hari `warna_tidak_wajar` salah, warna tidak dinilai 57,5 %, MAE muka air 1,46 cm. Rekaman live 14 Nov 2026 (KP4 muka dasar 0,8 m; canvas kamera 320×240): muka air kamera 0,81–0,89 m pada muka benar 0,80–0,89 m (air normal); air normal `warna_tidak_wajar` 0, indeks oranye maks 0,026; S4 indeks oranye > 0,188 pada 204/241 pesan (median 0,34, maks 0,43), dan simulator memakai indeks itu sebagai pemicu logam KP4. Alarm oranye salah pada sedimen pekat: S3 525/714, S7 3.639/6.085 pesan; KP4 penuh (2,47 m) terbaca −0,55 m. Rincian: `docs/hasil-evaluasi.md` (RQ3, rekaman live).

Hasil awal (dataset seed 1 = seed pengembangan, bias optimistis; 300 latih / 100 uji): set uji MAE muka air 2,1 cm, AUC indeks oranye (Fe(OH)₃ > 0 vs 0) 0,96, deteksi Fe ≥ 7 mg/L 100 %, alarm oranye salah pada citra tanpa Fe 4 %, Spearman indeks kekeruhan–TSS 0,98, latensi p50 ±3 ms, alarm warna salah pada air normal uji 0 %. Deret 1 hari air normal seed 1 (pengembangan; sebelum default diganti ke seed 2), cahaya siklus harian 0,4–1,6 dan matahari 10–80°, di luar rentang latih): 0 citra oranye salah (indeks maks 0,14), tetapi 162/1.440 citra (5 acara) `warna_tidak_wajar` salah di sekitar tengah hari (intensitas 1,4–1,6 bersamaan dengan matahari 70–80°); `--seeds 2`: MAE muka air 2,0 cm, AUC oranye 0,94. Render pasangan S4/air normal (cahaya dan pose sama): indeks oranye 0,37–0,50 vs ≤ 0,07 pada 12 pasangan (6 di rentang cahaya latih, 6 di luar), S4 juga `warna_tidak_wajar` 12/12 (`tests/test_cv.py` memeriksa satu pasangan). Citra render tanpa pantulan atau derau kamera: angka ini **tidak** berlaku untuk kamera nyata (domain gap, §6.2), dan indeks kekeruhan terikat pada model opasitas scene 3D.

## Kesehatan sensor pH (drift S5/S5b, fouling, macet)

Aturan (ambang = asumsi desain, ditetapkan sebelum evaluasi; detail di docstring `drift.py`):
- **macet**: simpangan baku pH 40 s < 0,005 (sensor sehat selalu berderau ±0,02).
- **drift**: konsistensi silang pH–konduktivitas. pH air hanya berubah bila ion asam/basa masuk, dan itu mengubah konduktivitas. pH bergeser > 0,3 dari acuan sementara konduktivitas tetap (< 3 µS/cm) -> pergeseran berasal dari sensor. Acuan diambil ulang setelah konduktivitas stabil 5 menit.
- **fouling**: setelah lompatan konduktivitas (> 50 µS/cm dalam 10 s), t90 pH > 2 × 15 s (t90 desain §4.2).

Konduktivitas berasal dari model ion simulator (`src/sim/riverguard_sim/kimia.py`, Λ⁰ dari CRC/PhreeqC via aqion).

Hasil (`evaluasi_sensor`, 20 seed; kontrol kejadian nyata: S1 AAT, S2 AAT pH 6,5, asam naik lambat 2 jam; kesalahan: drift −0,5 dan −0,1 pH/jam, fouling t90 × 5 diukur pada lonjakan S1, macet), run 14 Nov 2026 (sama dengan 13 Nov): 0/20 alarm salah pada keempat kontrol nyata; drift −0,5 pH/jam 20/20 dalam 37,0 menit (dua elektroda 42,0), −0,1 pH/jam 20/20 dalam 180,6 menit (dua elektroda 186,4); fouling 20/20 dalam 4,4 menit; macet 20/20 dalam 0,6 menit; baseline rentang + laju 0/20 untuk semua.

Cara membaca:
- Waktu deteksi drift ≈ waktu sampai offset mencapai ambang 0,3 pH (0,3 / laju drift). Drift yang lebih kecil dari 0,3 pH tidak terdeteksi.
- Baseline rentang nilai + laju perubahan (§4.6) tidak dirancang menangkap drift, fouling, atau macet, karena ketiganya tetap di rentang wajar dan berubah pelan.
- Fouling hanya bisa diukur saat air benar-benar berubah (perlu kejadian dengan lompatan konduktivitas dan perubahan pH > 0,5). Jendela ukur 150 s membatasi t90 yang terukur untuk fouling berat.
- Pada latar air yang bervariasi alami (`evaluasi_l2`, ASUMSI), acuan drift terus disetel ulang sehingga aturan pH–konduktivitas tunggal lemah. Opsi elektroda kedua (`DeteksiSensor.proses(..., ph_b)`, `telemetri(..., ph_ganda=True)`, argumen `ganda` pada evaluator) memakai selisih rata-rata 2 menit kedua elektroda > 0,3 pH selama ≥ 5 menit. `node_l2` memakai `ph_b` bila telemetri membawanya; node virtual belum mengirimnya.
- Pertukaran CO₂ (mengubah pH tanpa mengubah konduktivitas) tidak dimodelkan.
