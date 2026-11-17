# Tinjauan Pustaka Sistem Sejenis — RIVER-GUARD

Dokumen pendukung untuk §9.4 "Batas Klaim Kebaruan" pada `Proposal Proyek AIoT - RIVER-GUARD`.

- Jenis tinjauan: tinjauan pustaka naratif-*scoping*, bukan tinjauan sistematis. Penyaringan dilakukan satu orang dari judul dan abstrak.
- Tanggal pencarian: 13 November 2026 (OpenAlex). Pencarian 3 November 2026 untuk studi kasus sebelumnya dipakai ulang hanya untuk tema yang tidak bergantung sektor (jar-test otomatis, katup otomatis, deteksi drift).
- Pertanyaan: apakah sudah ada sistem atau penelitian yang melakukan sebagian atau seluruh fungsi RIVER-GUARD di outlet kolam pengendap tambang? Fungsi yang dimaksud: (1) pemantauan dan penahanan air di titik penaatan, (2) dosis kapur/jar-test otomatis, (3) deteksi Fe/Mn atau AAT dari sensor murah dan kamera, (4) deteksi anomali dan drift sensor.

---

## 1. Ringkasan Temuan

1. Kombinasi RIVER-GUARD tidak ditemukan dalam satu karya: penutupan gerbang outlet kolam pengendap, olah batch dengan jar-test kapur, pemicu uji Fe/Mn dari pH minimum, konduktivitas, dan kamera, serta pemantauan kesehatan sensor. Ini hasil pencarian terbatas (§5), bukan bukti bahwa kombinasi tersebut belum ada.
2. Komponennya sudah ada terpisah:
   - Bo dkk. (2022) membangun sistem pemantauan IoT nirkabel untuk kualitas dan kuantitas air tambang dan memakai Isolation Forest untuk menandai data sensor yang tidak wajar [P1].
   - More dkk. (2020) meninjau sistem ukur otomatis, jaringan sensor, dan IoT untuk pengelolaan air tambang, dan menyatakan penerapan teknologi digital pada pengolahan air tambang masih terbatas [P2].
   - Supriyanto dkk. (2025) menentukan dosis kapur tohor dengan jar-test manual di kolam pengendap lumpur PT Bukit Asam; pemakaian lapangan sekitar dua kali kebutuhan hasil jar-test [P3].
   - Toh-arlim dkk. (2026) dan Calderón & González (2017) mengotomatiskan jar-test, masing-masing dengan ESP32 + MQTT + Three.js dan dengan PLC, untuk air minum [P4, P5].
   - Chavhan dkk. (2025, APAH) memakai katup otomatis dan peringatan real-time pada pemantauan limbah industri [P6].
3. Akibatnya klaim kebaruan dipersempit ke integrasi sebagai gerbang titik penaatan. Pemantauan IoT air tambang, deteksi anomali Isolation Forest, dan jar-test otomatis masing-masing bukan hal baru.

---

## 2. Metode

| Kode | Query OpenAlex (`title_and_abstract.search`, terbit ≥ 2018/2019) | Hasil |
| :-- | :-- | --: |
| M1 | `acid mine drainage automatic lime dosing control` | 1 |
| M2 | `coal mine settling pond IoT monitoring` | 0 |
| M3 | `mine water discharge real-time monitoring automatic` | 5 (tidak relevan) |
| M4 | `acid mine drainage online monitoring sensor` | 0 |
| M5 | `"acid mine drainage" IoT` | 11 (tidak relevan) |
| M6 | `"acid mine drainage" real-time monitoring` | 32 |
| M7 | `"acid mine drainage" automatic control` | 2 |
| M8 | `"acid mine drainage" machine learning` | 65 |
| M9 | `"mine water" IoT` | 9 |
| M10 | `"mine water" real-time monitoring` | 47 |
| M11 | `turbidity camera image water level gauge` | 4 |

- Disertakan: karya yang melakukan setidaknya satu fungsi RIVER-GUARD pada air tambang atau air limbah, ditambah karya metodologis untuk deteksi drift dan jar-test otomatis.
- Dikecualikan: prediksi *water inrush* (bahaya geoteknik, bukan kualitas buangan), penginderaan jauh AAT dari UAV, dan proses pengolahan tanpa unsur pemantauan atau kontrol.
- Semua dinilai dari judul dan abstrak; teks lengkap tidak dibaca.

---

## 3. Sintesis per Tema

### 3.1 Pemantauan IoT air tambang

Bo dkk. [P1] paling dekat dari sisi arsitektur: sensor nirkabel kualitas dan kuantitas air tambang, platform eksperimen, dan Isolation Forest untuk anomali data akibat masalah perangkat sensor. Tujuannya pemantauan dan pemanfaatan ulang air tambang, bukan penahanan di titik penaatan. More dkk. [P2] memetakan teknologi (IoT, jaringan sensor, otomasi) dan tidak membangun sistem.

Implikasi: Isolation Forest untuk telemetri air tambang harus dikutip dari [P1]. Pembeda RIVER-GUARD adalah tindakan: gerbang, olah batch, dan verifikasi baku mutu.

### 3.2 Pengapuran dan jar-test

Jar-test kapur sudah menjadi praktik di tambang batubara Indonesia, tetapi manual [P3]. Jar-test otomatis sudah ada untuk air minum [P4, P5]. Tidak ditemukan jar-test kapur otomatis yang membaca keasaman laten AAT dan terhubung ke gerbang.

Implikasi: klaim "dosis per batch lewat jar-test otomatis" wajib mengutip [P4, P5]. RIVER-GUARD sepenuhnya virtual, sedangkan [P4] dan [P5] adalah perangkat fisik; ini kelemahan yang diakui terbuka.

### 3.3 Kamera untuk air

Pengukuran muka air dari citra rambu duga sudah diteliti dengan ANN, CNN, dan pembelajaran mendalam [P7]. Tidak ditemukan karya yang memakai kamera di outlet kolam pengendap untuk menandai Fe(OH)₃ ("yellow boy"). Indikator Fe partikulat dari kekeruhan sudah ada untuk sistem pengolahan pasif (Opitz dkk. 2020, dikutip di proposal [T20]).

### 3.4 Deteksi drift sensor

Hansen dkk. [P8] menerapkan algoritma deteksi drift dari literatur pada data tangki proses nyata dan menyimpulkan drift sulit dideteksi karena log yang hilang, perubahan setelan ad hoc, dan kualitas data rendah. Temuan ini menjadi alasan hasil deteksi drift di simulator tidak diklaim berlaku di lapangan.

### 3.5 Katup otomatis pada pemantauan limbah

APAH [P6] memiliki katup otomatis dan peringatan real-time, diuji di empat IPAL industri. Dari abstraknya tidak disebut siklus tahan → olah → verifikasi → lepas.

---

## 4. Peta Posisi RIVER-GUARD

| Fungsi | Sudah ada | Rujukan terdekat | Yang masih membedakan RIVER-GUARD |
| :-- | :-- | :-- | :-- |
| Pemantauan IoT air tambang | Ya | P1, P2 | Fondasi; tidak ada pembeda |
| Anomali Isolation Forest pada telemetri | Ya | P1 | Dipakai sebagai lapis L2 yang dapat menutup gerbang |
| Katup/kontrol otomatis | Ya | P6 | Siklus tahan → olah → verifikasi → lepas/kembali ke KP1 |
| Jar-test otomatis | Ya | P4, P5 | Titrasi kapur dengan keasaman laten AAT; *feedforward* ke kontrol |
| Jar-test kapur di tambang | Ya, manual | P3 | Otomasi dan keterkaitan dengan gerbang |
| Muka air dari citra rambu | Ya | P7 | Kamera yang sama juga membaca kekeruhan dan warna oranye |
| Pemicu uji Fe/Mn dari sensor murah | Tidak ditemukan | – | Aturan pemicu (pH min, konduktivitas, kamera) |
| Deteksi drift sensor | Ya | P8 | Elektroda pH ganda dan konsistensi pH–konduktivitas |

---

## 5. Keterbatasan Tinjauan

- Satu basis data (OpenAlex). Scopus, IEEE Xplore, Google Scholar, Garuda/SINTA, dan basis paten tidak dicari.
- Hanya judul dan abstrak; angka yang dikutip berasal dari abstrak.
- Satu penyaring, tanpa penilaian kualitas atau risiko bias.
- Literatur abu-abu tidak tercakup: laporan PROPER, dokumen lingkungan tambang, dan sistem vendor untuk pintu outlet otomatis.
- [P4] belum dapat dicek langsung: DOI belum terdaftar di Crossref saat diperiksa.

---

## 6. Daftar Karya yang Ditinjau

- **[P1]** Bo, L., Liu, Y., Zhang, Z., Zhu, D., & Wang, Y. (2022). Research on an Online Monitoring System for Efficient and Accurate Monitoring of Mine Water. *IEEE Access*, 10, 18743–18756. https://doi.org/10.1109/ACCESS.2022.3151244
- **[P2]** More, K. S., Wolkersdorfer, C., Kang, N., & Elmaghraby, A. S. (2020). Automated measurement systems in mine water management and mine workings – A review of potential methods. *Water Resources and Industry*, 24, 100136. https://doi.org/10.1016/j.wri.2020.100136 (klasik)
- **[P3]** Supriyanto, A. S., Husni, A., & Nursani, R. (2025). Analisis Pengendalian Air Asam Tambang Menggunakan Kapur Tohor pada KPL AL-14 (Taman) Site Tambang Air Laya PT Bukit Asam Tbk. *Blantika: Multidisciplinary Journal*, 3(12), 1856–1874. https://doi.org/10.57096/blantika.v3i12.471
- **[P4]** Toh-arlim, M., Sukaridhoto, S., Al Rasyid, M. U. H., dkk. (2026). Development of an Automated Jar Testing System Based on the Internet of Things (IoT) with 3D Web Visualization. *JITEKI*. https://journal.uad.ac.id/index.php/JITEKI/article/view/32077 (DOI 10.26555/jiteki.v12i1.32077 belum terdaftar saat diperiksa)
- **[P5]** Calderón, A., & González, I. (2017). Some Hardware and Instrumentation Aspects of the Development of an Automation System for Jar Tests in Drinking Water Treatment. *Sensors*, 17(10), 2305. https://doi.org/10.3390/s17102305 (klasik)
- **[P6]** Chavhan, N., Bhattad, R., Khot, S., dkk. (2025). APAH: An autonomous IoT driven real-time monitoring system for industrial wastewater. *Digital Chemical Engineering*. https://doi.org/10.1016/j.dche.2025.100217
- **[P7]** Santos, C. A. G., Ghorbani, M. A., Abdi, E., dkk. (2024). Estimating Water Levels through Smartphone-Imaged Gauges: A Comparative Analysis of ANN, DL, and CNN Models. *Water Resources Management*, 39(4), 1639–1654. https://doi.org/10.1007/s11269-024-04038-w
- **[P8]** Hansen, B. D., Hansen, T. B., Moeslund, T. B., dkk. (2022). Data-Driven Drift Detection in Real Process Tanks: Bridging the Gap between Academia and Practice. *Water*, 14(6), 926. https://doi.org/10.3390/w14060926
