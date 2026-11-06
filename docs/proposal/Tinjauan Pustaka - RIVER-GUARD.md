# Tinjauan Pustaka Sistem Sejenis — RIVER-GUARD

Dokumen pendukung untuk §9.4 "Batas Klaim Kebaruan" pada `Proposal Proyek AIoT - RIVER-GUARD`.

- **Jenis tinjauan:** tinjauan pustaka naratif-*scoping*. Ini bukan tinjauan sistematis: penyaringan dilakukan satu orang dan hanya dari judul dan abstrak.
- **Tanggal pencarian:** 3 November 2026.
- **Pertanyaan:** Apakah sudah ada sistem atau penelitian yang melakukan sebagian atau seluruh fungsi RIVER-GUARD? Fungsi yang dimaksud: (1) pemantauan dan pengalihan air limbah di titik buang, (2) jar-test/dosing otomatis, (3) kontrol pH adaptif, (4) deteksi warna air berbasis citra, dan (5) deteksi drift/fault sensor. Jika sudah ada, apa yang membedakan RIVER-GUARD?

---

## 1. Ringkasan Temuan

1. **Kombinasi utama RIVER-GUARD tidak ditemukan dalam satu karya.** Kombinasinya adalah pengalihan ke tangki karantina di titik buang IPAL tekstil, jar-test per batch yang memperhitungkan kapasitas penyangga, kamera warna yang dikaitkan dengan baku mutu Pt-Co, dan pemantauan kesehatan sensor. Ini hasil pencarian terbatas (§6), bukan bukti bahwa kombinasi tersebut belum pernah ada.
2. **Hampir setiap komponen sudah ada di literatur**, beberapa sangat dekat dengan rancangan RIVER-GUARD:
   - **Toh-arlim dkk. (2026)** membangun jar-test otomatis berbasis ESP32 dengan sensor SEN0189 (turbiditas), TDS, dan pH, dihubungkan lewat MQTT ke visualisasi 3D Three.js. Tumpukan teknologinya hampir sama dengan RIVER-GUARD, tetapi untuk air baku PDAM (alum, turbiditas), bukan limbah tekstil.
   - **Mridha dkk. (2025)** memantau air di luar outlet ETP tekstil/garmen dengan IoT, video CNN, dan analisis kolorimetri warna air.
   - **Chavhan dkk. (2025, APAH)** sudah memakai kontrol katup otomatis dan peringatan real-time, serta diuji di empat IPAL industri (termasuk tekstil) di India.
   - **Nazuwatussya'diyah dkk. (2026)** menyimulasikan kontrol pH adaptif (MRAC) untuk limbah batik dan membandingkannya dengan PI.
3. **Akibatnya, klaim kebaruan harus dipersempit.** "Jar-test otomatis + visualisasi 3D web", "IoT pemantau limbah tekstil", "kamera warna air", dan "kontrol pH adaptif" masing-masing **bukan hal baru**. Kebaruan yang masih dapat dipertahankan ada pada **integrasinya sebagai gerbang titik buang**. Karya-karya di atas wajib dikutip di §9.

---

## 2. Metode

### 2.1 Sumber dan query

| Basis data | Status |
| :-- | :-- |
| OpenAlex (API, filter `title_and_abstract.search` dan `search`) | Dipakai; seluruh hasil disimpan |
| Crossref (API) | Dipakai untuk verifikasi DOI |
| Semantic Scholar (API) | **Gagal** (HTTP 429, *rate limit*); tidak ada hasil dari sumber ini |
| Google Scholar, Scopus, IEEE Xplore, Garuda/SINTA, basis paten | Tidak dicari |

| Kode | Query | Hasil |
| :-- | :-- | --: |
| A3 | `"emergency basin"` | 0 |
| A4 | `"guard basin"` | 0 |
| A5 | `wastewater diversion "off-specification" effluent` | 0 |
| A6 | `industrial effluent real-time monitoring automatic diversion valve` | 0 |
| A9 | `early warning influent toxicity online monitoring wastewater treatment plant` (search) | 570 |
| B1 | `automated jar test coagulant dosing` | 5 |
| B2 | `coagulant dosage prediction machine learning water treatment` | 37 |
| B3 | `pH neutralization control adaptive wastewater` | 21 |
| C3 | `smartphone color textile wastewater` | 2 |
| C4 | `image analysis color dye effluent` | 20 |
| C6 | `RGB image dye concentration estimation` | 2 |
| D1 | `sensor fault detection drift wastewater treatment plant` | 15 |
| D2 | `soft sensor COD wastewater machine learning` | 11 |
| E1 | `IoT textile wastewater monitoring` | 27 |
| E2 | `SPARING wastewater Indonesia` | 1 |

Query lain (A1, A2, A7, A8, A10, C1, C2, C5, C7, E3) menghasilkan 0 hasil atau hasil yang tidak relevan. Contohnya, A1 memakai `OR` yang tidak didukung filter dan menghasilkan 510.255 hasil acak. Query-query itu tidak dipakai.

### 2.2 Kriteria dan penyaringan

- **Disertakan:** karya yang melakukan setidaknya satu fungsi RIVER-GUARD pada air limbah atau air baku, ditambah karya metodologis untuk kontrol pH atau deteksi sensor.
- **Dikecualikan:** karya tentang proses pengolahan (fotokatalis, adsorben, elektrokoagulasi) tanpa unsur pemantauan atau kontrol; duplikat seperti versi SSRN dan Figshare dari artikel yang sama.
- **Hasil:** 21 karya disertakan. Semua dinilai dari judul dan abstrak; **teks lengkap tidak dibaca**.

---

## 3. Sintesis per Tema

### 3.1 Pemantauan IoT air limbah industri/tekstil

Sistem pemantauan IoT untuk limbah industri sudah umum:
- **Pemantauan multi-parameter:** pH, DO, EC, TDS, turbiditas, dan suhu [P18, P21].
- **Kontrol pH sederhana di ETP tekstil** [P19].
- **Konteks Indonesia:** purwarupa pemantau pH dan TSS "sparing" dengan router RUT955 dan tenaga surya [P20].
- **Kontrol aktif:** APAH [P18] menyatakan memiliki kontrol katup otomatis dan diuji di empat IPAL industri.

Sebagian besar karya ini berhenti pada **pemantauan dan alarm**. Dari abstraknya, tidak ada yang menyebut pengalihan ke tangki karantina yang diikuti pengolahan ulang dan verifikasi sebelum dilepas. Abstrak APAH tidak menjelaskan fungsi katupnya secara rinci; perlu dicek di teks lengkap.

**Implikasi:** klaim "preventif, bukan hanya pelaporan" (§9.2 no. 1) perlu disandingkan dengan APAH. Pembedanya adalah siklus karantina → olah → verifikasi → lepas/kembali ke inlet, bukan sekadar adanya katup otomatis.

### 3.2 Peringatan dini di titik buang IPAL

Kizgin dkk. [P2–P4] mengoperasikan *biological early warning systems* (alga, *Daphnia*, *Gammarus*) bersama HRMS daring di efluen IPAL, termasuk IPAL dengan masukan industri. Sistem ini memicu alarm saat respons organisme melewati ambang toksisitas akut. Fokusnya mikropolutan dan toksisitas, dengan instrumen mahal (HRMS); tidak ada pengalihan aliran.

Literatur akademik tentang kolam penahan darurat (*emergency/guard basin*) tidak ditemukan (query A3–A6: 0 hasil). Topik ini lebih banyak ada di pedoman teknik dan standar desain IPAL, yang tidak dicakup pencarian ini.

**Implikasi:** proposal sudah menyatakan bahwa kolam penahan darurat adalah praktik yang dikenal (§9.2). Pernyataan itu perlu satu rujukan pedoman desain. Rujukan ini belum ditemukan.

### 3.3 Deteksi warna air berbasis citra

- **Paling dekat:** Mridha dkk. [P11] memakai kolorimetri citra untuk memantau variasi warna air di luar outlet ETP tekstil/garmen. CNN berbasis video dipakai untuk menentukan ETP hidup/mati, ditambah KNN dan LSTM untuk data sensor. Akurasi yang dilaporkan 94,9–98,3%. Dari abstraknya, tidak ada kalibrasi terhadap satuan Pt-Co atau keterkaitan dengan baku mutu.
- **Kolorimetri pewarna di laboratorium:** kolorimetri citra smartphone sudah dipakai untuk mengukur kadar pewarna [P12, P13], tetapi pada sampel di laboratorium, bukan aliran kontinu.

**Implikasi:** "kamera sebagai sensor warna" bukan hal baru. Pembeda RIVER-GUARD yang masih dapat dipertahankan adalah **kalibrasi indeks warna terhadap Pt-Co** dan penggunaannya sebagai **masukan keputusan gerbang**. Keduanya harus benar-benar dikerjakan di §4.6 agar klaim ini sah.

### 3.4 Jar-test otomatis dan prediksi dosis koagulan

- **Paling relevan: Toh-arlim dkk. [P1].** Mereka membangun jar-test otomatis berbasis ESP32 dengan kontrol motor DC loop tertutup (0–100 RPM) dan sensor SEN0189, TDS, dan pH-4502C. Datanya dikirim lewat MQTT ke visualisasi 3D Three.js dengan latensi < 1,5 s. Hasil yang dilaporkan: dosis alum optimum 70 mg/L dengan penurunan turbiditas 90,15% pada air baku 6,6 NTU, untuk konteks PDAM.
- **Prediksi dosis dengan ML** sudah banyak diteliti, mulai dari graph attention untuk deret waktu [P5], AutoML + SHAP [P6], hingga ANN untuk limbah pengeboran yang menggantikan jar-test lapangan dengan PAC + PAM [P7]. Hampir semuanya di instalasi air minum. P7 berbeda karena berlatih dari 200 laporan lapangan nyata, bukan data simulasi.

**Implikasi:** klaim "dosis ditentukan per batch lewat jar-test otomatis" (§9.2 no. 3) **wajib mengutip P1**. Pembeda RIVER-GUARD terhadap P1:
- (a) diterapkan pada air limbah tekstil di tangki karantina, bukan air baku;
- (b) menggabungkan titrasi kapasitas penyangga untuk netralisasi dengan uji dosis PAC;
- (c) hasil jar-test menjadi *feedforward* bagi pengendali umpan balik;
- (d) purwarupanya virtual, sedangkan P1 adalah perangkat fisik yang sudah divalidasi.

Poin (d) justru kelemahan RIVER-GUARD dibanding P1 dan perlu diakui terbuka.

### 3.5 Kontrol pH netralisasi

Kontrol pH adaptif sudah lama diteliti (sejak 1970-an menurut hasil B3) karena sifatnya yang sangat nonlinear:
- **MRAC untuk limbah batik [P8]:** simulasi CSTR dengan penetral asam asetat. MRAC mencapai pH 7 dalam 2.489 s, sedangkan PI 3.081 s. Penghematan bahan penetral hanya 0,61%.
- **Reinforcement learning untuk limbah elektroplating [P9].**
- **Model-free adaptive predictive control untuk netralisasi di IPAL [P10].**

**Implikasi:** rencana proposal membandingkan dengan baseline PID (§4.6, §6) sudah sesuai praktik di literatur. Hasil P8 menunjukkan selisih yang kecil, jadi RIVER-GUARD sebaiknya tidak menjanjikan penghematan bahan kimia yang besar. P8 juga bisa menjadi pembanding langsung karena sama-sama simulasi untuk limbah tekstil Indonesia.

### 3.6 Deteksi drift/fault sensor dan soft-sensor

- **Data simulasi:** deteksi bias, drift, *gain* salah, dan nilai macet pada sensor DO dengan PCA (T², SPE) [P16].
- **Data nyata:** drift sensor amonium dideteksi dengan *Gaussian process regression* [P15].
- **Peringatan penting:** Hansen dkk. [P14] menerapkan algoritma deteksi drift dari literatur pada data IPAL nyata dan menyimpulkan bahwa **drift sulit dideteksi** karena log yang hilang atau tidak tepat, perubahan setelan kontrol ad hoc, dan kualitas data yang rendah.
- **Soft-sensor COD/TSS:** sudah pernah dikembangkan untuk sistem pengolahan setempat [P17], selain R9 di proposal.

**Implikasi:** temuan P14 mendukung sikap hati-hati proposal (§4.7, "Pencegahan validasi sirkular"). Proposal sebaiknya mengutip P14 secara eksplisit sebagai alasan mengapa hasil deteksi drift di simulator tidak bisa langsung diklaim berlaku di lapangan.

---

## 4. Peta Posisi RIVER-GUARD

| Fungsi | Sudah ada di literatur | Rujukan terdekat | Yang masih membedakan RIVER-GUARD |
| :-- | :-- | :-- | :-- |
| Pemantauan IoT multi-parameter limbah | Ya, umum | P18, P19, P20, P21 | Tidak ada; ini fondasi |
| Katup/kontrol otomatis | Ya | P18 | Siklus karantina → olah → verifikasi → lepas/kembali |
| Peringatan dini di efluen | Ya (toksisitas, HRMS) | P2–P4 | Parameter murah (pH, konduktivitas, warna) dan aksi pengalihan |
| Jar-test otomatis + MQTT + 3D Three.js | **Ya, sangat mirip** | P1 | Limbah tekstil, titrasi penyangga + PAC, *feedforward* ke kontrol |
| Prediksi dosis koagulan dengan ML | Ya, banyak | P5–P7 | Hanya sebagai penyempit rentang jar-test (§4.5) |
| Kontrol pH adaptif | Ya, lama | P8–P10 | Tidak ada; RIVER-GUARD memakai PID + *feedforward* |
| Warna air dari kamera di outlet ETP | Ya | P11 (P12, P13 di lab) | Kalibrasi ke Pt-Co dan dipakai untuk keputusan gerbang |
| Deteksi drift/fault sensor | Ya | P14–P16 | Tidak ada; penerapan pada sensor pH/konduktivitas di outfall |

---

## 5. Usulan Teks Pengganti §9.4

Teks di bawah dapat menggantikan butir terakhir §9.4. Isinya saya tulis berdasarkan abstrak saja, jadi periksa dulu sebelum dipakai.

> Tinjauan pustaka awal (OpenAlex, 3 November 2026; lihat `Tinjauan Pustaka - RIVER-GUARD.md`) menemukan bahwa setiap komponen RIVER-GUARD sudah pernah dikembangkan secara terpisah:
> - pemantauan IoT dan katup otomatis untuk limbah industri (Chavhan dkk., 2025);
> - pemantauan warna air di luar outlet ETP tekstil berbasis citra (Mridha dkk., 2025);
> - jar-test otomatis berbasis ESP32 dengan visualisasi 3D Three.js untuk air baku PDAM (Toh-arlim dkk., 2026);
> - kontrol pH adaptif untuk limbah batik (Nazuwatussya'diyah dkk., 2026).
>
> Dalam pencarian tersebut tidak ditemukan karya yang menggabungkan pengalihan ke tangki karantina, jar-test per batch yang memperhitungkan kapasitas penyangga, indeks warna terkalibrasi Pt-Co, dan pemantauan kesehatan sensor sebagai satu gerbang titik buang IPAL tekstil. Kebaruan RIVER-GUARD karena itu dibatasi pada integrasi tersebut. Pencarian ini belum mencakup basis data paten, Scopus/IEEE Xplore, dan pedoman desain IPAL.

Selain itu, P1 sebaiknya ditambahkan ke tabel §9.3 sebagai pembanding langsung.

---

## 6. Keterbatasan Tinjauan

- **Satu basis data efektif.** Hanya OpenAlex yang terpakai; Semantic Scholar gagal karena *rate limit*. Scopus, IEEE Xplore, Google Scholar, Garuda/SINTA, dan basis paten tidak dicari.
- **Hanya judul dan abstrak.** Teks lengkap tidak dibaca. Angka yang dikutip (akurasi, waktu, persentase) berasal dari abstrak.
- **Satu penyaring, tanpa penilaian kualitas atau risiko bias.**
- **Literatur abu-abu tidak tercakup.** Pedoman teknik tentang kolam penahan darurat dan produk komersial (misalnya penganalisis warna daring atau sistem *diversion* dari vendor) tidak tercakup.
- **P1 belum bisa dicek langsung.** DOI P1 belum terdaftar di Crossref (doi.org mengembalikan 404), dan halaman jurnalnya menolak akses otomatis (403). Metadatanya diambil dari OpenAlex. Nama jurnal di OpenAlex ("Optimum") tidak cocok dengan prefiks DOI-nya (JITEKI, UAD), jadi **cek manual sebelum dikutip**.

---

## 7. Pemeriksaan Rujukan Proposal (R1–R12)

| Ref | Status | Catatan / tindakan |
| :-- | :-- | :-- |
| R1, R2 | Peraturan; isi sudah dicek dari PDF resmi pada revisi sebelumnya | — |
| R3 | Berita | Cukup untuk fakta pemisahan kementerian |
| R4 | URL repositori UNESP dapat diakses; **DOI tidak ditemukan** di OpenAlex | Lengkapi penulis dan tahun dari halaman repositori |
| R5 | **DOI terverifikasi (Crossref):** Wei, Zhang, Liu, Wu (2015), *Chinese Journal of Chemical Engineering* 23, 1041–1046, doi:10.1016/j.cjche.2015.02.003 | Ganti URL bohrium dengan DOI ini |
| R6 | Standar BIS, salinan archive.org | — |
| R7, R8 | Peraturan negara bagian dan materi presentasi AWWA | Dapat diterima untuk nilai tipikal G |
| R9 | **DOI terverifikasi (Crossref):** Kern, Wolf, Gaida, Bongards (2014), *IEEE CASE 2014*, hlm. 812–817, doi:10.1109/COASE.2014.6899419 | Tambahkan DOI dan penulis |
| R10, R12 | Halaman toko | Hanya cocok untuk harga; jangan dipakai untuk klaim teknis |
| R11 | Repositori GitHub | — |

---

## 8. Daftar Karya yang Ditinjau

DOI diverifikasi lewat Crossref, kecuali yang diberi tanda.

- **[P1]** Toh-arlim, M., Sukaridhoto, S., Al Rasyid, M. U. H., dkk. (2026). Development of an Automated Jar Testing System Based on the Internet of Things (IoT) with 3D Web Visualization. *JITEKI* (Universitas Ahmad Dahlan). doi:10.26555/jiteki.v12i1.32077 — **DOI belum terdaftar; verifikasi manual.** https://journal.uad.ac.id/index.php/JITEKI/article/view/32077
- **[P2]** Kizgin, A., Schmidt, D., Bosshard, J., dkk. (2024). Integrating Biological Early Warning Systems with High-Resolution Online Chemical Monitoring in Wastewater Treatment Plants. *Environmental Science & Technology*. https://doi.org/10.1021/acs.est.4c07316
- **[P3]** Kizgin, A., Schmidt, D., Joss, A., dkk. (2023). Application of biological early warning systems in wastewater treatment plants. *Journal of Environmental Management*. https://doi.org/10.1016/j.jenvman.2023.119001
- **[P4]** Kizgin, A., Salvisberg, M., Singer, H., dkk. (2025). Advanced on-site monitoring of industrial wastewater: integration of online biological and chemical tools to identify toxic compounds. *Water Research*. https://doi.org/10.1016/j.watres.2025.124280
- **[P5]** Lin, S., Kim, J., Hua, C., dkk. (2023). Coagulant dosage determination using deep learning-based graph attention multivariate time series forecasting model. *Water Research*. https://doi.org/10.1016/j.watres.2023.119665
- **[P6]** Feng, L., Zhang, Y., Wei, X., dkk. (2025). Interpretable prediction of coagulant dosage in drinking water treatment plant based on automated machine learning and SHAP method. *Journal of Water Process Engineering*. https://doi.org/10.1016/j.jwpe.2025.107925
- **[P7]** Kalhormohammadi, M., & Khoramipour, S. (2025). Predictive modeling of coagulant dosing in drilling wastewater treatment using artificial neural networks. *Scientific Reports*. https://doi.org/10.1038/s41598-025-15155-w
- **[P8]** Nazuwatussya'diyah, Ekawati, E., & Pradipta, J. (2026). Model Reference Adaptive Control for pH Neutralization in Batik Wastewater Treatment. *Jurnal Otomasi Kontrol dan Instrumentasi*, 18(1). https://doi.org/10.5614/joki.2026.18.1.4
- **[P9]** Goulart, D. A., & Pereira Filho, R. D. (2020). Autonomous pH control by reinforcement learning for electroplating industry wastewater. *Computers & Chemical Engineering*. https://doi.org/10.1016/j.compchemeng.2020.106909
- **[P10]** Li, J., Tang, Z., Luan, H., dkk. (2023). An Improved Method of Model-Free Adaptive Predictive Control: A Case of pH Neutralization in WWTP. *Processes*. https://doi.org/10.3390/pr11051448
- **[P11]** Mridha, M. J. H., Hossain, M. S., Imran, S. M., dkk. (2025). Real-Time ETP Outlet Monitoring Framework Leveraging Environmental IoT, Colorimetry, and Learning Theory. *IEEE Access*. https://doi.org/10.1109/ACCESS.2025.3576826
- **[P12]** Wang, S., Ding, Y., Zhang, L., dkk. (2022). Combination of Colorimetry, Inner Filter Effect-Induced Fluorometry and Smartphone-Based Digital Image Analysis … for Multi-Mode Visualization of Food Dyes. *Journal of Hazardous Materials*. https://doi.org/10.1016/j.jhazmat.2022.130563
- **[P13]** Wang, S., Ding, Y., Zhang, L., dkk. (2024). Multiplexed colorimetry collaborated with smartphone-based image analysis for simultaneous and fast visualization of dyes in environmental and food samples. *Journal of Hazardous Materials*. https://doi.org/10.1016/j.jhazmat.2024.134154
- **[P14]** Hansen, B. D., Hansen, T. B., Moeslund, T. B., dkk. (2022). Data-Driven Drift Detection in Real Process Tanks: Bridging the Gap between Academia and Practice. *Water*, 14(6). https://doi.org/10.3390/w14060926
- **[P15]** Samuelsson, O., Björk, A., Zambrano, J., dkk. (2017). Gaussian process regression for monitoring and fault detection of wastewater treatment processes. *Water Science & Technology*. https://doi.org/10.2166/wst.2017.162
- **[P16]** Luca, A.-V., Simon-Várhelyi, M., Mihály, N.-B., dkk. (2021). Data Driven Detection of Different Dissolved Oxygen Sensor Faults for Improving Operation of the WWTP Control System. *Processes*, 9(9). https://doi.org/10.3390/pr9091633
- **[P17]** Shyu, H.-Y., Castro, C. J., Bair, R. A., dkk. (2023). Development of a Soft Sensor Using Machine Learning Algorithms for Predicting the Water Quality of an Onsite Wastewater Treatment System. *ACS Environmental Au*. https://doi.org/10.1021/acsenvironau.2c00072
- **[P18]** Chavhan, N., Bhattad, R., Khot, S., dkk. (2025). APAH: An autonomous IoT driven real-time monitoring system for industrial wastewater. *Digital Chemical Engineering*. https://doi.org/10.1016/j.dche.2025.100217
- **[P19]** Das Gupta, A., Islam, M. M., Islam, M. R., dkk. (2023). Devising an IoT-Based Water Quality Monitoring and pH Controlling System for Textile ETP. *ECCE 2023*. https://doi.org/10.1109/ECCE57851.2023.10101616
- **[P20]** Supriyanto, S., Wicaksono, B., & Qolbi, F. N. (2022). Manufacturing of IoT-Based Industrial Wastewater pH and TSS Monitoring Instruments Using RUT 955. *FLYWHEEL: Jurnal Teknik Mesin Untirta*. https://doi.org/10.36055/fwl.v0i0.15394
- **[P21]** Nishan, R. K., Akter, S., Sony, R. I., dkk. (2024). Development of an IoT-based multi-level system for real-time water quality monitoring in industrial wastewater. *Discover Water*. https://doi.org/10.1007/s43832-024-00092-y

---

*Perangkat:* tinjauan ini disusun dengan bantuan skill `literature-review` dari Scientific Agent Skills — Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. arXiv:2609.00065. https://doi.org/10.48550/arXiv.2609.00065
