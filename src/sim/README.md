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
print(sim.total)   # sungai_m3, sungai_tidak_memenuhi_m3, tangki_m3, luapan_m3
```

## Model

| Modul | Isi | Asumsi utama |
| :-- | :-- | :-- |
| `kimia.py` | pH dari kesetimbangan muatan; asam/basa kuat + penyangga poliprotik (fosfat, karbonat, asetat); pencampuran kekal; ion Na⁺/Cl⁻ dicatat (garam hasil netralisasi); konduktivitas EC25 = Σ Λ⁰·c (Kohlrausch) | 25 °C, aktivitas = konsentrasi, tanpa pertukaran CO₂; konduktivitas tanpa koreksi kekuatan ion (terlalu tinggi pada larutan pekat); garam latar 10 mmol/L (asumsi) |
| `simulator.py` | Saluran plug-flow (sel 1 m, dt = dx/v), gerbang dengan waktu aktuasi, tangki karantina tercampur sempurna, luapan saat penuh, volume tidak memenuhi baku mutu yang lolos ke sungai | L = 31 m, v = 0,8 m/s, t_aktuasi = 20 s, debit 1.200 m³/hari, tangki 150 m³ (contoh proposal §4.2–4.3) |
| `sensor.py` | Respons orde-1 (t90), derau, drift, fouling (pengali t90), nilai macet; sensor konduktivitas; sensor COD *online* ±10% [R19] + bias warna + kalibrasi terhadap lab | pH t90 = 15 s (contoh §4.2); konduktivitas t90 = 10 s, derau 5 µS/cm (asumsi); ±10% dibaca sebagai ±2σ; bias warna 0,02 mg/L per Pt-Co (asumsi) |
| `interlock.py` | L1: ambang tetap pH 6,3–8,7, suhu 38 °C, turbiditas 50 NTU, warna 160 Pt-Co; konfirmasi 3 s; kembali `lepas` setelah normal 60 s. L0: heartbeat > 3 s atau gerbang putus -> `alih` | Ambang turbiditas = asumsi (belum dikalibrasi ke TSS); warna 160 = 0,8 × 200 Pt-Co; tahan 60 s > waktu tempuh 36 s |
| `spektral.py` | Absorbansi campuran zat warna (Beer–Lambert, ε dari [R22]); sensor 8 kanal F1–F8 (pusat/FWHM AS7341 [R21]); Pt-Co acuan pada 455 nm (single wavelength, SNI 6989.80:2011); estimasi Pt-Co sensor dari F2/F3 | Bentuk respons kanal Gaussian dan sumber cahaya rata (datasheet hanya memberi kurva sebagai gambar); **skala absorbansi per unit Pt-Co = asumsi** dari kepekaan Hach 8025 dengan anggapan sel 2,54 cm |
| `koagulasi.py` | Turbiditas sisa vs dosis PAC dan pH (interpolasi data R5 Fig. 1), penurunan alkalinitas oleh PAC (R4 Fig. 4) | Data air kaolin, bukan limbah tekstil; zat warna tersisih 30% × efisiensi, COD partikulat 40% (asumsi) |
| `verifikasi.py` | Baku mutu per kelas debit [R2], kelas lolos/abu/gagal dengan k = 0,85, lab virtual (jeda 2,5–3 jam [R18]) | Galat lab 5% (asumsi) |
| `dosing.py` | Netralisasi tangki: jar-test (titrasi sub-sampel) + feedforward 90% + umpan balik (titrasi ulang), dan baseline PID pada pH terukur | Pompa maks 2 mmol/L/menit, pencampuran + sensor τ = 120 s, galat sampel 5% (satu faktor konsentrasi); PID disetel grid search pada S1 |
| `olah.py` | Satu siklus olah batch: netralisasi → jar-test PAC pada sub-sampel (dosis terendah yang memenuhi target [R6]) → koagulasi (aduk 15,3 menit [R4], endap 10 menit [R5]) → sensor → verifikasi | Derau turbidimeter jar-test 5% |
| `simulator.py` (siklus) | Fase tangki menampung → netralisasi → koagulasi → endap → verifikasi → kuras (sungai/IPAL); batch dibatalkan bila air baru masuk; alarm > 80%; metrik salah lepas, kembali ke IPAL, bahan kimia | Pompa kuras 100 m³/jam; olah dimulai setelah gerbang "lepas" 60 s |
| `evaluasi.py` | Tabel evaluasi offline: `dosing` (RQ2), `s7`, `s10`, `rq1`, `matriks` (confusion matrix RQ1), `sampel` (20 sampel bernilai diketahui per parameter), `tangki`, `keputusan` (tangki: COD sensor online vs lab), `siklus` (lolos siklus pertama), `sensitivitas` (volume lolos vs L dan t_sensor) | n = 20 seed untuk dosing; 4.000 batch untuk RQ1 |
| `tampilan.py` | Warna tampak air (sRGB) dari spektrum zat warna: T(λ) → XYZ (CIE 1931 2°) → sRGB, dan ΔE*ab terhadap air bening; hanya untuk citra/tampilan/label CV, bukan nilai ukur | Cahaya equal-energy; kedalaman air terlihat 10 cm |
| `dataset_citra.py` | Daftar sampel citra CV (`sampel.json`) + label nilai sebenarnya (`label.csv`): zat warna, Pt-Co acuan, warna, ΔE*ab terhadap air bening, busa, cahaya, sudut kamera; set uji di luar rentang cahaya/sudut latih | Konsentrasi maks = absorbansi puncak 0,2/cm; 50% sampel tanpa busa; 25% uji |
| `skenario.py` | `normal`, `s1` (asam kuat pH 2, 10 menit), `s2` (asam lemah ber-penyangga, pH awal 2), `s3` (metilen biru 2 µmol/L, pH normal), `s4` (busa 50%), `s7`, `s11-a/b/c`; `normal_bervariasi(seed)` (variasi alami lambat); `DEMO` (skenario live + gangguan sensor/jaringan S5, S5b, S6, S8 pada node virtual) | Air normal pH 7,5 + karbonat 2 mmol/L, garam 10 mmol/L, 20 NTU, ±70 Pt-Co; S2 fosfat 50 mmol/L; variasi normal dan nilai gangguan demo = asumsi |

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

## Evaluasi RQ1: ketepatan keputusan lepas (`evaluasi rq1`)

4.000 batch hasil olah acak, debit 1.200 m³/hari (COD ≤ 115, TSS ≤ 30 mg/L, warna ≤ 200 Pt-Co, pH 6–9, suhu ≤ 38 °C [R2]). **Sebaran batch = asumsi** (tiap parameter independen, seragam 0,5–1,2 × baku mutu; pH 5,8–9,2; suhu 26–40 °C; zat warna campuran acak MO/RB5/MB), sengaja ditaruh di sekitar baku mutu. Hanya 27,1% batch yang memenuhi semua parameter. Salah lepas = % dari batch yang sebenarnya tidak memenuhi; salah tahan = % dari batch yang memenuhi. "Tanpa lab" = zona abu-abu langsung ditolak.

| Galat | k | salah_lepas_% | salah_tahan_% | uji_lab_% | tanpa_lab_salah_lepas_% | tanpa_lab_salah_tahan_% | batch_memenuhi_% |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| COD σ 5%, TSS σ 15%, lab σ 5% | k = 0.7 | 1.34 | 30.2 | 27.3 | 0.0 | 99.8 | 27.1 |
| COD σ 5%, TSS σ 15%, lab σ 5% | k = 0.8 | 1.75 | 28.1 | 25.8 | 0.07 | 94.5 | 27.1 |
| COD σ 5%, TSS σ 15%, lab σ 5% | k = 0.85 | 2.02 | 27.1 | 23.3 | 0.24 | 85.8 | 27.1 |
| COD σ 5%, TSS σ 15%, lab σ 5% | k = 0.9 | 2.54 | 28.2 | 19.6 | 0.65 | 73.1 | 27.1 |
| COD σ 5%, TSS σ 15%, lab σ 5% | k = 1.0 | 6.51 | 17.6 | 5.2 | 5.31 | 32.8 | 27.1 |
| COD σ 5%, TSS σ 15%, lab σ 2% | k = 0.7 | 1.06 | 22.3 | 27.3 | 0.0 | 99.8 | 27.1 |
| COD σ 5%, TSS σ 15%, lab σ 2% | k = 0.8 | 1.41 | 22.4 | 25.8 | 0.07 | 94.5 | 27.1 |
| COD σ 5%, TSS σ 15%, lab σ 2% | k = 0.85 | 1.75 | 22.5 | 23.3 | 0.24 | 85.8 | 27.1 |
| COD σ 5%, TSS σ 15%, lab σ 2% | k = 0.9 | 2.23 | 22.4 | 19.6 | 0.65 | 73.1 | 27.1 |
| COD σ 5%, TSS σ 15%, lab σ 2% | k = 1.0 | 6.51 | 17.6 | 5.2 | 5.31 | 32.8 | 27.1 |
| COD σ 10%, TSS σ 25%, lab σ 5% | k = 0.7 | 2.61 | 35.8 | 27.4 | 0.0 | 99.6 | 27.1 |
| COD σ 10%, TSS σ 25%, lab σ 5% | k = 0.8 | 3.05 | 34.8 | 25.6 | 0.24 | 93.7 | 27.1 |
| COD σ 10%, TSS σ 25%, lab σ 5% | k = 0.85 | 3.6 | 35.7 | 23.2 | 0.75 | 86.1 | 27.1 |
| COD σ 10%, TSS σ 25%, lab σ 5% | k = 0.9 | 4.29 | 35.0 | 19.4 | 1.78 | 74.6 | 27.1 |
| COD σ 10%, TSS σ 25%, lab σ 5% | k = 1.0 | 9.67 | 25.4 | 5.3 | 7.85 | 39.2 | 27.1 |

Di bawah asumsi ini:
- Uji lab untuk zona abu-abu menurunkan salah tahan secara besar (pada k = 0,85: 86% → 27%) dengan harga salah lepas yang naik (0,24% → 2,0%) dan ±23% batch diuji lab. Salah lepas tambahan berasal dari batch yang nilainya sedikit di atas baku mutu tetapi terbaca lolos oleh lab yang juga punya galat; galat lab 2% hanya sedikit menurunkannya (1,75%). Galat lab adalah asumsi (presisi metode belum diambil dari SNI).
- k yang lebih kecil menurunkan salah lepas dan menaikkan beban lab, seperti dugaan proposal §4.4. Tanpa lab, k = 0,7 hampir tidak pernah salah lepas, tetapi hampir semua batch yang memenuhi ikut ditahan.
- Target proposal "salah lepas mendekati 0" baru tercapai pada kebijakan tanpa lab dengan k ≤ 0,8 (dengan salah tahan > 90%). Dengan lab, salah lepas 1–4% tergantung k dan galat.
- Sebaran batch sangat memengaruhi angka absolut. Dengan data batch nyata dari pabrik, tabel ini harus dihitung ulang.

## Confusion matrix, sampel bernilai diketahui, tangki per sumber COD, siklus pertama

```bash
.venv/bin/python -m riverguard_sim.evaluasi matriks     # jumlah batch lepas/tahan vs memenuhi/tidak, k = 0,8 / 0,85 / 0,9 (±1 s)
.venv/bin/python -m riverguard_sim.evaluasi lab         # margin hasil lab, duplo, k TSS, lab semua parameter; seed 7 + seed uji 101–105 (±30 s)
.venv/bin/python -m riverguard_sim.evaluasi sampel      # 20 sampel per parameter, galat + kesesuaian kelas (±1 s)
.venv/bin/python -m riverguard_sim.evaluasi keputusan   # V = Q × t untuk kejadian 30 menit, COD online ±3 menit, lab 3 jam, lab luar 2 hari
.venv/bin/python -m riverguard_sim.evaluasi siklus      # olah_batch S1, S2, S3, S11-C × jar-test/PID, 20 seed (±15 s)
```

Tabel hasil dan cara membacanya ada di `docs/hasil-evaluasi.md` (RQ1, "Sampel bernilai diketahui", RQ2). Catatan:
- `matriks` memakai batch dan galat yang sama dengan baris "COD σ 5%, TSS σ 15%, lab σ 5%" pada `rq1` (diuji di `tests/test_evaluasi.py`).
- `sampel` adalah analog virtual uji bench larutan standar. Untuk pH, suhu, TSS, dan COD, galatnya hanya derau yang diasumsikan model; untuk warna, galat juga memuat efek lebar pita kanal sensor.
- `siklus`: S11-C lolos 4/20 setelah uji lab padahal COD sebenarnya 115,0–115,4 mg/L (> 115): lepas palsu karena galat lab 5% dan keputusan lab tanpa margin.

## Evaluasi RQ2: kebutuhan tangki terhadap debit (`evaluasi tangki`)

Satu kejadian asam kuat berdurasi D, tangki tak terbatas. "Rumus" = Q × t_kejadian (§4.3).

| Debit | | 10 mnt: simulasi / rumus (m³) | 30 mnt: simulasi / rumus (m³) | 60 mnt: simulasi / rumus (m³) | 240 mnt: simulasi / rumus (m³) | tahan sampai lab 3 jam (m³) |
| :-- | :-- | --: | --: | --: | --: | --: |
| 50 m³/hari |  | 0.4 / 0.3 | 1.1 / 1.0 | 2.1 / 2.1 | 8.4 / 8.3 | 6.2 |
| 100 m³/hari |  | 0.8 / 0.7 | 2.2 / 2.1 | 4.2 / 4.2 | 16.7 / 16.7 | 12.5 |
| 500 m³/hari |  | 3.8 / 3.5 | 10.8 / 10.4 | 21.2 / 20.8 | 83.7 / 83.3 | 62.5 |
| 1200 m³/hari |  | 9.2 / 8.3 | 25.9 / 25.0 | 50.9 / 50.0 | 200.9 / 200.0 | 150.0 |
| 3000 m³/hari |  | 23.0 / 20.8 | 64.7 / 62.5 | 127.2 / 125.0 | 502.2 / 500.0 | 375.0 |

- Volume tertampung ≈ rumus + Q × ±65 s (jeda deteksi + konfirmasi L1 3 s + aktuasi + masa tahan 60 s sebelum gerbang kembali `lepas`). Jadi untuk ukuran tangki, rumus §4.3 cukup bila ditambah margin ±1–2 menit aliran.
- Pada kebijakan saat ini, uji lab dilakukan pada isi tangki, bukan dengan menahan aliran, sehingga jeda lab (2,5–3 jam) tidak menambah volume tampung kejadian; ia memperpanjang t_siklus (S11-C: ±218 menit, termasuk 177 menit lab). Bila gerbang ditahan `alih` sampai hasil lab, kebutuhan tangki menjadi Q × 3 jam (kolom terakhir), contoh 150 m³ pada 1.200 m³/hari.
- Kejadian kedua selama siklus olah membatalkan batch dan menambah isi tangki, sehingga ukuran tangki juga bergantung pada frekuensi kejadian (belum dianalisis: perlu data frekuensi kejadian pabrik).

## Citra latih/uji CV (generator dari scene 3D)

```bash
.venv/bin/python -m riverguard_sim.dataset_citra --n 400 --seed 1 --keluar ../../data/citra
cd ../scene3d && npm run citra -- ../../data/citra       # -> data/citra/img/<id>.png (320×240)
```

`data/citra/` tidak di-commit (dapat dibangkitkan ulang dari seed). Batasan: warna air = warna transmisi × albedo dasar beton 0,6 (asumsi), tanpa model hamburan turbiditas; busa = gumpalan putih pada sel 0,1 m, label `busa` = fraksi sel berbusa di permukaan air depan kamera. Hasil CV pada citra ini **tidak** berlaku langsung untuk kamera nyata (*domain gap*, §6.2).

## Sensitivitas proteksi (`evaluasi sensitivitas`)

Volume air tidak memenuhi baku mutu yang lolos ke sungai per kejadian (m³, median dan maks dari 20 seed), sebagai fungsi panjang saluran L dan pengali t90 sensor pH (t90 desain 15 s). Hanya proteksi L1, tanpa siklus olah.

| Air | L | t90 × 1 | t90 × 2 | t90 × 5 | t90 × 10 |
| :-- | :-- | --: | --: | --: | --: |
| S1 pH 2 | 10 m | 0,08 (0,08) | 0,10 (0,10) | 0,16 (0,16) | 0,27 (0,29) |
| S1 pH 2 | 20 m | 0,00 (0,00) | 0,01 (0,01) | 0,03 (0,03) | 0,10 (0,11) |
| S1 pH 2 | 31 m | 0,00 (0,00) | 0,00 (0,00) | 0,00 (0,00) | 0,00 (0,01) |
| S1 pH 2 | 45 m | 0,00 (0,00) | 0,00 (0,00) | 0,00 (0,00) | 0,00 (0,00) |
| lonjakan pH 5,5 | 10 m | 0,13 (0,15) | 0,22 (0,23) | 0,48 (0,49) | 0,89 (0,93) |
| lonjakan pH 5,5 | 20 m | 0,02 (0,02) | 0,06 (0,07) | 0,30 (0,32) | 0,72 (0,76) |
| lonjakan pH 5,5 | 31 m | 0,00 (0,00) | 0,00 (0,00) | 0,11 (0,13) | 0,53 (0,56) |
| lonjakan pH 5,5 | 45 m | 0,00 (0,00) | 0,00 (0,00) | 0,00 (0,00) | 0,29 (0,32) |

- Pada L = 31 m (contoh L_min §4.2), tidak ada yang lolos sampai t90 × 2 untuk kedua jenis lonjakan.
- Lonjakan ringan (dekat ambang L1 6,3) lebih rentan terhadap fouling daripada lonjakan besar, karena ambang baru terlewati setelah sebagian besar respons sensor berjalan. Rumus L_min dengan t_sensor = t90 tidak konservatif untuk lonjakan ringan bila t90 sebenarnya ≥ 5× desain.

## Belum ada (langkah berikutnya)

ADMI belum dihitung: tabel bobot spektrofotometri dan acuan putih (Allen dkk. 1973 / SM 2120 F) tidak ditemukan dalam sumber terbuka. Konduktivitas dihitung tanpa koreksi kekuatan ion dan tanpa pengaruh suhu. Ukuran tangki terhadap frekuensi kejadian belum dianalisis, karena perlu data frekuensi kejadian pabrik. Evaluasi Edge AI (S3–S6, S9) ada di `src/edge`, dan ringkasan semua hasil di `docs/hasil-evaluasi.md`.
