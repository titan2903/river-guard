# Skema Topic/Payload MQTT RIVER-GUARD (v1)

Skema ini dipakai oleh node sensor virtual sekarang dan oleh perangkat fisik pada tahap lanjutan (proposal §4.8), sehingga dashboard dan modul AI tidak membedakan sumber data. Implementasi: `src/sim/riverguard_sim/mqtt_io.py`.

- Akar topic: `riverguard/v1/{lokasi}/...`. `v1` dinaikkan bila ada perubahan yang tidak kompatibel.
- Payload JSON UTF-8. Setiap payload membawa `skema` (nama/versi) dan `ts`.
- `ts` = detik epoch. Pada simulator, `ts` = waktu mulai + waktu simulasi (jam simulasi, bisa lebih cepat dari waktu nyata).
- Satuan ditulis di nama field (`suhu_c`, `debit_m3_hari`, `isi_m3`).

| Topic | Arah | QoS / retain | Payload |
| :-- | :-- | :-- | :-- |
| `riverguard/v1/{lokasi}/node/{node}/telemetri` | node → broker | 0 / tidak | `{"skema":"telemetri/1","node":"ukur-01","ts":…,"seq":123,"nilai":{"ph":7.48,"suhu_c":28.1,"debit_m3_hari":1201.0}}` |
| `riverguard/v1/{lokasi}/node/{node}/status` | node → broker | 1 / ya | `{"online":true,"ts":…}`. Last Will: `{"online":false}` |
| `riverguard/v1/{lokasi}/gerbang/perintah` | pengendali → gerbang | 1 / tidak | `{"skema":"gerbang-perintah/1","ts":…,"target":"lepas"\|"alih","sumber":"L0"\|"L1"\|"L2"\|"operator","alasan":"…"}` |
| `riverguard/v1/{lokasi}/gerbang/status` | gerbang → broker | 0 / ya | `{"skema":"gerbang-status/1","ts":…,"posisi":0.0–1.0,"target":"lepas"\|"alih"}` (0 = lepas ke sungai, 1 = alih ke karantina) |
| `riverguard/v1/{lokasi}/tangki/status` | tangki → broker | 0 / ya | `{"skema":"tangki-status/1","ts":…,"isi_m3":…,"kapasitas_m3":150}` |
| `sim/v1/{lokasi}/kebenaran` | simulator → node virtual | 0 / tidak | Ground truth simulator. **Hanya** untuk node virtual dan evaluasi; dashboard dan modul AI tidak boleh berlangganan topic ini |

Catatan:
- `seq` naik satu per pesan. Celah `seq` = pesan hilang; tidak ada telemetri lebih dari N detik dipakai fail-safe L0 (minggu 2, N = 3 s, §4.4).
- Pada simulator, status gerbang dan tangki diterbitkan oleh simulator (mewakili aktuator dan sensor level). Pada perangkat fisik, keduanya diterbitkan node aktuator/level dengan payload yang sama.
- Parameter lain (konduktivitas/TDS, turbiditas, warna spektral, COD *online*) ditambahkan ke `nilai` saat modelnya dibuat (minggu 3) tanpa mengubah versi, karena field baru tidak memutus pembaca lama.
