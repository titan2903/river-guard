# Panduan Demo RIVER-GUARD (untuk juri dan mentor)

Demo ini adalah **purwarupa virtual**: simulator fisika-kimia, node sensor IoT virtual (MQTT), Edge AI L2 di container, backend, dan scene 3D. Tidak ada perangkat fisik dan tidak ada limbah nyata. Semua komposisi air dan karakteristik sensor adalah asumsi. Angka terukur ada di [hasil-evaluasi.md](hasil-evaluasi.md).

## 1. Persiapan (sekali, sebelum hari presentasi)

```bash
cd src/sim && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt -r ../backend/requirements.txt
cd ../edge && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cd ../scene3d && npm install && npm run build
docker pull eclipse-mosquitto:2.0.22 && (cd ../edge && docker compose build)   # butuh internet sekali saja
```

Uji cepat: `./scripts/demo.sh`, lalu buka `http://localhost:8000/scene/` dan klik **S1**.

## 2. Menjalankan

```bash
./scripts/demo.sh            # broker, backend, node sensor + L1, edge L2 (container 1 CPU / 1 GiB), simulator
./scripts/stop-demo.sh       # matikan demo (proses, container edge, broker MQTT); KEEP_BROKER=1 = broker tetap jalan
```

| Halaman | Isi |
| :-- | :-- |
| `http://localhost:8000/scene/` | Scene 3D + panel kendali skenario, status L0/L1/L2, tangki, log, kamera virtual |
| `http://localhost:8000/scene/?demo=s11` | Tiga air pembanding (S11) + kurva titrasi (tab **Tiga air (S11)** di header) |
| `http://localhost:8000/` | Dashboard 2D (Command Center) |

Biarkan tab scene terbuka. Kamera virtual di panel kanan bawah mengirim citra tiap 1 detik ke Edge AI; tanpa tab ini, L2 tidak punya citra kamera (S4). Dua tab di kanan atas memilih tampilan: **Saluran (S1–S8)** (saluran, gerbang, tangki, panel skenario) dan **Tiga air (S11)**; tab yang aktif berlatar gelap. Tombol **Panel** menyembunyikan panel untuk menampilkan 3D penuh. Tombol **Tema** mengganti terang/gelap.

## 3. Alur presentasi yang disarankan (±10 menit)

| Urutan | Klik | Kecepatan | Yang ditunjukkan | Kalimat yang aman diucapkan |
| :-- | :-- | :-- | :-- | :-- |
| 1 | Normal | 20× | Gerbang `lepas`, L1/L2 normal | "Air normal dilepas ke sungai; ketiga lapis proteksi aktif." |
| 2 | S1 | 20× → 60× | ±6 detik setelah t = 2 menit: L1 `alih`. Tangki terisi, lalu fase olah. Metrik simulator: 0 m³ lolos | "Di bawah asumsi model, deteksi dan aktuasi selesai sebelum air asam mencapai gerbang (L = 31 m)." |
| 3 | S3 | 20× | L1 tetap `lepas` (Pt-Co ±84 < 160), L2 `alih`: anomali spektral. Kamera: ΔE tinggi | "Warna biru tidak terbaca oleh skala Pt-Co; lapis L2 menangkapnya dari kanal spektral." |
| 4 | S4 | 20× | Busa terlihat di saluran dan di kamera virtual; CV L2 ±50% → `alih` | "Kamera virtual dan CV L2 mendeteksi busa; pada citra uji F1 0,90 (20 seed); live ±1,3 s." |
| 5 | S6 | 20× | t = 3 menit: pH membeku; L2 "macet" → `alih` + alarm kalibrasi | "Sensor yang macet tetap di rentang normal, sehingga ambang biasa tidak menangkapnya." |
| 6 | S8 | 20× | t = 3 menit: telemetri berhenti 20 s; L0 `alih` ±3 s; pulih otomatis | "Fail-safe: bila komunikasi putus, gerbang default ke karantina." |
| 7 | S7 | 60× | Tangki naik, alarm > 80%, lalu luapan | "Kapasitas tangki adalah batas fisik; ukurannya harus dihitung dari debit dan durasi kejadian." |
| 8 | Tab **Tiga air (S11)** | – | A/B lepas, C tahan (L1: warna ±233 Pt-Co > 160); kurva titrasi A jauh lebih landai | "pH sama tidak berarti dosis sama: inilah alasan jar-test." |

Opsional: S2 (dosis basa ±6× S1, lihat panel tangki), S5 (drift +1 pH/jam, perlu ±1 menit pada 60×), S5B (fouling: L1 bereaksi lebih lambat; pada L = 31 m volume lolos tetap ±0; L2 memberi alarm perawatan setelah lonjakan).

## 4. Yang **tidak** boleh diklaim

- Kinerja lapangan, akurasi pada limbah nyata, atau kesetaraan dengan perangkat industri tertentu.
- "AI lebih baik dari L1" secara umum. L2 melengkapi L1 pada kasus tertentu (S3, S4, S6). L2 juga punya alarm salah (4/20 run dalam 7 hari) dan tidak menangkap S1.
- Bahwa deteksi drift andal. Pada latar air yang konduktivitasnya bervariasi alami, deteksi drift hanya 1–3 dari 20.
- Bahwa ML dosis siap dipakai. Pada S1, dosis dari sensor saja membuat pH tangki naik sampai ±12.
- Nilai ADMI: indeks ini belum dihitung.

## 5. Bila ada masalah

| Gejala | Tindakan |
| :-- | :-- |
| Header "TERPUTUS, menyambung ulang…" | Backend mati: lihat `build/demo-log/backend.log`, jalankan `./scripts/stop-demo.sh` lalu `./scripts/demo.sh` |
| `demo.sh` gagal karena port 8000 atau 1883 sudah dipakai | Sisa demo sebelumnya masih jalan (mis. terminal ditutup tanpa Ctrl+C): `./scripts/stop-demo.sh`, lalu jalankan ulang |
| L0 terus aktif ("heartbeat node/edge hilang") | Edge tidak jalan: `docker compose -f src/edge/docker-compose.yml logs`; atau `EDGE=venv ./scripts/demo.sh` |
| Kamera "belum ada hasil" | Tab scene harus terbuka dan terlihat (kamera berhenti saat tab tersembunyi) |
| Tidak ada Docker / internet | **Mode rekaman** tanpa backend: `cd src/scene3d && npx vite preview`, buka `http://localhost:4173/?mock=demo-s1` (rekaman keluaran simulator live, bukan ilustrasi) |
| FPS rendah | Tutup aplikasi lain; sembunyikan panel; ukur dengan `src/sim/.venv/bin/python scripts/ukur-fps.py` |

Hentikan demo dengan **Ctrl+C** di terminal `demo.sh`. Bila terminal itu sudah tertutup atau ada proses yang tertinggal, jalankan `./scripts/stop-demo.sh` dari folder repo. Script ini menghentikan backend, node sensor, simulator, edge L2, container edge, dan broker MQTT (`KEEP_BROKER=1 ./scripts/stop-demo.sh` membiarkan broker jalan). Proses lain yang kebetulan bernama `uvicorn app:app` juga ikut dihentikan.
