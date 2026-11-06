# RIVER-GUARD

Gerbang titik buang air limbah tekstil berbasis sensor multimodal, Edge AI, dan jar-test otomatis.

Proyek Kelompok 15, SUCOFINDO NextGen Initiative, tema **IoT Pembacaan Limbah**.

## Ringkasan

RIVER-GUARD adalah lapis pencegahan di titik buang (*outfall*) IPAL industri tekstil:

1. **Baca** air limbah: pH, konduktivitas/TDS, turbiditas, suhu, debit, COD *online* (estimasi), sensor warna spektral (Pt-Co dan indeks bergaya ADMI), dan kamera untuk busa.
2. **Alihkan** ke tangki karantina bila ada parameter di luar batas aman (fail-safe L0, interlock L1, Edge AI L2).
3. **Olah** dengan netralisasi + koagulasi PAC, dosis dari jar-test otomatis per batch.
4. **Verifikasi**: lepas ke sungai bila semua parameter ≤ k × baku mutu; zona abu-abu ditahan dan diuji laboratorium; gagal dikembalikan ke inlet IPAL.

Purwarupa dibuat **sepenuhnya virtual**: simulator fisika-kimia (Python), node sensor IoT virtual via MQTT, dashboard, dan visualisasi 3D (Three.js). Tidak ada perangkat fisik.

**Status:** tahap proposal. Sudah ada: simulator inti (hidraulika + pH dengan penyangga), node sensor virtual, skema MQTT ([docs/skema-mqtt.md](docs/skema-mqtt.md)), interlock L1 + fail-safe L0, backend + dashboard 2D, dan scene 3D yang digerakkan data live (termasuk demo S11). Juga: sensor warna spektral 8 kanal, COD *online*, model koagulasi dari data literatur, dan verifikasi batch (zona abu-abu + laboratorium virtual). Juga: jar-test dengan galat sampel + umpan balik vs baseline PID, siklus olah tangki otomatis (live), skenario S7 dan S10. Juga: evaluasi RQ1 (salah lepas/salah tahan/uji lab terhadap k) dan kebutuhan tangki terhadap debit, lihat [src/sim/README.md](src/sim/README.md). Belum: ADMI, CV, Edge AI, skenario S3–S6 dan S9.

## Struktur repo

```
docs/proposal/     Proposal (.md sumber utama; .tex, .pdf, .docx hasil build) dan tinjauan pustaka
docs/references/   Slide brainstorming (.pptx)
src/diagrams/      Sumber diagram Mermaid (.mmd)
src/scene3d/       Visualisasi 3D web (Three.js + React Three Fiber), lihat README di folder itu
src/blender/       Skrip bpy pembangun aset 3D (.glb) untuk scene
src/sim/           Simulator fisika-kimia, node sensor virtual + interlock L1, fail-safe L0, MQTT
src/backend/       Backend FastAPI (MQTT -> log kejadian SQLite -> dashboard + WebSocket)
assets/diagrams/   Diagram hasil render (.jpg) yang dipakai proposal
scripts/           Skrip build .tex/.pdf dan .docx dari proposal .md
```

## Build dokumen proposal

Edit hanya `docs/proposal/Proposal Proyek AIoT - RIVER-GUARD.md`, lalu jalankan:

```bash
./scripts/build-tex.sh    # -> .tex dan .pdf
./scripts/build-docx.sh   # -> .docx (Daftar Isi terisi)
```

Kebutuhan: Python 3, [pandoc](https://pandoc.org/) 3.x (dicari juga di `~/bin`), `pdflatex` (TeX Live), dan `pdftotext`/`pdfinfo` (poppler-utils). Nomor halaman Daftar Isi `.docx` memakai konverter OnlyOffice (`/opt/onlyoffice/desktopeditors/converter/x2t`); tanpa itu nomor halaman diisi 0 dan perlu diperbarui di Word.

Diagram di proposal memakai gambar jadi di `assets/diagrams/`. Jika sumber `.mmd` diubah, render ulang gambarnya dengan [mermaid-cli](https://github.com/mermaid-js/mermaid-cli) (`mmdc`).
