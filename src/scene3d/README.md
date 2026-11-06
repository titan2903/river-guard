# Scene 3D RIVER-GUARD

Visualisasi web (Three.js + React Three Fiber) untuk proposal §4.9. Scene **hanya menampilkan state simulator**; tidak ada perhitungan fisika di sini.

```bash
npm install
npm run dev                                  # putar mock S1 (default)
# http://localhost:5173/?demo=s11            # demo tiga air pembanding (S11)
# http://localhost:5173/?mock=<nama>         # file lain di public/mock/
# http://localhost:5173/?ws=ws://localhost:8000/ws/lokasi/demo        # live dari backend (src/backend)
# http://localhost:5173/?demo=s11&ws=ws://localhost:8000/ws/s11
npm run build                                # -> dist/
```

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

Demo S11 (`?demo=s11`) memakai pesan `{ "t", "s11": [ ... ] }`, satu objek per air (A, B, C):

| Field | Arti |
| :-- | :-- |
| `id`, `nama` | Kode dan nama air |
| `warna`, `busa` | Warna air (hex) dan tingkat busa 0–1 |
| `sensor.ph`, `sensor.turbiditas_ntu`, `sensor.warna_ptco` | Pembacaan sensor virtual |
| `keputusan`, `alasan` | `lepas` / `tahan` dan alasannya (dihitung simulator, bukan scene) |
| `titrasi` | Kurva jar-test: daftar `[HCl mmol/L, pH]` |

Kontrak ini dipakai untuk `/ws` di backend FastAPI. Skema *topic/payload* MQTT ditetapkan terpisah (minggu 1, §8).

`public/mock/s1-lonjakan-asam.json` berisi **angka ilustrasi** untuk menguji scene, bukan keluaran simulator. Di `public/mock/s11-tiga-air.json`, pembacaan sensor juga ilustrasi; kurva titrasinya dihitung dengan kesetimbangan muatan sederhana (fosfat, pKa 7,2) pada konsentrasi asumsi A 10, B 0, C 1 mmol/L.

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
