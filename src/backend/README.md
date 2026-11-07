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
| `GET /` | Dashboard 2D: status node, telemetri, gerbang (sumber L0/L1), isi tangki, log kejadian |
| `GET /api/status` | State semua lokasi (tanpa data simulator) |
| `GET /api/kejadian?limit=50` | Log: perubahan status node, perintah gerbang, perubahan target / L0 |
| `WS /ws/lokasi/{lokasi}` | Kontrak scene tata letak (`src/scene3d/README.md`) |
| `WS /ws/s11` | Kontrak scene S11 dari lokasi `s11-a`, `s11-b`, `s11-c` |
| `POST /api/demo/{lokasi}` | `{"skenario": "s3", "kecepatan": 30}` → topic `sim/v1/{lokasi}/kontrol` (hanya simulator); log `demo` |
| `POST /api/kamera/{lokasi}` | Citra PNG/JPEG ≤ 2 MB dari kamera virtual → `riverguard/v1/{lokasi}/kamera/kam-01/citra` |
| `GET /scene/` | Build scene 3D (`src/scene3d/dist`), bila ada |

Env: `MQTT_HOST` (localhost), `MQTT_PORT` (1883), `DB_PATH` (`kejadian.sqlite` di folder ini).

Angka dan keputusan berasal dari topic perangkat `riverguard/v1/...` (termasuk `l2/status` dan heartbeat edge). Topic simulator `sim/v1/.../kebenaran` hanya dipakai untuk **tampilan** scene 3D (warna air, busa), nama skenario demo, dan metrik simulator yang diberi label terpisah. Perintah gerbang disimpan per sumber (L1, L2). Log mencatat perubahan keputusan L2 dan status edge. Endpoint tanpa autentikasi: jalankan hanya di `127.0.0.1` (default `scripts/demo.sh`). Pompa dosing dan flok di scene 3D mengikuti fase tangki (netralisasi → pompa basa; koagulasi → pompa PAC; koagulasi/endap → flok). Log mencatat juga perubahan fase tangki dan alarm > 80%.
