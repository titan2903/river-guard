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

Env: `MQTT_HOST` (localhost), `MQTT_PORT` (1883), `DB_PATH` (`kejadian.sqlite` di folder ini).

Angka dan keputusan berasal dari topic perangkat `riverguard/v1/...`. Topic simulator `sim/v1/.../kebenaran` hanya dipakai untuk **warna tampilan** air di scene 3D. Pompa dosing dan flok di scene 3D mengikuti fase tangki (netralisasi → pompa basa; koagulasi → pompa PAC; koagulasi/endap → flok). Busa (kamera/CV) masih bernilai tetap. Log mencatat juga perubahan fase tangki dan alarm > 80%.
