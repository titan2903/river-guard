# Backend RIVER-GUARD

FastAPI (proposal §4.10): berlangganan topic MQTT perangkat, menyimpan state dan **log kejadian** (SQLite), lalu melayani dashboard dan WebSocket untuk scene 3D.

```bash
# dari src/backend; broker harus aktif (docker compose up -d di src/sim)
../sim/.venv/bin/pip install -r requirements.txt     # atau venv sendiri
../sim/.venv/bin/python -m uvicorn app:app --port 8000
../sim/.venv/bin/python -m pytest -q test_backend.py # uji ujung-ke-ujung (menjalankan sim + node sendiri)
```

| Endpoint | Isi |
| :-- | :-- |
| `GET /` | Dashboard 2D: status node, telemetri, gerbang (sumber L0/L1), kolam KP4 (fase, kapur, flokulan, Fe/Mn lab, pemicu logam), lumpur/luapan (simulator), log kejadian |
| `GET /api/status` | State semua lokasi (tanpa data simulator) |
| `GET /api/kejadian?limit=50` | Log: perubahan status node/edge, perintah gerbang, perubahan target / L0, keputusan L2, fase KP4, alarm KP4 ≥ 80% |
| `WS /ws/lokasi/{lokasi}` | Kontrak scene tata letak (`src/scene3d/README.md`) |
| `WS /ws/s11` | Kontrak scene S11 dari lokasi `s11-a`, `s11-b`, `s11-c`, `s11-d` |
| `POST /api/demo/{lokasi}` | `{"skenario": "s4", "kecepatan": 30, "jeda": true}` (semua opsional) → topic `sim/v1/{lokasi}/kontrol` (hanya simulator); log `demo`; status jeda di `demo.jeda` scene |
| `POST /api/kamera/{lokasi}` | Citra PNG/JPEG ≤ 2 MB dari kamera virtual → `riverguard/v1/{lokasi}/kamera/kam-01/citra` |
| `GET /scene/` | Build scene 3D (`src/scene3d/dist`), bila ada |

Env: `MQTT_HOST` (localhost), `MQTT_PORT` (1883), `DB_PATH` (`kejadian.sqlite` di folder ini).

Angka dan keputusan berasal dari topic perangkat `riverguard/v1/...` (termasuk `l2/status`, `kolam/status`, dan heartbeat edge; payload: `docs/skema-mqtt.md`). Topic simulator `sim/v1/.../kebenaran` hanya dipakai untuk **tampilan** scene 3D (warna air saluran dan KP4), nama skenario demo, dan metrik simulator (`demo.lolos_m3`, `luapan_m3`, `lumpur_kg`) yang diberi label terpisah. Perintah gerbang disimpan per sumber (L1, L2). Endpoint tanpa autentikasi: jalankan hanya di `127.0.0.1` (default `scripts/demo.sh`).

Frame scene (`ke_scene`, spek §5.10): `sensor{ph, turbiditas_ntu, tss_mg_l, konduktivitas_us_cm, debit_m3_hari, muka_air_m}`, `saluran{warna}`, `kolam{level, warna, isi_m3, kapasitas_m3, muka_air_m, fase, sisa_fase_s, alarm, keputusan, kapur_g_l, flokulan_mg_l, uji_lab, pemicu_logam}` (`uji_lab`/`pemicu_logam` diteruskan apa adanya dari `kolam/status`), `gerbang`, `pompa{kapur, flokulan, resirkulasi}`, `status`, `lapis{L0,L1,L2}`, `perangkat`, `demo{skenario, kecepatan, t_sim, lolos_m3, luapan_m3, lumpur_kg}`, `log`. Warna default sebelum ada `tampilan`: `#3a7d6e`. Pompa mengikuti fase KP4: `kapur_*` → pompa kapur; `endap` dengan dosis flokulan > 0 → pompa flokulan; `kembali` → pompa resirkulasi KP4 → KP1. Log mencatat perubahan fase KP4 (jenis `kolam`) dan alarm isi ≥ 80%.
