# Simulator RIVER-GUARD

Simulator fisika-kimia (proposal §4.7) dan node sensor IoT virtual (§4.8). Langkah 1 rencana kerja: hidraulika saluran + pH dengan penyangga, broker MQTT, skema topic/payload ([`docs/skema-mqtt.md`](../../docs/skema-mqtt.md)), node sensor virtual.

```bash
cd src/sim
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
docker compose up -d                                   # Mosquitto 2.0.22 di localhost:1883
.venv/bin/python -m pytest -q tests                    # uji MQTT dilewati bila broker mati

.venv/bin/python -m riverguard_sim.node_mqtt --node ukur-01 &           # node sensor virtual
.venv/bin/python -m riverguard_sim.sim_mqtt --skenario s1 --kecepatan 10 # simulator live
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
| `sensor.py` | Respons orde-1 (t90), derau, drift, fouling (pengali t90), nilai macet | pH t90 = 15 s (contoh §4.2); derau = nilai contoh |
| `skenario.py` | `normal`, `s1` (asam kuat pH 2, 10 menit), `s2` (asam lemah ber-penyangga, pH awal 2) | Air normal pH 7,5 + karbonat 2 mmol/L; S2 fosfat 50 mmol/L |

Semua komposisi dan parameter adalah **asumsi** untuk simulasi, bukan data pabrik. Kriteria "memenuhi" saat ini hanya pH 6–9 dan suhu ≤ 38 °C [R2]. Parameter lain (warna, COD, TSS) ditambahkan pada minggu 3.

## Hasil cek awal (offline, S1)

- Tanpa kendali: 8,33 m³ air ber-pH 2 lolos ke sungai (= debit × 10 menit).
- Gerbang diperintah "alih" saat pembacaan pH < 4 (uji MQTT): 0 m³ lolos. Sesuai desain L = L_min: deteksi + aktuasi selesai sebelum air asam menempuh 29 m dari titik ukur ke gerbang.

## Belum ada (langkah berikutnya)

Interlock L1 dan fail-safe L0 (minggu 2), backend WebSocket ke scene 3D, dashboard; koagulasi, warna, COD, verifikasi, jar-test (minggu 3–4).
