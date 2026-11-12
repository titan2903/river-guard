# Edge AI RIVER-GUARD (L2)

Lapis L2 (proposal §4.4–4.6). `node_l2.py` berlangganan telemetri dan citra kamera lewat MQTT, lalu menerbitkan `l2/status`, perintah gerbang `sumber: "L2"`, dan heartbeat untuk watchdog L0 (topic: `docs/skema-mqtt.md`). Di dalamnya ada tiga modul:

| Modul | Isi | Keputusan |
| :-- | :-- | :-- |
| `cv.py` | Busa dan indeks warna (ΔE*ab) dari citra kamera titik ukur S (OpenCV, metode klasik) | Busa → `alih`; ΔE hanya pembanding |
| `anomali.py` | Isolation Forest pada pH, konduktivitas, turbiditas, suhu, debit, dan absorbansi 8 kanal spektral, **diekspor ke ONNX** dan dijalankan dengan ONNX Runtime | Anomali (8 pesan berturut) → `alih` |
| `drift.py` | Kesehatan sensor pH: macet, drift (konsistensi pH–konduktivitas), fouling (t90 respons) | Macet/drift → `alih` + alarm kalibrasi; fouling → alarm perawatan |
| `keputusan.py` | Aturan keputusan L2, dipakai **bersama** oleh `node_l2` (live) dan `evaluasi_l2` (offline) | Kembali `lepas` setelah tidak ada masalah selama 60 s |

Gerbang menggabungkan L1 dan L2: `alih` bila salah satu meminta.

```bash
cd src/edge
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q tests
.venv/bin/python -m riverguard_edge.node_l2 --lokasi demo          # node L2 (biasanya lewat scripts/demo.sh)

# latih ulang model (hasil disimpan di riverguard_edge/model/)
.venv/bin/python -m riverguard_edge.cv --data ../../data/citra      # CV; citra dari src/sim + src/scene3d
.venv/bin/python -m riverguard_edge.cv --seeds 20                   # CV 20 dataset independen, median (IQR) (±25 menit)
.venv/bin/python -m riverguard_edge.cv --deret                      # alarm salah kamera: 1 hari air normal (±4 menit)
.venv/bin/python -m riverguard_edge.anomali                         # Isolation Forest -> anomali.onnx (±1 menit)
.venv/bin/python -m riverguard_edge.dosis_ml                        # ML dosis -> dosis_*.onnx + evaluasi RQ2 (±2 menit)
.venv/bin/python -m riverguard_edge.dosis_ml berpasangan            # uji Wilcoxon berpasangan vs jar-test, perlu dosis_*.onnx (±2 menit)

# evaluasi
.venv/bin/python -m riverguard_edge.evaluasi_sensor                 # S5/S6 pada latar konstan, 20 seed
.venv/bin/python -m riverguard_edge.evaluasi_l2                     # L1 vs L1+L2 (S1, S3, S5, S6), latar bervariasi
.venv/bin/python -m riverguard_edge.evaluasi_l2 s9                  # S9: 7 hari × 20 seed (±10 menit, paralel)
.venv/bin/python -m riverguard_edge.evaluasi_l2 ganda               # sama, dengan elektroda pH kedua (juga: s9 ganda, evaluasi_sensor ganda)
.venv/bin/python -m riverguard_edge.bench                           # latensi p50/p95
```

Modul pelatihan dan evaluasi mengimpor simulator dari `src/sim` (`offline.py`). Container hanya berisi runtime: ONNX Runtime, OpenCV, paho, tanpa scikit-learn.

## Container dengan batas sumber daya (§4.6 "Deployment edge")

```bash
docker compose up -d --build                                                    # node L2, 1 CPU / 1 GiB, network host
docker compose run --rm --entrypoint python edge -m riverguard_edge.bench       # latensi di dalam batas tersebut
docker run --rm --cpus 0.5 --memory 256m --entrypoint python edge-edge -m riverguard_edge.bench
```

| Lingkungan | Telemetri p50 / p95 | Citra 320×240 p50 / p95 | Memori puncak |
| :-- | :-- | :-- | :-- |
| Laptop (i7-1165G7), tanpa batas | 0,97 / 1,52 ms | 2,38 / 2,88 ms | 138 MiB |
| Container 1 CPU, 1 GiB | 1,07 / 1,89 ms | 2,50 / 3,08 ms | 124 MiB |
| Container 0,5 CPU, 256 MiB | 1,01 / 3,99 ms | 2,43 / 53,15 ms | 122 MiB |

Masukan bench sintetis (biaya komputasi tidak bergantung pada nilainya). Saat live, latensi p95 yang dilaporkan `l2/status` lebih tinggi (±5 ms) karena CPU dipakai bersama simulator, broker, backend, dan browser. ONNX Runtime mencetak peringatan "Failed to persist telemetry device ID" di container (pengguna `nobody` tanpa folder rumah). Telemetri ORT dimatikan lewat `disable_telemetry_events()`.

## Anomali multivariat (ONNX)

Dilatih pada air normal bervariasi (`skenario.normal_bervariasi`, asumsi) lewat sensor virtual, dengan seed latih 1000–1009. Ambang = skor minimum pada validasi (seed 2000–2004) − 0,01, ditetapkan sebelum pengujian. Hasil pada seed uji 0–19 (`evaluasi_l2`): S3 (warna biru di bawah ambang Pt-Co) 20/20 terdeteksi, sedangkan L1 0/20. Model ini **tidak** menandai S1 (pH 2): Isolation Forest tidak memberi skor lebih ekstrem untuk nilai jauh di luar rentang latih, jadi S1 ditangani L1. S9 (7 hari): 4/20 run punya ≥ 1 alarm salah L2 (maks 0,14 per hari); keempatnya berasal dari aturan drift, bukan dari model anomali.

## ML usulan dosis (RQ2)

`dosis_ml.py` membandingkan regresi linear dan Gradient Boosting (ONNX), dari sensor saja atau dari sensor + 3 langkah titrasi parsial, dengan jar-test penuh dan PID. Tabel lengkap ada di `docs/hasil-evaluasi.md`. Ringkasnya, pada galat sampel 5% jar-test penuh + umpan balik adalah satu-satunya metode yang selalu tercapai tanpa melampaui target. Dosis dari sensor saja berlebihan pada S1 (pH tangki ±12,3). Model dosis hanya dipakai untuk evaluasi, tidak di demo live; `dosis_*.onnx` dibangkitkan ulang oleh skrip dan tidak di-commit.

**Uji berpasangan** (`dosis_ml berpasangan`, hasil di `model/dosis_berpasangan.json`). Semua metode memakai batch dan *seed* yang sama, sehingga tiap metode dibandingkan per batch dengan jar-test penuh memakai uji Wilcoxon signed-rank dua sisi (scipy). Selisih = metode − jar-test. Batch yang tidak tercapai memakai waktu = batas 4 jam. 40 uji; batas Bonferroni p < 0,00125.

| Kasus | Metode | Besaran | n | Selisih median | Metode lebih kecil | p |
| :-- | :-- | :-- | --: | --: | --: | --: |
| S1 (asam kuat) | PID | waktu (menit) | 20 | -19,6 | 20/20 | < 0,001 |
| S1 (asam kuat) | PID | bahan kimia (mmol/L) | 20 | 1,4 | 0/20 | < 0,001 |
| S1 (asam kuat) | FF linear (pH, konduktivitas) + PID | waktu (menit) | 20 | 8,4 | 1/20 | < 0,001 |
| S1 (asam kuat) | FF linear (pH, konduktivitas) + PID | bahan kimia (mmol/L) | 20 | 45,1 | 0/20 | < 0,001 |
| S1 (asam kuat) | FF ML sensor + PID (ML-only) | waktu (menit) | 20 | 11,2 | 4/20 | < 0,001 |
| S1 (asam kuat) | FF ML sensor + PID (ML-only) | bahan kimia (mmol/L) | 20 | 48,7 | 0/20 | < 0,001 |
| S1 (asam kuat) | FF ML + titrasi parsial 3 langkah + umpan balik | waktu (menit) | 20 | 20,2 | 1/20 | < 0,001 |
| S1 (asam kuat) | FF ML + titrasi parsial 3 langkah + umpan balik | bahan kimia (mmol/L) | 20 | 39,3 | 0/20 | < 0,001 |
| S2 (asam lemah ber-penyangga) | PID | waktu (menit) | 20 | 173,5 | 0/20 | < 0,001 |
| S2 (asam lemah ber-penyangga) | PID | bahan kimia (mmol/L) | 20 | -3,8 | 20/20 | < 0,001 |
| S2 (asam lemah ber-penyangga) | FF linear (pH, konduktivitas) + PID | waktu (menit) | 20 | 163,2 | 0/20 | < 0,001 |
| S2 (asam lemah ber-penyangga) | FF linear (pH, konduktivitas) + PID | bahan kimia (mmol/L) | 20 | -3,8 | 20/20 | < 0,001 |
| S2 (asam lemah ber-penyangga) | FF ML sensor + PID (ML-only) | waktu (menit) | 20 | 164,4 | 0/20 | < 0,001 |
| S2 (asam lemah ber-penyangga) | FF ML sensor + PID (ML-only) | bahan kimia (mmol/L) | 20 | -3,8 | 20/20 | < 0,001 |
| S2 (asam lemah ber-penyangga) | FF ML + titrasi parsial 3 langkah + umpan balik | waktu (menit) | 20 | 8,1 | 3/20 | < 0,001 |
| S2 (asam lemah ber-penyangga) | FF ML + titrasi parsial 3 langkah + umpan balik | bahan kimia (mmol/L) | 20 | 0,2 | 9/20 | 0,231 |
| batch acak, dalam rentang latih | PID | waktu (menit) | 30 | 57,0 | 2/30 | < 0,001 |
| batch acak, dalam rentang latih | PID | bahan kimia (mmol/L) | 30 | -1,3 | 28/30 | < 0,001 |
| batch acak, dalam rentang latih | FF linear (pH, konduktivitas) + PID | waktu (menit) | 30 | 11,7 | 10/30 | 0,005 |
| batch acak, dalam rentang latih | FF linear (pH, konduktivitas) + PID | bahan kimia (mmol/L) | 30 | -1,3 | 18/30 | 0,855 |
| batch acak, dalam rentang latih | FF ML sensor + PID (ML-only) | waktu (menit) | 30 | 11,9 | 12/30 | 0,010 |
| batch acak, dalam rentang latih | FF ML sensor + PID (ML-only) | bahan kimia (mmol/L) | 30 | -1,1 | 19/30 | 0,855 |
| batch acak, dalam rentang latih | FF ML + titrasi parsial 3 langkah + umpan balik | waktu (menit) | 30 | 0,2 | 7/30 | 0,007 |
| batch acak, dalam rentang latih | FF ML + titrasi parsial 3 langkah + umpan balik | bahan kimia (mmol/L) | 30 | 0,2 | 9/30 | 0,019 |
| batch acak, di luar rentang latih (konsentrasi) | PID | waktu (menit) | 30 | 153,2 | 0/30 | < 0,001 |
| batch acak, di luar rentang latih (konsentrasi) | PID | bahan kimia (mmol/L) | 30 | -3,4 | 30/30 | < 0,001 |
| batch acak, di luar rentang latih (konsentrasi) | FF linear (pH, konduktivitas) + PID | waktu (menit) | 30 | 108,1 | 0/30 | < 0,001 |
| batch acak, di luar rentang latih (konsentrasi) | FF linear (pH, konduktivitas) + PID | bahan kimia (mmol/L) | 30 | -3,4 | 30/30 | < 0,001 |
| batch acak, di luar rentang latih (konsentrasi) | FF ML sensor + PID (ML-only) | waktu (menit) | 30 | 128,2 | 0/30 | < 0,001 |
| batch acak, di luar rentang latih (konsentrasi) | FF ML sensor + PID (ML-only) | bahan kimia (mmol/L) | 30 | -3,4 | 30/30 | < 0,001 |
| batch acak, di luar rentang latih (konsentrasi) | FF ML + titrasi parsial 3 langkah + umpan balik | waktu (menit) | 30 | 7,8 | 10/30 | 0,002 |
| batch acak, di luar rentang latih (konsentrasi) | FF ML + titrasi parsial 3 langkah + umpan balik | bahan kimia (mmol/L) | 30 | -0,0 | 15/30 | 0,318 |
| batch acak, penyangga jenis lain (format) | PID | waktu (menit) | 30 | -13,4 | 29/30 | < 0,001 |
| batch acak, penyangga jenis lain (format) | PID | bahan kimia (mmol/L) | 30 | 0,6 | 0/30 | < 0,001 |
| batch acak, penyangga jenis lain (format) | FF linear (pH, konduktivitas) + PID | waktu (menit) | 30 | -10,3 | 23/30 | < 0,001 |
| batch acak, penyangga jenis lain (format) | FF linear (pH, konduktivitas) + PID | bahan kimia (mmol/L) | 30 | 13,5 | 0/30 | < 0,001 |
| batch acak, penyangga jenis lain (format) | FF ML sensor + PID (ML-only) | waktu (menit) | 30 | -7,1 | 23/30 | 0,001 |
| batch acak, penyangga jenis lain (format) | FF ML sensor + PID (ML-only) | bahan kimia (mmol/L) | 30 | 14,4 | 0/30 | < 0,001 |
| batch acak, penyangga jenis lain (format) | FF ML + titrasi parsial 3 langkah + umpan balik | waktu (menit) | 30 | 10,7 | 5/30 | < 0,001 |
| batch acak, penyangga jenis lain (format) | FF ML + titrasi parsial 3 langkah + umpan balik | bahan kimia (mmol/L) | 30 | 14,4 | 7/30 | < 0,001 |

## CV warna & busa

Metode klasik OpenCV, tanpa jaringan saraf: white balance gray-world, ROI tetap di air terdekat kamera, piksel busa = putih dan terang (min R,G,B > ambang), indeks warna = ΔE*ab air terhadap acuan air bening, lalu kalibrasi linear pada set latih. ROI dipilih dari 18 kandidat di bagian bawah citra dan ambang busa dari grid, keduanya **hanya dengan set latih** (galat tutupan busa terkecil). ROI terpilih disimpan di `model/cv.json`.

Label (dari simulator, `label.csv`): tutupan busa dan **ΔE*ab warna model terhadap air bening**. "Warna tidak wajar" = ΔE > ΔE air MO pada 160 Pt-Co (39,5); "ada busa" = tutupan > 0,2. Kedua ambang = asumsi. ΔE dipakai, bukan Pt-Co, karena Pt-Co tidak mewakili corak biru/merah dan campuran gelap [R20].

Hasil pada set uji, **20 dataset independen** (seed 0–19, tiap seed 400 citra: 300 latih, 100 uji; cahaya dan geser kamera uji di luar rentang latih), median (IQR), `cv --seeds 20`:

| Metrik (set uji) | Median (IQR) |
| :-- | :-- |
| Galat tutupan busa (MAE) | 0,061 (0,044–0,077) |
| Deteksi busa P / R / F1 | 0,88 / 0,93 / **0,90 (0,83–0,92)** |
| Galat ΔE (MAE) | 5,7 (4,9–6,8) |
| "Warna tidak wajar" F1 | 0,97 (0,96–0,98) |
| Pembanding L1 160 Pt-Co (sensor ideal) F1 | 0,74 (0,72–0,78) |

Model demo (`model/cv.json`, seed 1): ROI terpilih (0,60–0,98; 0,42–0,56), set uji F1 busa 0,96, latensi 1,5 / 2,2 ms (p50/p95).

Deteksi live dan alarm salah:
- **Time-to-detect** (`scripts/ukur-kamera.py`, S4 pada 1×, 5 ulangan): perintah L2 `alih` 1,26 s median (maks 2,51 s) setelah busa muncul. Batas bawahnya periode telemetri 1,25 s, karena keputusan L2 dievaluasi saat telemetri datang.
- **Alarm salah** (`cv --deret`): 0 dari 1.440 citra air normal (1 hari, 1 citra/menit, cahaya mengikuti siklus harian 0,4–1,6×, di luar rentang latih). Busa terdeteksi maks 0,7%; ΔE maks 33,6 (ambang 39,5).

Cara membaca:
- Pembanding L1 memakai Pt-Co acuan tanpa galat (sensor ideal). Recall-nya rendah karena air biru (MB/RB5) dan sebagian campuran tetap di bawah 160 Pt-Co walau ΔE-nya besar. Ini **mengikuti definisi label ΔE yang kita pilih**, jadi bukan bukti bahwa kamera lebih baik dari sensor spektral; keputusan warna tetap dari sensor spektral (§4.8).
- F1 busa 20 seed (0,90) lebih rendah daripada model demo (0,96): angka satu seed tidak mewakili sebaran.
- ROI dan ambang dipilih hanya dari set latih. Versi sebelumnya memilih ROI dengan melihat rentang geser kamera set uji; ini sudah diperbaiki.
- Citra render: tanpa hamburan turbiditas, pantulan, atau derau kamera. Angka ini **tidak** berlaku untuk kamera nyata (domain gap, §6.2).
- Latensi CV di atas diukur di laptop tanpa batas CPU; latensi di container terbatas ada di bagian Container.

## Kesehatan sensor pH (S5, S6)

Aturan (ambang = asumsi desain, ditetapkan sebelum evaluasi; detail di docstring `drift.py`):
- **macet**: simpangan baku pH 40 s < 0,005 (sensor sehat selalu berderau ±0,02).
- **drift**: konsistensi silang pH–konduktivitas. pH air hanya berubah bila ion asam/basa masuk, dan itu mengubah konduktivitas. pH bergeser > 0,3 dari acuan sementara konduktivitas tetap (< 3 µS/cm) -> pergeseran berasal dari sensor. Acuan diambil ulang setelah konduktivitas stabil 5 menit.
- **fouling**: setelah lompatan konduktivitas (> 50 µS/cm dalam 10 s), t90 pH > 2 × 15 s (t90 desain §4.2).

Konduktivitas berasal dari model ion simulator (`src/sim/riverguard_sim/kimia.py`, Λ⁰ dari CRC/PhreeqC via aqion).

Hasil (`evaluasi_sensor`, 20 seed; waktu = menit sejak kesalahan mulai, median dan IQR):

| Skenario | Status benar | Terdeteksi | Waktu deteksi | Run dengan alarm salah | Baseline rentang + laju |
| :-- | :-- | --: | :-- | :-- | :-- |
| normal 6 jam | sehat | - | - | 0/20 | 0/20 |
| S1 lonjakan asam (nyata) | sehat | - | - | 0/20 | 0/20 |
| asam naik lambat 2 jam, pH 7,5 → 5,5 (nyata) | sehat | - | - | **1/20 (drift)** | 0/20 |
| S5 drift pH −0,5/jam | drift | 20/20 | 37,0 (36,8–37,2) | 0/20 | 0/20 |
| S5 drift pH −0,1/jam | drift | 20/20 | 180,6 (179,3–181,1) | 0/20 | 0/20 |
| S5 fouling t90 × 5, diukur pada lonjakan S1 | fouling | 20/20 | 4,3 (4,3–4,3) | 0/20 | 0/20 |
| S6 pH macet | macet | 20/20 | 0,6 (0,6–0,6) | 0/20 | 0/20 |

Cara membaca:
- Waktu deteksi drift = waktu sampai offset mencapai ambang 0,3 pH (0,3 / laju drift). Drift yang lebih kecil dari 0,3 pH tidak terdeteksi.
- Baseline rentang nilai + laju perubahan (§4.6) tidak menangkap satu pun kesalahan ini, karena drift, fouling, dan macet semuanya tetap di rentang wajar dan berubah pelan.
- Fouling hanya bisa diukur saat air benar-benar berubah (perlu kejadian dengan lompatan konduktivitas dan perubahan pH > 0,5). Jendela ukur 150 s membatasi t90 yang terukur: pada fouling × 10 (t90 sebenarnya 150 s) terukur ±110 s. Statusnya tetap benar (> 30 s), tetapi angka t90 untuk fouling berat terlalu rendah.
- Satu alarm drift palsu pada kejadian asam lambat yang nyata: di awal kejadian, pH air ber-penyangga turun sementara konduktivitas hanya naik sedikit (dekat ambang 3 µS/cm). Ambang tidak disetel ulang setelah melihat hasil ini.
- Tabel di atas memakai latar air **konstan**. Pada latar air yang bervariasi alami (`evaluasi_l2`: pH ±0,3, konduktivitas ±15% dalam hitungan jam, asumsi), acuan drift terus disetel ulang. Akibatnya drift +1 pH/jam hanya terdeteksi 3/20 dan −0,5 pH/jam 1/20, sedangkan macet tetap 20/20. Metode konsistensi pH–konduktivitas ini belum cukup untuk drift di lapangan. Opsi elektroda kedua (`DeteksiSensor.proses(..., ph_b)`, `telemetri(..., ph_ganda=True)`, argumen `ganda` pada evaluator) memakai selisih rata-rata 2 menit kedua elektroda > 0,3 pH selama ≥ 5 menit. Pada latar bervariasi drift +1 pH/jam terdeteksi 20/20 (24,1 menit) dan −0,5 pH/jam 20/20 (42,0 menit); S9 7 hari: 0/20 run dengan alarm salah (satu elektroda: 4/20, semuanya dari aturan drift). Node live belum mengirim `ph_b`.
- Pertukaran CO₂ (mengubah pH tanpa mengubah konduktivitas) dan pengaruh suhu pada konduktivitas tidak dimodelkan.
