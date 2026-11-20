# Scene 3D RIVER-GUARD

Visualisasi web (Three.js + React Three Fiber) untuk proposal §4.9: outlet kolam pengendapan tambang batubara (KP4 + gerbang penaatan). Scene **hanya menampilkan state simulator**; tidak ada perhitungan fisika di sini.

```bash
npm install
npm run build        # -> dist/, disajikan backend di http://localhost:8000/scene/ (live, panel kendali)
npm test             # node --test src/frame.test.js: lengkapi(), meluap(), momenPenting() pada rekaman public/mock
npm run dev          # pengembangan: putar rekaman S1 (public/mock/demo-s1.json)
# http://localhost:5173/?mock=demo-s4                                   # rekaman lain di public/mock/
# http://localhost:5173/?ws=ws://localhost:8000/ws/lokasi/demo          # live dari backend saat dev
# http://localhost:5173/?demo=s11&ws=ws://localhost:8000/ws/s11         # empat air pembanding
npm run citra -- ../../data/citra                                       # generator citra CV (lihat di bawah)
```

Seluruh demo (broker, backend, node, edge, simulator): `scripts/demo.sh` di root repo; panduan: `docs/panduan-demo.md`.

Panel presentasi (mode live):
- Kiri: pemilih skenario (`skenario.js`; kunci = `skenario.DEMO` di simulator), kecepatan, dan narasi "diuji / perilaku yang dirancang". Ada juga log kejadian skenario yang sedang berjalan.
- Kanan: gerbang dan status lapis L0/L1/L2 dengan alasannya, telemetri (pH, turbiditas, TSS estimasi, konduktivitas, debit, muka air), kesehatan sensor pH, batch KP4 (kapur g/L, flokulan, Fe/Mn lab terakhir + pemicu logam), dan metrik simulator (air tak memenuhi baku mutu yang lolos, luapan, lumpur; diberi label "nilai sebenarnya, bukan data perangkat").
- **Kamera virtual titik ukur S** (`Kamera.jsx`): scene yang sama dirender dari pose kamera citra latih CV dan dikirim tiap 1 s ke `POST /api/kamera/demo`, lalu ke Edge AI. Hasil CV L2 (indeks kekeruhan, indeks oranye, muka air) tampil di bawahnya. Kamera berhenti saat tab tersembunyi.
- **Aliran animasi** (`Aliran.jsx`): pulsa bergerak di saluran sump → KP1–KP4 (debit masuk), KP4 → S → gerbang → sungai (debit flume × bukaan gerbang), pipa resirkulasi KP4 → KP1, dan lima tangki: air bersih (pelarut) dan slurry kapur, asam, flokulan → pipa kolektor → bak pencampur, lalu loop bak pencampur ⇄ KP4 (saat pompa jalan). Tombol **Uji aliran** di bawah layar menganimasikan semua jalur itu untuk demo visual saja; status pompa, label, dan simulator tidak berubah. Laju pulsa relatif terhadap debit rancangan 5.000 m³/hari, bukan kecepatan m/s sebenarnya. Hanya di kanvas utama: tidak dirender oleh kamera virtual dan generator citra (`LabelCtx` = false), jadi citra Edge AI tidak berubah.
- **Preset kamera dan sorotan** (`Interaksi.jsx`): tombol di bawah layar (Ikhtisar, lalu per komponen searah aliran: Sump pit, KP1, KP2, KP3, KP4, Unit bak, Titik ukur S, Gerbang; ◀ ▶ = komponen sebelumnya/berikutnya; **▶ Tur aliran** = tur otomatis 7 s per komponen dengan keterangan singkat, berulang, berhenti bila tombol kamera diklik) memindahkan kamera dengan transisi halus; transisi berhenti bila kamera digeser manual. Pointer di atas sump, KP1–KP4, unit bak, titik ukur S, atau gerbang menampilkan kotak sorot dan nama objek; klik = terbang ke preset objek itu. Label sekunder (bak, pompa, rambu duga) disembunyikan bila kamera > 85 m, dan ukuran huruf label dibatasi 9–14 px. Semua ini hanya di kanvas utama (`LabelCtx`), tidak di kamera virtual dan generator citra.
- **Mode presentasi** (`Presentasi.jsx`, tombol *Presentasi* atau `?presentasi`): untuk investor/pemangku kepentingan. Panel teknis dan FPS disembunyikan, diganti 4 kartu besar (kondisi air di titik ukur, keputusan gerbang + lapisan yang memutuskan, fase KP4, air tak memenuhi baku mutu yang lolos ke sungai dari metrik simulator). Cerita otomatis: tiap gerbang berganti target atau fase KP4 berganti, kamera terbang ke komponen terkait dan keterangan 6 s tampil (rekaman dijeda selama itu; mode live tidak dijeda). Semua teks dari state simulator. Lompatan penggeser/momen tidak memicu cerita.
- **Pitch investor** (`Pitch.jsx`; tombol *▶ Pitch otomatis* dan *Nilai & bukti* di header): pitch otomatis 12 langkah ±3,3 menit (pembuka → gerbang menutup S1 → batch S1 lolos lab dan dilepas → KP4 > 80 % S7 → luapan S7 → kamera menutup pada air oranye S4 → AI menahan pH lolos Mn tinggi S2 → batasan fouling turbiditas S6 (L1 pH tetap menutup) → L0 S8 → alarm AI S5 → jar-test S11 → Nilai & bukti); `?lompat=<jenis>:<nilai>` (mis. `fase:lepas`) melompat ke momen dengan nilai tertentu, langkah disimpan di `?pitch=<i>`, bisa dilewati/dihentikan, dari live kembali ke live. Kartu pembuka (masalah, solusi) dan *Nilai & bukti* (CAPEX, biaya kimia, contoh denda, pasar, bukti simulasi, batasan) menyalin angka dari `docs/estimasi-biaya.md` dan `docs/hasil-evaluasi.md` dengan rujukan bagian di samping tiap angka; ubah angkanya hanya bersama dokumen sumber.
- **Lompat ke peringatan** (`DemoPeringatan` di `Presentasi.jsx`; di kartu presentasi dan panel kiri): 6 tombol (gerbang menutup S1, KP4 > 80 % S7, luapan S7, sensor mati L0 S8, alarm AI L2 S5, uji lab Fe/Mn S7) untuk demo tanpa menunggu. Sumbernya rekaman keluaran simulator, bukan alert buatan: rekaman yang sama dilompati ke 2 frame sebelum peringatan lalu diputar (cerita + denyut terpicu ±2–10 s); dari live atau skenario lain halaman membuka `?mock=demo-<sk>&lompat=<jenis>&presentasi` (`momenPenting` di `useSimState.js`), dengan tautan *← Kembali ke live*.
- **Keterangan** (tombol *ⓘ Keterangan* di header, semua halaman): arti warna status, warna air (tampilan dari `tampilan.py`, bukan nilai ukur), dan istilah L0/L1/L2, KP1–KP4, AAT, TSS/NTU, baku mutu Kepmen LH 113/2003.
- **S11**: judul + pengantar di atas; tiap bejana diberi chip dosis kapur ke pH 8,5 hasil interpolasi kurva titrasi simulator (1 desimal), atau *Kapur tidak diperlukan* bila pH awal ≥ 6 (batas bawah baku mutu).
- **Sorotan peristiwa** (`Denyut` di `Scene.jsx`, semua mode): cincin berdenyut + teks melayang 6 s di gerbang (merah tutup / hijau buka) dan di KP4 (fase baru). Peringatan berlangsung tetap berlabel selama aktif: KP4 > 80 % / PENUH (oranye), LUAPAN ke sungai di pelimpah (merah), SENSOR MATI → fail-safe L0 dan alarm AI edge L2 di titik ukur S. Cerita mode presentasi juga memberi keterangan untuk L0 aktif/pulih, alarm KP4, luapan, alarm operator (gagal 2 siklus), alarm L2, dan sampel/hasil lab Fe/Mn. Hanya kanvas utama; kamera CV dan citra tidak terpengaruh.
- **Gaya ilustrasi teknis** (`Ilustrasi.jsx`, tombol **Gaya teknis**, aktif bawaan; `?gaya=standar` mematikannya): garis tepi 2 pass (render warna MSAA + `DepthTexture`, lalu render `MeshNormalMaterial`; garis = tepi kedalaman atau tepi normal), grid lantai shader (`fwidth`/`smoothstep`, 5 m dan 25 m) di atas tanah, dan cahaya lingkungan `RoomEnvironment` + `PMREMGenerator` (intensitas 0,18). Tombol **Isometrik** mengganti ke kamera ortografis isometrik; preset kamera tetap berlaku (jarak preset diterjemahkan jadi zoom). Pulsa aliran dan kotak sorot ada di lapis 1 sehingga tidak ikut pass normal. Hanya di kanvas utama tab Kolam & outlet; kamera virtual dan generator citra punya renderer sendiri dan tidak berubah. Terukur `scripts/ukur-fps.py` 1920×1080, Intel Iris Xe: median 60, minimum 59 FPS (18 Nov 2026).
- **Penanda kamera CV** (`PenandaKamera` di `Kamera.jsx`): titik oranye di tiang titik ukur S + kerucut pandang sampai 7 m (bidang oranye tipis di rambu duga), dihitung dari `aturKamera`/`FOV`/`UKURAN` yang sama dengan render citra Edge AI. Hanya di kanvas utama tab Kolam & outlet; kamera virtual tidak merendernya.
- **Penanda komponen** (`Penanda.jsx`, tombol **Penanda**, aktif bawaan): 13 pin bernomor urut aliran (sump → KP1–KP3 → KP4 → rambu duga → tangki larutan → bak pencampur → pompa resirkulasi → sensor S → kamera CV → gerbang → sungai), warna per kategori (biru kolam/aliran, hijau pengolahan, oranye sensor & Edge AI, merah aktuator). Legenda warna tampil di tengah atas selama penanda aktif. Arahkan kursor = keterangan peran; klik = kamera fokus ke komponen. Pin menggantikan label nama polos; label data (isi KP4, telemetri S, status gerbang) tetap. Posisi lensa kamera CV (`KAMERA_CV`) satu sumber di `Scene.jsx`, dipakai juga oleh `Citra.jsx`.
- Header: sumber data, waktu simulasi, FPS (juga `window.__fps`, dibaca `scripts/ukur-fps.py`), tombol Panel (sembunyikan) dan Tema.

Tanpa backend (mode rekaman), panel kiri menampilkan pilihan **rekaman keluaran simulator live** (`public/mock/demo-<id>.json`, dibuat `scripts/rekam-demo.py`). Rekaman ini bukan angka ilustrasi. Skenario baru: definisi air, gangguan, dan rencana rekam di `skenario.DEMO` (src/sim), narasi di `src/skenario.js` (`rekam: true` bila ada rekamannya).

Tombol **Tema** di kanan atas berganti urut: sistem → terang → gelap. Mode *sistem* (default) mengikuti `prefers-color-scheme` dan ikut berganti saat tema sistem diubah; pilihan disimpan di browser (localStorage). Warna tiap tema ada di `src/theme.js`.

## Kontrak state (satu pesan WebSocket = satu objek JSON; spesifikasi pivot §5.10)

| Field | Tipe | Arti |
| :-- | :-- | :-- |
| `t` | detik | Waktu simulasi |
| `sensor.{ph, turbiditas_ntu, tss_mg_l, konduktivitas_us_cm, debit_m3_hari, muka_air_m}` | angka | Telemetri node di titik ukur S; `tss_mg_l` = estimasi dari turbiditas; `muka_air_m` = muka air KP4 (rambu duga); `ph_b` opsional (elektroda kedua) |
| `saluran.warna` | hex | Warna air outlet (campuran jernih kehijauan / coklat TSS / oranye Fe(OH)₃, dari simulator) |
| `saluran.tss` | mg/L | TSS benar air yang tiba di S (`kebenaran.tampilan.tss_saluran`), hanya untuk opasitas saluran, sump, dan KP1–KP3. Kosong (rekaman lama) → `sensor.tss_mg_l` |
| `kolam.level` | 0–1 | Isi KP4 terhadap kapasitas; tinggi air = `kolam.muka_air_m` bila ada, kalau tidak 0,8 + `level` × (2,47 − 0,8) m (muka dasar + volume kerja, seperti simulator) |
| `kolam.warna` | hex | Warna air KP4 |
| `kolam.tss` | mg/L | TSS benar isi KP4 yang tampak (`kebenaran.tampilan.tss_kolam`; saat aliran lintas = `saluran.tss`), hanya untuk opasitas KP4. Kosong → `saluran.tss`, lalu `sensor.tss_mg_l` |
| `kolam.{isi_m3, kapasitas_m3, muka_air_m, fase, sisa_fase_s, alarm, alarm_operator, keputusan, kapur_g_l, flokulan_mg_l, uji_lab, lab_terakhir, pemicu_logam}` | | Status batch KP4 (`kolam/status`). `uji_lab` = `null` atau `{parameter, jeda_s, hasil: {fe, mn, …} \| null, keputusan}` (`hasil` null = sampel sedang di lab); `pemicu_logam` = daftar (teks/bool diterima untuk rekaman lama) |
| `gerbang.posisi` | 0–1 | 0 = buka (lepas ke sungai), 1 = tutup (tahan di KP4; default fail-safe L0) |
| `gerbang.target`, `gerbang.sumber`, `gerbang.l0` | teks/bool | Target gabungan, sumber perintah (mis. `L1+L2`), fail-safe aktif |
| `pompa.{kapur, flokulan, resirkulasi, asam}` | bool | Pompa slurry kapur dan flokulan (di KP1), pompa resirkulasi KP4 → KP1 (menyala pada fase `kapur_*`, `asam_*`, dan `kembali`: kapur & asam dibubuhkan ke batch KP4 lewat loop resirkulasi), pompa asam di KP4 (fase `asam_*`). `asam` tidak ada di rekaman lama → mati |
| `status.lapisan`, `status.keputusan` | teks | Lapisan proteksi yang memutuskan (L0/L1/L2) dan keputusannya |
| `lapis.L0.aktif`, `lapis.L1.{target, alasan}`, `lapis.L2.{target, alasan, sensor_ph, t90_ph_s, alarm, anomali, kamera, latensi_ms}` | | Keputusan per lapis. `L2.kamera = {kekeruhan_indeks, oranye_indeks, muka_air_m, warna_tidak_wajar, umur_s, di_luar_rentang}` (`di_luar_rentang` = muka air node > 2,0 m: kamera hanya dilaporkan) |
| `perangkat.node.{online, umur_telemetri_s}`, `perangkat.edge.{online, umur_s}` | | Kesehatan perangkat |
| `demo.{skenario, kecepatan, jeda, t_sim, lolos_m3, luapan_m3, lumpur_kg}` | | Nama skenario, kendali demo (`jeda` = simulator dijeda lewat `/api/demo`) dan metrik simulator (kebenaran), hanya untuk tampilan |
| `log[]` | `{ts, t, jenis, detail}` | Kejadian sejak skenario terakhir dimulai; `t` = detik simulasi |

Frame yang tidak lengkap tetap dirender: `lengkapi()` di `src/useSimState.js` mengisi default (warna air jernih, gerbang tertutup, pompa mati). Kontrak bersifat aditif: rekaman tanpa `saluran.tss`/`kolam.tss`/`pompa.asam` tetap diputar. Rekaman `public/mock` direkam ulang 14 Nov 2026 (kontrak dengan `saluran.tss`, `kolam.tss`, `pompa.asam`; S1 dan S2 sampai `lepas`).

Demo S11 (`?demo=s11`) memakai pesan `{ "t", "s11": [ ... ], "catatan" }`, satu objek per air (A, B, C):

| Field | Arti |
| :-- | :-- |
| `id`, `nama` | Kode dan nama air |
| `warna` | Warna air (hex) |
| `sensor.{ph, turbiditas_ntu, tss_mg_l}` | Pembacaan sensor virtual |
| `sumber` | Sumber perintah gerbang (mis. `L1`, `L0`) |
| `keputusan`, `alasan` | `lepas` / `tahan` dan alasannya (dihitung simulator, bukan scene) |
| `titrasi` | Kurva jar-test kapur dari `jartest/hasil`: daftar `[Ca(OH)₂ g/L, pH]`; sumbu x panel mengikuti nilai maksimum data |

Kontrak ini dipakai untuk `/ws` di backend FastAPI. Skema *topic/payload* MQTT ditetapkan terpisah (minggu 1, §8).

`public/mock/demo-*.json` = rekaman pesan WebSocket backend selama demo live (`{selang_ms, frames}`), dibuat ulang dengan `scripts/rekam-demo.py` bila model berubah.

## Generator citra CV (`?citra=1`)

`npm run citra -- <folder>` menjalankan server Vite + Chrome headless (env `CHROME` bila bukan `google-chrome`), merender tiap sampel di `<folder>/sampel.json` dari kamera titik ukur S (320×240, fov 28°), lalu menyimpan `<folder>/img/<id>.png`. Kamera membidik ke hulu: **rambu duga 0–2,5 m** di dasar KP4 dan permukaan air KP4, sehingga garis air pada rambu, kekeruhan (seberapa jauh rambu terendam masih terlihat), dan rona air terbaca CV (spesifikasi §5.9). `sampel.json` dibuat oleh `riverguard_sim.dataset_citra`.

Field sampel yang dibaca renderer:

| Field | Arti |
| :-- | :-- |
| `id` | Nama file PNG (`[\w-]+`) |
| `warna` | Warna air (hex sRGB dari simulator); dipakai untuk saluran dan KP4 |
| `tss_mg_l` | TSS; menentukan opasitas air (`opasitas()` di `Scene.jsx`, ASUMSI visual: 0,45 + 0,52 (1 − e^(−TSS/150))) |
| `muka_air_m` | Tinggi air KP4 di atas angka 0 rambu duga (0–2,5 m; default 1,25). Bidang air di render = nilai ini, jadi label garis air tepat |
| `intensitas`, `cahaya`, `matahari_deg` | Pencahayaan (rentang latih/uji sama seperti sebelum pivot: intensitas 0,7–1,3 latih, 0,4–0,7 & 1,3–1,6 uji; rona hangat–dingin; elevasi matahari) |
| `geser_m`, `geser_arah_deg` | Geser titik bidik kamera (getaran/pemasangan) |

Field lain (`split`, `seed`, `fe_oh3_mg_l`, `rona`, …) hanya label untuk `label.csv` dan tidak dibaca renderer. Field yang hilang memakai default, jadi sampel lama tidak membuat renderer gagal.

## Tata letak dan skala

1 unit = 1 m. Urutan objek mengikuti spesifikasi pivot §5.1/§5.11: sump → saluran → KP1–KP3 (statis, air 70 %) → KP4 kolam penaatan (visual 28 × 28 m, tidak berskala terhadap luas model 1.200 m²; bidang air naik-turun mengikuti `kolam.muka_air_m`/`kolam.level`) → saluran keluar L = 31 m dengan titik ukur S, rambu duga (di dalam KP4 dekat outlet, menghadap kamera S), kamera → gerbang (pintu sorong; daun turun = tutup) → sungai. Unit kapur (silo + pompa kapur + pompa flokulan) di sisi KP1; pipa + pompa resirkulasi KP4 → KP1 dan pompa asam di belakang KP4 (hijau saat jalan). Ukuran KP1–KP3 dan sump hanya visual. Saat KP4 penuh dan gerbang tertutup, saluran hilir dan sungai berwarna air KP4 dengan label "PELIMPAH (luapan)". Ubah konstanta di `src/Scene.jsx` bila asumsi berubah.

**Batasan tata letak (I-1):** Batch KP4 diolah terisolasi dari outlet (pintu inlet/bypass KP3→S tidak digambar di 3D); pengenceran pulsa oleh volume mati KP4 (±960 m³) tidak dimodelkan — pulsa tiba di S tanpa pengenceran (konservatif untuk deteksi).

**Batasan kamera muka air (I-4):** Kamera muka air valid pada rentang latih 0,5–2,0 m; di atas 2,0 m (zona alarm 80 % ≈ 2,13 m dan penuh 2,47 m) pembacaan tidak andal — muka air untuk kendali tetap dari sensor level node, kamera hanya pembanding. Edge L2 mengabaikan kamera untuk keputusan dan pemicu logam bila muka air node > 2,0 m (`kamera.di_luar_rentang`).

## Pedoman Three.js dan template scene

Kode scene mengikuti [threejs-skills](https://github.com/CloudAI-X/threejs-skills) (`threejs-fundamentals`, `threejs-react-three-fiber`; versi yang dituju sama dengan proyek ini: fiber 9.8, drei 10.7). Yang wajib dijaga:

- `<Canvas shadows="percentage">`, bukan `shadows` boolean (memilih PCFSoftShadowMap yang sudah deprecated; three memberi peringatan).
- `dpr` dibatasi (`[1, 2]`, bawaan fiber); tone mapping ACES dan output sRGB sudah bawaan fiber, jangan diatur ulang.
- Animasi di `useFrame((_, delta) => …)` lewat `ref`: kalikan dengan `delta`, jangan `setState` tiap frame (kecuali sekali saat nilai berubah, seperti label di `Scene.jsx`).
- Gerak menuju nilai tujuan memakai `MathUtils.damp(nilai, tuju, λ, delta)` (pedoman `threejs-animation`), bukan `nilai += (tuju − nilai) × min(1, delta·k)` yang hasilnya bergeser dengan refresh rate; contoh: daun gerbang (`Gate`), pudar pulsa aliran (`Tabung`), serta muka air, warna, dan opasitas air kolam (`Air`) yang kini bergerak halus ke nilai simulator alih-alih melompat tiap pesan. Penghalusan hanya di kanvas utama; kamera virtual dan generator citra (`LabelCtx` false) memakai nilai persis karena CV membaca muka air dan warna.
- Model GLB yang gagal dimuat (`Model`, `Gate`, `PumpModel`) ditangkap error boundary `AmanModel` di `Scene.jsx`: hanya model itu yang hilang, scene dan header ("gagal memuat …") tetap tampil.
  Kamera virtual tidak mengirim citra ke Edge AI dan generator citra (`npm run citra`) berhenti tanpa menulis PNG bila ada model gagal dimuat: citra tanpa model (mis. rambu duga) akan salah dibaca CV.
- Uji asap: `src/sim/.venv/bin/python scripts/uji-asap-3d.py [BASE]` (termasuk halaman `&presentasi`) memuat S1–S8 (teknis dan standar) dan S11, lalu gagal (kode 1) bila ada galat konsol, scene tidak tergambar, model gagal dimuat, atau label tidak muncul.
- Tanpa WebGL 2, `main.jsx` menampilkan pesan dan tautan ke dashboard 2D, bukan kanvas kosong. Sebelum frame pertama tiba tampil "Menunggu data simulator…".
- Cakupan rekaman: `public/mock` memuat S1–S8 dan S11. `normal` dan `s5b` hanya bisa dipilih saat live. S9 (normal bervariasi 7 hari) dan S10 (fouling) hanya dievaluasi offline (`docs/hasil-evaluasi.md`) dan tidak ditampilkan di scene. Belum ada rekaman batch gagal (fase `kembali`, pompa balik ke KP1).
- Invarian kamera CV (lapisan presentasi tidak mengubah piksel `Kamera.jsx`/`Citra.jsx`) dijaga lewat tinjauan kode. Belum ada uji piksel otomatis.
- Aset GLB lewat `useGLTF` (`Model`/`useModel` di `Scene.jsx`) di bawah `<Suspense>`; jangan `new GLTFLoader()` di `useEffect`.
- Impor addon dari `three/addons/…`, bukan `three/examples/jsm/…`.
- `ShaderMaterial` kustom yang menggambar ke layar diakhiri `#include <tonemapping_fragment>` dan `#include <colorspace_fragment>` (pedoman `threejs-shaders`), agar warnanya diproses sama seperti material bawaan; contoh: pulsa aliran (`Aliran.jsx`) dan komposit garis tepi (`Ilustrasi.jsx`).
- Geometri yang ukurannya ikut data simulator memakai kotak satuan + `scale`, bukan `args` yang berubah (`args` baru = geometri dibangun ulang dan diunggah lagi ke GPU); contoh: air kolam di `Kolam`.
- Kontrol kamera `<OrbitControls makeDefault />` dengan batas: `maxPolarAngle` sedikit di bawah horizon (kamera tidak menembus tanah), jarak 3–600 m (mencakup semua preset).
- Klik objek (`Sorot` di `Interaksi.jsx`) memeriksa `e.delta ≤ 4` px: seret kamera yang mulai dan berakhir di objek yang sama bukan klik. Objek sorotan memakai `raycast={() => null}` agar tidak ikut di-raycast.

Peringatan konsol `THREE.Clock … deprecated` berasal dari fiber 9.8 sendiri, bukan dari kode proyek.

Kinerja (pedoman `threejs-performance`: ukur dulu). `window.__info` memuat `renderer.info` satu frame utuh (draw call, segitiga, geometri, tekstur, program shader); `scripts/ukur-fps.py` ikut mencetaknya. Pengukuran 18 Nov 2026 (Intel Iris Xe, `?mock=demo-s1`, tanpa batas frame):

| Kondisi | Draw call/frame | Segitiga | FPS |
| :-- | --: | --: | --: |
| Gaya teknis, 1920×1080, dpr 1 | 256 | 21.302 | 97 |
| Gaya standar, 1920×1080, dpr 1 | 134 | 13.690 | 458 |
| Gaya teknis, 1440×900, dpr 2, sebelum `PerformanceMonitor` | 256 | 21.302 | 40 |
| Gaya teknis, 1440×900, dpr 2, dengan `PerformanceMonitor` (turun ke dpr 1) | 256 | 21.302 | 60–80 |
| Gaya teknis, 1920×1080, dpr 1, bayangan menutup seluruh pabrik | 319 | 27.790 | 73,5 |
| Gaya standar, 1920×1080, dpr 1, bayangan menutup seluruh pabrik | 197 | 20.178 | 345 |
| Gaya teknis, 1920×1080, dpr 1, bayangan seluruh pabrik + peta bayangan beku | 256 | 21.302 | 97 |
| Gaya standar, 1920×1080, dpr 1, bayangan seluruh pabrik + peta bayangan beku | 134 | 13.690 | 463 |

Hambatannya fill rate, bukan draw call: gaya teknis me-render layar penuh dua kali (warna dengan MSAA 4× dan normal) lalu komposit; menurunkan pixel ratio menggandakan FPS, sedangkan mematikan atau membekukan peta bayangan tidak mengubah FPS. Karena itu Canvas utama memakai `<PerformanceMonitor>` yang menurunkan `dpr` dari `[1, 2]` ke 1 saat frame rate menurun. Tidak ada alokasi objek di dalam `useFrame`.

Pencahayaan (pedoman `threejs-lighting`): kamera bayangan cahaya utama dipaskan ke area pabrik (`Matahari` di `main.jsx`: target di pusat pabrik, ortografis ±75 m, peta 2048 px ≈ 7 cm per texel, `normalBias` 0,05). Sebelumnya kamera bayangan bawaan hanya menutup ±5 m di sekitar titik asal, sehingga hampir semua objek tanpa bayangan; dua baris terakhir tabel adalah biaya bayangan yang kini benar-benar dirender. Arah cahaya tidak berubah. Karena cahaya diam, peta bayangan dibekukan (`BayanganBeku` di `main.jsx`, `shadowMap.autoUpdate = false`) dan hanya digambar ulang saat React merender ulang (state simulator baru), saat model GLB masuk (`useModel`), dan selama daun gerbang bergerak (`Gate`); dua baris terakhir tabel menunjukkan biaya bayangan kembali nol tanpa kehilangan bayangan. Kamera virtual dan generator citra CV memakai `Pencahayaan` sendiri (`Citra.jsx`, dikalibrasi untuk CV) dan tidak diubah. Angka FPS berfluktuasi ±20 % antar-run di laptop yang sama; FPS mode 60 Hz di Chrome headless tidak dapat dipakai (gaya standar pun hanya 33 FPS di sana).

Template scene dasar: `src/Template.jsx` (halaman `template.html`; dev `http://localhost:5173/template.html`, build `/scene/template.html`). Isinya Canvas, lampu dengan bayangan, lantai, satu model GLB, satu objek beranimasi, dan OrbitControls. Salin berkas ini sebagai titik awal scene baru.

## Aset

Model `.glb` dibangun oleh skrip `bpy` (rencana cadangan §4.9, tanpa MCP) lalu disimpan di `public/models/`. Setelah mengubah skrip, bangun ulang dengan:

```bash
blender -b --factory-startup -P src/blender/buat-aset.py -- src/scene3d/public/models   # dari root repo
```

| Objek | Komponen di `Scene.jsx` | Sumber | Catatan |
| :-- | :-- | :-- | :-- |
| Titik ukur S (tiang, probe, kamera, panel) | `useModel('titik-ukur')` | `titik-ukur.glb` | |
| Gerbang (pintu sorong outlet) G | `Gate` | `gerbang.glb` | node `daun` diputar melintang saluran, diangkat 1 m saat buka, turun saat tutup |
| Rambu duga 0–2,5 m | `Model name="rambu-duga"` | `rambu-duga.glb` | titik asal = angka 0 (dasar KP4); pola E merah + garis tiap 0,5 m |
| Silo kapur Ca(OH)₂ + pelarut | `Model name="silo-kapur"` | `silo-kapur.glb` | di sisi KP1 |
| Pompa kapur, flokulan, resirkulasi, asam | `Pump` | `pompa.glb` | node `lampu` hijau saat ON |
| Sump, KP1–KP4, saluran, pipa resirkulasi, sungai | `Kolam`, `Tanah`, `Channel`, `Pipa`, bidang | primitif | warna air dari state; opasitas dari TSS benar air yang tampak (`saluran.tss`, `kolam.tss`) |
| Empat bejana jar-test kapur (S11) | `S11Scene.jsx` | model bejana di `public/models/` (skala 0,35) + `titik-ukur.glb` | kurva titrasi kapur di panel 2D |

Aturan model: satuan meter, sumbu Y ke atas, titik asal di dasar objek, ukuran file sekecil mungkin (tanpa tekstur besar), lisensi aset dicatat di `public/models/SUMBER.md`.
