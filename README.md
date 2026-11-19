# RIVER-GUARD

Gerbang titik penaatan air limbah tambang batubara berbasis sensor multimodal, Edge AI, dan jar-test kapur otomatis.

Proyek Kelompok 15, SUCOFINDO NextGen Initiative, tema **IoT Pembacaan Limbah**.

## Ringkasan

RIVER-GUARD adalah lapis pencegahan di outlet kolam pengendap tambang batubara (aliran KP1-KP3 -> KP4 kolam penaatan -> titik ukur S -> gerbang -> sungai):

1. **Baca** air di titik ukur S: pH (opsi dua elektroda), konduktivitas, turbiditas (TSS estimasi), debit, muka air KP4 (rambu duga), dan kamera untuk kekeruhan, warna oranye (Fe(OH)3, "yellow boy"), dan muka air.
2. **Tahan** air di KP4 bila ada parameter di luar batas aman: fail-safe L0, interlock L1 (ambang tetap), Edge AI L2 (anomali, kamera, drift/macet/fouling).
3. **Olah** dua tahap dengan kapur Ca(OH)2 dan flokulan: kapur sampai pH 8,5 lalu endap, atau, bila ada pemicu logam (pH rendah, lonjakan konduktivitas, indeks oranye kamera), kapur sampai pH 10,5 (Mn mengendap), endap 2 jam, asam kembali ke 8,5. Dosis dari jar-test titrasi kapur otomatis per batch.
4. **Verifikasi**: lepas ke sungai bila semua parameter <= k x baku mutu (pH 6-9, TSS 400, Fe 7, Mn 4 mg/L); Fe dan Mn hanya lewat uji laboratorium (tidak diukur online); zona abu-abu ditahan dan diuji lab; gagal dikembalikan lewat pompa resirkulasi ke KP1.

Purwarupa dibuat **sepenuhnya virtual**: simulator fisika-kimia (Python), node sensor IoT virtual via MQTT, dashboard, dan visualisasi 3D (Three.js). Tidak ada perangkat fisik.

**Status:** purwarupa virtual lengkap dan siap didemokan. Skenario S1-S11 berjalan; hasil evaluasinya ada di [docs/hasil-evaluasi.md](docs/hasil-evaluasi.md) (dievaluasi ulang 13 Nov 2026; RQ3 L2 diulang 14 Nov 2026 setelah model anomali dilatih ulang; kinerja di bawah asumsi model, bukan kinerja lapangan). Ringkasan: S1 0,00 m³ air tidak memenuhi lolos pada L = 31 m; lepas palsu 16,46 % pada k = 0,85 dan 4,96 % pada kebijakan lab terketat (target nol tidak tercapai); L2 menangkap S2 20/20, S3 hanya oleh L1; alarm salah L2 S9 6/20 run; kamera AUC indeks oranye 0,925, MAE muka air 1,9 cm (20 dataset render); demo live S4: kamera menutup gerbang dan memicu tahap logam KP4 (0,01–0,03 m³ lolos pada dua rekaman 30×, 0,55 m³ pada 1×; lihat hasil-evaluasi RQ3 "Rekaman live"). Komponennya:
- Simulator fisika-kimia: pH dari kesetimbangan muatan (Fe, Mn, sulfat, karbonat), konduktivitas dari ion, pengendapan kolam (kelas kasar, halus, hidroksida), jar-test titrasi kapur + umpan balik, batch KP4 dengan lab virtual Fe/Mn.
- Node sensor virtual dengan L1 dan fail-safe L0 lewat MQTT ([docs/skema-mqtt.md](docs/skema-mqtt.md)).
- Edge AI L2 di container terbatas: CV kamera (indeks kekeruhan, indeks oranye, muka air), anomali multivariat (ONNX), deteksi drift/macet/fouling, ML dosis kapur, dengan watchdog L0.
- Backend + dashboard 2D, dan scene 3D dengan panel kendali skenario untuk presentasi.

Batasan: tanpa validasi dengan perangkat atau air tambang nyata (pekerjaan lanjutan); seluruh komposisi air, sebaran batch, dan kecepatan endap adalah asumsi yang ditandai di kode dan dokumen.

## Demo (presentasi)

```bash
./scripts/demo.sh        # lalu buka http://localhost:8000/scene/
./scripts/stop-demo.sh   # matikan semua proses demo + container edge + broker MQTT
KEEP_BROKER=1 ./scripts/stop-demo.sh   # sama, tetapi broker MQTT tetap jalan
```

Persiapan, alur presentasi, klaim yang aman, dan penanganan masalah: [docs/panduan-demo.md](docs/panduan-demo.md). Deploy ke VPS (GitHub Actions, manual): [docs/deploy-vps.md](docs/deploy-vps.md). Tanpa backend/Docker, scene dapat memutar **rekaman keluaran simulator** (`?mock=demo-s1`; rekaman dibuat dengan `scripts/rekam-demo.py`, hasil rekaman dibahas di [docs/hasil-evaluasi.md](docs/hasil-evaluasi.md) bagian RQ3 "Rekaman live").

## Struktur repo

```
docs/proposal/     Proposal (.md sumber utama; .tex, .pdf, .docx hasil build) dan tinjauan pustaka
docs/              Skema MQTT, hasil evaluasi, panduan demo, estimasi biaya
docs/references/   Slide brainstorming (.pptx)
src/diagrams/      Sumber diagram Mermaid (.mmd)
src/scene3d/       Visualisasi 3D web (Three.js + React Three Fiber), lihat README di folder itu
src/blender/       Skrip bpy pembangun aset 3D (.glb) untuk scene
src/sim/           Simulator fisika-kimia KP4, node sensor virtual + interlock L1, fail-safe L0, MQTT, evaluasi offline
src/edge/          Edge AI L2: CV kamera (kekeruhan, oranye, muka air), anomali (ONNX), drift/macet/fouling, ML dosis kapur; container; lihat README
src/backend/       Backend FastAPI (MQTT -> log kejadian SQLite -> dashboard + WebSocket)
assets/diagrams/   Diagram hasil render (.jpg) yang dipakai proposal
scripts/           Build dokumen proposal; demo.sh (jalankan seluruh demo), stop-demo.sh (matikan demo), test.sh (jalankan semua pytest), rekam-demo.py, ukur-fps.py
```

## Uji dan evaluasi

```bash
./scripts/test.sh                                                              # jalankan semua pytest: simulator, Edge AI, dan backend (otomatis nyalakan broker MQTT bila perlu)
cd src/sim && docker compose up -d && .venv/bin/python -m pytest -q tests     # uji MQTT butuh broker
cd src/edge && .venv/bin/python -m pytest -q
cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi <kunci>             # evaluasi offline
```

Kunci evaluasi: `dosing`, `s7`, `s10`, `rq1`, `rq1-tanpa-pemicu`, `rq1-fe-mn`, `matriks`, `lab`, `sampel`, `kolam`, `keputusan`, `siklus`, `sensitivitas`, `hidroksida`, `ulang` (tabel dan waktu jalan: [src/sim/README.md](src/sim/README.md)). Evaluasi Edge AI: `src/edge/README.md`. Ringkasan semua hasil: [docs/hasil-evaluasi.md](docs/hasil-evaluasi.md); biaya: [docs/estimasi-biaya.md](docs/estimasi-biaya.md).

## Build dokumen proposal

Edit hanya `docs/proposal/Proposal Proyek AIoT - RIVER-GUARD.md`, lalu jalankan:

```bash
./scripts/build-tex.sh    # -> .tex dan .pdf
./scripts/build-docx.sh   # -> .docx (Daftar Isi terisi)
```

Kebutuhan: Python 3, [pandoc](https://pandoc.org/) 3.x (dicari juga di `~/bin`), `pdflatex` (TeX Live), dan `pdftotext`/`pdfinfo` (poppler-utils). Nomor halaman Daftar Isi `.docx` memakai konverter OnlyOffice (`/opt/onlyoffice/desktopeditors/converter/x2t`); tanpa itu nomor halaman diisi 0 dan perlu diperbarui di Word.

Diagram di proposal memakai gambar jadi di `assets/diagrams/`. Jika sumber `.mmd` diubah, render ulang gambarnya dengan [mermaid-cli](https://github.com/mermaid-js/mermaid-cli) (`mmdc`).

## Lisensi

- **Kode** (`src/`, `scripts/`): [MIT](LICENSE). Seluruh dependensi runtime berlisensi permisif (MIT, BSD, Apache-2.0; paho-mqtt EPL-2.0/EDL-1.0), jadi MIT dapat dipakai tanpa konflik.
- **Dokumen dan data** (`docs/`, rekaman `src/scene3d/public/mock/`, model 3D `src/scene3d/public/models/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.id); boleh dipakai ulang dengan menyebut RIVER-GUARD, Kelompok 15.
- **Tidak termasuk**: logo pihak ketiga (Danantara, IDSurvey, SUCOFINDO, Ruangguru) di dek presentasi, serta isi peraturan dan publikasi yang dikutip; hak tetap pada pemiliknya.
- Simulator adalah purwarupa virtual tanpa jaminan; keluarannya bukan data kepatuhan resmi.
