# Simulator RIVER-GUARD

Simulator fisika-kimia (proposal §4.7) dan node sensor IoT virtual (§4.8) untuk outlet kolam pengendap tambang batubara: hidraulika saluran + KP4, kimia AAT (pH, Fe, Mn, sulfat, karbonat), pengendapan, broker MQTT, skema topic/payload ([`docs/skema-mqtt.md`](../../docs/skema-mqtt.md)), node sensor virtual, interlock L1, fail-safe L0, dosing kapur, dan evaluasi offline.

```bash
cd src/sim
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
docker compose up -d                                   # Mosquitto 2.0.22 di localhost:1883
.venv/bin/python -m pytest -q tests                    # uji MQTT dilewati bila broker mati

.venv/bin/python -m riverguard_sim.node_mqtt --lokasi demo,s11-a,s11-b,s11-c,s11-d &  # node sensor virtual + L1
.venv/bin/python -m riverguard_sim.sim_mqtt --skenario s1 --lokasi demo --kecepatan 10 &
.venv/bin/python -m riverguard_sim.sim_mqtt --skenario s11 --kecepatan 10 &
# lalu backend (src/backend) dan scene 3D (src/scene3d); seluruh demo sekaligus: scripts/demo.sh

# mode demo: jalan terus, skenario diganti lewat topic sim/v1/{lokasi}/kontrol (scene 3D / POST /api/demo);
# --watchdog-edge: L0 juga aktif bila heartbeat edge L2 hilang
.venv/bin/python -m riverguard_sim.sim_mqtt --kontrol --watchdog-edge --lokasi demo --skenario normal --kecepatan 20
```

Mode offline (tanpa MQTT, untuk evaluasi cepat):

```python
from riverguard_sim.simulator import Konfigurasi, jalankan
from riverguard_sim.skenario import SKENARIO
sim = jalankan(Konfigurasi(), SKENARIO["s1"], durasi_s=900)
print(sim.total)   # volume ke sungai, tidak memenuhi baku mutu, ditampung KP4, luapan (kunci: lihat simulator.py)
```

## Model

| Modul | Isi |
| :-- | :-- |
| `kimia.py` | pH dari kesetimbangan muatan (asam/basa kuat, penyangga karbonat, Fe²⁺/Fe³⁺, Mn²⁺, sulfat); kapur Ca(OH)₂ dan H₂SO₄; pencampuran kekal; konduktivitas EC25 = Σ Λ⁰·c (Kohlrausch, tanpa koreksi kekuatan ion). Konstanta Singer-Stumm semi-terverifikasi (via PHREEQC); komposisi air = ASUMSI berbasis data lapangan |
| `pengendapan.py` | Efisiensi pengendapan kolam per kelas partikel (kasar, halus, hidroksida) dari kecepatan endap; flokulan biner. v_s hidroksida = ASUMSI (arah didukung jar-test [T4]); sensitivitas ×0,5 = tebing |
| `skenario.py` | `normal`, `s1`-`s4`, `s7`, `s11-a/b/c/d`, `normal_bervariasi(seed)` (S9), `DEMO` (kunci live: `normal, s1..s8, s5b`, gangguan sensor/jaringan pada node virtual); S11 = tiga lokasi sendiri |
| `sensor.py` | Respons orde-1 (t90), derau, drift, fouling (pengali t90), nilai macet; sensor pH, konduktivitas, turbiditas |
| `tampilan.py` | Warna tampak air (sRGB) untuk scene/citra CV; bukan nilai ukur |
| `verifikasi.py` | Baku mutu (pH 6-9, TSS 400/200, Fe 7, Mn 4 mg/L), kelas lolos/abu/gagal dengan k = 0,85, pemicu logam, lab virtual Fe/Mn |
| `interlock.py` | L1: pH 6,3-8,7, turbiditas ≤ 227 NTU (penambangan) / 113 (pengolahan); konfirmasi 3 s, kembali `lepas` setelah normal 60 s. L0: heartbeat hilang atau gerbang putus → tutup |
| `dosing.py` | Jar-test titrasi kapur + umpan balik, dan baseline PID pada pH KP4 |
| `olah.py` | Satu batch olah: kapur ke pH 8,5, atau tahap logam (kapur ke pH 10,5, endap 2 jam, asam kembali ke 8,5), jar flokulan, verifikasi |
| `simulator.py` | Saluran plug-flow ke gerbang, KP4 batch tertutup (fase isi, kapur, endap, verifikasi, lepas/kembali), "kembali" = pompa resirkulasi ke KP1, luapan hanya saat KP4 penuh dan gerbang tertutup, alarm 80 %. KP4 2.000 m³ volume kerja di atas muka dasar 0,8 m, luas 1.200 m² (keduanya ASUMSI; muka air 0,8–2,47 m). Pemicu logam batch: pH min, rasio κ maks, dan indeks oranye kamera maks selama KP4 terisi (offline: oranye 0) |
| `sim_mqtt.py`, `node_mqtt.py`, `mqtt_io.py` | Simulator dan node sensor virtual + L1/L0 lewat MQTT; mode `--kontrol` untuk demo. `sim_mqtt` membaca `l2/status.kamera.oranye_indeks` (bacaan > 10 s diabaikan) sebagai pemicu logam kamera siklus KP4, dan pH/κ telemetri node sebagai pemicu (a)/(b). `--kelas pengolahan` (keduanya) = TSS 200 mg/L dan ambang L1 113 NTU |
| `dataset_citra.py` | Daftar sampel citra CV kamera S (`sampel.json`) + label (`label.csv`, `meta.json`) |
| `evaluasi.py` | Evaluasi offline, lihat tabel di bawah |

Semua komposisi dan parameter yang bukan dari sumber terverifikasi adalah **ASUMSI** (ditandai di komentar kode). Sumber data literatur dan lisensinya: [`riverguard_sim/data/SUMBER.md`](riverguard_sim/data/SUMBER.md).

## Uji

```bash
.venv/bin/python -m pytest -q tests          # dari src/sim; test_mqtt_e2e dan test_backend butuh `docker compose up -d`
ruff check src                                # dari root repo
```

## Evaluasi (`python -m riverguard_sim.evaluasi <kunci>`)

Semua hasil = kinerja **di bawah asumsi model**. Tabel hasil dan cara membacanya: [`docs/hasil-evaluasi.md`](../../docs/hasil-evaluasi.md) (run ulang 13 Nov 2026).

| Kunci | Isi | Waktu jalan (8 inti, 13 Nov 2026, dua perintah bersamaan) |
| :-- | :-- | :-- |
| `dosing` | RQ2: jar-test kapur + umpan balik vs PID (S1, S2, S11-a, S11-c) | 212 s |
| `s7` | KP4 penuh saat AAT + hujan 4 jam | 16 s |
| `s10` | Fouling sensor pH dan turbiditas | 38 s |
| `rq1` | RQ1: lepas palsu pH/TSS dan Fe/Mn, tahan palsu, uji lab vs k (olah dengan dan tanpa pemicu) | 230 s |
| `rq1-tanpa-pemicu` | RQ1 tanpa pemicu logam (pembanding) | 234 s |
| `rq1-fe-mn` | RQ1: ringkasan Fe/Mn, seed 7 + 101-105, tiga mode pemicu | 1.315 s |
| `matriks` | RQ1: confusion matrix lepas/tahan (jumlah batch) | 120 s |
| `lab` | RQ1: kebijakan lab, seed desain 7 vs seed uji 101-105 | 738 s |
| `sampel` | Lapis 3: ≥ 20 sampel bernilai diketahui per parameter (virtual) | < 1 s |
| `kolam` | RQ2: kebutuhan KP4 vs debit | 31 s |
| `keputusan` | RQ2: KP4 untuk sensor online vs lab | < 1 s |
| `siklus` | RQ2: kapur, flokulan, lumpur, waktu siklus, lolos siklus pertama | 199 s |
| `sensitivitas` | Volume lolos vs L dan fouling | 217 s |
| `hidroksida` | Sensitivitas v_s hidroksida × 0,5 (siklus S1/S2): lepas siklus pertama S1/S2 100 % → 0 % | 112 s |
| `ulang` | Uji ulang 7 kali (masukan mentor CP3): simpangan maks terhadap rata-rata ≤ 10 %; bacaan TSS dari turbiditas tidak lolos (27,3 %) | ±26 s |

Waktu terukur saat dua perintah evaluasi berjalan bersamaan (beban mesin tinggi), jadi di mesin kosong bisa lebih cepat.

## Citra latih/uji CV (generator dari scene 3D)

```bash
.venv/bin/python -m riverguard_sim.dataset_citra --n 400 --seed 1 --keluar ../../data/citra
cd ../scene3d && npm run citra -- ../../data/citra       # -> data/citra/img/<id>.png (320×240)
```

Kamera S membidik rambu duga 0-2,5 m di KP4. Label per sampel (semua ASUMSI): TSS, Fe(OH)₃ partikulat, muka air KP4, warna air, pencahayaan, geser kamera; set uji di luar rentang latih. `data/citra/` tidak di-commit (dapat dibangkitkan ulang dari seed). Hasil CV pada citra ini **tidak** berlaku langsung untuk kamera nyata (*domain gap*, §6.2); hasil CV: `src/edge/README.md` dan `docs/hasil-evaluasi.md`.
