# Skema Topic/Payload MQTT RIVER-GUARD (v1)

Skema ini dipakai oleh node sensor virtual sekarang dan oleh perangkat fisik pada tahap lanjutan (proposal §4.8), sehingga dashboard dan modul AI tidak membedakan sumber data. Implementasi: `src/sim/riverguard_sim/mqtt_io.py`.

- Akar topic: `riverguard/v1/{lokasi}/...`. `v1` dinaikkan bila ada perubahan yang tidak kompatibel.
- Payload JSON UTF-8. Setiap payload membawa `skema` (nama/versi) dan `ts`.
- `ts` = detik epoch. Pada simulator, `ts` = waktu mulai + waktu simulasi (jam simulasi, bisa lebih cepat dari waktu nyata).
- Satuan ditulis di nama field (`suhu_c`, `debit_m3_hari`, `isi_m3`).

| Topic | Arah | QoS / retain | Payload |
| :-- | :-- | :-- | :-- |
| `riverguard/v1/{lokasi}/node/{node}/telemetri` | node → broker | 0 / tidak | `{"skema":"telemetri/1","node":"ukur-01","ts":…,"seq":123,"nilai":{"ph":7.48,"suhu_c":28.1,"debit_m3_hari":1201.0,"turbiditas_ntu":19.8,"konduktivitas_us_cm":1351.2,"cod_mg_l":68.2,"warna_ptco":70.3,"spektral":{"F1":0.968,…,"F8":1.0}}}` |
| `riverguard/v1/{lokasi}/node/{node}/status` | node → broker | 1 / ya | `{"skema":"status/1","online":true,"ts":…}`. Last Will: `{"skema":"status/1","online":false}` (tanpa `ts`: waktu putus tidak diketahui saat Last Will dipasang) |
| `riverguard/v1/{lokasi}/gerbang/perintah` | pengendali → gerbang | 1 / tidak | `{"skema":"gerbang-perintah/1","ts":…,"target":"lepas"/"alih","sumber":"L1"/"L2"/"operator","alasan":"…"}` |
| `riverguard/v1/{lokasi}/kamera/{node}/citra` | kamera → broker | 0 / tidak | Biner PNG/JPEG (≤ 2 MB), mis. 320×240. Pada simulator: kamera virtual di scene 3D (browser) → `POST /api/kamera/{lokasi}` → backend menerbitkan ke topic ini |
| `riverguard/v1/{lokasi}/l2/status` | edge → broker | 0 / tidak | `{"skema":"l2-status/1","ts":…,"node":"edge-01","keputusan":"alih"/"lepas"/null,"alasan":"…","sensor_ph":["drift"/"macet"/"fouling"],"t90_ph_s":…,"alarm":["…"],"anomali":{"skor":…,"ambang":…,"aktif":false},"kamera":{"busa":0–1,"delta_e":…,"ada_busa":false,"warna_tidak_wajar":false,"umur_s":…} \| null,"latensi_ms":{"telemetri_p50":…,"telemetri_p95":…,"kamera_p50":…,"kamera_p95":…}}` |
| `riverguard/v1/{lokasi}/edge/{node}/status` | edge → broker | 1 / ya | `{"skema":"status/1","online":true,"ts":…}` tiap 1 s (heartbeat watchdog L0). Last Will: `{"skema":"status/1","online":false}` |
| `riverguard/v1/{lokasi}/gerbang/status` | gerbang → broker | 0 / ya | `{"skema":"gerbang-status/1","ts":…,"posisi":0.0–1.0,"target":"lepas"/"alih","sumber":"L1","l0":false}`. Posisi 0 = lepas ke sungai, 1 = alih ke karantina; `l0` = fail-safe sedang aktif |
| `riverguard/v1/{lokasi}/tangki/status` | tangki → broker | 0 / ya | `{"skema":"tangki-status/1","ts":…,"isi_m3":…,"kapasitas_m3":150,"fase":"menampung"/"netralisasi"/"koagulasi"/"endap"/"verifikasi"/"kuras_sungai"/"kuras_ipal","sisa_fase_s":…,"alarm":false,"keputusan":"lepas"/"tolak"/null,"dosis_al_mg_l":…,"basa_mmol_l":…,"uji_lab":false}`. `alarm` = isi > 80% (§4.3) |
| `riverguard/v1/{lokasi}/jartest/hasil` | jar-test → broker | 1 / ya | `{"skema":"jartest-hasil/1","ts":…,"sampel":"…","kurva":[[HCl mmol/L, pH],…],"catatan":"…"}`. Sementara: titrasi asam kuat tanpa galat sampel (minggu 4 menambah galat) |
| `sim/v1/{lokasi}/kontrol` | backend → simulator | 1 / tidak | Demo saja: `{"skema":"kontrol/1","ts":…,"skenario":"s3","kecepatan":30}` (kunci `skenario.DEMO`). Simulator dimulai ulang dengan sumber air skenario; jam `ts` tetap maju |
| `sim/v1/{lokasi}/kebenaran` | simulator → node virtual | 0 / tidak | Ground truth simulator, termasuk `skenario` (nama demo; node virtual memakainya untuk gangguan sensor S5/S6/S8). **Hanya** untuk node virtual, evaluasi, tampilan scene 3D (warna air, busa), nama skenario demo, dan "metrik simulator" yang di scene diberi label terpisah sebagai nilai sebenarnya simulator; telemetri, status, dan keputusan di dashboard serta modul AI tidak boleh memakai topic ini |

Aturan:
- `seq` naik satu per pesan; celah `seq` = pesan hilang.
- **L0:** gerbang dipaksa `alih` bila tidak ada telemetri dari node lokasinya > 3 s (jam dinding), tidak ada heartbeat edge > 3 s (bila watchdog edge diaktifkan, `--watchdog-edge`), atau gerbang putus dari broker; selama itu perintah `lepas` ditolak. Posisi awal gerbang = `alih`.
- **Gabungan perintah:** gerbang menyimpan perintah terakhir per `sumber`. Target = `alih` bila salah satu sumber meminta `alih`; `lepas` hanya bila semua sumber yang pernah mengirim meminta `lepas`. L1 dan L2 sama-sama mengulang keputusannya tiap 20 pesan (idempoten).
- **L1** berjalan di node sensor dan menerbitkan `gerbang/perintah` saat keputusannya berubah, lalu mengulanginya tiap 20 pesan (idempoten) agar gerbang kembali `lepas` setelah L0 pulih.
- Pada simulator, status gerbang, tangki, dan hasil jar-test diterbitkan oleh simulator (mewakili aktuator, sensor level, dan perangkat jar-test). Pada perangkat fisik, payloadnya sama.
- `spektral` = transmitansi kanal F1–F8 sensor spektral (pusat 415–680 nm, AS7341 [R21]); `warna_ptco` = estimasi Pt-Co dari kanal F2/F3; `cod_mg_l` = estimasi sensor COD *online* (bukan hasil laboratorium). Field baru ditambahkan tanpa mengubah versi, karena tidak memutus pembaca lama. `konduktivitas_us_cm` = konduktivitas pada 25 °C (EC25) dari sensor konduktivitas.
- Pesan retained dihapus dengan payload kosong; pembaca harus mengabaikan payload kosong.
