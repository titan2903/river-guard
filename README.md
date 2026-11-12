# RIVER-GUARD

Gerbang titik buang air limbah tekstil berbasis sensor multimodal, Edge AI, dan jar-test otomatis.

Proyek Kelompok 15, SUCOFINDO NextGen Initiative, tema **IoT Pembacaan Limbah**.

## Ringkasan

RIVER-GUARD adalah lapis pencegahan di titik buang (*outfall*) IPAL industri tekstil:

1. **Baca** air limbah: pH, konduktivitas/TDS, turbiditas, suhu, debit, COD *online* (estimasi), sensor warna spektral (Pt-Co dan absorbansi 8 kanal; indeks bergaya ADMI di proposal belum dihitung), dan kamera untuk busa.
2. **Alihkan** ke tangki karantina bila ada parameter di luar batas aman (fail-safe L0, interlock L1, Edge AI L2).
3. **Olah** dengan netralisasi + koagulasi PAC, dosis dari jar-test otomatis per batch.
4. **Verifikasi**: lepas ke sungai bila semua parameter ≤ k × baku mutu; zona abu-abu ditahan dan diuji laboratorium; gagal dikembalikan ke inlet IPAL.

Purwarupa dibuat **sepenuhnya virtual**: simulator fisika-kimia (Python), node sensor IoT virtual via MQTT, dashboard, dan visualisasi 3D (Three.js). Tidak ada perangkat fisik.

**Status:** purwarupa virtual lengkap dan siap didemokan. Semua skenario S1–S11 berjalan, dan hasil evaluasinya ada di [docs/hasil-evaluasi.md](docs/hasil-evaluasi.md) (kinerja di bawah asumsi model, bukan kinerja lapangan). Komponennya:
- Simulator fisika-kimia: hidraulika, pH dengan penyangga, konduktivitas dari ion, koagulasi dari data literatur, jar-test + umpan balik, verifikasi batch dengan lab virtual.
- Node sensor virtual dengan L1 dan fail-safe L0 lewat MQTT ([docs/skema-mqtt.md](docs/skema-mqtt.md)).
- Edge AI L2 di container terbatas: CV busa/warna dari kamera virtual, anomali multivariat (ONNX), deteksi drift/macet/fouling, dengan watchdog L0.
- Backend + dashboard 2D, dan scene 3D dengan panel kendali skenario untuk presentasi.

Yang belum dikerjakan: indeks ADMI, soft-sensor COD, WebGIS. Validasi dengan perangkat atau limbah nyata adalah pekerjaan lanjutan.

## Demo (presentasi)

```bash
./scripts/demo.sh        # lalu buka http://localhost:8000/scene/
./scripts/stop-demo.sh   # matikan semua proses demo + container edge + broker MQTT
KEEP_BROKER=1 ./scripts/stop-demo.sh   # sama, tetapi broker MQTT tetap jalan
```

Persiapan, alur presentasi, klaim yang aman, dan penanganan masalah: [docs/panduan-demo.md](docs/panduan-demo.md). Tanpa backend/Docker, scene dapat memutar **rekaman keluaran simulator** (`?mock=demo-s1`).

## Struktur repo

```
docs/proposal/     Proposal (.md sumber utama; .tex, .pdf, .docx hasil build) dan tinjauan pustaka
docs/              Skema MQTT, hasil evaluasi, panduan demo
docs/references/   Slide brainstorming (.pptx)
src/diagrams/      Sumber diagram Mermaid (.mmd)
src/scene3d/       Visualisasi 3D web (Three.js + React Three Fiber), lihat README di folder itu
src/blender/       Skrip bpy pembangun aset 3D (.glb) untuk scene
src/sim/           Simulator fisika-kimia, node sensor virtual + interlock L1, fail-safe L0, MQTT
src/edge/          Edge AI L2: CV busa/warna, anomali (ONNX), drift/macet/fouling, ML dosis; container; lihat README
src/backend/       Backend FastAPI (MQTT -> log kejadian SQLite -> dashboard + WebSocket)
assets/diagrams/   Diagram hasil render (.jpg) yang dipakai proposal
scripts/           Build dokumen proposal; demo.sh (jalankan seluruh demo), stop-demo.sh (matikan demo), rekam-demo.py, ukur-fps.py
```

## Build dokumen proposal

Edit hanya `docs/proposal/Proposal Proyek AIoT - RIVER-GUARD.md`, lalu jalankan:

```bash
./scripts/build-tex.sh    # -> .tex dan .pdf
./scripts/build-docx.sh   # -> .docx (Daftar Isi terisi)
```

Kebutuhan: Python 3, [pandoc](https://pandoc.org/) 3.x (dicari juga di `~/bin`), `pdflatex` (TeX Live), dan `pdftotext`/`pdfinfo` (poppler-utils). Nomor halaman Daftar Isi `.docx` memakai konverter OnlyOffice (`/opt/onlyoffice/desktopeditors/converter/x2t`); tanpa itu nomor halaman diisi 0 dan perlu diperbarui di Word.

Diagram di proposal memakai gambar jadi di `assets/diagrams/`. Jika sumber `.mmd` diubah, render ulang gambarnya dengan [mermaid-cli](https://github.com/mermaid-js/mermaid-cli) (`mmdc`).
