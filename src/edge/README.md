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

# evaluasi
.venv/bin/python -m riverguard_edge.evaluasi_sensor                 # S5/S6 pada latar konstan, 20 seed
.venv/bin/python -m riverguard_edge.evaluasi_l2                     # L1 vs L1+L2 (S1, S3, S5, S6), latar bervariasi
.venv/bin/python -m riverguard_edge.evaluasi_l2 s9                  # S9: 7 hari × 20 seed (±10 menit, paralel)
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

Dilatih pada air normal bervariasi (`skenario.normal_bervariasi`, asumsi) lewat sensor virtual, dengan seed latih 1000–1009. Ambang = skor minimum pada validasi (seed 2000–2004) − 0,01, ditetapkan sebelum pengujian. Hasil pada seed uji 0–19 (`evaluasi_l2`): S3 (warna biru di bawah ambang Pt-Co) 20/20 terdeteksi, sedangkan L1 0/20. Model ini **tidak** menandai S1 (pH 2): Isolation Forest tidak memberi skor lebih ekstrem untuk nilai jauh di luar rentang latih, jadi S1 ditangani L1. S9 (7 hari): 4/20 run punya ≥ 1 alarm salah (maks 0,29 per hari).

## ML usulan dosis (RQ2)

`dosis_ml.py` membandingkan regresi linear dan Gradient Boosting (ONNX), dari sensor saja atau dari sensor + 3 langkah titrasi parsial, dengan jar-test penuh dan PID. Tabel lengkap ada di `docs/hasil-evaluasi.md`. Ringkasnya, pada galat sampel 5% jar-test penuh + umpan balik adalah satu-satunya metode yang selalu tercapai tanpa melampaui target. Dosis dari sensor saja berlebihan pada S1 (pH tangki ±12,3). Model dosis hanya dipakai untuk evaluasi, tidak di demo live; `dosis_*.onnx` dibangkitkan ulang oleh skrip dan tidak di-commit.

## CV warna & busa

Metode klasik OpenCV, tanpa jaringan saraf: white balance gray-world, ROI tetap di air terdekat kamera, piksel busa = putih dan terang (min R,G,B > ambang), indeks warna = ΔE*ab air terhadap acuan air bening, lalu kalibrasi linear pada set latih. ROI dipilih dari 18 kandidat di bagian bawah citra dan ambang busa dari grid, keduanya **hanya dengan set latih** (galat tutupan busa terkecil). ROI terpilih disimpan di `model/cv.json`.

Label (dari simulator, `label.csv`): tutupan busa dan **ΔE*ab warna model terhadap air bening**. "Warna tidak wajar" = ΔE > ΔE air MO pada 160 Pt-Co (39,5); "ada busa" = tutupan > 0,2. Kedua ambang = asumsi. ΔE dipakai, bukan Pt-Co, karena Pt-Co tidak mewakili corak biru/merah dan campuran gelap [R20].

Hasil (400 citra, seed 1; set uji = cahaya dan geser kamera di luar rentang latih):

| Set | Busa MAE | Deteksi busa P / R / F1 | ΔE MAE | Warna tidak wajar P / R / F1 | Pembanding L1 160 Pt-Co P / R / F1 | Latensi p50 / p95 |
| :-- | --: | :-- | --: | :-- | :-- | :-- |
| latih (300) | 0,043 | 0,95 / 0,92 / 0,94 | 3,4 | 0,98 / 0,98 / 0,98 | 0,98 / 0,66 / 0,79 | 2,0 / 2,1 ms |
| uji (100) | 0,049 | 0,95 / 0,90 / 0,92 | 5,8 | 0,98 / 0,95 / 0,97 | 0,92 / 0,58 / 0,71 | 2,2 / 2,4 ms |

Cara membaca:
- Pembanding L1 memakai Pt-Co acuan tanpa galat (sensor ideal). Recall-nya rendah karena air biru (MB/RB5) dan sebagian campuran tetap di bawah 160 Pt-Co walau ΔE-nya besar. Ini **mengikuti definisi label ΔE yang kita pilih**, jadi bukan bukti bahwa kamera lebih baik dari sensor spektral; keputusan warna tetap dari sensor spektral (§4.8).
- Satu seed (400 citra, 100 uji), satu set uji. Pengulangan 20 seed (§6.2) **belum** dilakukan untuk CV.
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
- Tabel di atas memakai latar air **konstan**. Pada latar air yang bervariasi alami (`evaluasi_l2`: pH ±0,3, konduktivitas ±15% dalam hitungan jam, asumsi), acuan drift terus disetel ulang. Akibatnya drift +1 pH/jam hanya terdeteksi 3/20 dan −0,5 pH/jam 1/20, sedangkan macet tetap 20/20. Metode konsistensi pH–konduktivitas ini belum cukup untuk drift di lapangan. Alternatifnya sensor pH redundan atau kalibrasi berkala; keduanya belum diuji.
- Pertukaran CO₂ (mengubah pH tanpa mengubah konduktivitas) dan pengaruh suhu pada konduktivitas tidak dimodelkan.
