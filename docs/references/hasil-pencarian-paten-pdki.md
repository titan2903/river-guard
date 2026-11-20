# Hasil Penelusuran Paten DJKI / PDKI — RIVER-GUARD

**Tanggal Penelusuran:** 20 November 2026  
**Basis Data Target:** Publikasi Berita Resmi Paten DJKI (`dgip.go.id`) dan Pangkalan Data Kekayaan Intelektual (`pdki-indonesia.dgip.go.id`)  
**Acuan Spesifikasi:** `docs/references/paten-search.md`  
**Peruntukan Dokumen:** Catatan kerja untuk pembaruan **§9.4 (Batas Klaim Kebaruan)** pada `docs/proposal/Proposal Proyek AIoT - RIVER-GUARD.md` dan **Slide B.3**

---

## 0. Hasil Verifikasi Dokumen PDKI (20 November 2026) — Menggantikan Data Terindeks di Bawah

Dokumen diunduh langsung dari PDKI oleh tim dan disimpan di `docs/references/paten/`. Kode (13) **A** = publikasi permohonan; kode (12)/(11) **B** = paten yang diberi. Bila bagian lain dokumen ini berbeda dengan tabel berikut, tabel ini yang berlaku.

| Rujukan proposal | Nomor permohonan | Pengumuman | Status dari dokumen PDKI | Berkas |
| :-- | :-- | :-- | :-- | :-- |
| [G28] Amman | S00202303920 | 2023/S/01492 | **Diberi**: IDS000006893 B, (45) 10 November 2023, 9 klaim | `S00202303920-A.pdf`, `S00202303920-B-IDS000006893.pdf` |
| [G29] Jorong | S00202203994 | 2022/S/00591 | Hanya dokumen A; dokumen B tidak ditemukan. Klaim IDS000004862 (majalah PROPER) **tidak terbukti** | `S00202203994-A.pdf` |
| [G30] Kemira | P00202103907 | 2021/PID/08702 | Hanya dokumen A; dokumen B tidak ditemukan. (22) 14 Nov 2019, prioritas FI 20185963 14 Nov 2018, (43) 01 Nov 2021 | `P00202103907-A.pdf` |
| [G31] Polines | S00202513265 | **2025/S/04860** | **Diberi**: IDS000013392 B, (45) 12 Mei 2026, 6 klaim | `S00202513265-A.pdf`, `S00202513265-B-IDS000013392.pdf` |
| [G32] PENS | **S00202412587** | 2024/S/06280 | **Diberi**: IDS000011795 B, (45) 12 November 2025, 1 klaim. Judul saat diberi: *Sistem Otomatisasi Jar Testing Berbasis Internet of Things (IoT) untuk Pengujian Efektivitas Koagulan dalam Pengolahan Air* | `S00202412587-A.pdf`, `S00202412587-B-IDS000011795.pdf` |

**Koreksi atas data terindeks:**
1. Nomor jar-test PENS ternyata memang **S00202412587** (dokumen A berjudul *Otomatisasi Jar Testing berdasarkan Internet of Things di PDAM Surya Sembada Kota Surabaya*). Catatan Koreksi di §2.2 yang mengembalikan nomor ini ke "belum pasti" sudah tidak berlaku.
2. Nomor pengumuman Polines adalah **2025/S/04860**, bukan 2025/S/04997 *[usang: benar 2025/S/04860]* seperti di cuplikan indeks.
3. Klaim "Granted" Polines di profil SINTA terbukti benar (IDS000013392).
4. Dua salinan identik Amman (`(2)`, `(3)`) dihapus; berkas lain diganti nama dengan akhiran `-A`/`-B-IDS…`.

---

> **Catatan:** §1–§5 di bawah adalah catatan kerja dari cuplikan mesin pencari sebelum dokumen PDKI diunduh. Bila berbeda dengan §0, yang berlaku §0. Data yang terbukti keliru ditandai *[usang]*.

## 1. Metodologi Penelusuran & Keterbatasan Akses

### 1.1 Kendala Teknis Akses Langsung Portal Web PDKI dan Unduhan PDF
Pengaksesan langsung secara terprogram ke portal pencarian `https://pdki-indonesia.dgip.go.id/` maupun pengunduhan langsung berkas PDF dari `https://www.dgip.go.id/uploads/berita_resmi/file/...` diblokir oleh *Web Application Firewall* (Imperva Incapsula, `HTTP/2 307` dengan *cookie* tantangan sesi `visid_incap` / `incap_ses`). Sesuai pedoman keamanan sistem, proteksi anti-bot tersebut tidak di-bypass.

### 1.2 Strategi Kueri dan Konsekuensi Pembuktian
Penelusuran dilakukan melalui indeks mesin pencari terhadap dokumen **Berita Resmi Paten (Seri-A Paten Biasa & Paten Sederhana)** dan daftar paten pada domain resmi DJKI (`site:dgip.go.id`) serta portal SINTA Kemdiktisaintek (`site:kemdiktisaintek.go.id`) dan repositori universitas. Karena dokumen diambil melalui cuplikan teks (*snippet*) indeks mesin pencari atas berkas PDF DJKI dan belum dibuka langsung pada halaman detail PDKI:
1. **URL Sumber Per Baris:** Setiap entri di bawah ini dilengkapi dengan URL berkas PDF Berita Resmi Paten DJKI (`dgip.go.id/uploads/...`) atau halaman SINTA/institusi tempat data tersebut terindeks.
2. **Status Permohonan:** Publikasi dalam **Berita Resmi Paten Seri-A** hanya membuktikan bahwa permohonan telah melewati pemeriksaan administratif dan **sedang diumumkan** (bukan bukti bahwa paten sudah diberi/granted atau masih diperiksa). Status **`Diberi`** hanya ditulis apabila ditemukan bukti nomor sertifikat paten (`IDS...` / `IDP...`) pada dokumen resmi DJKI. Untuk permohonan lain yang baru terbukti lewat pengumuman Seri-A, statusnya ditulis **`Diumumkan (Seri-A)`** sampai status pemeriksaan substantifnya dicek langsung di PDKI.
3. **Batas Klaim Penelusuran:** Tidak ditemukannya kombinasi tertentu dalam laporan ini berarti *tidak ditemukan dalam penelusuran publikasi DJKI yang terindeks mesin pencari*, bukan jaminan bahwa dokumen tersebut tidak ada di dalam pangkalan data internal PDKI.

### 1.3 Verifikasi Kode Klasifikasi (IPC vs CPC)
Hasil pemeriksaan skema klasifikasi pada [WIPO IPC Publication](https://www.wipo.int/classifications/ipc/en/) ([viewer IPC](https://ipcpub.wipo.int/)) dan [Skema CPC Kelas C02F di USPTO](https://www.uspto.gov/web/patents/classification/cpc/html/cpc-C02F.html) terhadap 6 kode di `docs/references/paten-search.md`:
* **Empat kode adalah kode IPC standar (valid di WIPO IPC):**
  * `C02F 1/66` — Pengolahan air/air limbah dengan pengaturan pH (netralisasi).
  * `C02F 1/52` — Pengolahan air/air limbah dengan flokulasi atau pengendapan (*precipitation*).
  * `G01N 33/18` — Pengujian atau analisis kimia/fisika air atau air limbah.
  * `E02B 7/20` — Pintu air (*sluice gates*) pada bendung atau saluran.
* **Dua kode adalah skema ekstensi CPC / *Indexing Code* ([`cpc-C02F.html`](https://www.uspto.gov/web/patents/classification/cpc/html/cpc-C02F.html)):**
  * `C02F 2103/10` — Kode indeks tambahan untuk air limbah dari kegiatan tambang atau kuari (di dalam WIPO IPC ditulis sebagai kode pengindeksan `C02F 103/10`).
  * `C02F 2209/00` (beserta sub-kode seperti `C02F 2209/06` untuk pH dan `C02F 2209/10` untuk padatan tersuspensi/TSS) — Merupakan kode indeks **CPC** (*Cooperative Patent Classification*, EPO/USPTO) untuk pemantauan atau pengendalian parameter dalam pengolahan air, sehingga tidak muncul pada kolom IPC `(51)` di dokumen Berita Resmi Paten DJKI yang hanya memakai IPC.

---

## 2. Tabel Ringkasan Dokumen Paten di DJKI

Kategori bagian RIVER-GUARD dibagi secara presisi agar sesuai dengan substansi teknis tiap paten:
* **Empat kategori utama RIVER-GUARD:** `Gerbang`, `Kapur`, `Verifikasi Lab`, `Kamera`
* **Tiga sub-kategori teknis terkait:** `Flokulan/Koagulan` (kontrol dosis koagulan/flokulan tanpa kapur AAT), `Sensor/Validasi` (validasi anomali sensor atau pengambilan sampel otomatis tanpa uji lab Fe/Mn), dan `Netralisasi Non-Kapur` (penaik pH AAT menggunakan filtrasi organik atau sel elektrokimia).

### 2.1 Daftar Utama (14 Paten dengan Nomor Permohonan Teridentifikasi)

| No. | Nomor Permohonan | Judul & Pemohon | Tanggal & Catatan Tanggal | Status & Bukti Status | Bagian RIVER-GUARD / Kategori Teknis | Sumber Berkas Resmi (URL) |
| :-: | :-- | :-- | :-- | :-- | :-- | :-- |
| **1** | **S00202203994**<br>*(Pengumuman: 2022/S/00591)* | **Sistem Pencampuran Kapur Bertenaga Surya untuk Pengolahan Air Asam Tambang**<br>*(PT Jorong Barutama Greston)* | Terima: 04 Apr 2022<br>Umum: 13 Apr 2022<br>*(Klaim diberi: 15 Agu 2022)* | **Diumumkan (Seri-A)**<br>*(Dokumen PROPER KLHK mencatat telah diberi paten No. **IDS000004862** / tertulis `IDSO00004862`; konfirmasi di PDKI)* | **Kapur**<br>*(Pengaduk kapur tenaga surya di settling pond AAT)* | • [PDF Berita Resmi DJKI (`49d0d785...pdf`)](https://dgip.go.id/uploads/berita_resmi/file/49d0d785141c26991b368b5b6de4dee6.pdf)<br>• [PDF Majalah PROPER KLHK 2022](https://proper.kemenlh.go.id/propercms/uploads/magazine/docs/inovasi/magazine3._Best_Practice_Pertambangan_2022_.pdf) |
| **2** | **S00202303920**<br>*(Pengumuman: 2023/S/01492)*<br>**No. Paten: IDS000006893** | **Sistem Pengatur Aliran Air Asam Tambang pada Daerah Reklamasi**<br>*(PT Amman Mineral Nusa Tenggara)* | Terima: 07 Mei 2023¹<br>Umum: 16 Mei 2023 | **Diberi (Granted)**<br>*(Terbukti dengan No. Paten **IDS000006893** pada daftar biaya tahunan paten DJKI)* | **Gerbang**<br>*(Pengaturan aliran AAT saat curah hujan tinggi agar tidak mencemari sungai)* | • [PDF Daftar Paten Granted DJKI (`858c59d3...pdf`)](https://www.dgip.go.id/uploads/menu_utama/photo/id/858c59d3b65d37c9e378d0b2b155be94.pdf)<br>• [Unduhan Berita Resmi 982](https://dgip.go.id/index.php/berita-resmi/982/download) |
| **3** | **S00202513265**<br>*(Pengumuman: 2025/S/04997 *[usang: benar 2025/S/04860]*)* | **Sistem Pemantauan Kualitas Air Limbah dengan Pendukung Keputusan Terintegrasi Berbasis Artificial Intelligence of Things (AIoT)**<br>*(Politeknik Negeri Semarang)* | Terima: 28 Nov 2025<br>Umum: 10 Des 2025 | **Diumumkan (Seri-A)**<br>*(Klaim "Granted" ada di profil SINTA inventor, tetapi belum ditemukan nomor IDS dan jeda terima–umum hanya 12 hari; **wajib cek PDKI**)* | **Sensor/Validasi**<br>*(SPARING AIoT dengan DSS pemisah kerusakan sensor vs pencemaran aktual; bukan uji lab Fe/Mn)* | • [PDF Berita Resmi DJKI (`a5fc594e...pdf`)](https://dgip.go.id/uploads/berita_resmi/file/a5fc594edebd72803746c19f1c07726d.pdf)<br>• [Profil SINTA Inventor](https://sinta.kemdiktisaintek.go.id/authors/profile/6794946/?view=iprs) |
| **4** | **P00202103907**<br>*(Pengumuman: 2021/PID/08702)* | **Pengukuran dan Pengontrolan Bahan Organik dalam Aliran Air Limbah**<br>*(Kemira Oyj, Finlandia)* | Prioritas FI: 14 Nov 2018<br>Terima: 14 Nov 2019²<br>Umum: 01 Nov 2021 | **Diumumkan (Seri-A)**<br>*(Belum ada data IDP di indeks publik; perlu cek PDKI)* | **Flokulan/Koagulan**<br>*(Kontrol dosis koagulan berbasis absorbansi UV & dosis flokulan berbasis kekeruhan)* | [PDF Berita Resmi DJKI (`17b07db3...pdf`)](https://dgip.go.id/uploads/berita_resmi/file/17b07db3f1958eae382840897009e26e.pdf) |
| **5** | **Belum pasti**<br>*(PDF Seri-A 26 Nov 2024; lihat Catatan Koreksi di §2.2)* | **Otomatisasi Jar Testing berdasarkan Internet of Things di PDAM Surya Sembada Kota Surabaya**<br>*(Politeknik Elektronika Negeri Surabaya / PENS)* | Terima: 08 Nov 2024<br>Umum: 26 Nov 2024 | **Diumumkan (Seri-A)**<br>*(Teridentifikasi dengan IPC `C02F 1/00, G06Q 50/06, G16Y 10/35, G16Y 40/10`; konfirmasi di PDKI)* | **Kapur**<br>*(Otomatisasi alat pengaduk jar-test berbasis IoT dan visualisasi 3D untuk air baku PDAM; rujukan `[G12]`)* | [PDF Berita Resmi DJKI (`56d8dec2...pdf`)](https://www.dgip.go.id/uploads/berita_resmi/file/56d8dec25338760fc4464fe7199efadf.pdf) |
| **6** | **S00202213222**<br>*(Pengumuman: 2023/S/00725)* | **Alat Modifikasi Pengolahan Air Limbah Tekstil**<br>*(Institut Pertanian Bogor / IPB)* | Terima: 22 Nov 2022<br>Umum: 06 Feb 2023 | **Diumumkan (Seri-A)**<br>*(Tercatat "Terdaftar" di portal KI IPB & SINTA, tetapi nomor IDS belum terindeks; perlu cek PDKI)* | **Flokulan/Koagulan & Sensor**<br>*(Unit koagulasi-flokulasi-sedimentasi dengan mikrokontroler penentu dosis koagulan optimum)* | • [PDF Berita Resmi DJKI (`44030a08...pdf`)](https://www.dgip.go.id/uploads/berita_resmi/file/44030a08b95a78d026ee0526edd884ae.pdf)<br>• [Profil SINTA Inventor](https://sinta.kemdiktisaintek.go.id/authors/profile/6082168/?view=iprs) |
| **7** | **S00202610968**<br>*(Pengumuman: 2026/S/05487)* | **Metode Pengoperasian Instalasi Pengolahan Air Limbah Tempat Pengolahan Sampah Terpadu (TPST)**<br>*(Universitas AKPRIND Indonesia)* | Terima: 22 Sep 2026<br>Umum: 08 Okt 2026 | **Diumumkan (Seri-A)**<br>*(Diumumkan Oktober 2026; perlu cek PDKI)* | **Flokulan/Koagulan**<br>*(Penentuan dosis koagulan-flokulan adaptif berdasarkan kualitas efluen reaktor)* | [PDF Berita Resmi DJKI (`baf96f73...pdf`)](https://dgip.go.id/uploads/berita_resmi/file/baf96f7348d4306a73adfb45c059785e.pdf) |
| **8** | **S00202505847** | **Sistem Modular Pengolahan Air Limbah Batik Menggunakan Proses Koagulasi, Flokulasi, Pengendapan, dan Filtrasi**<br>*(LPPM Universitas Negeri Surabaya)* | Terima: 25 Jun 2025<br>Umum: 09 Jul 2025 | **Diumumkan (Seri-A)**<br>*(Perlu cek PDKI)* | **Kapur & Flokulan/Koagulan**<br>*(Unit ekualisasi berpompa otomatis dan unit koagulasi dengan penambahan kapur pada limbah batik)* | [PDF Berita Resmi DJKI (`687389aa...pdf`)](https://dgip.go.id/uploads/berita_resmi/file/687389aa489eab0e0b47dfda32921e97.pdf) |
| **9** | **S00202612358**<br>*(Pengumuman: 2026/S/06257)* | **Metode Pemantauan Kualitas Air Otomatis Near-Online pada Elektrokoagulator Air Gambut dengan Prediksi Durasi Proses Berbasis Pembelajaran Mesin**<br>*(Pusat HKI Universitas Tanjungpura)* | Terima: 19 Okt 2026<br>Umum: 02 Nov 2026 | **Diumumkan (Seri-A)**<br>*(Diumumkan November 2026; perlu cek PDKI)* | **Sensor/Validasi**<br>*(Pemompaan sampel berkala ke wadah ukur terpisah untuk sinkronisasi pH, TDS, kekeruhan + ML; bukan uji lab Fe/Mn)* | [PDF Berita Resmi DJKI (`76486dc8...pdf`)](https://dgip.go.id/uploads/berita_resmi/file/76486dc8f45a9bc019efd40de3726bb8.pdf) |
| **10** | **P00201904630**<br>*(Pengumuman: 2020/01565)* | **Pintu Air Komposit Otomatis Modular Penahan Banjir Pasang Surut atau Rob Tanpa Motor Penggerak**<br>*(BPPT / BRIN)* | Terima: 29 Mei 2019<br>Umum: 23 Des 2020 | **Diumumkan (Seri-A)**<br>*(Tercatat di halaman KI Terdaftar BRIN, namun nomor IDP belum terindeks; perlu cek PDKI)* | **Gerbang**<br>*(Pintu air otomatis mekanis berbasis pelampung untuk menahan aliran banjir rob)* | • [PDF Berita Resmi DJKI (`9649fcb4...pdf`)](https://dgip.go.id/uploads/berita_resmi/file/9649fcb43eccf6228acc6b54efb633c5.pdf)<br>• [Halaman KI BRIN](https://brin.go.id/ornm/en/pusat-riset-teknologi-polimer/page/ki-registered) |
| **11** | **P00202416153** | **Sistem Simulasi Mitigasi Bencana Banjir Berbasis IoT**<br>*(Universitas PGRI Semarang)* | Terima: 25 Des 2024¹ | **Diumumkan (Seri-A)**<br>*(Perlu cek PDKI)* | **Gerbang**<br>*(Kendali pintu air otomatis bermotor servo dengan ESP32 dan sensor tinggi muka air)* | [PDF Berita Resmi DJKI (`95833c41...pdf`)](https://www.dgip.go.id/uploads/berita_resmi/file/95833c419ba3bed307a1c01faa49c8c7.pdf) |
| **12** | **S00202607908**<br>*(Pengumuman: 2026/S/02473)* | **Sistem Irigasi Cerdas Adaptif Berbasis Fusi Data Multimodal untuk Pengelolaan Air dan Nutrisi Tanaman**<br>*(LPPM UIN Sunan Kalijaga Yogyakarta)* | Terima: 20 Jul 2026 | **Diumumkan (Seri-A)**<br>*(Perlu cek PDKI)* | **Kamera & Sensor/Validasi**<br>*(Fusi data multimodal sensor pH & konduktivitas listrik/EC dengan citra visual untuk kontrol katup/pompa)* | [PDF Berita Resmi DJKI (`4487fdd7...pdf`)](https://www.dgip.go.id/uploads/berita_resmi/file/4487fdd7c882f82264293b055935975a.pdf) |
| **13** | **S00202313164**<br>*(Pengumuman: 2024/S/01318)* | **Alat Filtrasi Air Asam Tambang Bertenaga Surya**<br>*(LPPM Institut Teknologi Kalimantan / ITK)* | Terima: 29 Nov 2023<br>Umum: 18 Apr 2024 | **Diumumkan (Seri-A)**<br>*(Perlu cek PDKI)* | **Netralisasi Non-Kapur**<br>*(Penetralan pH AAT dengan filtrasi media organik bertenaga surya & kendali pompa jarak jauh; tidak memakai kapur)* | • [PDF Berita Resmi DJKI (`77b75ca7...pdf`)](https://www.dgip.go.id/uploads/berita_resmi/file/77b75ca79030c22e7c81e9b11894c2f1.pdf)<br>• [Profil SINTA Dept. ITK](https://sinta.kemdiktisaintek.go.id/departments/profile/536/3C6900F4-A801-4F4C-ABE1-D1485589B07F/1FBACFF9-799A-424E-BC71-4D2ABD51EFFC/?view=iprs) |
| **14** | **S00202501004**<br>*(Pengumuman: 2025/S/00982)* | **Komposisi Bahan Organik Pengolahan Air Asam Tambang dengan Sistem Hutan Berawa (Swampy Forest)**<br>*(LPPM Universitas Lambung Mangkurat / ULM)* | Terima: 03 Feb 2025 | **Diumumkan (Seri-A)**<br>*(Perlu cek PDKI)* | **Netralisasi Non-Kapur**<br>*(Komposisi bahan organik TKKS dan bokashi untuk menaikkan pH AAT sebagai pengganti kapur)* | [PDF Berita Resmi DJKI (`dbb2851c...pdf`)](https://www.dgip.go.id/uploads/berita_resmi/file/dbb2851c574701255620832241709a7b.pdf) |

> **Catatan Tanggal pada Tabel 2.1:**
> ¹ Tanggal penerimaan ditulis apa adanya sesuai yang tercantum pada Berita Resmi Paten Sederhana Seri-A No. `2023/S/01492` (`07 Mei 2023`) dan Berita Resmi Paten Seri-A untuk `P00202416153` (`25 Desember 2024`).
> ² Tanggal pada kolom `(22) Tanggal Penerimaan` (`14 November 2019`) dan data prioritas Finlandia No. `20185963` (`14 November 2018`) ditulis sesuai yang tercantum pada Berita Resmi Paten Seri-A No. `2021/PID/08702` ([`17b07db3f1958eae382840897009e26e.pdf`](https://dgip.go.id/uploads/berita_resmi/file/17b07db3f1958eae382840897009e26e.pdf)). Diduga `14 November 2019` adalah tanggal penerimaan PCT internasional dan `2021` pada kode `P00202103907` adalah tahun masuk fase nasional Indonesia (perlu dipastikan di halaman detail PDKI).

---

### 2.2 Entri yang Kurang Relevan untuk Dikutip sebagai Pembanding Langsung di Proposal

Dua entri berikut nomor permohonannya juga telah teridentifikasi melalui kode klasifikasi IPC-nya, namun substansi teknisnya kurang relevan untuk dikutip di proposal:

| No. | Nomor Permohonan | Judul & Pemohon | Alasan Tidak Dikutip di Proposal | Sumber Berkas Resmi (URL) |
| :-: | :-- | :-- | :-- | :-- |
| **A** | **Belum pasti**<br>*(PDF Seri-A 16 Nov 2022, IPC terindeks: `G06Q 50/02, G06T 7/00`; lihat Catatan Koreksi)* | **Alat Pengontrol Suhu, Kelembaban Air dan Waktu Panen pada Tambak**<br>*(Institusi Teknologi dan Bisnis Kalla — Andi Hutami Endang)* | Meskipun mencantumkan klasifikasi pengolahan citra (`G06T 7/00`) dan frasa *"menggunakan pengolahan citra pada tambak"*, judul dan klaim perangkat keras di abstraknya berfokus pada sensor suhu Modbus RTU/RS485 (4–20 mA), jaringan GSM, dan estimasi waktu panen tambak. | [PDF Berita Resmi DJKI (`4645737c...pdf`)](https://www.dgip.go.id/uploads/berita_resmi/file/4645737cdf6361d79c69aaa8f5e52b46.pdf) |
| **B** | **S00202001071**<br>*(Pengumuman: 2020/SID/01170)* | **Modul Apung Pembangkit Listrik Tenaga Surya-Air Asam Tambang (*Solar Acid Mine Drainage Floating Cell*)**<br>*(Yuli Sulistiyohadi, S.T., M.Si.)* | Fokus utamanya adalah **pembangkitan energi listrik** dari kolam bekas tambang ber-pH asam (1–5) menggunakan sel apung fotovoltaik-elektrokimia (kenaikan pH menjadi 6–9 adalah efek samping reaksi elektrokimia, bukan sistem pengolahan kapur atau pengatur outlet). | [PDF Berita Resmi DJKI (`71a6dcaa...pdf`)](https://www.dgip.go.id/uploads/berita_resmi/file/71a6dcaa0ad374a34946e30dce597fdd.pdf) |

---

> *[usang — tidak berlaku, lihat §0: nomor PENS terbukti S00202412587]* **Catatan Koreksi (20 Nov 2026):** Versi awal laporan ini mencatat bahwa `S00202412587` (`2024/S/06280`) milik invensi PENS lain (*Sistem Suspensi Kendaraan Roda Tiga Tilting*) dan `S00202211949` (`2022/S/03336`) milik invensi lain dari kampus yang sama (*Kue Kering Tepung Gayam*). Revisi berikutnya memakai kedua nomor itu untuk *Otomatisasi Jar Testing* dan *Alat Pengontrol Tambak* tanpa bukti baru. Karena berkas PDF DJKI tidak dapat diunduh secara terprogram (HTTP 403), kedua nomor dikembalikan ke **belum pasti**. Nomor yang benar harus dibaca langsung pada kolom (21) halaman judul tersebut di PDF Berita Resmi atau di PDKI. Rujukan `[G32]` tidak boleh dikutip sebelum itu.

---

## 3. Ringkasan Abstrak Terindeks & Sumber Kutipan per Kategori

Catatan: Ringkasan abstrak di bawah ini diekstrak dari indeks mesin pencari atas berkas PDF Berita Resmi Paten DJKI yang ditautkan pada masing-masing butir. Sebelum dimasukkan sebagai kutipan langsung di naskah final, teks abstrak perlu dicocokkan dengan berkas PDF aslinya atau halaman detail PDKI.

### 3.1 Kategori `Gerbang` (Pengatur Aliran AAT & Pintu Air Otomatis)
1. **S00202303920 / IDS000006893 — Sistem Pengatur Aliran Air Asam Tambang pada Daerah Reklamasi (PT Amman Mineral Nusa Tenggara)**
   * **Sumber:** Berita Resmi Paten Sederhana Seri-A No. `2023/S/01492` ([unduhan Berita Resmi 982](https://dgip.go.id/index.php/berita-resmi/982/download)) dan Daftar Paten Terdaftar DJKI ([`858c59d3b65d37c9e378d0b2b155be94.pdf`](https://www.dgip.go.id/uploads/menu_utama/photo/id/858c59d3b65d37c9e378d0b2b155be94.pdf)).
   * **Isi Abstrak Terindeks:** Pengatur aliran air asam tambang pada daerah reklamasi bekas pertambangan (IPC `C02F 1/10, E03F 5/10`) agar volume berlebih air asam akibat curah hujan tinggi di kolam penampungan tidak langsung mencemari badan sungai dan air yang dialirkan memenuhi baku mutu.
   * **Perbedaan dengan RIVER-GUARD:** Mengatur tata aliran hidrologis di area reklamasi, bukan gerbang elektromekanis di titik penaatan yang dikendalikan *interlock* sensor kualitas air, pengolahan *batch* kapur, dan verifikasi lab Fe/Mn.

2. **P00201904630 (BPPT/BRIN) & P00202416153 (Univ. PGRI Semarang)**
   * **Sumber:** PDF Berita Resmi Paten [`9649fcb43eccf6228acc6b54efb633c5.pdf`](https://dgip.go.id/uploads/berita_resmi/file/9649fcb43eccf6228acc6b54efb633c5.pdf) (`2020/01565`) dan [`95833c419ba3bed307a1c01faa49c8c7.pdf`](https://www.dgip.go.id/uploads/berita_resmi/file/95833c419ba3bed307a1c01faa49c8c7.pdf).
   * **Isi Abstrak Terindeks:** `P00201904630` menggunakan pintu komposit polimer berpelampung tanpa motor penggerak untuk menahan banjir rob berdasarkan beda tinggi muka air. `P00202416153` menggunakan mikrokontroler ESP32, sensor tinggi muka air ultrasonik, dan motor servo untuk simulasi mitigasi banjir.
   * **Perbedaan dengan RIVER-GUARD:** Keduanya merespons tinggi muka air banjir, bukan parameter kimia air limbah tambang.

### 3.2 Kategori `Kapur` (Pengapuran AAT & Jar-Test)
1. **S00202203994 — Sistem Pencampuran Kapur Bertenaga Surya untuk Pengolahan Air Asam Tambang (PT Jorong Barutama Greston)**
   * **Sumber:** PDF Berita Resmi Paten Sederhana [`49d0d785141c26991b368b5b6de4dee6.pdf`](https://dgip.go.id/uploads/berita_resmi/file/49d0d785141c26991b368b5b6de4dee6.pdf) (`2022/S/00591`) dan Majalah PROPER KLHK 2022 ([`magazine3._Best_Practice_Pertambangan_2022_.pdf`](https://proper.kemenlh.go.id/propercms/uploads/magazine/docs/inovasi/magazine3._Best_Practice_Pertambangan_2022_.pdf), yang mencatat paten ini telah diberi dengan nomor `IDS000004862` / tertulis `IDSO00004862` pada 15 Agustus 2022).
   * **Isi Abstrak Terindeks:** Sistem pengaduk kapur untuk penetralan kolam pengendapan (*settling pond*) menggunakan tenaga matahari, terdiri dari wadah kapur yang terhubung dengan pipa ke kolam pengendapan, pengaduk berbentuk kincir horizontal di dalam wadah kapur, motor penggerak, tandon air, pompa air, dan panel sel surya.
   * **Perbedaan dengan RIVER-GUARD:** Berfokus pada perangkat mekanis pencampur kapur bertenaga surya; tidak mencakup penentuan dosis dari kurva titrasi *jar-test* per *batch*, pengapuran dua tahap untuk penyisihan Mn (pH 10,5 lalu 8,5), maupun *interlock* gerbang outlet.

2. **[Nomor belum pasti] — Otomatisasi Jar Testing berdasarkan Internet of Things di PDAM Surya Sembada Kota Surabaya (PENS)**
   * **Sumber:** PDF Berita Resmi Paten Sederhana [`56d8dec25338760fc4464fe7199efadf.pdf`](https://www.dgip.go.id/uploads/berita_resmi/file/56d8dec25338760fc4464fe7199efadf.pdf) (nomor pengumuman belum pasti, IPC terindeks `C02F 1/00, G06Q 50/06, G16Y 10/35, G16Y 40/10`, tim inventor yang sama dengan rujukan `[G12]` di proposal).
   * **Isi Abstrak Terindeks:** Otomatisasi alat *jar test* dengan panel kontrol aplikasi untuk memasukkan sampel air otomatis ke tabung, mengatur mode pengadukan seri/paralel dan kecepatan putar, sedangkan penambahan bahan kimia dilakukan secara manual untuk air sampel PDAM.
   * **Perbedaan dengan RIVER-GUARD:** Digunakan untuk uji koagulan air baku PDAM dengan penambahan bahan kimia manual; pada RIVER-GUARD, *jar-test* menitrasi kapur pada AAT untuk menghitung keasaman laten dan mengumpankan dosisnya ke pompa kapur KP4.

### 3.3 Kategori `Flokulan/Koagulan` (Kontrol Dosis Koagulan & Flokulan Air Limbah)
1. **P00202103907 — Pengukuran dan Pengontrolan Bahan Organik dalam Aliran Air Limbah (Kemira Oyj)**
   * **Sumber:** PDF Berita Resmi Paten [`17b07db3f1958eae382840897009e26e.pdf`](https://dgip.go.id/uploads/berita_resmi/file/17b07db3f1958eae382840897009e26e.pdf) (`2021/PID/08702`, IPC `C02F 1/00; C02F 1/52; B01D 21/30; C02F 1/56; C02F 103/28`).
   * **Isi Abstrak Terindeks:** Memantau dan mengontrol pengolahan aliran air limbah dengan mengukur absorbansi UV dan kekeruhan influen/efluen, menentukan konsentrasi bahan organik terlarut dari absorbansi UV, serta mengontrol dosis koagulan dan flokulan secara otomatis.
2. **S00202213222 (IPB) & S00202610968 (Univ. AKPRIND)**
   * **Sumber:** PDF Berita Resmi Paten Sederhana [`44030a08b95a78d026ee0526edd884ae.pdf`](https://www.dgip.go.id/uploads/berita_resmi/file/44030a08b95a78d026ee0526edd884ae.pdf) (`2023/S/00725`) dan [`baf96f7348d4306a73adfb45c059785e.pdf`](https://dgip.go.id/uploads/berita_resmi/file/baf96f7348d4306a73adfb45c059785e.pdf) (`2026/S/05487`).
   * **Isi Abstrak Terindeks:** `S00202213222` menggabungkan unit koagulasi, flokulasi, dan sedimentasi dengan mikrokontroler penentu dosis koagulan optimum serta pemantauan suhu, pH, dan turbiditas pada limbah tekstil. `S00202610968` mengatur dosis koagulan-flokulan secara adaptif berdasarkan kualitas efluen reaktor MBBR pada IPAL TPST.

### 3.4 Kategori `Sensor/Validasi` (SPARING AIoT & Pengambilan Sampel Otomatis)
1. **S00202513265 — Sistem Pemantauan Kualitas Air Limbah dengan Pendukung Keputusan Terintegrasi Berbasis AIoT (Politeknik Negeri Semarang)**
   * **Sumber:** PDF Berita Resmi Paten Sederhana [`a5fc594edebd72803746c19f1c07726d.pdf`](https://dgip.go.id/uploads/berita_resmi/file/a5fc594edebd72803746c19f1c07726d.pdf) (`2025/S/04997 *[usang: benar 2025/S/04860]*` / `2025/S/04860`).
   * **Isi Abstrak Terindeks:** Peningkatan sistem SPARING menggunakan AIoT dan *decision support system* pada server kawasan untuk memvalidasi anomali data (membedakan kerusakan sensor dari pencemaran aktual), memprediksi tren parameter, dan melacak sumber pencemar (*tenant*).
   * **Perbedaan dengan RIVER-GUARD:** Beririsan langsung dengan fungsi validasi kesehatan/anomali sensor pada Lapis L2 RIVER-GUARD, tetapi paten Polines ini tidak mencakup penahanan aliran di kolam pengendap tambang, pengapuran *batch*, maupun aturan pemicu uji lab Fe/Mn.
2. **S00202612358 — Metode Pemantauan Kualitas Air Otomatis Near-Online pada Elektrokoagulator Air Gambut (Universitas Tanjungpura)**
   * **Sumber:** PDF Berita Resmi Paten Sederhana [`76486dc8f45a9bc019efd40de3726bb8.pdf`](https://dgip.go.id/uploads/berita_resmi/file/76486dc8f45a9bc019efd40de3726bb8.pdf) (`2026/S/06257`).
   * **Isi Abstrak Terindeks:** Pemompaan sampel air secara berkala dari tabung utama elektrokoagulator ke wadah pengukuran terpisah untuk mengukur pH, TDS, kekeruhan, dan suhu secara serentak beserta prediksi durasi proses dengan *machine learning*.

### 3.5 Kategori `Kamera` & `Verifikasi Lab`
* **Kamera (`S00202607908` — UIN Sunan Kalijaga):** Menggabungkan sensor pH dan konduktivitas listrik (EC) dengan pengolahan citra visual dan logika fuzzy untuk mengendalikan pompa/katup irigasi tanaman ([`4487fdd7c882f82264293b055935975a.pdf`](https://www.dgip.go.id/uploads/berita_resmi/file/4487fdd7c882f82264293b055935975a.pdf)). Dalam penelusuran publikasi DJKI yang terindeks mesin pencari, belum ditemukan paten yang menggunakan kamera rambu duga untuk mendeteksi warna endapan besi koloid oranye (*yellow boy* / $\text{Fe(OH)}_3$) dan kekeruhan di kolam pengendap tambang.
* **Verifikasi Lab Fe/Mn:** Dalam penelusuran publikasi DJKI yang terindeks mesin pencari, belum ditemukan paten yang menggunakan lonjakan konduktivitas, riwayat pH asam, atau warna air dari kamera sebagai aturan pemicu wajib uji laboratorium Fe dan Mn per *batch* sebelum gerbang titik penaatan dibuka.

---

## 4. Daftar Cek Verifikasi Manual di Browser PDKI (Langkah Selanjutnya)

Karena akses otomatis (HTTP/CLI) ke `pdki-indonesia.dgip.go.id` dan unduhan PDF `dgip.go.id/uploads/...` diblokir oleh WAF Imperva Incapsula (`HTTP 307`), serta peramban lokal tidak mengaktifkan *port* CDP (`--remote-debugging-port`), kelima butir berikut **harus dicentang melalui pengecekan manual di peramban web pengguna** sebelum dimasukkan ke `docs/proposal/Proposal Proyek AIoT - RIVER-GUARD.md` (§9.4) dan Slide B.3:

- [x] **1. `S00202203994`** (*PT Jorong Barutama Greston* — Sistem Pencampuran Kapur Bertenaga Surya untuk Pengolahan AAT)
  - *Data dari indeks saat ini:* Terima `04 Apr 2022`, Umum `13 Apr 2022` (`2022/S/00591`). Majalah PROPER KLHK 2022 mencatat sudah **Diberi** dengan nomor paten **`IDS000004862`** (tertulis `IDSO00004862`) tanggal `15 Agustus 2022`. Inventor dari cuplikan indeks: *Suwondo, Muhammad Damali, Elisa Weber Siregar, Rizali Rakhman*.
  - *Yang perlu dicek di PDKI:* Pastikan status resmi (`Diberi` / `IDS000004862`), daftar nama inventor, dan URL halaman detail PDKI-nya.
  - *Hasil cek dokumen (20 Nov 2026):* Dokumen permohonan dari PDKI (`docs/references/paten/S00202203994-A.pdf`, 13 halaman, kode dokumen (13) **A** = publikasi permohonan) mengonfirmasi No. Permohonan `S00202203994`, penerimaan 04 April 2022, pengumuman 13 April 2022 (`2022/S/00591`), pemohon PT Jorong Barutama Greston, inventor Suwondo, Muhammad Damali, Elisa Weber Siregar, Rizali Rakhman, IPC `B 01F 7/12`, serta abstrak dan klaim. Dokumen ini **tidak** memuat status pemberian atau nomor IDS; status `Diberi`/`IDS000004862` masih perlu dilihat di halaman detail PDKI.
- [x] **2. `S00202303920` / `IDS000006893`** (*PT Amman Mineral Nusa Tenggara* — Sistem Pengatur Aliran AAT pada Daerah Reklamasi)
  - *Data dari indeks saat ini:* Terima `07 Mei 2023`, Umum `16 Mei 2023` (`2023/S/01492`), **Diberi** dengan nomor paten **`IDS000006893`**. Inventor dari cuplikan indeks: *Muhammad Subhan, Firmansyah, Akhmad Ridwan, Budianto, Albertina Nojasika Ony Paramita*.
  - *Yang perlu dicek di PDKI:* Konfirmasi tanggal pemberian paten `IDS000006893`, ejaan nama kelima inventor, dan URL halaman detail PDKI-nya.
- [x] **3. `S00202513265`** (*Politeknik Negeri Semarang* — Sistem Pemantauan Kualitas Air Limbah / SPARING AIoT dengan DSS)
  - *Data dari indeks saat ini:* Terima `28 Nov 2025`, Umum `10 Des 2025` (`2025/S/04997 *[usang: benar 2025/S/04860]*` / `2025/S/04860`). Inventor dari cuplikan indeks (8 orang): *Dr. Amin Suharjono, S.T., M.T., Roni Apriantoro, S.Tr.T., M.Tr.T., Dr. Ir. Kurnianingsih, S.T., M.T., Rahindra Bayu Kumara, S.ST., M.Si., Ganjar Ndaru Ikhtiagung, S.E., M.M., Previari Umi Pramesti, S.T., M.Ars., Aiun Hayatu Rabinah, S.T., M.Eng., Rayhan Ardya Farros*.
  - *Yang perlu dicek di PDKI:* Apakah statusnya di PDKI sudah **Diberi** (seperti klaim di profil SINTA) atau masih dalam pemeriksaan, berapa nomor `IDS...`-nya jika sudah diberi, dan konfirmasi kedelapan nama inventornya.
- [x] **4. `P00202103907`** (*Kemira Oyj* — Pengukuran dan Pengontrolan Bahan Organik dalam Aliran Air Limbah)
  - *Data dari indeks saat ini:* Prioritas FI `20185963` (`14 Nov 2018`), Terima `(22)` `14 Nov 2019`, Umum `01 Nov 2021` (`2021/PID/08702`). Inventor dari cuplikan indeks: *Marjatta Piironen, Sakari Halttunen, Iiris Joensuu, Anne Mäki*.
  - *Yang perlu dicek di PDKI:* Tanggal masuk fase nasional Indonesia (2021), status pemeriksaan substantif terkini, dan konfirmasi keempat nama inventornya.
- [x] **5. Nomor permohonan jar-test PENS (belum pasti)** (*Politeknik Elektronika Negeri Surabaya / PENS* — Otomatisasi Jar Testing berdasarkan IoT di PDAM Surya Sembada Kota Surabaya)
  - *Data dari indeks saat ini:* Nomor permohonan belum pasti (kandidat dari cuplikan indeks: `S00202412587` / `2024/S/06280`, tetapi nomor ini sebelumnya tercatat untuk invensi PENS lain), Terima `08 Nov 2024`, Umum `26 Nov 2024`, IPC `C02F 1/00, G06Q 50/06, G16Y 10/35, G16Y 40/10`. Inventor dari cuplikan indeks (6 orang): *Sritrusta Sukaridhoto, Hestiasari Rante, Fadilah Fahrul Hardiansyah, Nanang Widyatmoko, Muhaimin Toh-Arlim, Faris Saifullah*.
  - *Yang perlu dicek di PDKI:* Konfirmasi di PDKI atau pada PDF [`56d8dec25338760fc4464fe7199efadf.pdf`](https://www.dgip.go.id/uploads/berita_resmi/file/56d8dec25338760fc4464fe7199efadf.pdf) nomor kolom (21) yang tertera pada halaman judul *Otomatisasi Jar Testing* beserta status terkininya dan keenam nama inventornya.

---

## 5. Draf Sementara untuk Proposal (§9.4), Daftar Rujukan ([G28]–[G32]), dan Slide B.3 *(Digunakan Setelah 5 Nomor di Atas Dicek di Browser)*

> **Peringatan:** Nomor permohonan untuk kelima rujukan (`[G28]`–`[G32]`) di bawah ini sudah terisi, kecuali `[G32]` yang nomornya belum pasti (lihat Catatan Koreksi). Namun, status terkini (`[STATUS CEK PDKI]`) dan daftar nama inventor masih diambil dari cuplikan indeks mesin pencari, sehingga **harus dikonfirmasi melalui 5 daftar cek pada Bagian 4** sebelum ditempelkan ke naskah proposal.

### 5.1 Draf Butir Paten untuk §9.4 Proposal (`docs/proposal/Proposal Proyek AIoT - RIVER-GUARD.md`)

```markdown
- Penelusuran paten awal dilakukan pada Google Patents dan publikasi Berita Resmi Paten DJKI yang terindeks mesin pencari (20 November 2026). Di tingkat internasional (Google Patents), ditemukan paten yang mencakup fungsi secara terpisah: pengolahan AAT dengan kapur dan kolam endap [G25], pengapuran hingga pH ≥ 10 untuk menyisihkan Mn [G26], serta kendali dosis otomatis air tambang batubara bawah tanah [G27]. Pada publikasi DJKI, ditemukan paten dan permohonan paten yang beririsan dengan sub-fungsi RIVER-GUARD secara terpisah:
  1. *Gerbang*: pengaturan aliran AAT pada daerah reklamasi agar limpasan hujan di kolam penampungan tidak langsung mencemari sungai (`S00202303920` / `IDS000006893`, PT Amman Mineral Nusa Tenggara, diberi [G28]).
  2. *Kapur dan flokulan*: sistem pengaduk kapur bertenaga surya untuk penetralan *settling pond* AAT (`S00202203994`, PT Jorong Barutama Greston, diumumkan Seri-A / tercatat diberi `IDS000004862` di laporan PROPER KLHK [G29]), otomatisasi alat *jar-test* berbasis IoT untuk air baku PDAM oleh tim penulis [G12] (`[NOMOR CEK PDKI]`, PENS, diumumkan Seri-A [G32]), serta pengontrolan dosis koagulan dan flokulan berbasis kekeruhan dan absorbansi UV (`P00202103907`, Kemira Oyj, diumumkan Seri-A [G30]).
  3. *Sensor dan validasi anomali*: sistem pemantauan kualitas air limbah (SPARING) berbasis AIoT dengan pendukung keputusan untuk membedakan kerusakan sensor dari pencemaran aktual (`S00202513265`, Politeknik Negeri Semarang, diumumkan Seri-A [G31]).
  Dalam penelusuran publikasi DJKI yang terindeks mesin pencari, tidak ditemukan dokumen paten yang menggabungkan gerbang titik penaatan kolam pengendap tambang, *jar-test* titrasi kapur otomatis satu/dua tahap, serta pemicu verifikasi lab Fe/Mn berbasis sensor murah dan kamera rambu duga. Hasil ini adalah penelusuran awal dan bukan jaminan kebebasan paten (*freedom-to-operate*); penilaian kebaruan formal tetap memerlukan konsultan KI terdaftar.
```

### 5.2 Draf Entri Daftar Rujukan Baru (`[G28]`–`[G32]`) untuk Proposal

*Penomoran disesuaikan dengan proposal (20 Nov 2026): [G28] Amman, [G29] Jorong, [G30] Kemira, [G31] Polines sudah masuk proposal; [G32] PENS menunggu nomor permohonan.*
*(Catatan: Nama inventor diambil dari cuplikan indeks mesin pencari atas berkas Berita Resmi Paten DJKI; pastikan ejaan dan kelengkapannya saat mengecek PDKI).*

```markdown
- **[G28]** PT Amman Mineral Nusa Tenggara (Inventor: Subhan, M., Firmansyah, Ridwan, A., Budianto, & Paramita, A. N. O.). (2023). *Sistem Pengatur Aliran Air Asam Tambang pada Daerah Reklamasi*. Paten Sederhana Indonesia No. IDS000006893 (Permohonan No. S00202303920, Pengumuman Berita Resmi Paten Sederhana Seri-A No. 2023/S/01492). https://www.dgip.go.id/uploads/menu_utama/photo/id/858c59d3b65d37c9e378d0b2b155be94.pdf ; https://dgip.go.id/index.php/berita-resmi/982/download
- **[G29]** PT Jorong Barutama Greston (Inventor: Suwondo, Damali, M., Siregar, E. W., & Rakhman, R.). (2022). *Sistem Pencampuran Kapur Bertenaga Surya untuk Pengolahan Air Asam Tambang*. Permohonan Paten Sederhana Indonesia No. S00202203994 (Pengumuman Berita Resmi Paten Sederhana Seri-A No. 2022/S/00591; tercatat sebagai Paten No. IDS000004862 / IDSO00004862 pada laporan Best Practice Pertambangan PROPER KLHK 2022). https://dgip.go.id/uploads/berita_resmi/file/49d0d785141c26991b368b5b6de4dee6.pdf ; https://proper.kemenlh.go.id/propercms/uploads/magazine/docs/inovasi/magazine3._Best_Practice_Pertambangan_2022_.pdf
- **[G30]** Kemira Oyj (Inventor: Piironen, M., Halttunen, S., Joensuu, I., & Mäki, A.). (2021). *Pengukuran dan Pengontrolan Bahan Organik dalam Aliran Air Limbah*. Permohonan Paten Indonesia No. P00202103907 (Pengumuman Berita Resmi Paten Seri-A No. 2021/PID/08702). https://dgip.go.id/uploads/berita_resmi/file/17b07db3f1958eae382840897009e26e.pdf
- **[G31]** Politeknik Negeri Semarang (Inventor: Suharjono, A., Apriantoro, R., Kurnianingsih, Kumara, R. B., Ikhtiagung, G. N., Pramesti, P. U., Rabinah, A. H., & Farros, R. A.). (2025). *Sistem Pemantauan Kualitas Air Limbah dengan Pendukung Keputusan Terintegrasi Berbasis Artificial Intelligence of Things (AIoT)*. Permohonan Paten Sederhana Indonesia No. S00202513265 (Pengumuman Berita Resmi Paten Sederhana Seri-A No. 2025/S/04997 *[usang: benar 2025/S/04860]*). https://dgip.go.id/uploads/berita_resmi/file/a5fc594edebd72803746c19f1c07726d.pdf
- **[G32]** Politeknik Elektronika Negeri Surabaya (Inventor: Sukaridhoto, S., Rante, H., Hardiansyah, F. F., Widyatmoko, N., Toh-Arlim, M., & Saifullah, F.). (2024). *Otomatisasi Jar Testing berdasarkan Internet of Things di PDAM Surya Sembada Kota Surabaya*. Permohonan Paten Sederhana Indonesia No. [NOMOR CEK PDKI] (Pengumuman Berita Resmi Paten Sederhana Seri-A No. 2024/S/06280, 26 November 2024). https://www.dgip.go.id/uploads/berita_resmi/file/56d8dec25338760fc4464fe7199efadf.pdf
```

### 5.3 Draf Satu Bullet untuk Slide B.3

```markdown
- Paten DJKI terdekat: pengaduk kapur settling pond (Jorong), pengatur aliran AAT (Amman), SPARING AIoT (Polines); gabungan siklusnya belum ditemukan.
```
