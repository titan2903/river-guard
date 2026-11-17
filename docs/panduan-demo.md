# Panduan Demo RIVER-GUARD

Demo ini adalah **purwarupa virtual**: simulator fisika-kimia, node sensor IoT virtual (MQTT), Edge AI L2 di container, backend, dan scene 3D. Tidak ada perangkat fisik dan tidak ada limbah nyata. Semua komposisi air dan karakteristik sensor adalah asumsi. Angka terukur ada di [hasil-evaluasi.md](hasil-evaluasi.md). Skenarionya air tambang batubara: outlet kolam pengendap (KP1-KP3), kolam penaatan KP4 (2.000 m³), titik ukur S, dan gerbang ke sungai.

## 1. Persiapan (sekali, sebelum hari presentasi)

```bash
cd src/sim && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt -r ../backend/requirements.txt
cd ../edge && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cd ../scene3d && npm install && npm run build
docker pull eclipse-mosquitto:2.0.22 && (cd ../edge && docker compose build)   # butuh internet sekali saja
```

Bila backend sudah pernah dijalankan sebelum pivot batubara, **matikan dan jalankan ulang** (`./scripts/stop-demo.sh` lalu `./scripts/demo.sh`): backend lama masih memakai nama payload sebelum pivot dan tidak akan menampilkan KP4.

Uji cepat: `./scripts/demo.sh`, lalu buka `http://localhost:8000/scene/` dan klik **S1**.

## 2. Menjalankan

```bash
./scripts/demo.sh            # broker, backend, node sensor + L1, edge L2 (container 1 CPU / 1 GiB), simulator
./scripts/stop-demo.sh       # matikan demo (proses, container edge, broker MQTT); KEEP_BROKER=1 = broker tetap jalan
```

| Halaman | Isi |
| :-- | :-- |
| `http://localhost:8000/scene/` | Scene 3D + panel kendali skenario, status L0/L1/L2, KP4 (fase, kapur, flokulan, Fe/Mn lab), log, kamera virtual |
| `http://localhost:8000/scene/?demo=s11` | Empat air pembanding (S11: bejana jar-test kapur) + kurva titrasi (tab **Empat air (S11)** di header) |
| `http://localhost:8000/` | Dashboard 2D (Command Center) |

Biarkan tab scene terbuka. Kamera virtual di panel kanan bawah mengirim citra tiap 1 detik ke Edge AI; tanpa tab ini, L2 tidak punya citra kamera (S4). Dua tab di kanan atas memilih tampilan: **Kolam & outlet (S1–S8)** (KP1–KP4, saluran keluar, gerbang, panel skenario) dan **Empat air (S11)**; tab yang aktif berlatar gelap. Di belakang KP4 ada unit dosing: bak air bersih (pelarut, bukan pengencer), bak slurry kapur dengan silo, bak asam encer, bak larutan flokulan, dan bak pencampur pada loop KP4; bak yang dipakai fase olah saat itu berlabel "aktif". Tombol **Panel** menyembunyikan panel untuk menampilkan 3D penuh. Tombol **Tema** mengganti terang/gelap.

## 3. Alur presentasi yang disarankan (±10 menit)

| Urutan | Klik | Kecepatan | Yang ditunjukkan | Kalimat yang aman diucapkan |
| :-- | :-- | :-- | :-- | :-- |
| 1 | Normal | 20× | Gerbang terbuka (`lepas`), L1/L2 normal; sampel lab Fe/Mn harian tidak menahan aliran | "Air normal keluaran KP3 dilepas ke sungai; ketiga lapis proteksi aktif." |
| 2 | S1 | 20× → 60× | Mulai t = 2 menit: pH jatuh, L1 menutup gerbang; AAT ditahan di KP4 (muka air naik di rambu duga); gerbang dibuka lagi setelah AAT lewat (rekaman: 13,2′). pH < 6 = pemicu logam: kapur & asam dibubuhkan ke batch KP4 lewat loop resirkulasi (pompa kapur + resirkulasi menyala) sampai pH 10,5 → endap (pompa flokulan) → asam turunkan pH ≤ 8,5 (pompa asam + resirkulasi) → verifikasi + lab Fe/Mn → lepas (rekaman 60×: 15′ → 36′ → 156′ → 177′ → 355′). Metrik simulator: 0 m³ lolos | "Di bawah asumsi model, gerbang diharapkan menutup sebelum air asam mencapainya (ASUMSI model; hasil terukur di hasil-evaluasi.md); air ditahan, dikapur dua tahap, diverifikasi, baru dilepas." |
| 3 | S2 | 60× | pH 6,5 lolos L1 dan TSS hampir normal; L2 (anomali) menutup gerbang (rekaman: 2,2′). Pemicu logam (lonjakan konduktivitas) → batch langsung `kapur_10.5` (Mn mengendap) → endap → asam ≤ 8,5 → verifikasi + lab Fe/Mn → lepas (rekaman: 14′ → 43′ → 163′ → 192′ → 429′; lab Mn 0,0 mg/L) | "Mn tidak terukur online; pemicu logam dan lab yang menangkapnya. Tanpa pemicu, kasus semacam ini berisiko lolos (lihat RQ1 `rq1-fe-mn` di hasil-evaluasi.md)." |
| 4 | S3 | 20× | Hujan: debit ×6, TSS ±1.000 mg/L. L1 turbiditas menutup gerbang (rekaman: 2,1′); KP4 cepat terisi air coklat pekat; gerbang dibuka lagi setelah hujan lewat (13,1′; isi KP4 maks ±210 m³). Endapan pekat yang ditahan di KP4 membuat kamera memberi oranye salah (hampir semuanya saat gerbang tertutup, jadi tidak menahan gerbang), tetapi pemicu `kamera` → batch `kapur_10.5` + lab Fe/Mn. L2 anomali tidak mendeteksinya (L1 yang menangkap) | "Lonjakan TSS saat hujan ditangkap ambang turbiditas L1; KP4 menampung dan mengendapkannya." |
| 5 | S4 | 20× | "Yellow boy": pH 7, 80 NTU (di bawah ambang L1) tetapi air oranye. Kamera virtual: indeks oranye > 0,188 ±1 s setelah air oranye tiba di S (rekaman: median 0,33, maks 0,43) → L2 menutup lewat `kamera_oranye`; pemicu logam `kamera` sampai ke KP4 (panel KP4: "pemicu logam: kamera", fase "Kapur → pH 10,5"). Penutupan oleh kamera ditahan ≥ 300 s jam dinding (kamera hanya melihat air yang ditahan): pada 20–30× gerbang tetap tertutup sampai jauh setelah kejadian (rekaman 30×: 0,03 m³ lolos, KP4 terisi ±500 m³); pada 1× tahan 5 menit < kejadian 10 menit, gerbang sempat dibuka sekali (0,55 m³ lolos) | "Sensor celup dalam ambang; hanya kamera yang melihat Fe(OH)₃. Karena kamera membidik KP4, penutupannya ditahan minimal 5 menit: batasan yang dicatat." |
| 6 | S5 / S5b | 60× | Drift elektroda pH (+1 atau −0,5 pH/jam, air normal). L2 menandai drift: pH berubah tanpa perubahan konduktivitas (satu elektroda; elektroda kedua hanya diuji offline), sebelum bacaan menembus ambang L1; perlu ±1 menit pada 60× | "Drift sensor ditandai sebelum menyebabkan penutupan atau pelepasan karena bacaan palsu." |
| 7 | S6 | 20× | Fouling sensor turbiditas ×10 lalu AAT: L1 tetap menutup lewat pH (2,2′), buka lagi 13,4′; respons turbiditas lambat tampak di telemetri; belum ada alarm L2 untuk fouling turbiditas | "Sensor yang kotor tidak membuat proteksi buta, karena pH tetap menutup gerbang." |
| 8 | S7 | 60× | AAT + hujan 4 jam melebihi KP4: alarm > 80 %, lalu luapan: saluran hilir dan sungai berwarna air KP4 dengan label "PELIMPAH (luapan)" (rekaman: luapan 3.002,3 m³). Kamera tidak andal di atas muka 2,0 m, jadi L2 mengabaikannya saat KP4 hampir penuh (panel kamera tetap tampil; `di_luar_rentang`); gerbang dibuka 243′ setelah kejadian dan tetap terbuka | "Kapasitas KP4 adalah batas fisik; ukurannya dihitung dari debit dan durasi kejadian." |
| 9 | S8 | 20× | t = 3 menit: telemetri node berhenti 20 s; L0 menutup gerbang ±3 s (rekaman: 4,0′); pulih otomatis (9,5′) | "Fail-safe: bila komunikasi putus, gerbang default ke tutup." |
| 10 | Tab **Empat air (S11)** | - | Empat bejana jar-test kapur: A AAT keasaman laten, B air larian TSS tinggi, C AAT Mn tinggi, D air netral berendapan besi; keterangan di atas tiap bejana | "A dan C sama-sama pH 3 tetapi dosisnya jauh berbeda: inilah alasan jar-test. B tidak perlu kapur, masalahnya TSS (flokulan). D lolos sensor tetapi Fe di atas baku mutu: hanya kamera atau lab Fe yang menangkap." |

Rekaman keluaran simulator untuk mode `?mock=demo-sX` (s1, s2, s3, s4, s5, s6, s7, s8, s11): direkam ulang 17 Nov 2026 dari satu stack live bersih (`REKAM_LOG=docs/hasil/live-2026-11-17 scripts/rekam-demo.py`), sehingga memuat `lab_terakhir` dan `alarm_operator` serta kurva Mn [T17] terbaru; angka per skenario: bagian "Rekaman 17 Nov" di hasil-evaluasi.md. Rekaman sebelumnya (14 Nov) dibuat setelah perbaikan scene 3D (opasitas air dari TSS benar air yang tampak; kamera tidak menahan gerbang yang sudah tertutup; pompa asam dan resirkulasi saat kapur/asam; luapan tampak). S1 dan S2 direkam 60× selama 8 jam simulasi sehingga siklus batch lengkap sampai `lepas` terlihat. Air normal: indeks oranye ≤ 0,022 dan `warna_tidak_wajar` 0. S7 direkam ulang (ronde 4, 60×, 600 s) setelah kamera diabaikan di atas muka 2,0 m: luapan 3.002,3 m³, gerbang tetap terbuka setelah kejadian. S3 dan S4 direkam ulang (ronde 2, 30×, 360 s) setelah penutupan oleh kamera ditahan ≥ 300 s: S4 indeks oranye > 0,188 pada 202 dari 241 pesan L2 selama air oranye, satu penutupan, 0,01 m³ lolos (ronde 1 tanpa tahan: 5× buka-tutup, 18,39 m³). Oranye salah S3 hampir semuanya saat gerbang tertutup (endapan pekat yang ditahan di KP4). Angka lengkap: `python3 scripts/ringkas_live.py` dan bagian "Rekaman live" di [hasil-evaluasi.md](hasil-evaluasi.md).

Catatan: pakai kecepatan seperti pada tabel; pada kecepatan sangat rendah (< 0,42×) L0 bisa aktif terus karena jeda antar-pesan > 3 s.

## 4. Yang **tidak** boleh diklaim

- Kinerja lapangan, akurasi pada air tambang nyata, atau kesetaraan dengan perangkat industri tertentu.
- Komposisi air S1-S11 dan kecepatan endap adalah asumsi berbasis data lapangan yang dirujuk; kurva kapur hanya cocok dengan satu titik uji lapangan, bukan seluruh kurva.
- "AI lebih baik dari L1" secara umum. L2 melengkapi L1 pada kasus tertentu (S5; fouling sensor pH, diuji offline; belum untuk fouling turbiditas S6); S4 hanya terdeteksi lewat kamera; S2 lewat pemicu konduktivitas (bukan kamera); S3 ditangkap L1, bukan L2.
- Alarm salah L2 dan deteksi drift pada konduktivitas yang bervariasi: lihat RQ3 di hasil-evaluasi.md.
- Hasil siklus S1/S2 ("lepas siklus pertama", "0 m³ lolos") bergantung pada v_s hidroksida yang diasumsikan: pada v_s ×0,5, lepas siklus pertama S1 turun 100 % → 0 % (`evaluasi hidroksida`).
- Bahwa Fe dan Mn terukur online: keduanya hanya lewat uji laboratorium; pemicu logam adalah proksi.
- Angka cakupan pemicu logam sebagai statistik lapangan: itu sifat populasi batch yang diasumsikan.
- Bahwa ML dosis lebih cepat dari jar-test; ia menurunkan galat dosis, bukan waktu siklus.
- Angka dari versi sebelum pivot batubara (komoditas air limbah lain).

## 5. Bila ada masalah

| Gejala | Tindakan |
| :-- | :-- |
| Header "TERPUTUS, menyambung ulang…" | Backend mati: lihat `build/demo-log/backend.log`, jalankan `./scripts/stop-demo.sh` lalu `./scripts/demo.sh` |
| `demo.sh` gagal karena port 8000 atau 1883 sudah dipakai | Sisa demo sebelumnya masih jalan (mis. terminal ditutup tanpa Ctrl+C): `./scripts/stop-demo.sh`, lalu jalankan ulang |
| L0 terus aktif ("heartbeat node/edge hilang") | Edge tidak jalan: `docker compose -f src/edge/docker-compose.yml logs`; atau `EDGE=venv ./scripts/demo.sh` |
| Kamera "belum ada hasil" | Tab scene harus terbuka dan terlihat (kamera berhenti saat tab tersembunyi) |
| Tidak ada Docker / internet | **Mode rekaman** tanpa backend: `cd src/scene3d && npx vite preview`, buka `http://localhost:4173/?mock=demo-s1` (rekaman keluaran simulator, bukan ilustrasi) |
| FPS rendah | Tutup aplikasi lain; sembunyikan panel; ukur dengan `src/sim/.venv/bin/python scripts/ukur-fps.py` |

Hentikan demo dengan **Ctrl+C** di terminal `demo.sh`. Bila terminal itu sudah tertutup atau ada proses yang tertinggal, jalankan `./scripts/stop-demo.sh` dari folder repo. Script ini menghentikan backend, node sensor, simulator, edge L2, container edge, dan broker MQTT (`KEEP_BROKER=1 ./scripts/stop-demo.sh` membiarkan broker jalan). Proses lain yang kebetulan bernama `uvicorn app:app` juga ikut dihentikan.
