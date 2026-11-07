# Scene 3D RIVER-GUARD

Visualisasi web (Three.js + React Three Fiber) untuk proposal §4.9. Scene **hanya menampilkan state simulator**; tidak ada perhitungan fisika di sini.

```bash
npm install
npm run build        # -> dist/, disajikan backend di http://localhost:8000/scene/ (live, panel kendali)
npm run dev          # pengembangan: putar rekaman S1 (public/mock/demo-s1.json)
# http://localhost:5173/?mock=demo-s4                                   # rekaman lain di public/mock/
# http://localhost:5173/?ws=ws://localhost:8000/ws/lokasi/demo          # live dari backend saat dev
# http://localhost:5173/?demo=s11&ws=ws://localhost:8000/ws/s11         # tiga air pembanding
npm run citra -- ../../data/citra                                       # generator citra CV (lihat di bawah)
```

Seluruh demo (broker, backend, node, edge, simulator): `scripts/demo.sh` di root repo; panduan: `docs/panduan-demo.md`.

Panel presentasi (mode live):
- Kiri: pemilih skenario (`skenario.js`; kunci = `skenario.DEMO` di simulator), kecepatan, dan narasi "diuji / perilaku yang dirancang". Ada juga log kejadian skenario yang sedang berjalan.
- Kanan: gerbang dan status lapis L0/L1/L2 dengan alasannya, telemetri, kesehatan sensor pH, tangki, dan metrik simulator (air tak memenuhi baku mutu yang lolos, diberi label "nilai sebenarnya, bukan data perangkat").
- **Kamera virtual titik ukur S** (`Kamera.jsx`): scene yang sama dirender dari pose kamera citra latih CV dan dikirim tiap 1 s ke `POST /api/kamera/demo`, lalu ke Edge AI. Hasil CV L2 tampil di bawahnya. Kamera berhenti saat tab tersembunyi.
- Header: sumber data, waktu simulasi, FPS (juga `window.__fps`, dibaca `scripts/ukur-fps.py`), tombol Panel (sembunyikan) dan Tema.

Tanpa backend (mode rekaman), panel kiri menampilkan pilihan **rekaman keluaran simulator live** (`public/mock/demo-<id>.json`, dibuat `scripts/rekam-demo.py`). Rekaman ini bukan angka ilustrasi. Skenario baru: definisi air, gangguan, dan rencana rekam di `skenario.DEMO` (src/sim), narasi di `src/skenario.js` (`rekam: true` bila ada rekamannya).

Tombol **Tema** di kanan atas berganti urut: sistem → terang → gelap. Mode *sistem* (default) mengikuti `prefers-color-scheme` dan ikut berganti saat tema sistem diubah; pilihan disimpan di browser (localStorage). Warna tiap tema ada di `src/theme.js`.

## Kontrak state (satu pesan WebSocket = satu objek JSON)

| Field | Tipe | Arti |
| :-- | :-- | :-- |
| `t` | detik | Waktu simulasi |
| `sensor.ph`, `sensor.turbiditas_ntu`, `sensor.warna_ptco` | angka | Pembacaan sensor virtual di titik ukur S (label) |
| `saluran.warna` | hex | Warna air di saluran (dari model warna simulator) |
| `saluran.busa` | 0–1 | Tingkat busa (> 0,2 ditampilkan "busa") |
| `gerbang.posisi` | 0–1 | 0 = lepas ke sungai, 1 = alih ke karantina (default fail-safe L0 = 1) |
| `tangki.level` | 0–1 | Isi tangki karantina terhadap kapasitas |
| `tangki.warna` | hex | Warna air di tangki |
| `tangki.flok` | 0–1 | Representasi flok (kekasaran permukaan), bukan simulasi partikel |
| `pompa.netralisasi`, `pompa.pac` | bool | Status pompa dosing |
| `status.lapisan`, `status.keputusan` | teks | Lapisan proteksi yang memutuskan (L0/L1/L2) dan keputusannya |
| `sensor.konduktivitas_us_cm`, `sensor.suhu_c`, `sensor.debit_m3_hari`, `sensor.cod_mg_l` | angka | Telemetri lain dari node |
| `gerbang.target`, `gerbang.sumber`, `gerbang.l0` | teks/bool | Target gabungan, sumber perintah (mis. `L1+L2`), fail-safe aktif |
| `tangki.{isi_m3, kapasitas_m3, fase, sisa_fase_s, alarm, keputusan, dosis_al_mg_l, basa_mmol_l, uji_lab}` | | Status tangki dari `tangki/status` |
| `lapis.L0.aktif`, `lapis.L1.{target, alasan}`, `lapis.L2.{target, alasan, sensor_ph, t90_ph_s, alarm, anomali, kamera, latensi_ms}` | | Keputusan per lapis (L2 dari `l2/status`) |
| `perangkat.node.{online, umur_telemetri_s}`, `perangkat.edge.{online, umur_s}` | | Kesehatan perangkat |
| `demo.{skenario, kecepatan, t_sim, lolos_m3, luapan_m3}` | | Nama skenario dan metrik simulator (kebenaran), hanya untuk tampilan |
| `log[]` | `{ts, t, jenis, detail}` | Kejadian sejak skenario terakhir dimulai; `t` = detik simulasi |

Demo S11 (`?demo=s11`) memakai pesan `{ "t", "s11": [ ... ] }`, satu objek per air (A, B, C):

| Field | Arti |
| :-- | :-- |
| `id`, `nama` | Kode dan nama air |
| `warna`, `busa` | Warna air (hex) dan tingkat busa 0–1 |
| `sensor.ph`, `sensor.turbiditas_ntu`, `sensor.warna_ptco` | Pembacaan sensor virtual |
| `sumber` | Sumber perintah gerbang (mis. `L1`, `L0`) |
| `keputusan`, `alasan` | `lepas` / `tahan` dan alasannya (dihitung simulator, bukan scene) |
| `titrasi` | Kurva jar-test: daftar `[HCl mmol/L, pH]` |

Kontrak ini dipakai untuk `/ws` di backend FastAPI. Skema *topic/payload* MQTT ditetapkan terpisah (minggu 1, §8).

`public/mock/demo-*.json` = rekaman pesan WebSocket backend selama demo live (`{selang_ms, frames}`), dibuat ulang dengan `scripts/rekam-demo.py` bila model berubah.

## Generator citra CV (`?citra=1`)

`npm run citra -- <folder>` menjalankan server Vite + Chrome headless (env `CHROME` bila bukan `google-chrome`), merender tiap sampel di `<folder>/sampel.json` dari kamera titik ukur S, lalu menyimpan `<folder>/img/<id>.png`. `sampel.json` dibuat oleh `riverguard_sim.dataset_citra` (lihat `src/sim/README.md`). Field sampel yang dipakai: `id`, `seed`, `warna`, `busa`, `intensitas`, `cahaya`, `matahari_deg`, `geser_m`, `geser_arah_deg`. Busa (`saluran.busa`, `saluran.seed` opsional) juga tampil di scene live.

## Tata letak dan skala

1 unit = 1 m. Urutan objek mengikuti `src/diagrams/diagram-tata-letak.mmd`. Ukuran memakai contoh di proposal: saluran L = 31 m (§4.2), tangki ±150 m³ (r = 3 m, t = 5,3 m; §4.3). Keduanya contoh asumsi; ubah konstanta di `src/Scene.jsx` bila asumsi berubah.

## Aset

Model `.glb` dibangun oleh skrip `bpy` (rencana cadangan §4.9, tanpa MCP) lalu disimpan di `public/models/`. Setelah mengubah skrip, bangun ulang dengan:

```bash
blender -b --factory-startup -P src/blender/buat-aset.py -- src/scene3d/public/models   # dari root repo
```

| Objek | Komponen di `Scene.jsx` | Sumber | Catatan |
| :-- | :-- | :-- | :-- |
| Titik ukur S (tiang, probe, kamera, panel) | `useModel('titik-ukur')` | `titik-ukur.glb` | |
| Gerbang 3-arah G | `Gate` | `gerbang.glb` | node `daun` diputar 0° (lepas) sampai 90° (alih) |
| Tangki karantina T (terbuka, tangga) | `Tank` | `tangki.glb` | air = silinder primitif, tinggi dari `tangki.level` |
| Pompa dosing | `Pump` | `pompa.glb` | node `lampu` hijau saat ON |
| Saluran + air, IPAL, sungai | `Channel`, kotak, bidang | primitif | warna air dinamis dari state |
| Tiga tangki pembanding (S11) | `S11Scene.jsx` | `tangki.glb` (skala 0,35) + `titik-ukur.glb` | kurva titrasi di panel 2D |

Aturan model: satuan meter, sumbu Y ke atas, titik asal di dasar objek, ukuran file sekecil mungkin (tanpa tekstur besar), lisensi aset dicatat di `public/models/SUMBER.md`.
