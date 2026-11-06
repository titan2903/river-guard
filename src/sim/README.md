# Simulator RIVER-GUARD

Simulator fisika-kimia (proposal §4.7) dan node sensor IoT virtual (§4.8). Isi: hidraulika saluran + pH dengan penyangga, broker MQTT, skema topic/payload ([`docs/skema-mqtt.md`](../../docs/skema-mqtt.md)), node sensor virtual, interlock L1, dan fail-safe L0.

```bash
cd src/sim
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
docker compose up -d                                   # Mosquitto 2.0.22 di localhost:1883
.venv/bin/python -m pytest -q tests                    # uji MQTT dilewati bila broker mati

.venv/bin/python -m riverguard_sim.node_mqtt --lokasi demo,s11-a,s11-b,s11-c &  # node sensor virtual + L1
.venv/bin/python -m riverguard_sim.sim_mqtt --skenario s1 --lokasi demo --kecepatan 10 &
.venv/bin/python -m riverguard_sim.sim_mqtt --skenario s11 --kecepatan 10 &
# lalu backend (src/backend) dan scene 3D (src/scene3d)
```

Mode offline (tanpa MQTT, untuk evaluasi cepat):

```python
from riverguard_sim.simulator import Konfigurasi, jalankan
from riverguard_sim.skenario import SKENARIO
sim = jalankan(Konfigurasi(), SKENARIO["s1"], durasi_s=900)
print(sim.total)   # sungai_m3, sungai_tidak_memenuhi_m3, tangki_m3, luapan_m3
```

## Model

| Modul | Isi | Asumsi utama |
| :-- | :-- | :-- |
| `kimia.py` | pH dari kesetimbangan muatan; asam/basa kuat + penyangga poliprotik (fosfat, karbonat, asetat); pencampuran kekal | 25 °C, aktivitas = konsentrasi, tanpa pertukaran CO₂ |
| `simulator.py` | Saluran plug-flow (sel 1 m, dt = dx/v), gerbang dengan waktu aktuasi, tangki karantina tercampur sempurna, luapan saat penuh, volume tidak memenuhi baku mutu yang lolos ke sungai | L = 31 m, v = 0,8 m/s, t_aktuasi = 20 s, debit 1.200 m³/hari, tangki 150 m³ (contoh proposal §4.2–4.3) |
| `sensor.py` | Respons orde-1 (t90), derau, drift, fouling (pengali t90), nilai macet; sensor COD *online* ±10% [R19] + bias warna + kalibrasi terhadap lab | pH t90 = 15 s (contoh §4.2); ±10% dibaca sebagai ±2σ; bias warna 0,02 mg/L per Pt-Co (asumsi) |
| `interlock.py` | L1: ambang tetap pH 6,3–8,7, suhu 38 °C, turbiditas 50 NTU, warna 160 Pt-Co; konfirmasi 3 s; kembali `lepas` setelah normal 60 s. L0: heartbeat > 3 s atau gerbang putus -> `alih` | Ambang turbiditas = asumsi (belum dikalibrasi ke TSS); warna 160 = 0,8 × 200 Pt-Co; tahan 60 s > waktu tempuh 36 s |
| `spektral.py` | Absorbansi campuran zat warna (Beer–Lambert, ε dari [R22]); sensor 8 kanal F1–F8 (pusat/FWHM AS7341 [R21]); Pt-Co acuan pada 455 nm (single wavelength, SNI 6989.80:2011); estimasi Pt-Co sensor dari F2/F3 | Bentuk respons kanal Gaussian dan sumber cahaya rata (datasheet hanya memberi kurva sebagai gambar); **skala absorbansi per unit Pt-Co = asumsi** dari kepekaan Hach 8025 dengan anggapan sel 2,54 cm |
| `koagulasi.py` | Turbiditas sisa vs dosis PAC dan pH (interpolasi data R5 Fig. 1), penurunan alkalinitas oleh PAC (R4 Fig. 4) | Data air kaolin, bukan limbah tekstil; zat warna tersisih 30% × efisiensi, COD partikulat 40% (asumsi) |
| `verifikasi.py` | Baku mutu per kelas debit [R2], kelas lolos/abu/gagal dengan k = 0,85, lab virtual (jeda 2,5–3 jam [R18]) | Galat lab 5% (asumsi) |
| `dosing.py` | Netralisasi tangki: jar-test (titrasi sub-sampel) + feedforward 90% + umpan balik (titrasi ulang), dan baseline PID pada pH terukur | Pompa maks 2 mmol/L/menit, pencampuran + sensor τ = 120 s, galat sampel 5% (satu faktor konsentrasi); PID disetel grid search pada S1 |
| `olah.py` | Satu siklus olah batch: netralisasi → jar-test PAC pada sub-sampel (dosis terendah yang memenuhi target [R6]) → koagulasi (aduk 15,3 menit [R4], endap 10 menit [R5]) → sensor → verifikasi | Derau turbidimeter jar-test 5% |
| `simulator.py` (siklus) | Fase tangki menampung → netralisasi → koagulasi → endap → verifikasi → kuras (sungai/IPAL); batch dibatalkan bila air baru masuk; alarm > 80%; metrik salah lepas, kembali ke IPAL, bahan kimia | Pompa kuras 100 m³/jam; olah dimulai setelah gerbang "lepas" 60 s |
| `evaluasi.py` | Tabel evaluasi offline: `dosing` (RQ2), `s7`, `s10` | n = 20 seed untuk dosing |
| `skenario.py` | `normal`, `s1` (asam kuat pH 2, 10 menit), `s2` (asam lemah ber-penyangga, pH awal 2), `s11-a/b/c` (tiga air pembanding) | Air normal pH 7,5 + karbonat 2 mmol/L, 20 NTU, 80 Pt-Co; S2 fosfat 50 mmol/L; S11 lihat kode |

Semua komposisi dan parameter adalah **asumsi** untuk simulasi, bukan data pabrik. Kriteria "memenuhi" untuk metrik volume lolos saat ini hanya pH 6–9 dan suhu ≤ 38 °C [R2]. Sumber data literatur dan lisensinya: [`riverguard_sim/data/SUMBER.md`](riverguard_sim/data/SUMBER.md).

## Hasil cek (di bawah asumsi di atas)

- S1 tanpa kendali: 8,33 m³ air ber-pH 2 lolos ke sungai (= debit × 10 menit).
- S1 dan S2 dengan sensor + L1: 0 m³ lolos (offline dan live lewat MQTT). Sesuai desain L = L_min: deteksi + aktuasi selesai sebelum air asam menempuh 29 m dari titik ukur ke gerbang.
- Fouling pH 2× (S10): masih 0 m³ lolos, karena untuk lonjakan besar ambang 6,3 terlewati jauh sebelum t90. Fouling 10×: sebagian lolos. Rumus L_min dengan t_sensor = t90 (§4.2) jadi konservatif untuk lonjakan besar; lonjakan kecil dekat ambang belum diuji.
- S8 (node mati): L0 memaksa `alih` 3–4,5 s setelah telemetri berhenti; setelah node hidup lagi dan pembacaan normal 60 s, L1 mengembalikan `lepas`.
- S11: A dan B `lepas`, C `tahan` (warna ±232 Pt-Co > 160). pH A setelah 1 mmol/L HCl = 6,8; B = 3,0.
- Galat estimasi Pt-Co sensor (F2/F3) terhadap acuan 455 nm: −3% (MO), +4% (MB), +2% (RB5). Metilen biru 2 µmol/L hanya ±14 Pt-Co walau tampak biru: skala Pt-Co (455 nm) memang kurang mewakili warna biru (§4.6, [R20]).
- Olah batch: S1 dan S2 dinetralkan lalu `lepas`; S2 butuh basa ±6× S1 (74 vs 12 mmol/L). S11-C `tolak` (COD 120 > 115 mg/L): koagulasi tidak cukup untuk COD dan zat warna terlarut, sesuai batasan §4.5.

## Evaluasi RQ2: netralisasi (`python -m riverguard_sim.evaluasi dosing`)

| Air | Metode | tercapai | menit_median | menit_maks | kimia_mmol_l | ph_maks_transien | ph_akhir |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| S1 asam kuat | jar-test + umpan balik (galat sampel 5%) | 20/20 | 50.5 | 63.0 | 11.8 | 7.48 | 7.43 |
| S1 asam kuat | jar-test + umpan balik (galat sampel 15%) | 20/20 | 46.2 | 54.5 | 12.2 | 10.37 | 7.44 |
| S1 asam kuat | PID (disetel pada S1) | 20/20 | 29.2 | 32.5 | 13.3 | 9.53 | 7.48 |
| S2 asam lemah ber-penyangga | jar-test + umpan balik (galat sampel 5%) | 20/20 | 60.8 | 69.2 | 73.3 | 7.49 | 7.45 |
| S2 asam lemah ber-penyangga | jar-test + umpan balik (galat sampel 15%) | 20/20 | 60.8 | 69.2 | 75.0 | 7.88 | 7.48 |
| S2 asam lemah ber-penyangga | PID (disetel pada S1) | 20/20 | 234.3 | 235.2 | 69.4 | 7.32 | 7.32 |

Di bawah asumsi model: pada air tanpa penyangga kuat (S1), PID yang disetel pada S1 lebih cepat (29 vs 50 menit median) karena jar-test + umpan balik menghabiskan waktu menunggu pembacaan stabil. Pada air ber-penyangga (S2), PID yang sama butuh ±234 menit, sedangkan jar-test ±61 menit; pemakaian bahan kimia setara (selisih < 10%). Galat sampel 15% membuat jar-test sempat melampaui target (pH transien 10,4 pada S1). Kesimpulan ini bergantung pada τ, laju pompa, dan penyetelan PID yang semuanya asumsi.

## S7 dan S10 (`evaluasi s7`, `evaluasi s10`)

| Air | Metode | lolos_tak_memenuhi_m3 | luapan_m3 | ditampung_m3 | dilepas_setelah_olah_m3 | salah_lepas_m3 | kembali_ipal_m3 | batch | alarm |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: |
| S7 asam kuat 4 jam | tangki 150 m³ | 50.29 | 50.89 | 150.0 | 150.0 | 0.0 | 0.0 | 1 | 1 |
| S7 asam kuat 4 jam | tangki 250 m³ | 0.0 | 0.0 | 200.9 | 200.9 | 0.0 | 0.0 | 1 | 1 |

- S7: kejadian 4 jam (200 m³) melebihi tangki 150 m³; ±50 m³ air asam meluap ke sungai, alarm > 80% tercatat. Tangki 250 m³ menampung seluruhnya. Sistem tidak pernah melepas air belum terolah demi mengosongkan tangki; luapan adalah batas kapasitas fisik.
- S10 (S1 dengan t90 pH × 1; 1,5; 2; 5; 10 dan galat sampel 5%/15%): 0 m³ lolos dan 0 m³ salah lepas pada seed yang diuji. Pada `tests/test_interlock.py`, fouling 10× dengan seed lain membuat sebagian lolos, jadi 10× berada di sekitar batas. Galat sampel tidak memengaruhi volume lolos; ia memengaruhi waktu dan bahan kimia olah.

## Belum ada (langkah berikutnya)

Generator citra dari scene 3D, CV, Edge AI (minggu 4–5); skenario S3–S6, S9; kurva RQ1 (salah lepas/tahan terhadap k). ADMI belum dihitung: tabel bobot spektrofotometri dan acuan putih (Allen dkk. 1973 / SM 2120 F) tidak ditemukan dalam sumber terbuka. Konduktivitas/TDS belum dimodelkan. Watchdog proses edge untuk L0 menunggu container edge (minggu 5).
