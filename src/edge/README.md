# Edge AI RIVER-GUARD (L2)

Lapis L2 (proposal §4.4–4.6) untuk air tambang batubara di titik penaatan KP4. `node_l2.py` berlangganan telemetri dan citra kamera lewat MQTT, lalu menerbitkan `l2/status`, perintah gerbang `sumber: "L2"`, dan heartbeat untuk watchdog L0 (topic: `docs/skema-mqtt.md`). Telemetri yang diproses cukup berisi `ph`, `konduktivitas_us_cm`, `turbiditas_ntu`, `debit_m3_hari`, `muka_air_m` (`tss_mg_l`, `ph_b`, dan kamera opsional); telemetri tanpa field itu diabaikan dan dicatat sekali di log (level debug). Tanpa citra kamera atau tanpa `model/cv.json`, `l2/status.kamera` = `null` dan node tetap berjalan. Di dalamnya ada tiga modul:

| Modul | Isi | Keputusan |
| :-- | :-- | :-- |
| `cv.py` | Indeks kekeruhan, indeks oranye (Fe(OH)₃ "yellow boy"), dan muka air dari citra kamera rambu duga KP4 (OpenCV, metode klasik; Task 9) | Oranye (indeks > `ORANYE_AMBANG`) → `alih` + `pemicu_logam: ["kamera"]` di `l2/status`; warna tidak wajar → `alih` |
| `anomali.py` | Isolation Forest pada pH, konduktivitas, turbiditas, debit, dan muka air KP4, **diekspor ke ONNX** dan dijalankan dengan ONNX Runtime | Anomali (8 pesan berturut) → `alih` |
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
.venv/bin/python -m riverguard_edge.anomali                         # Isolation Forest -> anomali.onnx (±2 menit)
.venv/bin/python -m riverguard_edge.dosis_ml                        # ML dosis -> dosis_*.onnx + evaluasi RQ2 (±2 menit)
.venv/bin/python -m riverguard_edge.dosis_ml berpasangan            # uji Wilcoxon berpasangan vs jar-test, perlu dosis_*.onnx (±2 menit)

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
| Laptop, tanpa batas | diperbarui di Task 13 | diperbarui di Task 13 | diperbarui di Task 13 |
| Container 1 CPU, 1 GiB | diperbarui di Task 13 | diperbarui di Task 13 | diperbarui di Task 13 |
| Container 0,5 CPU, 256 MiB | diperbarui di Task 13 | diperbarui di Task 13 | diperbarui di Task 13 |

Masukan bench sintetis (biaya komputasi tidak bergantung pada nilainya). Saat live, latensi p95 yang dilaporkan `l2/status` lebih tinggi karena CPU dipakai bersama simulator, broker, backend, dan browser. ONNX Runtime mencetak peringatan "Failed to persist telemetry device ID" di container (pengguna `nobody` tanpa folder rumah). Telemetri ORT dimatikan lewat `disable_telemetry_events()`.

## Anomali multivariat (ONNX)

Fitur (`NAMA_FITUR`): pH, konduktivitas, turbiditas, debit, muka air KP4. Konduktivitas membuat air asam tambang yang lolos ambang pH L1 (S2: pH 6,5 dengan sulfat dan Mn tinggi) tetap dapat tampak sebagai anomali. Dilatih pada air normal bervariasi (`skenario.normal_bervariasi`, ASUMSI) lewat simulator dan sensor virtual, seed latih 1000–1009. Data latih memakai jadwal gerbang acak (`anomali._gerbang`, berganti tiap 0,5–3 jam; ASUMSI), sehingga debit 0 (gerbang tertutup) dan muka air KP4 0–2 m termasuk keadaan normal: di live gerbang tertutup saat mulai (fail-safe L0) dan setelah kejadian, dan tanpa itu L2 akan menahan `alih` terus. Akibatnya debit dan muka air hanya menandai nilai di luar rentang operasi (mis. debit ×6 saat hujan S3). Ambang = skor minimum pada validasi (seed 2000–2004) − 0,01, ditetapkan sebelum pengujian.

Hasil pada seed uji 0–19 (`evaluasi_l2`, S1–S4, S9): diperbarui di Task 13. S4 ("yellow boy") di `evaluasi_l2` hanya dideteksi lewat turbiditas/konduktivitas; indeks oranye kamera dievaluasi di bagian CV.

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

## CV kamera (kekeruhan, oranye, muka air)

Metode klasik OpenCV, tanpa jaringan saraf (Task 9): kamera membidik rambu duga dan permukaan air KP4. Keluaran `analisis(img, m)` = `{kekeruhan_indeks, oranye_indeks, muka_air_m, warna_tidak_wajar}` (kontrak `l2/status.kamera`, spek §5.10): indeks kekeruhan dari kontras rambu duga terendam, indeks oranye dari rona CIELAB, muka air dari baris garis air pada rambu duga (kalibrasi linear ke meter). Label dari simulator: TSS, Fe(OH)₃, muka air. Set uji di luar rentang pencahayaan latih.

`node_l2` memakai indeks oranye > `ORANYE_AMBANG` (`riverguard_sim.verifikasi`; cadangan di `keputusan.py` untuk container) sebagai masalah `kamera_oranye` → `alih`, dan menerbitkan `pemicu_logam: ["kamera"]` di `l2/status` (pemicu logam (c), §5.3). Bila `model/cv.json` tidak ada atau `analisis` gagal/berkeluaran lama, kamera = `null`.

Hasil set uji (MAE muka air, AUC indeks oranye vs label Fe(OH)₃), latensi, dan alarm salah kamera: diperbarui di Task 13. Citra render tanpa pantulan atau derau kamera: angka ini **tidak** berlaku untuk kamera nyata (domain gap, §6.2).

## Kesehatan sensor pH (drift S5/S5b, fouling, macet)

Aturan (ambang = asumsi desain, ditetapkan sebelum evaluasi; detail di docstring `drift.py`):
- **macet**: simpangan baku pH 40 s < 0,005 (sensor sehat selalu berderau ±0,02).
- **drift**: konsistensi silang pH–konduktivitas. pH air hanya berubah bila ion asam/basa masuk, dan itu mengubah konduktivitas. pH bergeser > 0,3 dari acuan sementara konduktivitas tetap (< 3 µS/cm) -> pergeseran berasal dari sensor. Acuan diambil ulang setelah konduktivitas stabil 5 menit.
- **fouling**: setelah lompatan konduktivitas (> 50 µS/cm dalam 10 s), t90 pH > 2 × 15 s (t90 desain §4.2).

Konduktivitas berasal dari model ion simulator (`src/sim/riverguard_sim/kimia.py`, Λ⁰ dari CRC/PhreeqC via aqion).

Hasil (`evaluasi_sensor`, 20 seed; kontrol kejadian nyata: S1 AAT, S2 AAT pH 6,5, asam naik lambat 2 jam; kesalahan: drift −0,5 dan −0,1 pH/jam, fouling t90 × 5 diukur pada lonjakan S1, macet): diperbarui di Task 13.

Cara membaca:
- Waktu deteksi drift ≈ waktu sampai offset mencapai ambang 0,3 pH (0,3 / laju drift). Drift yang lebih kecil dari 0,3 pH tidak terdeteksi.
- Baseline rentang nilai + laju perubahan (§4.6) tidak dirancang menangkap drift, fouling, atau macet, karena ketiganya tetap di rentang wajar dan berubah pelan.
- Fouling hanya bisa diukur saat air benar-benar berubah (perlu kejadian dengan lompatan konduktivitas dan perubahan pH > 0,5). Jendela ukur 150 s membatasi t90 yang terukur untuk fouling berat.
- Pada latar air yang bervariasi alami (`evaluasi_l2`, ASUMSI), acuan drift terus disetel ulang sehingga aturan pH–konduktivitas tunggal lemah. Opsi elektroda kedua (`DeteksiSensor.proses(..., ph_b)`, `telemetri(..., ph_ganda=True)`, argumen `ganda` pada evaluator) memakai selisih rata-rata 2 menit kedua elektroda > 0,3 pH selama ≥ 5 menit. `node_l2` memakai `ph_b` bila telemetri membawanya; node virtual belum mengirimnya.
- Pertukaran CO₂ (mengubah pH tanpa mengubah konduktivitas) tidak dimodelkan.
