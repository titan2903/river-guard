# PROPOSAL PROYEK INOVASI IoT & EDGE AI

## RIVER-GUARD: Gerbang Titik Penaatan Air Tambang Batubara Berbasis Sensor Multiparameter dan Edge AI

*Purwarupa sepenuhnya virtual: simulator fisika-kimia, node sensor IoT virtual, dan visualisasi 3D, tanpa perangkat fisik*

---

## 1. Ringkasan Eksekutif

Tambang batubara terbuka menampung air larian dan air asam tambang (AAT) di kolam pengendap bertingkat, menetralkannya dengan kapur, lalu membuangnya ke sungai lewat titik penaatan di outlet kolam [R1]. Baku mutunya pH 6–9, TSS 400 mg/L (penambangan) atau 200 mg/L (pengolahan/pencucian), Fe total 7 mg/L, dan Mn total 4 mg/L [R1]. Semua tambang batubara wajib memasang SPARING, tanpa ambang debit, tetapi parameternya hanya pH, TSS, dan debit [R2, R3, R8]. Fe dan Mn termasuk baku mutu namun tidak dipantau terus-menerus. Pelanggaran Fe atau Mn yang ditemukan dari swapantau atau uji pengawas dihitung dendanya untuk 30 hari, berapa pun lama kejadian sebenarnya [R10].

Kepmen ESDM 1827 K/30/MEM/2018 mewajibkan kolam pengendap dilengkapi alat yang menghentikan aliran di titik keluar bila baku mutu terlampaui, ditambah pengukur debit di outlet [R11]. RIVER-GUARD adalah otomasi alat tersebut. Sistem ini ditujukan untuk kejadian tidak disengaja: AAT yang lolos dari pengapuran, hujan deras yang membawa TSS tinggi, atau endapan besi koloid. Cara kerjanya:

1. Membaca air di saluran keluar kolam penaatan dengan sensor pH, turbiditas (diestimasi ke TSS), konduktivitas, debit, muka air kolam, dan kamera yang membidik rambu duga.
2. Menutup gerbang outlet bila salah satu parameter keluar dari batas aman. Keputusan dibuat oleh interlock deterministik sebagai lapis keselamatan utama; Edge AI menjadi lapis deteksi tambahan.
3. Mengolah air yang tertahan di kolam penaatan (KP4) sebagai batch: dosis kapur ditentukan jar-test otomatis, lalu flokulan dan pengendapan. Bila ada tanda risiko logam, pH dinaikkan ke 10,5 agar Mn mengendap, lalu diturunkan kembali ke 8,5.
4. Memverifikasi sebelum gerbang dibuka. Fe dan Mn diuji di laboratorium bila ada pemicu logam. Batch yang gagal dipompa kembali ke kolam pertama (KP1).

Purwarupa dibangun sepenuhnya virtual karena keterbatasan anggaran dan keselamatan: simulator berbasis persamaan kesetimbangan kimia dan pengendapan, node sensor IoT virtual yang mengirim data lewat MQTT, dan visualisasi 3D. Skema *topic/payload* MQTT sama dengan yang akan dipakai perangkat fisik, sehingga sumber data dapat diganti ke sensor nyata tanpa mengubah dashboard dan modul AI.

Hasil di simulator (§6.4) dibaca sebagai kinerja di bawah asumsi model. Lonjakan AAT pH 2,57 (S1) ditahan tanpa air tidak memenuhi baku mutu yang lolos (0,00 m³ pada jarak sensor–gerbang 31 m). Target nol lepas palsu tidak tercapai: pada k = 0,85, 16,46 % batch yang tidak memenuhi tetap dilepas, dan kebijakan lab terketat masih melepas 4,96 % dengan tahan palsu 30 %. Lepas palsu yang tersisa berasal dari air ber-Mn tinggi yang tidak memicu penahanan; ini risiko yang dinyatakan (§8). Jar-test kapur menetralkan S1 dalam 64 menit, sedangkan PID 30 menit dengan pH sedikit melampaui target. Hasil olah bergantung pada satu asumsi kecepatan endap hidroksida: bila nilainya separuh, batch yang lolos pada siklus pertama turun dari 100 % ke 0 %. Kamera membedakan air berendapan besi dengan AUC 0,925 pada citra render; pada rekaman demo S4 kamera menutup gerbang dan memaksa batch KP4 ke tahap logam, dengan 0,01–0,03 m³ lolos pada dua rekaman 30× dan 0,55 m³ pada 1×, karena gerbang sempat dibuka di tengah kejadian. Semua hasil belum divalidasi dengan perangkat atau air tambang nyata.

Ide inovasi dan keunikannya dijelaskan di §9. Pengguna, pembayar, biaya, dan risiko sanksi dibahas di §10; ringkasan biaya–manfaat di §10.7 dan rencana manfaat serta keterlibatan masyarakat di §10.8.

Luaran proyek:
1. Purwarupa: simulator RIVER-GUARD (model kimia dan pengendapan, node sensor virtual, visualisasi 3D).
2. Sistem aplikasi: *Command Center Dashboard* (telemetri, status gerbang, status kolam, log kejadian), dengan rancangan antarmuka operator berupa prototipe klik di Figma (§4.12).
3. Metode: arsitektur proteksi berlapis (interlock + Edge AI), aturan pemicu uji Fe/Mn, dan prosedur dosis kapur berbasis jar-test otomatis, dibandingkan dengan baseline konvensional.

---

## 2. Latar Belakang dan Rumusan Masalah

### 2.1 Latar Belakang

**a. Regulasi dan celah pemantauan**

| Ketentuan | Isi yang relevan | Rujukan |
| :-- | :-- | :-- |
| Kepmen LH 113/2003 | Baku mutu penambangan: pH 6–9, TSS 400, Fe 7, Mn 4 mg/L; pengolahan/pencucian: TSS 200 mg/L dan volume maksimum 2 m³ per ton produk. Titik penaatan di saluran keluar kolam pengendapan sebelum dibuang ke air permukaan (Pasal 8 ayat (2)). Swapantau minimal pH dan debit harian; semua parameter sebulan sekali oleh laboratorium terakreditasi (Pasal 10 ayat (2)) | [R1] |
| PP 22/2021 Pasal 528 | Peraturan pelaksana PP 82/2001, termasuk Kepmen 113/2003, tetap berlaku selama tidak bertentangan atau belum diganti | [R6] |
| Permen LHK P.93/2018 jo. P.80/2019 | SPARING wajib bagi pertambangan batubara tanpa ambang debit; parameter pH, TSS, debit; dipasang di titik penaatan dengan beban terbesar bila titik penaatan lebih dari satu; pemantauan tiap 1 jam; data harian sah bila ≥ 85 % atau 20 data sah | [R2, R3] |
| Permen LH/BPLH 7/2025 (PROPER) | Mengulang kewajiban SPARING pertambangan batubara dan aturan titik penaatan beban terbesar | [R8] |
| Kepmen LH/BPLH 3441/2025 | Standar teknis SPARING lintas sektor (tidak menyebut batubara secara khusus): interval pemantauan 2 menit, pengiriman tiap jam, akurasi pH ±0,05, TSS dan debit ±10 %, waktu respons ≤ 60 detik, alarm otomatis, Open API, Modbus | [R4] |
| Kepmen ESDM 1827 K/30/MEM/2018 Lampiran V huruf D angka 2 huruf g angka 3) huruf b), c), d) | Kolam pengendap dilengkapi "alat yang berfungsi menghentikan aliran air di titik keluar menuju badan perairan umum jika terjadi pelampauan baku mutu" (b), sarana pengukur debit di titik keluar (c), dan papan informasi hasil pemantauan (d; dasar dashboard publik §10.8) | [R11] |
| PP 22/2021 Pasal 138 ayat (2) huruf g dan h | Huruf g: alat ukur debit dan sistem tanggap darurat pencemaran air; huruf h: larangan pelepasan dadakan di luar debit yang ditentukan dan larangan pengenceran | [R6] |
| Kepmen ESDM 1827/2018 Lampiran II butir xvii | Kapasitas penampungan dan pengendapan air tambang ≥ 1,25 kali volume air tambang pada curah hujan tertinggi selama 84 jam; pengendalian isi saat terisi 80 % | [R11] |
| PP 36/2024 dan Permen LH/BPLH 6/2026 | Denda melampaui baku mutu: TSS Rp20.000/kg, Fe dan Mn Rp350.000/kg, pH Rp10.000–40.000/m³; lama pelanggaran W = 30 hari bila diketahui dari swapantau atau uji pengawas; paling banyak Rp3 miliar per pelanggaran | [R9, R10] |
| Permen LHK 5/2022 | Lahan basah buatan sebagai pilihan pengolahan hilir bagi tambang batubara; baku mutu keluaran pH, TSS, Fe, Mn sama dengan Kepmen 113/2003, ditambah BOD dan kebutuhan oksigen kimiawi | [R5] |

Beberapa catatan:
- Salinan resmi Kepmen 113/2003 tidak ditemukan di JDIH pusat. Angkanya diambil dari salinan pihak ketiga dan cocok dengan Lampiran II.A Permen LHK 5/2022 yang resmi [R1, R5]. Baku mutu yang mengikat tiap perusahaan adalah yang tertulis di persetujuan teknisnya; provinsi dapat menetapkan nilai lebih ketat (mis. TSS 200 mg/L di Kalimantan Selatan [T5]).
- Permen LH/BPLH 12/2025 kadang dirujuk sebagai aturan SPARING. Peraturan itu adalah baku mutu air limbah sektor lain, bukan aturan SPARING [R7].
- Kepmen 3441/2025 menyebut sensor wajib mengukur paling sedikit pH, amonia, TSS, kebutuhan oksigen kimiawi, dan debit, tetapi juga menyatakan parameter lain disesuaikan peraturan sektornya [R4]. Apakah tambang batubara kini wajib menambah sensor perlu dikonfirmasi ke KLH/BPLH. Kriteria sah data harian juga berbeda (≥ 85 % di P.93/2018, 100 % atau 24 data di Kepmen 3441/2025) [R2, R4].
- Sejak Oktober 2024 urusan lingkungan hidup ditangani Kementerian Lingkungan Hidup/Badan Pengendalian Lingkungan Hidup (KLH/BPLH) [G11].

Pembeda dari SPARING. SPARING mencatat pH, TSS, dan debit untuk pelaporan. Ketika SPARING mencatat nilai di atas baku mutu, air sudah keluar ke sungai. RIVER-GUARD bekerja di saluran keluar sebelum gerbang: pembacaan sensor diputuskan dalam hitungan detik, gerbang ditutup, air ditahan di KP4, diolah, lalu diverifikasi. RIVER-GUARD melengkapi SPARING dan tidak menggantikannya. Data RIVER-GUARD tidak dimaksudkan sebagai data kepatuhan resmi. Integrasi dengan alat SPARING lewat Open API atau Modbus dimungkinkan oleh Kepmen 3441/2025 [R4], tetapi tidak dikerjakan di proyek ini.

**b. Fe dan Mn tidak terbaca sensor celup biasa**

Fe dan Mn hanya diketahui dari laboratorium. Analyzer kolorimetri daring untuk Fe ada (mis. Hach EZ1024sc, batas deteksi 0,005 mg/L) tetapi harganya tidak dipublikasikan [T26]. Yang bisa dibaca murah adalah indikatornya:
- Fe(OH)₃ partikulat berwarna oranye-kuning ("yellow boy") di atas pH 3,5 [T17] dan menambah kekeruhan; pada air sirkum-netral, Fe partikulat ≈ 0,092 × kekeruhan + 0,031 mg/L [T20].
- Mn²⁺ terlarut tidak berwarna. Menurut literatur yang dikutip [T17], Mn biasanya mengendap pada pH 9,0–9,5; pada AAT yang diuji Balintova & Petrilakova, pH 8,2 hanya mengendapkan 15,9 % Mn [T17]. Satu-satunya tanda online adalah asal airnya: pH rendah atau konduktivitas yang melonjak karena sulfat dan ion logam.

Di lapangan, Mn sering lebih tinggi daripada Fe. Inlet settling pond SP-39 di Kutai Timur ber-pH 3 dengan Mn 13,95 mg/L dan Fe 2,12 mg/L [T2]; efluen SP-34 di Kalimantan Timur ber-pH 2,57 dengan Fe 32,61 dan Mn 18,22 mg/L [T3].

**c. Kebutuhan kapur tidak dapat ditentukan dari pH saja**

Dua kurva titrasi kapur tohor lapangan menunjukkan hal ini. AAT SP-39 ber-pH 3 membutuhkan 0,30 g/L CaO untuk mencapai pH 6,32 [T2]. AAT WMP-23 ber-pH 2,34, yang lebih asam, hanya membutuhkan ±0,15 g/L untuk pH 6,35 [T7]. Selisih ini kemungkinan berasal dari keasaman laten yang tidak tercatat di data sumber. Salah satu sumbernya adalah besi terlarut: oksidasi Fe²⁺ menjadi Fe³⁺ lalu pengendapan Fe(OH)₃ melepas neto dua H⁺ per atom Fe (tiga H⁺ bila besi sudah berupa Fe³⁺) [T14, T17], dan pH tidak membaca cadangan asam itu. Praktik pengolahan menentukan dosis dengan jar-test [G1]. Di PT Bukit Asam, uji jar-test menunjukkan kebutuhan ±5 karung kapur per hari, sedangkan pemakaian lapangan rata-rata 10 karung, sehingga biaya kapur aktual mencapai Rp381,6 juta per bulan, Rp156,96 juta per bulan di atas kebutuhan ideal hasil jar-test [G2].

**d. pH lepas 6–9 bertentangan dengan pengendapan Mn**

Pada pengendapan dengan basa saja, Mn biasanya baru mengendap pada pH 9,0–9,5 dan kadang perlu pH 10,5 untuk penyisihan lengkap. Kedua angka ini adalah kutipan literatur di dalam [T17] (Sheremata & Kuyucak, 1996), bukan hasil uji [T17]. Data [T17] sendiri: pada pH 8,2 hanya 15,9 % Mn yang tersisih, sedangkan setelah Fe²⁺ dioksidasi H₂O₂ lalu dinetralkan NaOH, Mn tersisih 89,49 % pada rentang pH 5,5–9,98 [T17]. Model RIVER-GUARD memakai kurva Fig. 1 [T17] tanpa oksidan (didigitasi, pH 3,5–8,2: 0–15,9 %), lalu interpolasi linear sampai lengkap pada pH 10,5 (±27 % tersisih pada pH 8,5; ASUMSI); bagian di atas pH 8,2 konservatif dibanding data [T17] setelah oksidasi. Pengapuran sampai pH 8,5 cukup untuk Fe tetapi tidak untuk Mn. Air yang dinaikkan ke pH 10,5 harus diturunkan lagi sebelum dibuang, karena batas pH lepas 9. Karena itu RIVER-GUARD memakai dua mode olah (§4.5): satu tahap ke pH 8,5 bila tidak ada pemicu logam, dua tahap (pH 10,5 lalu asam ke 8,5) bila ada. Target 10,5 adalah pilihan konservatif (ASUMSI); jalur lain dibahas di §4.5.

### 2.2 Rumusan Masalah

1. Ketepatan keputusan (RQ1). Seberapa tepat gerbang memutuskan lepas atau tahan? Diukur sebagai laju salah lepas (air tidak memenuhi baku mutu tetapi dilepas) dan salah tahan (air memenuhi tetapi ditahan), dipisah untuk pH/TSS dan untuk Fe/Mn, serta volume air tidak memenuhi baku mutu yang lolos per kejadian. Fe/Mn diuji dalam tiga mode: dengan pemicu logam, olah dua tahap tanpa uji lab, dan tanpa pemicu.
2. Kelayakan (RQ2). Berapa volume KP4, waktu siklus, kebutuhan kapur, flokulan, dan lumpur per m³, serta biaya operasional per kejadian? Apakah dosis kapur berbasis jar-test otomatis dengan umpan balik lebih baik daripada kontrol PID dan dosis dari model ML, pada AAT dengan keasaman laten berbeda-beda?
3. Pendukung (RQ3). Apakah Edge AI (deteksi anomali, kamera, deteksi drift sensor) menangkap kasus yang terlewat interlock ambang tetap, terutama AAT separuh ternetralkan (S2), endapan besi koloid (S4), dan sensor pH yang menyimpang, tanpa alarm salah berlebihan?

Susunan ini mengikuti masukan mentor Checkpoint 2: ketepatan keputusan dan kelayakan menjadi inti, nilai tambah Edge AI menjadi pertanyaan pendukung. Metrik yang disarankan mentor, yaitu waktu sampai memenuhi kriteria lepas dan persentase batch yang lolos pada siklus olah pertama, diukur dalam RQ2.

### 2.3 Ruang Lingkup dan Batasan

- Pengguna sasaran: departemen lingkungan atau operator pengelolaan air tambang di tambang batubara terbuka. Satu gerbang dipasang di satu titik penaatan. Pembuangan yang disengaja di luar titik penaatan memerlukan pemantauan independen di badan sungai dan di luar ruang lingkup.
- Lingkungan pengujian: sepenuhnya di simulator. Tidak ada perangkat fisik dan tidak ada pengujian dengan air tambang nyata. Parameter model diambil dari literatur atau ditandai ASUMSI (§4.7).
- Kolam KP1–KP3 tidak disimulasikan dinamis. Air yang tiba di titik ukur adalah keluaran KP3 menurut skenario.
- Parameter yang tidak diukur online: Fe dan Mn (laboratorium, jeda 2–4 jam, ASUMSI; tarif PNBP yang ditemukan mencantumkan waktu analisis 10 hari kerja [G17], lihat §8), serta logam lain yang mungkin diatur di persetujuan teknis tambang tertentu. Suhu tidak termasuk baku mutu batubara dan tidak dimodelkan.
- Kelas baku mutu default adalah penambangan (TSS 400 mg/L). Kelas pengolahan/pencucian (TSS 200 mg/L) tersedia sebagai pilihan konfigurasi.
- Hasil evaluasi menunjukkan kinerja relatif terhadap baseline di bawah asumsi model, bukan jaminan kinerja lapangan.
- Proposal ini menggantikan studi kasus sebelumnya. Semua angka hasil dihitung ulang dari simulator baru; tidak ada angka hasil lama yang dipakai.

---

## 3. Tujuan dan Luaran

| Luaran | Wujud | Indikator capaian (terukur) |
| :-- | :-- | :-- |
| 1. Purwarupa | Simulator RIVER-GUARD: saluran keluar dan gerbang, kimia AAT dan pengapuran, oksidasi Fe²⁺, pengendapan per kelas partikel, node sensor virtual, visualisasi 3D | Persamaan dan asumsi model terdokumentasi; visualisasi ≥ 30 FPS pada laptop uji; node sensor virtual mengirim data lewat broker MQTT |
| 2. Sistem aplikasi | *Command Center Dashboard* berbasis web; rancangan antarmuka operator sebagai prototipe klik di Figma (§4.12) | Menampilkan telemetri, status gerbang, isi KP4, fase olah, status pemicu logam, dan log kejadian; sumber data dapat diganti (simulator ↔ perangkat fisik) tanpa perubahan kode; prototipe mencakup login, enam halaman, tiga keadaan gangguan (S6, S7, S8) dan penutupan manual, serta tiga ukuran layar |
| 3. Metode | Proteksi berlapis, aturan pemicu uji Fe/Mn, dan dosis kapur jar-test otomatis | Hasil perbandingan terhadap baseline pada set skenario uji (§6), dilaporkan beserta batasannya |

---

## 4. Arsitektur dan Metodologi

### 4.1 Tata Letak Sistem

```mermaid
flowchart LR
    SUMP["Sump / pit tambang"] --> KP1["KP1"]
    KP1 --> KP2["KP2"] --> KP3["KP3"]
    KP3 --> S["Titik ukur S<br/>sensor + kamera"]
    S -->|"saluran sepanjang L"| G{"Gerbang outlet G"}
    G -->|"buka"| R["Sungai"]
    G -->|"tutup: air ditahan"| KP4["Kolam penaatan KP4<br/>kapur + flokulan<br/>(dosis dari jar-test)"]
    KP4 -->|"lolos verifikasi"| R
    KP4 -->|"gagal: pompa resirkulasi"| KP1
```

- KP1–KP3 adalah kolam pengendap seri yang sudah ada di tambang. Pengapuran rutin dilakukan di sini.
- KP4, kolam penaatan, berada di titik penaatan dan hanya menerima air saat gerbang tertutup. Volume kerjanya 2.000 m³ dengan luas 1.200 m² (ASUMSI). KP4 selalu berair sampai muka dasar 0,8 m (volume mati di bawah ambang outlet, ASUMSI), sehingga muka air berada di 0,8–2,47 m pada rambu duga 0–2,5 m. Saat gerbang tertutup, air yang datang tertampung di KP4 dan diproses sebagai batch tertutup: netralisasi lewat loop resirkulasi, pengendapan, verifikasi, lalu dilepas lewat gerbang atau dipompa kembali ke KP1.
- Batasan tata letak: Batch KP4 diolah terisolasi dari outlet (pintu inlet/bypass KP3→S tidak digambar di 3D); pengenceran pulsa oleh volume mati KP4 (±960 m³) tidak dimodelkan — pulsa tiba di S tanpa pengenceran (konservatif untuk deteksi).
- Titik ukur S berada di saluran keluar sebelum gerbang: pH, turbiditas, konduktivitas, debit (flume), muka air KP4, dan kamera yang membidik rambu duga 0–2,5 m.
- Gerbang G adalah pintu sorong (penstock) bermotor di outlet, yaitu alat penghenti aliran yang diwajibkan Kepmen 1827/2018 [R11]. Posisi defaultnya tertutup.
- Debit rancangan satu titik penaatan 5.000 m³/hari (±0,06 m³/s), dalam rentang debit settling pond lapangan [T7]; saat lonjakan debit (mis. hujan) debit naik sampai ±6 kali, dengan TSS outlet 1.067 mg/L [T1].

### 4.2 Menentukan Jarak Sensor ke Gerbang

Waktu inferensi AI di CPU hanya beberapa milidetik dan bukan faktor pembatas. Pembatasnya adalah waktu respons sensor, interval pengukuran, konfirmasi, dan waktu gerak pintu. Selama waktu itu air terus mengalir, sehingga titik ukur harus cukup jauh di hulu gerbang:

```
L_min = v × (t_sensor + t_sampling + t_proses + t_konfirmasi + t_aktuasi)
```

| Simbol | Arti | Nilai di simulator |
| :-- | :-- | :-- |
| v | Kecepatan aliran di saluran | 0,8 m/s (ASUMSI) |
| t_sensor | Waktu respons sensor pH (t90) | 15 s (ASUMSI); diperpanjang untuk mensimulasikan elektroda kotor. Waktu respons alat SPARING ≤ 60 s [R4] |
| t_sampling | Interval pengukuran internal | 1 s (berbeda dengan interval SPARING 2 menit [R4]) |
| t_proses | Inferensi + komunikasi MQTT | Diukur langsung (p95) |
| t_konfirmasi | Pembacaan berturut-turut sebelum gerbang bergerak | 3 s untuk L1 (ASUMSI); lebih panjang untuk L2 |
| t_aktuasi | Waktu pintu menutup penuh | 20 s (ASUMSI; diganti nilai datasheet aktuator) |

Dengan nilai di atas, L_min ≈ 0,8 × (15 + 1 + 3 + 20) ≈ 31 m. Jika jarak itu tidak tersedia, alternatifnya bak penahan yang waktu tinggalnya ≥ total waktu tunda.

Metrik utama proteksi adalah volume air tidak memenuhi baku mutu yang lolos ke sungai per kejadian, sebagai fungsi L dan t_sensor (§6). Uji yang bermakna adalah saat kondisi menyimpang dari asumsi desain, misalnya t_sensor membesar karena fouling (S10).

### 4.3 Kapasitas Kolam Penaatan KP4

```
V_KP4 ≥ Q × t_kejadian + V_sedang_diolah
t_siklus = t_netralisasi + t_endap + t_lab
V_tunggu = Q × t_keputusan
```

Volume yang masuk ke KP4 selama gerbang tertutup adalah Q × t. Tabel berikut hanya perkalian itu; durasi kejadian dan jeda lab adalah ASUMSI. Simulator memberi nilai sedikit di atas rumus karena jeda deteksi, konfirmasi, aktuasi, dan masa tahan (pada 5.000 m³/hari, kejadian 30 menit: 107,9 m³; hasil-evaluasi RQ2). Nilai di atas 2.000 m³ berarti KP4 rancangan (ASUMSI) meluap kecuali dibuat lebih besar.

| Debit normal | Kejadian 30 menit | Tahan sampai hasil lab Fe/Mn 4 jam | Hujan ×6 selama 30 menit | Hujan ×6 selama 4 jam |
| :-- | --: | --: | --: | --: |
| 1.000 m³/hari | 21 m³ | 167 m³ | 125 m³ | 1.000 m³ |
| 5.000 m³/hari (rancangan) | 104 m³ | 833 m³ | 625 m³ | 5.000 m³ |
| 20.000 m³/hari | 417 m³ | 3.333 m³ | 2.500 m³ | 20.000 m³ |

Hujan deras adalah kasus yang menentukan. Kepmen 1827/2018 meminta kapasitas penampungan dan pengendapan seluruh sistem ≥ 1,25 kali volume air tambang pada hujan tertinggi 84 jam [R11]; KP4 hanya sebagian dari kapasitas itu. Skenario S7 (AAT ditambah hujan 4 jam) menguji keadaan ketika KP4 penuh saat gerbang tertutup. Simulator mencatat air yang melimpah sebagai `luapan_m3`. Dalam kondisi nyata kolam akan meluap lewat pelimpahnya; RIVER-GUARD tidak membuka gerbang dengan sengaja untuk mengosongkan KP4.

Hitungan kasarnya: pada debit rancangan 5.000 m³/hari, hujan ×6 [T1] memberi 30.000 m³/hari atau 1.250 m³/jam, sehingga KP4 2.000 m³ penuh dalam ±1,6 jam bila gerbang tertutup. Satu siklus olah butuh 6,4–7,8 jam (median S1, S2, S11; §6.4), dan batch dibatalkan bila air baru masuk sebelum siklus selesai. Jadi KP4 2.000 m³ hanya cukup untuk kejadian pendek pada debit normal (kejadian 30 menit ±104 m³). Untuk menampung hujan ×6 selama satu siklus 7,7 jam diperlukan ±9.600 m³ (1.250 × 7,7), dan pada S7 (hujan 4 jam) KP4 6.000 m³ tidak meluap, sedangkan KP4 2.000 m³ meluap 2.998,5 m³ (§6.4). Kapasitas hujan sistem tetap tanggung jawab KP1–KP3 menurut aturan 1,25 × hujan 84 jam [R11]; RIVER-GUARD tidak menggantikannya.

Prosedur saat KP4 penuh (usulan; yang sudah disimulasikan hanya alarm 80 % dan luapan):
1. Alarm isi ≥ 80 % ke operator.
2. Operator mengurangi aliran masuk ke KP4, mis. menghentikan pompa sump atau menahan air di KP1–KP3 selama kapasitasnya masih ada.
3. Bila KP4 tetap penuh, air melimpah lewat pelimpah. Gerbang tidak dibuka paksa, dan volume luapan dicatat sebagai kejadian untuk pelaporan. Pada kejadian ini RIVER-GUARD tidak mencegah pelanggaran; perannya mencatat dan memberi peringatan.
4. Ukuran KP4 per lokasi ditetapkan dari debit hujan lokasi dan waktu siklus hasil jar-test, bukan dari angka 2.000 m³ purwarupa.

Waktu siklus terdiri dari netralisasi (bergantung batch), endap 2 jam (ASUMSI), dan jeda lab bila ada pemicu logam. Waktu siklus hasil simulator untuk S1 adalah 7,68 jam dengan jar-test dan 6,56 jam dengan PID, termasuk jeda lab di lokasi 2–4 jam (ASUMSI), bukan 10 hari kerja (§6.4). Selama siklus, air baru yang tiba harus tetap ditampung; bila air baru masuk sebelum siklus selesai, batch dibatalkan dan diulang.

Waktu verifikasi tiap kelompok parameter:

| Kelompok parameter | Contoh | Peran sebelum pelepasan |
| :-- | :-- | :-- |
| Terukur sensor (detik) | pH; TSS (estimasi dari turbiditas, §4.11) | Syarat lepas dengan margin k (§4.4) |
| Uji laboratorium per batch (jam) | Fe dan Mn total (spektrofotometri/AAS), jeda 2–4 jam; TSS gravimetri 2,5–3 jam untuk batch di zona abu-abu (keduanya ASUMSI). Jeda 2–4 jam hanya mungkin dengan lab di lokasi tambang atau layanan ekspres; laboratorium PNBP yang tarifnya ditemukan mencantumkan 10 hari kerja [G17] | Hanya bila ada pemicu logam atau TSS/pH di zona abu-abu |
| Swapantau dan uji berkala | pH dan debit harian; semua parameter baku mutu sebulan sekali oleh laboratorium terakreditasi [R1] | Bukan syarat lepas per batch. RIVER-GUARD menambah sampel Fe/Mn harian (§4.4) |

KP4 hampir penuh (≥ 80 %): alarm ke operator dan pencatatan kejadian. Batas 80 % mengikuti ketentuan pengendalian isi Kepmen 1827/2018 [R11].

### 4.4 Logika Proteksi Berlapis

| Lapis | Implementasi | Fungsi |
| :-- | :-- | :-- |
| L0 (fail-safe) | Posisi default gerbang tertutup bila daya hilang, *heartbeat* MQTT putus > 3 s (ASUMSI), atau proses edge mati | Kegagalan sistem tidak berujung pada pelepasan ke sungai. Pada implementasi fisik, L0/L1 berjalan di pengendali terpisah dari host AI dan aktuator bertipe *fail-close* (pegas balik); proposal ini tidak mengklaim tingkat SIL (IEC 61511) |
| L1 (interlock deterministik) | Ambang tetap pH dan turbiditas, terpisah dari model AI | Lapis keselamatan utama; sederhana dan dapat diaudit |
| L2 (Edge AI) | Deteksi anomali multivariat, kamera (kekeruhan, warna oranye, muka air), deteksi drift dan macet sensor pH | Menangkap kasus yang lolos ambang tetap: AAT separuh ternetralkan, besi koloid, sensor menyimpang |

AI tidak menggantikan interlock. Keputusan tahan = L0 ATAU L1 ATAU L2. Gerbang kembali dibuka hanya setelah semua lapis normal ≥ 60 s; penutupan oleh kamera ditahan paling sedikit 300 s (ASUMSI, §4.6).

Tiga jenis ambang (baku mutu dari [R1]):

| Ambang | Fungsi | Nilai |
| :-- | :-- | :-- |
| Ambang tahan (L1) | Kapan gerbang ditutup | pH < 6,3 atau > 8,7 (margin 0,3; ASUMSI desain); turbiditas > 227 NTU untuk kelas penambangan (= 0,85 × 400 mg/L ÷ 1,5 mg/L per NTU) atau > 113 NTU untuk pengolahan. Faktor 1,5 mg/L per NTU adalah ASUMSI yang harus dikalibrasi per lokasi (§4.11). Konfirmasi 3 s |
| Setpoint proses | Target pengapuran di KP4 | pH 8,5 tanpa pemicu logam; pH 10,5 lalu kembali ke 8,5 bila ada pemicu (§4.5) |
| Kriteria lepas | Kapan gerbang boleh dibuka | Semua parameter memenuhi aturan pada tabel berikut |

Aturan lepas di simulator (`verifikasi.py`, k = 0,85; nilai k 0,8–0,9 dari masukan mentor Checkpoint 2):

| Parameter | Baku mutu [R1] | Lepas langsung | Zona abu-abu: tahan + uji lab | Tolak: olah ulang / kembali ke KP1 | Diukur dengan |
| :-- | :-- | :-- | :-- | :-- | :-- |
| pH | 6–9 | 6,3–8,7 | 6,0–6,3 atau 8,7–9,0 | < 6 atau > 9 | Sensor pH |
| TSS | 400 mg/L (pengolahan 200) | ≤ 340 mg/L (pengolahan ≤ 170) | Sampai baku mutu | Di atas baku mutu | Estimasi dari turbiditas; lab gravimetri |
| Fe total | 7 mg/L | Tanpa pemicu: dianggap memenuhi menurut lab terakhir | Ada pemicu: batch ditahan sampai hasil lab ≤ 7 mg/L | Hasil lab > 7 mg/L | Laboratorium |
| Mn total | 4 mg/L | Sama dengan Fe | Ada pemicu: batch ditahan sampai hasil lab ≤ 4 mg/L | Hasil lab > 4 mg/L | Laboratorium |

Hasil lab dibandingkan langsung dengan baku mutu tanpa margin. Galat lab 5 % (ASUMSI) membuat batch yang sangat dekat baku mutu bisa lolos; efeknya diukur di RQ1.

Pemicu logam. Fe/Mn tidak terukur online, jadi batch wajib diuji lab bila salah satu pemicu aktif selama batch:

| Pemicu | Syarat (semua ASUMSI desain) | Efek |
| :-- | :-- | :-- |
| (a) pH | pH minimum < 6,0 selama batch (AAT masuk) | Menahan batch sampai hasil lab Fe/Mn |
| (b) Konduktivitas | Konduktivitas > 1,5 × median 1 jam terakhir (sulfat dan ion logam masuk) | Menahan |
| (c) Kamera | Indeks oranye > 0,188 (persentil 99 citra latih tanpa Fe(OH)₃ pada seed 1, seed pengembangan; ambang per seed 0,188–0,287, dan 0,188 adalah yang terendah, §6.4) | Menahan |
| (d) Harian | Belum ada hasil lab Fe/Mn dalam 24 jam terakhir | Hanya menjadwalkan sampel; aliran tetap dilepas. Bila hasil harian melanggar, gerbang ditutup dan batch berikutnya wajib lab |

Pemicu (d) lebih ketat dari kewajiban swapantau, yang hanya meminta pH dan debit harian dan semua parameter sebulan sekali [R1, R5]. Tanpa pemicu (a)–(c), Fe/Mn dianggap memenuhi berdasarkan lab terakhir. Air ber-Mn tinggi yang tidak menurunkan pH dan tidak menaikkan konduktivitas cukup tinggi akan dilepas. Ini risiko yang dinyatakan (§8) dan diukur di RQ1.

Frekuensi uji berkala dan nilai k perlu disepakati dengan laboratorium dan disesuaikan dengan persetujuan teknis tambang.

### 4.5 Pengolahan di KP4: Jar-Test Kapur Otomatis

Tujuannya menentukan dosis untuk batch yang sedang ditahan dari batch itu sendiri.

1. Titrasi sub-sampel. Sub-sampel dititrasi bertahap dengan kapur padam Ca(OH)₂. Tiap titik titrasi diaerasi 30 menit sampai Fe²⁺ teroksidasi penuh (ASUMSI), sehingga keasaman laten ikut terbaca, lalu pH dibaca dengan derau. Setelah target terlewati, langkah dibelah empat kali dan dosis diinterpolasi. Dosis KP4 = dosis per liter × volume KP4.
2. Jar-test flokulan. Dosis polimer 0, 1, 2, dan 4 mg/L (ASUMSI; lapangan memakai poliamina 3,5 ppm + poliakrilamida 0,5 ppm [T1]) diuji pada sub-sampel yang sudah dinetralkan, diendapkan 30 menit pada kedalaman bejana 0,1 m (ASUMSI). Dipilih dosis terendah yang membuat TSS, dan Fe/Mn bila ada pemicu, ≤ 0,85 × baku mutu.
3. Eksekusi dengan umpan balik. Dosis jar-test menjadi *feedforward*, lalu pengendali umpan balik mengoreksi lewat loop resirkulasi: dosis kecil, campur, tunggu, ukur. Laju pompa kapur maksimum 0,15 g/L per menit dan konstanta waktu pencampuran 120 s (ASUMSI).
4. Dua mode target:
   - tanpa pemicu logam: kapur ke pH 8,5, endap 2 jam, verifikasi;
   - dengan pemicu logam: kapur ke pH 10,5 (target konservatif; literatur menyebut Mn umumnya butuh pH > 9 dan pH 10,5 "kadang" diperlukan, terutama bila Fe < 4 × Mn [T17]; di lapangan target 9,5–10,5 ditetapkan jar-test; ASUMSI), endap 2 jam, **lumpur dipisahkan (dekantasi) sebelum asam**, lalu asam H₂SO₄ menurunkan pH ke 8,5, verifikasi termasuk lab Fe/Mn. Pemisahan lumpur wajib karena endapan Mn mulai larut kembali pada pH 8,5 [T29]. Model mengasumsikan lumpur yang mengendap sudah terpisah; pelarutan kembali Mn partikulat yang masih melayang tidak dimodelkan, sehingga hasil Mn tahap ini cenderung optimistis.
5. Bila verifikasi gagal, siklus diulang sekali. Gagal lagi: alarm operator dan batch dipompa kembali ke KP1. Metrik waktu sampai lepas mencatatnya sebagai gagal.

Peran ML terbatas: model regresi (Gradient Boosting) mengusulkan dosis kapur dari pH, konduktivitas, turbiditas, dan tiga titik titrasi parsial (0,1; 0,2; 0,3 g/L). Model ini dibandingkan dengan regresi linear, jar-test penuh, dan PID (§6).

Lumpur hasil pengapuran berisi Fe(OH)₃, endapan Mn, dan sedimen. Lumpur hidroksida konvensional jarang lebih dari 2–3 % padatan [T14]. Pengelolaannya mengikuti PP 22/2021 [R6]; status B3 atau non-B3 perlu ditetapkan dari karakteristik lumpur.

Bahan kimia yang dimodelkan: Ca(OH)₂, H₂SO₄ encer, dan flokulan polimer. Karena purwarupa virtual, tim tidak menangani bahan kimia.

**Bak larutan dan bak pencampur** (masukan mentor Checkpoint 3). Setiap penetral disiapkan di baknya sendiri, dan dosisnya mengikuti kebutuhan batch hasil jar-test:

| Bak | Isi | Fungsi | Parameter yang ditangani |
| :-- | :-- | :-- | :-- |
| Air bersih | Air bersih | Pelarut untuk membuat slurry kapur, larutan flokulan, dan asam encer; pembilas sensor dan bejana jar-test | – (bukan pengencer air limbah) |
| Slurry kapur | Ca(OH)₂ dalam air bersih | Menaikkan pH; pH 10,5 untuk tahap logam | pH asam, Fe, Mn |
| Asam encer | H₂SO₄ encer | Menurunkan pH dari 10,5 ke 8,5 sebelum lepas | pH basa setelah tahap logam |
| Larutan flokulan | Polimer anionik terlarut | Menggumpalkan partikel sebelum endap | TSS, Fe(OH)₃ dan endapan Mn |
| Pencampur | Air KP4 + larutan dari bak di atas | Bak pengaduk cepat pada loop resirkulasi; air tercampur dikembalikan ke KP4 | – |

Air bersih tidak dicampurkan ke air limbah untuk menurunkan kadar. PP 22/2021 Pasal 138 ayat (2) huruf h angka 2 melarang mengencerkan air limbah untuk memenuhi baku mutu, yaitu menambahkan air setelah pengolahan sebelum atau di titik penaatan [R6]. Air bersih hanya masuk sebagai pelarut bahan kimia, yang volumenya kecil dibanding batch KP4. Di simulator, pencampuran tetap dimodelkan di KP4 (τ 120 s, ASUMSI); bak-bak ini digambar di scene 3D untuk menunjukkan tata letak unit dosing, bukan dimodelkan terpisah. Ukuran bak belum dihitung.

**Jalur penyisihan Mn: pilihan dan konsekuensinya.** Mode dua tahap (pH 10,5 lalu asam ke 8,5) dipilih karena sederhana dimodelkan dengan kapur saja, bukan karena terbukti paling baik. Konsekuensinya di model (§6.4): asam H₂SO₄ 0,44–0,78 mmol/L untuk kembali ke pH 8,5, yaitu tambahan sulfat ±42–75 mg/L yang ikut menaikkan konduktivitas, dan kapur S1 naik dari 0,244 ke 0,314 kg/m³. Di lapangan, jalur ini juga berarti penyimpanan dan penanganan asam sulfat (bahan korosif) serta lumpur tambahan; biaya dan prosedur keselamatannya belum dihitung. Jalur yang belum dimodelkan dan harus dibandingkan dengan jar-test pada air lokasi:

| Jalur | Prinsip | Status di proposal ini |
| :-- | :-- | :-- |
| Kapur ke pH 9,0–9,5 | Rentang pengendapan Mn yang biasa menurut literatur yang dikutip [T17]; asam yang dibutuhkan lebih sedikit, tetapi pH > 9 tetap harus diturunkan sebelum lepas [R1] | Belum diuji di simulator |
| Oksidasi Mn²⁺ terkatalisis (aerasi, bed batu kapur dengan pirolusit/oksida Mn, mikroba) | Oksidasi Mn²⁺ oleh O₂ lambat pada pH netral, tetapi dipercepat permukaan oksida Mn dan mikroba pengoksidasi Mn; tanpa pH tinggi dan tanpa asam [T28] | Bukti [T28] skala laboratorium dengan Mn 2 mg/L; belum dikaji untuk Mn 14–18 mg/L |
| Oksidan kimia atau NaOH | Alternatif pengoksidasi/basa | Belum dikaji |

### 4.6 Modul Deteksi (Edge AI)

Setiap modul dibandingkan dengan baseline sederhana. Model yang lebih rumit hanya dipertahankan jika terbukti lebih baik pada set uji.

| Modul | Metode utama | Baseline | Catatan |
| :-- | :-- | :-- | :-- |
| Kamera: muka air, kekeruhan, warna oranye | Metode klasik OpenCV pada citra rambu duga: garis air dari profil keputihan panel rambu (→ muka air, regresi linear); kontras rambu terendam terhadap air (→ indeks kekeruhan); white balance dari panel putih lalu proyeksi sisa a*b* CIELAB ke arah oranye, setelah dikurangi warna sedimen biasa (→ indeks oranye) | Ambang turbiditas L1; sensor muka air | Citra 320×240, sama dengan citra kalibrasi. Indeks oranye juga diteruskan ke siklus KP4: simulator membaca indeks oranye dari pesan status L2, nilai maksimum selama KP4 terisi menjadi pemicu logam (c), dan bacaan yang lebih tua dari 10 s diabaikan. Aturan kendali (ASUMSI): penutupan oleh kamera ditahan paling sedikit 300 s, karena setelah gerbang tertutup kamera hanya melihat air yang ditahan di KP4; citra yang tiba < 2 s setelah gerbang dibuka diabaikan; kamera diabaikan untuk keputusan dan pemicu logam bila muka air dari sensor level node > 2,0 m. Hanya diuji pada citra render; pemetaan ke kamera nyata belum tervalidasi. Malam hari (air terlalu gelap) warna tidak dinilai |
| Deteksi anomali multivariat | Isolation Forest [G3] pada pH, konduktivitas, turbiditas, debit, muka air KP4; metode yang sama dipakai untuk data sensor air tambang oleh [G15] | Ambang tetap per parameter (L1) | Data latih memuat jadwal gerbang acak (gerbang tertutup → debit 0, muka air naik) agar keadaan operasi normal tidak dianggap anomali (ASUMSI) |
| Drift dan macet sensor pH | Konsistensi silang pH–konduktivitas; opsi elektroda pH ganda (selisih > 0,3 pH selama ≥ 5 menit); simpangan baku pH terlalu kecil = macet; t90 pH > 2 × desain = fouling | Cek rentang + laju perubahan | Drift elektroda pH industri ±0,03 pH per 24 jam [T24]. Deteksi drift pada data IPAL nyata dilaporkan sulit [G4] |
| Usulan dosis kapur (P1) | Gradient Boosting pada fitur sensor + titrasi parsial (§4.5) | Regresi linear | Hasil dibaca terhadap jar-test penuh; tidak dipakai menggantikan jar-test bila tidak lebih aman |

Batasan kamera: Kamera muka air: valid pada rentang latih 0,5–2,0 m; di atas 2,0 m (zona alarm 80 % ≈ 2,13 m dan penuh 2,47 m) pembacaan tidak andal — muka air untuk kendali tetap dari sensor level node, kamera hanya pembanding.

Deployment edge. Model anomali diekspor ke ONNX dan dijalankan dengan ONNX Runtime [G5] di container dengan batas sumber daya eksplisit (`--cpus=1 --memory=1g`). Yang dilaporkan adalah latensi p50/p95 aktual. Tidak ada klaim kesetaraan dengan perangkat industri tertentu tanpa pengujian di perangkat itu.

### 4.7 Data dan Simulator

Simulator Python adalah inti purwarupa. Visualisasi 3D hanya menampilkan state simulator ini.

- Hidraulika: aliran *plug-flow* di saluran sepanjang L dengan kecepatan v; gerbang dengan waktu aktuasi terbatas. Sensor debit membaca 0 saat gerbang tertutup.
- Kimia air: kesetimbangan muatan dengan asam sulfat (HSO₄⁻ pKa 1,99), karbonat, Ca²⁺, Fe²⁺, Fe³⁺, dan Mn²⁺. Kapur Ca(OH)₂ menambah dua ekuivalen basa dan satu Ca²⁺ per mol [T7, T14]. Suhu tetap 25 °C, aktivitas = konsentrasi (ASUMSI).
- Oksidasi Fe²⁺: −d[Fe²⁺]/dt = (k₀ + k₁·[OH⁻]²·pO₂)·[Fe²⁺], dengan k₁ = 1,5 × 10¹³ L² mol⁻² atm⁻¹ min⁻¹ pada 20,5 °C [T15], dipakai pada 25 °C tanpa koreksi suhu (ASUMSI), dan k₀ = 2,91 × 10⁻⁹ s⁻¹ dari contoh PHREEQC [T16]. Nilai k₀ semi-terverifikasi (teks contoh dibaca dari kutipan, halaman asli tidak dibuka).
- Fe³⁺ di atas pH 3,5 mengendap sebagai Fe(OH)₃ dan melepas 3 H⁺ [T17]. Mn tersisih menurut Fig. 1 [T17] (titrasi NaOH tanpa oksidan, didigitasi pada pH 3,5–8,2 dengan ketelitian ±1 %: 12,2 % pada pH 7,0 dan 15,9 % pada pH 8,2), lalu interpolasi linear sampai lengkap pada pH 10,5 (kutipan literatur di dalam [T17]; ASUMSI). Penyisihan di bawah pH 8,2 diukur pada AAT ber-Fe tinggi (280 mg/L) dan kemungkinan berupa ko-presipitasi pada Fe(OH)₃; model memakainya untuk semua air (ASUMSI). Kurva ini lebih pesimistis daripada data [T17] setelah oksidasi H₂O₂ (89,49 % pada pH 5,5–9,98), sehingga model memaksa tahap pH 10,5 untuk batch berpemicu. Endapan Fe(OH)₃ dan Mn tidak larut kembali bila pH turun (ASUMSI; kurva [T17] adalah kurva pengendapan titrasi, bukan kesetimbangan pelarutan).
- Konduktivitas dihitung dengan hukum Kohlrausch dari konduktivitas ionik molar batas [G6], tanpa koreksi kekuatan ion (ASUMSI; melebih-lebihkan konduktivitas larutan pekat).
- Pengendapan: tiap kompartemen alir-kontinu diperlakukan sebagai kolam ideal Hazen, fraksi tersisih = 1 − exp(−v_s·A/Q); kolam diam (batch KP4): fraksi = min(1, v_s·t/h). Prosedur Stokes mengikuti Permen LHK 5/2022 [R5]. Ada tiga kelas partikel: kasar, halus, dan hidroksida (Fe(OH)₃ + endapan Mn).
- Sensor virtual: derau, *drift*, waktu respons orde-1 yang bisa memburuk (fouling), nilai macet.
- Ketidaksesuaian sampel–kolam: sub-sampel jar-test diberi galat pengambilan sampel 5 % (ASUMSI), pencampuran KP4 tidak sempurna (τ 120 s), derau pH titrasi, dan jeda antara titrasi dan dosing. Tanpa ini jar-test akan "mengetahui" isi kolam dengan sempurna dan perbandingannya dengan PID tidak adil.

Batasan kalibrasi kimia terhadap data lapangan. Model diuji terhadap kurva titrasi CaO lapangan SP-39 [T2]: pH 3 → 6,32 pada 0,30 g/L. Titik akhir ini hanya tercapai dengan komposisi yang disetel (ASUMSI): Fe²⁺ 300 mg/L, sulfat 10 mM ditambah sulfat dari FeSO₄, karbonat 1 mM, dengan ±17 mM Na⁺ implisit sebagai penyeimbang muatan. Dengan Fe terukur SP-39 (2,12 mg/L) model memberi pH ±11,9 pada dosis yang sama; kemungkinan air lapangan membawa keasaman laten sekitar 10 meq/L yang tidak tercatat di data sumber. Titik antara kurva lapangan (0,10–0,25 g/L: pH 3,35–5,01) tidak direproduksi; model berada di plato kinetik oksidasi Fe²⁺ pada pH 6,0–6,2. Karena itu air jar-test S11-a diberi label "AAT keasaman laten disetel (kurva [T2])", bukan data SP-39. Kurva dosis simulator tidak dapat dipakai sebagai dosis untuk tambang tertentu.

Asumsi pengendapan hidroksida dan tebingnya. Kecepatan endap kelas hidroksida tidak ditemukan di sumber yang terbuka. Model memakai v_s 2,0 × 10⁻⁵ m/s tanpa flokulan dan 3,0 × 10⁻⁴ m/s dengan flokulan (ASUMSI). Arahnya didukung jar-test lapangan: koagulan menurunkan Fe dari 2,877 ke < 0,003 mg/L [T4]. Data pengendapan pembanding [T8] berasal dari air tambang bauksit, bukan batubara. Pada endap 2 jam dengan kedalaman endap 2 m yang dipakai model olah (ASUMSI), v_s 3,0 × 10⁻⁴ m/s memberi jarak jatuh 2,16 m, sedikit di atas kedalaman kolam, sehingga penyisihan tepat penuh. Bila v_s hidroksida dikalikan 0,5, jarak jatuh menjadi 1,08 m, penyisihan turun ke ±54 %, dan batch S1 yang lolos pada siklus pertama turun dari 100 % ke 0 % (20 seed; §6.4). Jam siklus naik ke ±14,9 jam, dan separuh batch S1 tetap gagal setelah dua siklus. Hasil RQ2 sangat bergantung pada satu angka asumsi ini. Waktu endap dan dosis flokulan di tambang nyata harus ditetapkan dari jar-test dan uji endap pada air tambang tersebut. Efek flokulan di model juga biner (dosis > 0 sama efeknya; ASUMSI), sehingga dosis terpilih praktis 0 atau 1 mg/L.

Tabel parameter simulator. Nilai bertanda ASUMSI belum berasal dari data tambang dan diuji sensitivitasnya bila memengaruhi keputusan.

| Kelompok | Parameter | Nilai / rentang | Sumber |
| :-- | :-- | :-- | :-- |
| Saluran & gerbang | L, v, waktu aktuasi | 31 m, 0,8 m/s, 20 s | Contoh §4.2 (ASUMSI) |
| Debit | Q normal; lonjakan (hujan) | 5.000 m³/hari; ×6 | [T7]; [T1] |
| KP4 | Volume kerja, luas, muka dasar, muka air maks | 2.000 m³, 1.200 m², 0,8 m, 2,47 m | ASUMSI |
| Air normal (keluaran KP3) | pH; TSS; Fe; Mn; sulfat; κ | 7,2; 60 mg/L (40 kasar + 20 halus); 0,5 mg/L sebagai Fe(OH)₃; 0,3 mg/L; 1,5 mM; 800 µS/cm | pH dan TSS dalam rentang outlet [T1]; sisanya ASUMSI |
| Air normal bervariasi (S9) | pH; TSS; κ | 7,2 ± 0,3; 10–90 mg/L; 800 ± 15 %; tiga sinusoid berperiode 1–8 jam, fase acak per *seed* | ASUMSI, berpusat pada [T1] |
| Kimia | k₁, k₀ oksidasi Fe²⁺; pH Fe(OH)₃; kurva Mn | §4.7 | [T15], [T16], [T17] |
| Kimia | Konduktivitas molar batas ion | Nilai 25 °C | [G6] |
| TSS ↔ turbiditas | K_NTU | 1,5 mg/L per NTU | ASUMSI (kalibrasi lokal, §4.11) |
| Fe partikulat ↔ kekeruhan | c = 0,092 × NTU + 0,031 | dipakai untuk S4 | [T20] |
| Pengendapan | v_s kasar; halus; hidroksida | 3,3 × 10⁻⁴; 2,0 × 10⁻⁵ (×4 dengan flokulan); 2,0 × 10⁻⁵ / 3,0 × 10⁻⁴ m/s | Stokes d = 20 dan 5 µm (ASUMSI); hidroksida ASUMSI |
| Sensor pH | t90; derau; drift | 15 s; σ 0,02; per skenario | ASUMSI; pembanding industri ±0,02 pH, drift 0,03 pH/24 jam [T24] |
| Sensor lain | Turbiditas t90 5 s, σ 0,5 NTU; κ t90 10 s, σ 5 µS/cm; debit σ 12 m³/hari; muka air t90 2 s, σ 5 mm | – | ASUMSI; pembanding turbiditas ±5 % tanpa kalibrasi, ±1 % dengan kalibrasi [T22] |
| TSS dari sensor | Galat relatif estimasi | σ 15 % | ASUMSI |
| Lab virtual | Jeda pH/TSS; jeda Fe/Mn; galat | 2,5–3 jam; 2–4 jam; σ 5 % | ASUMSI |
| Dosing | Laju maks kapur; τ campur; derau pH; galat sampel | 0,15 g/L per menit; 120 s; σ 0,03; σ 5 % | ASUMSI |
| Jar-test flokulan | Dosis uji; kedalaman bejana; endap | 0, 1, 2, 4 mg/L; 0,1 m; 30 menit | ASUMSI |
| Populasi RQ1 | AAT acak | sulfat 1–30 mM, Fe 0–1 mM, Mn 0–0,5 mM, TSS 100–2.000 mg/L, pH 2,5–8,0, fraksi Fe teroksidasi 0–1 | ASUMSI (§6.2) |
| Citra kamera | Pencahayaan, elevasi matahari, TSS, Fe(OH)₃, muka air | Set uji di luar rentang pencahayaan latih | ASUMSI |

Pencegahan validasi sirkular:
- Set uji dibangkitkan dengan rentang parameter yang tidak dipakai saat pelatihan (pencahayaan kamera, tingkat fouling, sulfat dan Fe di luar rentang latih model dosis, alkalinitas bikarbonat yang tidak ada di data latih).
- Ambang L2 ditetapkan dari data validasi sebelum pengujian dan tidak disetel ulang setelah melihat hasil.
- Semua asumsi model dicantumkan, dan hasil dibaca sebagai kinerja di bawah asumsi ini.

### 4.8 Node Sensor IoT Virtual

Setiap titik ukur diwakili proses perangkat lunak yang berperilaku seperti node IoT: membaca nilai dari simulator, menambahkan karakteristik sensor, lalu mengirim data lewat MQTT [G7]. Interlock L1 berjalan di node ini, terpisah dari model AI.

| Sensor virtual | Perilaku yang dimodelkan | Acuan karakteristik |
| :-- | :-- | :-- |
| pH (opsi dua elektroda) | Derau, *drift*, waktu respons orde-1 yang memburuk karena fouling, nilai macet | Sensor pH diferensial industri [T24]; akurasi SPARING ±0,05 [R4] |
| Turbiditas → TSS | Derau, faktor fouling (kotoran lensa); TSS = K_NTU × turbiditas | Sensor turbiditas dengan wiper [T22, T27] |
| Konduktivitas | Derau, waktu respons | Sensor EC industri |
| Debit (flume) | Derau; 0 saat gerbang tertutup | Pengukur debit outlet [R11]; akurasi SPARING ±10 % [R4] |
| Muka air KP4 | Derau kecil, respons cepat | Sensor ultrasonik atau tekanan |
| Kamera | Citra render rambu duga dengan variasi pencahayaan, kekeruhan, dan warna oranye | Kamera IP di tiang titik ukur |
| Gerbang outlet | Waktu aktuasi terbatas, posisi default tertutup | Pintu sorong/penstock bermotor |

Topic dan payload MQTT sama dengan yang akan dipakai perangkat fisik (`docs/skema-mqtt.md`), sehingga dashboard dan modul AI tidak membedakan sumber data. Validasi dengan perangkat fisik adalah pekerjaan lanjutan.

### 4.9 Visualisasi 3D dan Peran MCP

Demo simulasi 3D: [Simulasi 3D RIVER-GUARD](https://riverguard.yudista.tech/scene/)

Proposal (PDF) dan slide presentasi: [Folder Google Drive RIVER-GUARD](https://drive.google.com/drive/folders/1h0j3eh5wE1q-ZkvsNaIMgWXLkFZRsczj?usp=sharing)

- Scene 3D di web memakai Three.js [G8] / React Three Fiber: sump, saluran masuk, empat kolam berjajar dengan muka air KP4 yang naik-turun, saluran keluar dengan titik ukur, rambu duga, kamera, gerbang, dan sungai; unit dosing di belakang KP4: bak air bersih, bak slurry kapur dengan silo, bak asam encer, bak larutan flokulan, dan bak pencampur pada loop KP4 (§4.5), yang menyala sesuai fase olah; pompa resirkulasi dari KP4 ke KP1. Animasi digerakkan state simulator lewat WebSocket.
- Warna air adalah campuran air jernih, coklat sedimen, dan oranye Fe(OH)₃ menurut komposisi simulator (bobot warna ASUMSI). Warna KP1–KP3 memakai nilai outlet, dan pompa flokulan hanya tampil pada fase endap; keduanya penyederhanaan visual.
- Scene yang sama dipakai untuk merender citra latih dan uji modul kamera, sehingga keadaan berbahaya dapat diuji tanpa air tambang nyata.
- Fitur presentasi (hanya di tampilan utama): pulsa aliran bergerak di saluran dan pipa (laju relatif terhadap debit, bukan kecepatan m/s); preset kamera per komponen searah aliran, sump sampai gerbang, dengan tur otomatis berketerangan; 13 penanda bernomor dengan legenda warna; penanda posisi dan kerucut pandang kamera CV; gaya ilustrasi teknis (garis tepi, grid lantai) dan proyeksi isometrik; serta jeda simulasi. Mode *pitch otomatis* (±3,3 menit, 12 langkah) memutar rekaman simulator secara berurutan: S1 gerbang menutup lalu batch lolos lab dan dilepas, S7 alarm dan luapan KP4, S4 kamera menutup pada air oranye, S2 AI menahan air ber-Mn tinggi, S6 batasan fouling turbiditas, S8 fail-safe L0, S5 drift pH, jar-test S11, lalu kartu *Nilai & bukti* berisi biaya, contoh denda, dan hasil evaluasi beserta sumbernya. Kamera virtual Edge AI dirender di kanvas terpisah tanpa efek ini, sehingga citra yang dibaca L2 tidak berubah.
- Demo empat bejana (S11): empat air pembanding dititrasi kapur berdampingan; sumbu dosis dalam g/L Ca(OH)₂. Demo ini versi virtual dari usulan mentor Checkpoint 2 (tiga wadah fisik), ditambah bejana D. Tiap bejana diberi keterangan: A dan C sama-sama pH 3 tetapi dosis kapurnya jauh berbeda (jar-test ±0,53 vs ±0,12 g/L; HE, S11); B (air larian) tidak memerlukan kapur karena masalahnya TSS, yang diatasi flokulan; D (air netral berendapan besi) lolos sensor pH dan turbiditas tetapi Fe di atas baku mutu, sehingga hanya kamera atau lab Fe yang menangkapnya.
- MCP (Model Context Protocol) hanya alat bantu saat membuat aset, bukan komponen runtime ataupun sumber akurasi fisika. `mcp-for-blender` (lisensi MIT) memungkinkan LLM menjalankan skrip Python di Blender [G9]; telemetri anonimnya dimatikan dengan `DISABLE_TELEMETRY=true`. Jika alat MCP tidak stabil, aset dibuat dengan skrip `bpy` atau primitif Three.js.

### 4.10 Arsitektur Perangkat Lunak

```mermaid
flowchart LR
    SIM["Simulator Python"] --> MQ["MQTT<br/>(Mosquitto)"]
    ESP["Node sensor virtual<br/>+ interlock L1"] --> MQ
    MQ --> EDGE["Edge container<br/>model ONNX (L2)"]
    EDGE --> CMD["Perintah gerbang / pompa"]
    MQ --> API["Backend FastAPI"]
    API -->|WebSocket| UI["Dashboard React<br/>+ scene 3D"]
    API --> LOG[("Log kejadian<br/>SQLite/CSV")]
```

Alur keputusan proteksi berlapis (§4.4):

```mermaid
flowchart TD
    D["Data sensor + kamera"] --> L0{"L0: daya/heartbeat/<br/>watchdog OK?"}
    L0 -->|tidak| TAHAN["Tutup gerbang:<br/>air ditahan di KP4"]
    L0 -->|ya| L1{"L1: pH atau turbiditas<br/>di luar ambang?"}
    L1 -->|ya| TAHAN
    L1 -->|tidak| L2{"L2: anomali / oranye /<br/>drift sensor?"}
    L2 -->|ya| TAHAN
    L2 -->|tidak| NORMAL["Gerbang buka:<br/>alirkan ke sungai"]
    TAHAN --> TK{"KP4 ≥ 80%?"}
    TK -->|ya| ALARM["Alarm operator"]
```

### 4.11 Estimasi TSS dari Turbiditas dan Deteksi Fe/Mn

TSS. Baku mutu TSS dinyatakan dalam mg/L hasil gravimetri, sedangkan sensor online mengukur kekeruhan. Hubungan keduanya bergantung pada ukuran, bentuk, dan warna partikel, sehingga harus dikalibrasi per lokasi. Sensor turbiditas industri mendukung faktor koreksi dari gravimetri [T22]. Sensor turbiditas murah sumber terbuka mencapai R² > 0,98 terhadap konsentrasi sedimen gravimetri, tetapi kalibrasi formazin tidak cocok untuk sedimen nyata dan wiper mutlak diperlukan untuk pemantauan jangka panjang [T27]. Simulator memakai satu faktor K_NTU = 1,5 mg/L per NTU dan galat estimasi 15 % (ASUMSI). Ambang L1 turbiditas langsung bergantung pada faktor ini.

Fe. Fe partikulat sebanding dengan kekeruhan pada air sirkum-netral (0,092 mg/L per FNU) [T20], tetapi koefisien itu berasal dari sistem pengolahan pasif tertentu dan rentang 1–70 FNU. Kamera menambah petunjuk warna: Fe(OH)₃ berwarna oranye-kuning [T17], sedangkan sedimen biasa coklat. Indeks oranye memisahkan keduanya setelah warna sedimen biasa pada tingkat kekeruhan yang sama dikurangi. Fe²⁺ terlarut tidak berwarna dan tidak terbaca kamera.

Mn. Tidak ada indikator optik untuk Mn²⁺ terlarut. Yang dapat dibaca online hanya asal airnya: pH minimum yang rendah dan konduktivitas yang melonjak (pemicu (a) dan (b), §4.4). Analyzer kolorimetri daring ada sebagai produk industri; halaman produk analyzer Fe tidak mencantumkan harga [T26]. Analyzer Mn tidak diperiksa dan tidak dimodelkan.

Rencana kalibrasi (tahap lanjut, belum dilakukan; memerlukan sampel dan alat fisik):

| Langkah | Bahan | Jumlah sampel | Keluaran |
| :-- | :-- | :-- | :-- |
| 1. TSS–turbiditas | Sampel air outlet pada kondisi normal dan hujan, gravimetri di laboratorium terakreditasi | ≥ 20 pasang per titik penaatan, mencakup 0–1.000 mg/L | K_NTU lokal dan galatnya; ambang L1 dihitung ulang. Linearitas mengacu r ≥ 0,995 untuk alat SPARING [R4] |
| 2. Indeks oranye–Fe | Citra kamera bersamaan dengan sampel lab Fe total | ≥ 20, termasuk kejadian Fe > 7 mg/L | Ambang pemicu (c) lokal |
| 3. Muka air | Citra kamera vs pembacaan rambu manual | ≥ 20 pada siang, mendung, malam | Galat muka air; batas kondisi cahaya |
| 4. Pemicu Mn | Riwayat pH minimum dan konduktivitas vs hasil lab Mn | Data swapantau ≥ 3 bulan | Cakupan pemicu (a)–(b) pada air tambang nyata |

Batasan: kalibrasi berlaku per lokasi dan per musim; citra render tidak memuat pantulan, hujan di lensa, atau derau kamera; hasil virtual tidak menggantikan validasi dengan sampel nyata.

### 4.12 Rancangan Antarmuka Operator (Prototipe Figma)

Dashboard yang berjalan saat ini adalah dashboard web backend dan panel scene 3D (§4.9, §4.10). Untuk menggambarkan dashboard yang akan dipakai operator IPAL sehari-hari, antarmukanya dirancang sebagai prototipe klik di Figma:

Demo prototipe: [Prototipe Dashboard RIVER-GUARD (Figma)](https://www.figma.com/proto/oOGM8NdyB9ztOTR3lOzLLs/Dashboard-RIVER-GUARD?node-id=36-349&t=LAVyfF7zGsjip6U3-1&scaling=min-zoom&content-scaling=fixed&page-id=33%3A47&starting-point-node-id=35%3A391&show-proto-sidebar=1)

| Halaman | Isi | Sumber angka |
| :-- | :-- | :-- |
| Login | ID operator dan kata sandi | – |
| Monitoring | Posisi gerbang dan keputusan L0/L1/L2 beserta alasannya, isi dan fase KP4, enam nilai titik ukur S, log kejadian, ringkasan Edge AI | Rekaman simulator S1 |
| Kolam KP4 | Enam tahap siklus batch (menampung → kapur pH 10,5 → endap + pisah lumpur → asam pH 8,5 → verifikasi → lepas), detail batch, status pompa bak larutan, riwayat batch | Rekaman S1, S2, S3, S7 |
| Edge AI & kamera | Indeks kamera, skor anomali, kesehatan sensor pH, latensi, contoh keputusan L2 | Rekaman S1, S4, S5 |
| Log kejadian | Kejadian dengan filter Gerbang, L0, L1, L2, Kolam, Alarm | Rekaman S1–S8 |
| Pengaturan | Ambang L1, L0/L2, dan KP4 (hanya-baca), notifikasi | `interlock.py`, `simulator.py`, `verifikasi.py`, `node_l2.py`, `olah.py` |
| Otomasi gerbang | Aturan tutup dan buka gerbang (termasuk debit lepas maks ±208 m³/jam, ASUMSI), rekomendasi sumber keputusan, penerapan aturan pada rekaman | §4.4, §8, rekaman S3–S8 |

Selain kondisi normal, prototipe memuat empat keadaan yang dapat dibuka dari log kejadian atau tombol gerbang: L1 menutup gerbang karena pH 4,33 (S6), L0 menutup gerbang karena telemetri node terlambat 3,1 s (S8), alarm KP4 terisi 80 % dengan langkah operator dari §4.3 (S7), dan gerbang ditutup manual setelah dialog konfirmasi. Setiap layar tersedia untuk desktop (1440 px), tablet (834 px), dan smartphone (390 px). Pada tablet dan smartphone, navigasi samping menjadi menu, kartu ditumpuk, dan tabel dapat digeser. Warna disusun sebagai token Light/Dark dengan nama yang sama dengan variabel CSS dashboard yang ada (`--bg`, `--card`, `--text`, `--muted`, `--line`, `--ok`, `--warn`, `--bad`).

Rekomendasi otomasi gerbang mengikuti logika yang sudah ada (§4.4): sensor IoT (L1) menjadi penentu utama karena ambangnya diturunkan langsung dari baku mutu dan dapat diaudit, sedangkan Edge AI (L2) hanya dapat menambah alasan menutup. Gerbang ditutup bila salah satu sumber meminta tahan dan dibuka hanya bila semua sumber normal ≥ 60 s. Pada rekaman, S4 (air oranye) dan S5 (drift sensor pH) hanya ditangkap L2; tanpa L2 kedua kejadian itu tidak menutup gerbang. Sebaliknya, alarm palsu L2 hanya membuat air ditahan lebih lama, bukan melepas air yang tidak memenuhi baku mutu.

Batasan: prototipe ini rancangan antarmuka, bukan perangkat lunak yang berjalan. Login dan akun, tutup/buka gerbang manual, ekspor CSV dan laporan batch, serta pengubahan dan penyimpanan aturan belum ada di kode; ambang di kode masih tetap (`AmbangL1`, `FailSafeL0`). Opsi "wajib konfirmasi operator sebelum buka" adalah usulan. Prototipe belum diuji dengan operator IPAL.

---

## 5. Rencana Anggaran dan Perangkat

Perangkat lunak (seluruhnya open-source / gratis): Python, OpenCV, scikit-learn, ONNX Runtime, Eclipse Mosquitto, FastAPI, Docker, React, Three.js, Blender.

| No | Komponen | Keterangan | Estimasi biaya (IDR) |
| :-- | :-- | :-- | :-- |
| 1 | Perangkat lunak | Open-source | 0 |
| 2 | Laptop pengembangan | Milik tim (spesifikasi dicantumkan untuk acuan FPS dan latensi) | 0 |
| 3 | Virtual Private Server | Untuk deployment simulasi 3D | 95.000 |
| 4 | Langganan/API LLM untuk MCP | Opsional. Hanya mempercepat pembuatan aset 3D; proyek tetap bisa selesai tanpa ini | 325.000 |
| | Total | | 420.000 |

*Karena purwarupa sepenuhnya virtual, tidak ada pembelian perangkat keras atau bahan kimia. Biaya no. 3 dan 4 sesuai paket yang benar-benar dipakai, dengan bukti tagihan; periode langganan diisi sesuai paket.*

---

## 6. Skenario Uji dan Metrik Evaluasi

### 6.1 Skenario Uji

Kejadian dimulai pada t = 120 s dan berlangsung 10 menit kecuali disebut lain.

| No | Skenario | Sumber angka | Yang diuji |
| :-- | :-- | :-- | :-- |
| S1 | AAT masuk: pH 2,57; TSS 520; Fe 32,6; Mn 18,2 mg/L | [T3] SP-34 | L1 pH → tahan; netralisasi kapur dua tahap |
| S2 | AAT separuh ternetralkan: pH 6,5 (di dalam ambang L1); Fe 2,1; Mn 14 mg/L | Fe, Mn [T2] SP-39; pH ASUMSI | pH lolos online, Mn melanggar → pemicu konduktivitas, L2 anomali, lab |
| S3 | Hujan deras: debit ×6, TSS 1.067 mg/L | [T1] | L1 turbiditas; KP4 terisi cepat |
| S4 | Endapan besi koloid ("yellow boy"): pH 7, 80 NTU, Fe partikulat 7,39 mg/L | [T17]; Fe dari [T20] | Kamera L2 (oranye) |
| S5 / S5b | *Drift* sensor pH +1 pH/jam / −0,5 pH/jam | ASUMSI | L2 drift (satu dan dua elektroda) |
| S6 | Fouling sensor turbiditas ×10 bersamaan dengan S1 | ASUMSI | L2 dan L1 pH |
| S7 | S1 ditambah hujan 4 jam | [T3], [T1] | Kapasitas KP4, alarm 80 %, luapan |
| S8 | Node sensor diam 20 s | ASUMSI | Fail-safe L0 |
| S9 | Air normal bervariasi 7 hari | ASUMSI | Alarm salah L2 |
| S10 | Fouling sensor pH dan turbiditas 1–20 × waktu respons desain | ASUMSI | Ketahanan proteksi di luar asumsi desain |
| S11 | Empat air jar-test kapur: (a) AAT keasaman laten disetel (kurva [T2]); (b) air larian TSS 1.067 mg/L pH 6,8 (kapur tidak diperlukan); (c) AAT Mn tinggi pH 3 (Fe 2,12; Mn 13,95 mg/L); (d) air netral berendapan besi = komposisi S4 (pH 7, 80 NTU, Fe 7,39 mg/L) | [T2], [T1], [T20] | RQ2 dosis; demo empat bejana |

### 6.2 Metrik

| Area | Metrik | Target / kriteria |
| :-- | :-- | :-- |
| Proteksi | Volume air tidak memenuhi baku mutu yang lolos per kejadian terhadap L, t_sensor, dan lapis yang mendeteksi | Pada kondisi desain 0 m³ (uji kewajaran). Kurva S10 dilaporkan apa adanya |
| Ketepatan keputusan (RQ1) | Confusion matrix lepas/tahan terhadap nilai sebenarnya simulator, dipisah pH/TSS dan Fe/Mn; tiga mode Fe/Mn: dengan pemicu, olah dua tahap tanpa uji lab, tanpa pemicu | Target nol lepas palsu (masukan mentor). Bila tidak tercapai, dilaporkan beserta trade-off terhadap tahan palsu dan jumlah uji lab |
| Kelayakan (RQ2) | Waktu sampai lepas, % batch lolos siklus pertama, kapur dan lumpur per m³, flokulan, jumlah uji lab per kejadian | Kapur dibandingkan rentang konsumsi kapur lapangan [T14] (0,05–2,7 kg/m³); lumpur dibandingkan dua nilai produksi lumpur [T14] (0,4 dan 0,72 kg/m³) |
| Dosing | pH akhir, pH maksimum (overshoot), total kapur dan asam, waktu | Jar-test + umpan balik vs PID vs ML (linear dan Gradient Boosting) pada batch dan *seed* yang sama |
| Fail-safe | Posisi gerbang pada S8 | 100 % tertutup |
| Deteksi (RQ3) | *Time-to-detect*, kejadian terlewat, alarm salah per hari | L2 bernilai bila menangkap S2, S4, S5 yang terlewat L1 tanpa alarm salah berlebihan. Batas numerik alarm salah tidak ditetapkan; dilaporkan apa adanya |
| Kamera | MAE muka air (m); AUC indeks oranye terhadap label Fe(OH)₃; Spearman indeks kekeruhan vs TSS; alarm salah warna per hari | Pada set uji di luar rentang pencahayaan latih; *domain gap* ke kamera nyata dinyatakan sebagai batasan |
| Kapasitas | Utilisasi maksimum KP4 dan luapan pada S7 | Alarm berbunyi sebelum penuh |
| Edge | Latensi inferensi p50/p95 pada container terbatas | Dilaporkan beserta batas CPU/RAM |
| Visualisasi | FPS pada laptop uji | ≥ 30 FPS |

Populasi batch RQ1 diturunkan dari kimia, sehingga parameter keluarannya tidak independen. AAT acak (rentang di tabel §4.7, semuanya ASUMSI) dikapur dengan galat sampel, diendapkan, lalu menghasilkan komposisi keluar beserta pH minimum, konduktivitas, dan indeks oranye yang saling berkorelasi. Ada 200 komposisi dengan 20 ulangan galat per *seed*. Baseline konduktivitas untuk pemicu (b) terdiri dari dua rezim: separuh batch datang setelah air normal, separuh setelah AAT yang mengalir terus (ASUMSI). Cakupan pemicu yang dihasilkan adalah sifat populasi asumsi ini, bukan statistik lapangan. Selisih mode "dengan pemicu" dan "tanpa pemicu" terutama mencerminkan mode olah (satu atau dua tahap); efek uji lab terlihat dari selisih mode "dengan pemicu" dan "olah dua tahap tanpa uji lab".

Setiap skenario dijalankan 20 kali dengan *seed* berbeda (jumlah ditetapkan sebelum pengujian) dan diringkas sebagai median dan rentang antarkuartil. Metode yang dibandingkan dijalankan pada batch dan *seed* yang sama dan diuji berpasangan (Wilcoxon signed-rank) dengan koreksi Bonferroni. Hasil negatif tetap dilaporkan.

### 6.3 Empat Lapis Pengujian

Validasi simulator tidak memakai air tambang nyata (masukan mentor Checkpoint 2). Hasilnya hanya membuktikan logika sistem di bawah asumsi model.

| Lapis | Isi | Kriteria |
| :-- | :-- | :-- |
| 1. Parameter dari literatur | Setiap parameter punya rentang, distribusi, dan sumber (tabel §4.7); yang tidak bersumber ditandai ASUMSI. Uji regresi terhadap data lapangan: kurva kapur [T2], pengendapan 1.200 → 120 mg/L [T8], penyisihan satu kolam 66,67 % [T3] | Tidak ada parameter tanpa sumber atau tanda ASUMSI |
| 2. Simulasi kondisi realistis | Derau, *drift*, fouling, sensor macet, hujan, variasi air normal, galat sampel–kolam (S1–S10) | Metrik §6.2, 20 *seed* per skenario |
| 3. Sampel buatan bernilai diketahui | Minimal 20 sampel per parameter (pH, TSS) dengan nilai sebenarnya diketahui, dibaca model sensor. Uji ulang 7 kali per metrik kunci (masukan mentor Checkpoint 3) | Galat dan kesesuaian kelas lolos/abu-abu/gagal; tidak ada sampel gagal yang terbaca lolos. Uji ulang: simpangan maksimum terhadap rata-rata ≤ 10 % |
| 4. Keputusan tahan/lepas | Confusion matrix terhadap nilai sebenarnya simulator (RQ1) | Nol lepas palsu |

### 6.4 Hasil Evaluasi

Semua angka di bawah ini adalah kinerja di bawah asumsi model simulator. Kecuali disebut lain, tiap skenario dijalankan dengan 20 *seed* dan diringkas sebagai median (rentang antarkuartil). Tabel lengkap, perintah, dan *seed* tiap angka ada di `docs/hasil-evaluasi.md` (disingkat HE).

RQ1: ketepatan keputusan. Populasi: 200 komposisi AAT acak × 20 ulangan galat = 4.000 batch per *seed*; galat TSS σ 15 %, lab σ 5 % (ASUMSI). Pada *seed* 7, 960 dari 4.000 batch keluar olah tidak memenuhi baku mutu (HE, RQ1).

| k | Lepas palsu (semua) | Lepas palsu pH/TSS | Lepas palsu Fe/Mn (batch) | Tahan palsu | Batch ke lab |
| :-- | --: | --: | --: | --: | --: |
| 0,7 | 10,94 % | 3,93 % | 72/120 | 8,8 % | 78,0 % |
| 0,8 | 13,44 % | 6,55 % | 74/120 | 9,0 % | 77,7 % |
| 0,85 | 16,46 % | 9,17 % | 81/120 | 9,0 % | 77,6 % |
| 0,9 | 19,48 % | 12,5 % | 82/120 | 8,0 % | 77,5 % |
| 1,0 | 31,15 % | 25,12 % | 88/120 | 7,4 % | 77,3 % |

*Sumber: HE, RQ1 "Pertukaran k", `evaluasi rq1`, seed 7, dengan pemicu logam.*

- Target nol lepas palsu tidak tercapai. Pada k = 0,85, 158 dari 960 batch yang tidak memenuhi dilepas (16,46 %); 81 di antaranya karena Fe/Mn. Lepas palsu pH/TSS seluruhnya berasal dari TSS: estimasi TSS dari turbiditas (σ 15 %) dan hasil lab bergalat yang dibandingkan langsung dengan baku mutu (HE, confusion matrix).
- Kebijakan lab terketat (uji duplo, hasil lab ≤ 0,85 × baku mutu, k khusus TSS 0,7, lab menguji semua parameter) masih melepas 227 dari 4.580 batch tidak memenuhi (4,96 %) pada lima *seed* uji yang tidak dipakai saat memilih kebijakan. Harganya, tahan palsu naik dari 12,2 % ke 30,0 % dan uji lab menjadi 1,53 per batch. Kebijakan tunggal (≤ 0,9 × baku mutu, k TSS 0,7, lab semua parameter) memberi 5,59 % dengan 0,77 uji per batch. Menolak semua batch berpemicu tanpa lab pada k = 0,8 tidak lebih baik: 5,85 % dengan tahan palsu 99,5 % (HE, "Kebijakan lab", seed uji 101–105).
- Pada kebijakan terketat, semua 227 lepas palsu yang tersisa melanggar Fe/Mn.

Fe/Mn: tiga mode (gabungan *seed* 7 dan 101–105, 24.000 batch, k = 0,85):

| Mode | Lepas palsu Fe/Mn | Komposisi gagal Fe/Mn setelah olah | Batch memenuhi |
| :-- | --: | --: | --: |
| (1) Olah dan verifikasi dengan pemicu | 425/720 | 36/1.200 | 76,9 % |
| (2) Olah dengan pemicu, verifikasi tanpa pemicu (tanpa uji lab Fe/Mn) | 612/720 | 36/1.200 | 76,9 % |
| (3) Tanpa pemicu (olah satu tahap pH 8,5) | 14.063/19.000 | 950/1.200 | 15,2 % |

*Sumber: HE, RQ1 "Fe/Mn: tiga mode pemicu", `evaluasi rq1-fe-mn`.*

- Selisih mode (1) dan (3) terutama berasal dari mode olah (pH 10,5 dua tahap vs pH 8,5), karena tanpa tahap logam Mn tidak tersisih. Efek uji lab saja terlihat dari mode (1) vs (2): 612 → 425.
- Dari 425 lepas palsu Fe/Mn, 417 berasal dari 27 komposisi tanpa pemicu yang menahan (12 tanpa pemicu sama sekali, 15 hanya pemicu harian): pH masuk 6,02–7,99, Mn masuk 8,0–26,4 mg/L, Mn keluar setelah olah pH 8,5 sebesar 4,39–19,66 mg/L. Hanya 8 berasal dari komposisi berpemicu yang tetap gagal. Ini risiko yang dinyatakan (§4.4, §8).
- Angka per batch tidak independen: komposisi yang sama diverifikasi 20 kali. Misalnya 81/120 pada *seed* 7 berasal dari 6 komposisi.
- Cakupan pemicu yang menahan adalah 96,0–98,0 % komposisi per *seed* (HE, "Cakupan pemicu logam"). Angka ini sifat populasi ASUMSI (pH masuk seragam 2,5–8,0, fraksi Fe teroksidasi 0–1), bukan laju deteksi dan bukan perkiraan cakupan di tambang.

Proteksi dan sampel bernilai diketahui:
- S1: L1 mendeteksi 20/20 dalam 0,1 menit. Volume tidak memenuhi baku mutu yang lolos ke sungai 0,00 m³ pada L = 31 m untuk t90 × 1–10, dan 0,35 m³ pada t90 × 20 (HE, "Sensitivitas fouling", `evaluasi sensitivitas`). Pada L = 10 m volume lolos 0,35–1,84 m³.
- S10 (siklus olah lengkap, L = 31 m): 0,0 m³ sampai t90 × 10 dan 0,3 m³ pada t90 × 20, dengan galat sampel 5 % maupun 15 % (HE, `evaluasi s10`, seed 1). Lonjakan ringan pH 5,5 dekat ambang L1 lebih peka: 1,56 m³ pada t90 × 10 (HE, `evaluasi sensitivitas`, seed 0–19).
- Lapis 3: dari 20 sampel virtual per parameter (pH, TSS kedua kelas), tidak ada sampel gagal yang terbaca lolos (HE, "Sampel bernilai diketahui", seed 11). Uji bench fisik belum dilakukan.
- Uji ulang 7 kali (simpangan maksimum ≤ 10 %, masukan mentor Checkpoint 3): 9 dari 10 metrik lolos. Bacaan pH pada sampel pH 6,3 menyimpang 0,9 %, dosis kapur jar-test 0,1–2,2 %, jam siklus S1 7,3 %, kapur dan lumpur siklus 0,1–1,2 %, Mn keluar 8,2 % terhadap baku mutu. Bacaan TSS dari turbiditas pada sampel 340 mg/L **tidak lolos**: menyimpang 27,3 % (255–393 mg/L), karena galat estimasi TSS diasumsikan σ 15 %. Akurasi TSS alat SPARING ±10 % [R4]; estimasi TSS dari turbiditas baru layak setelah kalibrasi lokal (§4.11). Semua galat adalah asumsi model, jadi lolos di sini bukan bukti presisi alat nyata (HE, "Uji ulang 7 kali").

RQ2: kelayakan dan dosing.

| Air | Metode | Netralisasi ke pH 8,5 (menit) | pH maks transien | Jam siklus olah | Lepas siklus pertama | Kapur siklus (kg/m³) | Lumpur (kg/m³) | Mn keluar (mg/L) |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: |
| S1 (AAT pH 2,57) | Jar-test + umpan balik | 64 | 8,55 | 7,68 | 100 % | 0,314 | 0,463 | 0,22 |
| S1 | PID | 30 | 8,74 | 6,56 | 100 % | 0,317 | 0,462 | 0,55 |
| S2 (pH 6,5, Mn 14 mg/L) | Jar-test + umpan balik | 54 | 8,55 | 7,66 | 100 % | 0,107 | 0,106 | 0,07 |
| S2 | PID | 20 | 8,96 | 6,44 | 100 % | 0,109 | 0,106 | 0,39 |
| S11-a (keasaman laten disetel) | Jar-test + umpan balik | 66 | 8,51 | 7,77 | 100 % | 0,575 | 0,676 | 0,05 |
| S11-a | PID | 74 | 8,88 | 6,76 | 100 % | 0,584 | 0,676 | 0,03 |
| S11-c (AAT Mn tinggi) | Jar-test + umpan balik | 63 | 8,53 | 7,67 | 100 % | 0,189 | 0,106 | 0,17 |
| S11-c | PID | 25 | 9,15 | 6,42 | 100 % | 0,194 | 0,106 | 0,25 |

*Sumber: HE, RQ2 "Netralisasi kapur" (`evaluasi dosing`, galat sampel 5 %) dan "Siklus olah lengkap" (`evaluasi siklus`); seed 0–19. Kapur siklus memuat tahap logam pH 10,5; netralisasi ke 8,5 saja untuk S1 0,244 kg/m³.*

- PID lebih cepat daripada jar-test pada S1, S2, dan S11-c karena tidak menunggu titrasi teraerasi 30 menit (S1: selisih −34,2 menit, Wilcoxon p < 0,001); pada S11-a PID sedikit lebih lambat. PID memakai sedikit lebih banyak kapur dan melampaui target lebih jauh (pH maks 8,74–9,15 vs 8,51–8,55). Siklus PID ±1,1 jam lebih singkat; Mn keluar lebih tinggi tetapi di bawah baku mutu (HE, RQ2).
- Galat sampel 15 % membuat jar-test sendiri melampaui target, sampai pH 10,78 pada S11-a, lalu dikoreksi asam.
- Kapur siklus semua air (0,107–0,584 kg/m³) berada di dalam rentang konsumsi kapur lapangan [T14] (0,05–2,7 kg/m³). Lumpur S1 (0,463 kg/m³) dan S11-a (0,676 kg/m³) berada di antara dua nilai produksi lumpur [T14] (0,4 dan 0,72 kg/m³); S2 dan S11-c (0,106 kg/m³) di bawahnya. S11-b tidak termasuk tabel siklus HE.
- Model dosis ML: Gradient Boosting dengan tiga titik titrasi parsial menurunkan galat dosis menjadi ±0,21× regresi linear dalam rentang latih (median 0,0042 vs 0,0199 g/L) dan tetap lebih baik di luar rentang dan pada penyangga bikarbonat. Waktunya tidak berbeda bermakna dari jar-test penuh (S1 64,0 menit, p = 0,620), karena aerasi 30 menit tetap dominan; keuntungannya langkah titrasi lebih sedikit (S1: 6 vs 15). Dosis dari sensor saja (FF ML sensor + PID) cepat tetapi melampaui target: pH maks 9,36 pada S1 dan 9,72 pada S2 (HE, "ML usulan dosis kapur").
- Sensitivitas v_s hidroksida × 0,5: lepas siklus pertama S1 dan S2 turun 100 % → 0 %, jam siklus ±14,9 jam, dan 10 dari 20 batch S1 tetap gagal setelah dua siklus lalu dikembalikan ke KP1; air akhir S1 berisi Fe 6,90 dan Mn 3,94 mg/L (HE, "Sensitivitas v_s hidroksida").
- Sensitivitas pH Mn tersisih lengkap (10,5 dipakai, kutipan sekunder [T17]; diuji juga 9,5, ujung rentang "biasanya 9,0–9,5"): lepas palsu Fe/Mn dengan pemicu 425/720 → 420/680 dan tanpa pemicu 14.063/19.000 → 13.693/18.460; Mn keluar olah dua tahap S1 0,22 → 0,00 mg/L (HE, "Sensitivitas pH Mn tersisih lengkap"). Angka utama hampir tidak bergantung pada asumsi ini, karena sisa lepas palsu berasal dari batch tanpa pemicu yang diolah satu tahap ke pH 8,5.
- KP4 terhadap debit: simulasi sedikit di atas rumus Q × t (jeda deteksi, konfirmasi, aktuasi, masa tahan); pada 5.000 m³/hari, kejadian 30 menit butuh 107,9 m³ dan menahan sampai lab luar 2 hari butuh 10.000 m³, lima kali KP4 rancangan (HE, `evaluasi kolam`, `evaluasi keputusan`).
- S7 (S1 + hujan 4 jam, ±5.000 m³): KP4 2.000 m³ penuh, alarm isi tercatat, luapan 2.998,5 m³; dengan KP4 6.000 m³ luapan 0 m³ (HE, `evaluasi s7`, seed 1).

RQ3: nilai tambah Edge AI (L2).

| Kasus | L2 | Pembanding |
| :-- | :-- | :-- |
| AAT separuh ternetralkan (S2) | Anomali 20/20 dalam 0,2 menit | L1 0/20 (pH di dalam 6,3–8,7) |
| Hujan deras (S3) | 0/20 | L1 turbiditas 20/20 dalam 0,1 menit |
| Besi koloid (S4) | Kamera: deteksi Fe ≥ 7 mg/L 0,974 (0,961–1,000) pada 20 dataset citra | L1 0/20; anomali dua elektroda 0/20 (satu elektroda 1/20, lewat aturan drift, bukan karena Fe) |
| *Drift* pH +1 / −0,5 pH/jam (S5/S5b) | Satu elektroda 8/20 dan 6/20; dua elektroda 20/20 dalam 24,1 / 41,9 menit | L1 "mendeteksi" pada 92,4 / 110,6 menit karena bacaan pH palsu menembus ambang; cek rentang + laju 0/20 |
| pH macet | 20/20 dalam 0,6 menit | L1 0/20 |
| Alarm salah, air normal 7 hari (S9) | 6/20 run dengan ≥ 1 alarm salah (maks 1,43 per hari); dengan elektroda kedua juga 6/20 (maks 1,29) | L1 0/20 run |

*Sumber: HE, RQ3 (`evaluasi_l2`, `evaluasi_l2 ganda`, `evaluasi_l2 s9`, `cv --seeds 20`), seed uji 0–19; model anomali dilatih ulang 14 November 2026 setelah muka dasar KP4 0,8 m.*

- S2 lolos ambang pH L1 tetapi konduktivitasnya tinggi, sehingga hanya L2 yang menangkapnya. S3 tidak tertangkap L2; L1 turbiditas yang menangkapnya. Dugaan penyebabnya (belum diuji): data latih anomali memuat debit 0 dan muka air KP4 0,8–2,47 m dari jadwal gerbang acak, sehingga debit ×6 tidak cukup menyimpang.
- Alarm salah L2 pada S9 muncul pada 6 dari 20 run (5/20 sebelum model dilatih ulang). Jumlah run tidak berubah dengan elektroda kedua, jadi aturan drift bukan sebab utama; evaluator tidak mencatat sebab tiap alarm salah.

Kamera (20 dataset citra render; set uji di luar rentang pencahayaan dan pose latih; HE, `cv --seeds 20`):

| Metrik | Median (IQR) |
| :-- | :-- |
| MAE muka air | 1,9 cm (1,8–2,0) |
| Spearman indeks kekeruhan vs TSS | 0,982 (0,980–0,985) |
| AUC indeks oranye (Fe(OH)₃ > 0 vs 0) | 0,925 (0,914–0,940) |
| Deteksi oranye pada Fe ≥ 7 mg/L | 0,974 (0,961–1,000) |
| Alarm oranye salah (Fe = 0) | 0,020 (0,017–0,043) |
| Ambang oranye per *seed* | 0,252 (0,244–0,264); min 0,188, maks 0,287 |

- Ambang terpasang 0,188 berasal dari *seed* 1 (*seed* pengembangan) dan merupakan nilai terendah dari 20 *seed*. Deteksi dan alarm salah di tabel memakai ambang masing-masing *seed*; pada ambang terpasang, alarm oranye salah di *seed* lain kemungkinan lebih tinggi (tidak diukur).
- Deret satu hari air normal (1.440 citra, 1 per menit, *seed* 2): 0 citra oranye salah, tetapi 151 citra (6 acara per hari, sekitar tengah hari) ditandai warna tidak wajar secara palsu; 57,5 % citra (malam, matahari rendah) terlalu gelap sehingga warna tidak dinilai. S4 pada malam hari kemungkinan besar terlewat.
- Rekaman demo (stack live; HE, RQ3 "Rekaman live", Ronde 2 dan 4): pada S4 30× indeks oranye melewati 0,188 pada 202 dari 241 pesan L2 selama air oranye (median 0,33, maks 0,43); L2 menutup gerbang satu kali, pemicu `kamera` sampai ke KP4 dan batch mulai dengan tahap pH 10,5; 0,01 m³ lolos (rekaman ulang 17 November 2026: 0,03 m³, KP4 499 m³). Tahan 300 s jam dinding sama dengan 2,5 jam simulasi pada 30×, sehingga KP4 menampung 488 m³ air yang sudah normal. Pada 1× tahan 300 s lebih pendek dari kejadian 10 menit: gerbang dibuka pada menit 7,1 selagi air oranye masih datang, ±12 s kemudian kamera melihatnya lagi dan L2 menutup; 0,55 m³ lolos.
- Pada S1 dan S2 (60×) siklus batch berjalan sampai lepas (S1 pada menit 416, S2 pada menit 402 simulasi; lab Mn 0,0 dan 0,04 mg/L). Pada air normal (1.661 pesan dengan kamera) tidak ada alarm oranye atau warna; pada muka air ≤ 2,0 m selisih muka kamera median 0,006 m (maks 0,07 m).
- Indeks oranye salah pada sedimen pekat tanpa Fe(OH)₃ muncul hampir hanya saat gerbang sudah tertutup, ketika kamera melihat endapan yang ditahan di KP4: S3 149 dari 4.105 pesan L2 (134 saat tertutup; Ronde 2, 30×), S7 3.677 dari 13.024 (3.659 saat tertutup; Ronde 4, 60×); pada S1 dan S6 tidak ada. Pada S3 gerbang sudah ditutup L1, jadi tidak ada penutupan oleh kamera dan 0 m³ lolos, tetapi pemicu `kamera` tetap memaksa batch ke tahap pH 10,5 dan lab Fe/Mn. Pada S7 kamera diabaikan selama muka air > 2,0 m: gerbang dibuka pada menit 243,2 dan tetap terbuka setelah kejadian, luapan 3.002,3 m³.
- Angka kamera di tabel hanya berlaku untuk citra dataset.

Latensi L2 per pesan pada container 1 CPU / 1 GiB: telemetri p50/p95 1,37 / 1,95 ms, citra 320×240 4,01 / 4,52 ms, memori puncak 98,7 MiB (HE, `bench`, diukur ulang 14 November 2026). Pada 0,5 CPU p95 naik ke ±53–60 ms. Latensi lebih tinggi saat demo live (tidak dicatat ke log), ketika CPU dipakai bersama simulator, broker, dan browser. Scene 3D dengan fitur presentasi dan gaya ilustrasi teknis aktif: median 60, minimum 59 FPS pada 1920×1080 (`ukur-fps.py`, stack live, GPU Intel Iris Xe, 19 November 2026; target ≥ 30 FPS); laptop presentasi belum diukur. Fail-safe L0 (S8) diuji di tes unit simulator dan demo live; waktunya tidak diukur ulang di HE. Scene 3D berjalan 60 FPS (dibatasi) pada 1920×1080, kapasitas render tanpa batas 515,5 FPS (HE, "FPS scene 3D").

Batasan hasil. Tidak ada validasi dengan perangkat atau air tambang nyata. Citra kamera adalah hasil render tanpa pantulan, hujan, atau derau kamera. Kimia dikalibrasi hanya pada titik akhir satu kurva kapur dengan komposisi yang disetel (§4.7). Elektroda pH kedua hanya diuji offline.

---

## 7. Jadwal (8 Minggu)

Prinsip: sistem berjalan ujung-ke-ujung sejak minggu ke-2, lalu ditingkatkan bertahap. Integrasi tidak ditumpuk di akhir.

| Minggu | Kegiatan | Prioritas |
| :-- | :-- | :-- |
| 1 | Simulator inti (saluran, gerbang, kimia AAT dan kapur); broker MQTT; skema *topic/payload*; node sensor virtual | P0 |
| 2 | Interlock L1 + fail-safe L0; dashboard 2D minimal; demo ujung-ke-ujung pertama (S11: empat bejana) | P0 |
| 3 | Oksidasi Fe²⁺, pengendapan per kelas partikel, verifikasi dengan pemicu logam dan lab virtual; scene 3D kolam bertingkat | P0/P1 |
| 4 | Jar-test kapur dan flokulan + umpan balik; baseline PID; galat sampel–kolam; generator citra rambu duga | P0/P1 |
| 5 | Modul kamera (muka air, kekeruhan, oranye), deteksi anomali dan drift; ekspor ONNX; uji container terbatas | P1 |
| 6 | ML usulan dosis kapur; perbandingan terhadap baseline | P1/P2 |
| 7 | Eksekusi S1–S11; RQ1 populasi batch; sensitivitas L, t_sensor, k, v_s hidroksida, dan kapasitas KP4 | P0 |
| 8 | Poles dashboard dan scene 3D; rancangan antarmuka operator di Figma (§4.12); dokumentasi persamaan, asumsi, hasil, dan batasan | P0 |

Prioritas: P0 = wajib ada agar proyek dianggap selesai; P1 = penting; P2 = dikerjakan jika waktu cukup (ML dosis, aset 3D detail via MCP, peta multi-titik penaatan).

Inti P0 adalah RQ1 dan RQ2. RQ3 berstatus P1.

Kriteria minimum selesai: S1, S2, S7, S8, S10, dan S11 berjalan ujung-ke-ujung; L0/L1, pemicu logam, dan jar-test + umpan balik berjalan; laju salah lepas/tahan (pH/TSS dan Fe/Mn), kebutuhan KP4, dan perbandingan dosis terhadap PID dilaporkan; dashboard menampilkan status gerbang dan KP4.

---

## 8. Analisis Risiko

| Risiko | Dampak | Mitigasi |
| :-- | :-- | :-- |
| Air ber-Mn tinggi yang tidak memicu (pH minimum ≥ 6, konduktivitas tidak melonjak, tidak oranye) dilepas | 417 dari 425 lepas palsu Fe/Mn (24.000 batch) berasal dari komposisi Mn tinggi tanpa pemicu yang menahan (§6.4); denda Mn dihitung 30 hari [R10] | Risiko ini tetap ada dan dinyatakan. Sampel Fe/Mn harian (pemicu (d)) membatasi lama kejadian yang tidak terdeteksi; ambang pemicu dikalibrasi dari riwayat swapantau (§4.11 langkah 4); analyzer Mn daring sebagai opsi |
| Asumsi kecepatan endap hidroksida (v_s 3,0 × 10⁻⁴ m/s dengan flokulan) | Pada v_s ×0,5, batch S1 dan S2 yang lolos siklus pertama turun dari 100 % ke 0 % (§4.7, §6.4); hasil RQ2 bertumpu pada satu angka | Sensitivitas dilaporkan; waktu endap dan dosis flokulan ditetapkan dari uji endap air tambang setempat sebelum pemasangan |
| Kalibrasi kimia hanya cocok pada titik akhir satu kurva kapur dengan komposisi disetel [T2] | Dosis kapur simulator tidak dapat dipakai sebagai dosis tambang | Dosis selalu dari jar-test per batch; label S11-a menyebut komposisi disetel; kalibrasi ulang dengan kurva titrasi tambang mitra |
| Cakupan pemicu di RQ1 berasal dari populasi batch ASUMSI | Angka lepas palsu tidak berlaku sebagai statistik lapangan | Rentang populasi dicantumkan (§4.7); hasil dibaca sebagai sifat aturan di bawah populasi ini |
| Tidak ada validasi dengan perangkat atau air tambang nyata | Klaim kinerja hanya berlaku di bawah asumsi model | Skema MQTT siap untuk perangkat fisik; validasi fisik dicatat sebagai pekerjaan lanjutan |
| Jeda lab Fe/Mn | Asumsi 2–4 jam hanya berlaku dengan lab di lokasi tambang atau layanan ekspres, yang belum diperiksa. Laboratorium PNBP yang tarifnya ditemukan mencantumkan waktu analisis 10 hari kerja [G17]. Pada 4 jam, 833 m³ masuk ke KP4 pada debit rancangan; pada 10 hari kerja, batch yang dipicu tidak dapat ditahan di KP4 2.000 m³ dan kapasitas KP4 menjadi batas utama | Lab di lokasi tambang untuk Fe/Mn; konfirmasi waktu layanan ekspres; KP4 diukur dari debit hujan (§4.3); opsi analyzer daring [T26] |
| L2 tidak mendeteksi hujan deras (S3; 0/20) | Bila L1 turbiditas gagal (mis. lensa kotor), kejadian TSS tinggi lolos | S3 ditangkap L1 turbiditas; fouling turbiditas diuji di S6 dan S10; wiper sensor [T27] |
| Endapan besi koloid (S4) hanya terdeteksi kamera (L1 dan anomali 0/20) | Kamera gagal (malam, lensa kotor, hujan) berarti Fe partikulat tidak terdeteksi online; 57,5 % citra deret satu hari terlalu gelap untuk dinilai. Pada rekaman demo S4 terdeteksi (202/241 pesan) dengan 0,01–0,03 m³ lolos pada dua rekaman 30×, tetapi pada 1× gerbang sempat dibuka di tengah kejadian dan 0,55 m³ lolos | Sampel Fe/Mn harian; kamera dengan penerangan; alarm bila kamera tidak dapat menilai warna |
| Indeks oranye salah pada sedimen pekat yang ditahan di KP4 (S3 di scene live, saat gerbang sudah ditutup L1) | Batch hujan akan diolah sampai pH 10,5, dan menunggu lab Fe/Mn; arah aman, tetapi kapur, asam, dan uji lab bertambah | Kalibrasi lokus sedimen dengan citra air keruh lokal (§4.11 langkah 2); ambang oranye dari data validasi lokasi |
| Artefak pergantian skenario di demo (citra skenario sebelumnya masih terbaca beberapa pesan pertama) | Pemicu kamera palsu pada awal skenario berikutnya | Hanya terjadi di demo; jalur pemicu diperiksa uji unit tanpa artefak |
| Kamera tidak andal di atas muka air 2,0 m (zona alarm 80 % ≈ 2,13 m, penuh 2,47 m), sehingga diabaikan (ASUMSI) | Fe(OH)₃ yang datang saat KP4 > 2,0 m tidak terlihat kamera; muka air dari kamera tidak dapat menjadi cadangan sensor level | Sensor level node sumber muka air untuk kendali; sampel Fe/Mn harian; data latih kamera diperluas sampai rambu terendam |
| Tahan minimum 300 s untuk penutupan oleh kamera (ASUMSI) | Gerbang tertutup lebih lama dari kejadian: pada rekaman 30× KP4 menampung 488 m³ air yang sudah normal. Pada 1× tahan lebih pendek dari kejadian 10 menit, gerbang dibuka di tengah kejadian dan S4 masih meloloskan 0,55 m³ | Lama tahan disetel per lokasi dari lama kejadian dan waktu tempuh saluran; diuji ulang pada kecepatan 1× |
| Pintu inlet/bypass KP3→S tidak dimodelkan dan pengenceran pulsa oleh volume mati KP4 (±960 m³) tidak dimodelkan | Pulsa tiba di S tanpa pengenceran (konservatif untuk deteksi); konsentrasi dan volume di lapangan dapat berbeda | Rancangan hidraulik KP4 dan bypass ditetapkan bersama pengelola air tambang |
| Faktor TSS–turbiditas (K_NTU 1,5) adalah ASUMSI | Ambang L1 227 NTU bisa terlalu longgar atau ketat | Kalibrasi lokal ≥ 20 pasang sampel (§4.11) sebelum ambang dipakai |
| Alarm warna palsu kamera sekitar tengah hari (151/1.440 citra, 6 acara per hari pada deret evaluasi) dan alarm salah L2 pada 6/20 run S9 | Penutupan gerbang yang tidak perlu | Konfirmasi berturut-turut; ambang dari data validasi; mencatat sebab tiap alarm salah (belum dilakukan evaluator) |
| Model dosis ML dipakai di luar data latihnya | Dosis salah pada AAT berkomposisi lain | Dosis tetap dari jar-test penuh + umpan balik; ML hanya usulan |
| Alat MCP tidak stabil | Aset 3D terlambat | Skrip `bpy`/primitif Three.js; aset 3D berstatus P1 |
| Air bersih dari bak pelarut dipakai mengencerkan air limbah | Melanggar larangan pengenceran (PP 22/2021 Pasal 138 ayat (2) huruf h angka 2 [R6]) | Air bersih hanya sebagai pelarut kapur, flokulan, dan asam (§4.5); volume air bersih dicatat terpisah dari volume batch |
| Pengosongan KP4 setelah lolos verifikasi menambah debit keluar | Bila KP4 dikosongkan 500 m³/jam bersamaan dengan aliran normal ±208 m³/jam, debit di gerbang bisa ±3,4 × debit rancangan; PP 22/2021 Pasal 138 ayat (2) huruf h angka 1 melarang pelepasan dadakan di luar debit yang ditentukan [R6] | Simulator kini membatasi pelepasan lewat gerbang pada ±208 m³/jam (setara debit rancangan, ASUMSI), sehingga debit gerbang ≤ 2 × debit rancangan; pompa kembali ke KP1 tetap 500 m³/jam. Batas sebenarnya mengikuti persetujuan teknis |
| Scope melebar | Jadwal molor | Disiplin P0/P1/P2; demo ujung-ke-ujung sejak minggu 2 |

---

## 9. Ide Inovasi, Keunikan, dan Posisi terhadap Sistem yang Ada

### 9.1 Ide Inovasi (Solusi yang Dikembangkan)

RIVER-GUARD adalah alat penghenti aliran di outlet kolam pengendap tambang batubara [R11] yang dilengkapi pembacaan, pengolahan batch, dan verifikasi. Siklus kerjanya:

```mermaid
flowchart LR
    A["Baca<br/>sensor + kamera"] --> B{"Memenuhi<br/>batas aman?"}
    B -->|ya| R["Gerbang buka:<br/>lepas ke sungai"]
    B -->|tidak| C["Tutup gerbang:<br/>tahan di KP4"]
    C --> D["Jar-test kapur<br/>dan flokulan"]
    D --> E["Pengapuran + endap<br/>(dua tahap bila ada pemicu logam)"]
    E --> F{"Verifikasi<br/>(lab Fe/Mn bila dipicu)"}
    F -->|lolos| R
    F -->|gagal| G["Pompa kembali ke KP1"]
```

Solusi ini diwujudkan sebagai purwarupa virtual: simulator yang menggerakkan visualisasi 3D kolam bertingkat, saluran, gerbang, dan pompa, ditambah dashboard dan modul Edge AI.

### 9.2 Keunikan

Sebagian komponen sudah dikenal dalam praktik tambang (kolam pengendap, pengapuran, jar-test, interlock). Kebaruannya ada pada integrasi dan otomasinya di titik penaatan.

| No | Keunikan | Dasar / alasan |
| :-- | :-- | :-- |
| 1 | Bertindak sebelum air keluar. Air yang tidak memenuhi batas aman ditahan di KP4 | SPARING berorientasi pelaporan [R2, R4]; Kepmen 1827/2018 sudah mewajibkan alat penghenti aliran di outlet [R11], tetapi tidak menentukan cara memicunya |
| 2 | Menutup celah Fe/Mn dengan pemicu uji lab. pH minimum, lonjakan konduktivitas, dan warna oranye di kamera menentukan kapan batch wajib diuji Fe/Mn sebelum dilepas | Fe dan Mn termasuk baku mutu [R1] tetapi tidak termasuk parameter SPARING [R2, R3]; pelanggarannya dihitung 30 hari [R10] |
| 3 | Dosis kapur per batch lewat jar-test otomatis yang membaca keasaman laten | Pada dua AAT lapangan, air yang lebih asam justru butuh kapur lebih sedikit [T2, T7]; pengapuran berlebih menaikkan biaya [G2] |
| 4 | Mode olah dua tahap untuk Mn: pH 10,5 lalu kembali ke 8,5 | Mn biasanya mengendap pada pH 9,0–9,5 dan kadang perlu 10,5 (literatur yang dikutip [T17]), sedangkan pH lepas maksimum 9 [R1]. Target 10,5 adalah ASUMSI konservatif; jalur oksidasi terkatalisis belum dibandingkan (§4.5) |
| 5 | Proteksi berlapis: AI sebagai lapis tambahan | Fail-safe L0 dan interlock L1 tetap lapis utama; posisi default gerbang tertutup |
| 6 | Kamera rambu duga sebagai sensor ganda: muka air, kekeruhan, dan warna besi | Satu kamera memberi cadangan pengukuran muka air dan indikator Fe partikulat [T17, T20] |
| 7 | Desain diturunkan dari fisika sistem: jarak sensor–gerbang, volume KP4 terhadap debit hujan, dan waktu siklus | §4.2, §4.3; Kepmen 1827/2018 Lampiran II [R11] |
| 8 | Scene 3D sebagai penghasil data latih kamera, sehingga AAT, hujan, dan endapan besi bisa diuji tanpa air tambang nyata | S1–S10 (§6.1); S11 jar-test empat bejana divisualkan di scene tetapi tidak memakai kamera |

### 9.3 Perbandingan dengan Pendekatan yang Ada

| Aspek | SPARING | Pintu outlet manual | RIVER-GUARD |
| :-- | :-- | :-- | :-- |
| Tujuan utama | Pelaporan kepatuhan pH, TSS, debit | Menutup outlet bila operator melihat pelanggaran | Menahan, mengolah, memverifikasi, lalu melepas atau mengembalikan ke KP1 |
| Fe dan Mn | Tidak termasuk parameter [R2, R3] | Dari lab bulanan [R1] | Pemicu online yang mewajibkan lab per batch; sampel harian |
| Kecepatan reaksi | Interval 2 menit, kirim per jam [R4] | Bergantung inspeksi | Detik (L1), dengan jarak sensor–gerbang yang dihitung |
| Penanganan sensor kotor/drift | Kalibrasi dan perawatan alat [R4] | – | Konsistensi silang, elektroda ganda, pemantauan waktu respons |
| Dosis kapur | Di luar lingkup | Takaran tetap atau perkiraan operator | Jar-test per batch + umpan balik |
| Bukti kinerja | Data pemantauan | – | Dibandingkan baseline pada skenario uji (§6) |

Karya sejenis terdekat. Ringkasan berasal dari abstrak; rincian ada di dokumen Tinjauan Pustaka RIVER-GUARD.

| Karya | Yang sudah dilakukan | Perbedaan RIVER-GUARD |
| :-- | :-- | :-- |
| Pemantauan online air tambang dengan IoT [G15] | Jaringan sensor nirkabel kualitas dan kuantitas air tambang batubara bawah tanah (Tiongkok); Isolation Forest untuk data sensor yang tidak wajar | Tindakan di titik penaatan: gerbang, olah batch, verifikasi baku mutu |
| Jar-test otomatis IoT + 3D web [G12] | ESP32, sensor turbiditas/TDS/pH, MQTT, visualisasi Three.js; air baku PDAM (alum). Perangkat fisik tervalidasi | AAT di kolam penaatan; titrasi kapur dengan keasaman laten; hasil menjadi *feedforward*. RIVER-GUARD sepenuhnya virtual |
| APAH, IoT limbah industri [G14] | Sensor multi-parameter, katup otomatis, peringatan real-time; diuji di empat IPAL industri | Siklus tahan → olah → verifikasi → lepas/kembali; aturan Fe/Mn |
| Penutupan otomatis di kuari, EnviroHub/Senteos (Cemex) [G18] | Sensor turbiditas di titik buang menggerakkan katup bertenaga surya; peringatan batas lunak sebelum batas keras | Air asam tambang batubara; tahan di KP4, olah batch, verifikasi Fe/Mn; tiga lapis keputusan |
| Pengapuran AAT dengan jar-test di PT Bukit Asam [G2] | Dosis ideal kapur tohor 0,11–0,28 g/L dari jar-test manual; pemakaian lapangan dua kali kebutuhan | Jar-test diotomatisasi dan dihubungkan ke gerbang |

Produk komersial terdekat. Ringkasan berasal dari halaman vendor (klaim vendor, belum diverifikasi); harga tidak dipublikasikan.

| Produk | Yang sudah dilakukan | Perbedaan RIVER-GUARD |
| :-- | :-- | :-- |
| SPARING tekMIRA (ESDM) dan vendor SPARING lokal [G19] | RTU pH, TSS, debit bertenaga surya; data ke KLHK; 17 unit terpasang, termasuk 4 di PT Bukit Asam | Bertindak sebelum air keluar: tahan, olah, verifikasi; Fe/Mn lewat pemicu dan lab |
| Unit dosing kapur otomatis (Pinnacle Hire LDU-50; Reynolds Bauhm) [G20, G21] | Pompa kapur dikendalikan umpan balik pH (±0,2 pH), aliran sampai 50 L/s | Dosis dari kurva titrasi per batch, sehingga keasaman laten ikut dihitung (S11); terhubung ke keputusan lepas |
| Analyzer Mn daring (Hach EZ2725sc) [G22] | Kolorimetri Mn total 0,02–25 mg/L, berbasis reagen | Proksi murah (pH, konduktivitas, kamera) + uji lab; lebih lambat tetapi tanpa analyzer berbasis reagen di lapangan |
| Kendali proses berbasis ML (Hach Claros RTC) [G23] | Optimasi dosis koagulan dan TSS di IPAL kota/industri | Logika gerbang titik penaatan tambang batubara (L0/L1/L2) |

### 9.4 Batas Klaim Kebaruan

- Proposal ini tidak mengklaim sebagai sistem pertama di Indonesia atau di dunia; klaim seperti itu memerlukan penelusuran paten dan basis data yang lebih luas.
- Penelusuran OpenAlex (13 November 2026) menemukan bahwa komponen-komponennya sudah ada terpisah: pemantauan IoT air tambang dengan deteksi anomali Isolation Forest [G15], jar-test otomatis [G12], katup otomatis pada pemantauan limbah industri [G14], penutupan otomatis berbasis turbiditas di kuari [G18], dan jar-test kapur manual di tambang batubara Indonesia [G2]. Jar-test otomatis, pemantauan IoT air tambang, dan deteksi anomali masing-masing bukan kebaruan proyek ini.
- Dalam pencarian itu tidak ditemukan karya yang menggabungkan penutupan gerbang outlet kolam pengendap, olah batch dengan jar-test kapur, pemicu uji Fe/Mn dari sensor murah dan kamera, serta pemantauan kesehatan sensor sebagai satu gerbang titik penaatan tambang batubara. Kebaruan RIVER-GUARD dibatasi pada integrasi tersebut.
- Query OpenAlex `coal mine settling pond IoT monitoring` dan `acid mine drainage online monitoring sensor` tidak memberi hasil (Tinjauan Pustaka, M2 dan M4). Literatur abu-abu (laporan PROPER, sistem vendor) belum dicari.
- Penelusuran produk komersial (20 November 2026) menemukan bahwa setiap fungsi juga sudah dijual terpisah: pemantauan SPARING [G19], penutupan katup berbasis turbiditas [G18], dosing kapur berbasis pH [G20, G21], analyzer Mn daring [G22], dan kendali dosis berbasis ML [G23]. Tidak ditemukan produk yang menjalankan siklus tahan → olah → verifikasi Fe/Mn → lepas atau kembali di titik penaatan tambang batubara. Kamera untuk air oranye juga tidak ditemukan sebagai produk; yang ada masih riset di IPAL kota [G24].
- Penelusuran paten awal lewat Google Patents (20 November 2026) hanya menemukan paten yang mencakup sebagian: pengolahan AAT dengan kapur dan kolam endap [G25], kapur hingga pH ≥ 10 untuk menyisihkan Mn [G26], dan kendali dosis otomatis air tambang batubara bawah tanah [G27]. Dokumen paten DJKI yang diunduh dari PDKI (20 November 2026; salinan di `docs/references/paten/`) juga hanya mencakup sebagian: pengatur aliran AAT di daerah reklamasi agar limpasan hujan tidak langsung ke sungai (PT Amman Mineral Nusa Tenggara, IDS000006893, diberi 10 November 2023 [G28]); pengaduk kapur bertenaga surya untuk *settling pond* AAT (PT Jorong Barutama Greston, S00202203994, baru dokumen publikasi permohonan yang ditemukan [G29]); kendali dosis koagulan dan flokulan dari absorbansi UV dan kekeruhan (Kemira Oyj, P00202103907, baru dokumen publikasi permohonan yang ditemukan [G30]); SPARING berbasis AIoT yang membedakan kerusakan sensor dari pencemaran (Politeknik Negeri Semarang, IDS000013392, diberi 12 Mei 2026 [G31]); dan otomatisasi *jar test* berbasis IoT untuk air PDAM dengan penambahan bahan kimia manual, dari tim penulis [G12] (Politeknik Elektronika Negeri Surabaya, IDS000011795, diberi 12 November 2025 [G32]). Tidak ditemukan dokumen yang menggabungkan gerbang titik penaatan, olah kapur per batch, dan pemicu uji lab Fe/Mn. Hasil ini bukan penelusuran kebebasan paten (*freedom-to-operate*).

Keterbatasan dibanding produk yang ada:
- Produk pembanding sudah terpasang di lapangan; RIVER-GUARD masih sepenuhnya virtual.
- Menunggu hasil lab Fe/Mn lebih lambat daripada analyzer daring, sehingga kapasitas KP4 menjadi batas.
- Vendor besar yang sudah mampu menggerakkan katup dan mengatur dosis dapat menambahkan logika serupa. Keunggulan RIVER-GUARD terletak pada aturan regulasi dan kimia air tambang batubara Indonesia, bukan pada perangkat kerasnya.

---

## 10. Model Bisnis dan Jasa

Bab ini menjawab masukan mentor bahwa kelemahan utama proposal ada pada nilai bisnis. Tambang batubara dipilih karena kewajiban alat penghenti aliran di outlet sudah ada [R11] dan pemegang izinnya memiliki anggaran pengelolaan lingkungan. Rincian harga dan sumbernya ada di `docs/estimasi-biaya.md`.

### 10.1 Pengguna, Pembayar, dan Pasar

| Pihak | Peran | Kepentingan |
| :-- | :-- | :-- |
| Departemen lingkungan / pengelola air tambang | Pengguna | Penutupan outlet otomatis saat kejadian; dosis kapur per batch; log kejadian untuk laporan swapantau |
| Pemegang IUP Operasi Produksi, PKP2B, IUPK | Pembayar | Denda dan paksaan pemerintah dikenakan kepada penanggung jawab usaha [R10]; kewajiban alat penghenti aliran dan pengukur debit di outlet [R11]; peringkat PROPER [R8] |
| Kontraktor penambangan | Pengguna / pembayar sebagian | Pengelolaan air tambang sering dikerjakan kontraktor di lokasi |
| Laboratorium terakreditasi | Mitra jasa | Uji Fe/Mn per batch, uji bulanan, kalibrasi sensor |
| Penyedia SPARING dan pengujian lingkungan | Mitra / kanal | Contoh: SUCOFINDO mencantumkan layanan pengujian air limbah dan konsultasi SPARING [G10]; vendor SPARING (mis. tekMIRA [G19]) sudah punya sensor di titik yang sama, sehingga RIVER-GUARD dapat ditawarkan sebagai modul tambahan (rencana, belum dihubungi) |
| Regulator (KLH/BPLH, ESDM, DLH) | Bukan pembayar | Data RIVER-GUARD bukan data kepatuhan resmi |

Pasar. Per November 2025 terdapat 854 IUP operasi produksi batubara dan 59 PKP2B [R14]. Sumber yang sama juga mencatat 25 IUPK, tetapi angka itu gabungan mineral dan batubara sehingga tidak ikut dihitung. Jadi ada sekitar 913 izin batubara tahap produksi. Jumlah izin bukan jumlah tambang yang beroperasi: per Maret 2026 baru 580 RKAB batubara yang disetujui [R19], sehingga 580 dipakai sebagai perkiraan bawah jumlah perusahaan yang benar-benar menambang. Angka izin ini kutipan media dari data Kementerian ESDM, bukan dokumen MODI. Produksi batubara nasional 836 juta ton pada 2024 dan 790 juta ton pada 2025 [R12, R13]. Setiap badan usaha wajib SPARING dan memiliki minimal satu kolam pengendap. Unit penjualan RIVER-GUARD adalah titik penaatan, bukan perusahaan. Jumlah titik penaatan per tambang tidak tersedia sebagai statistik resmi; contoh satu perusahaan memiliki 15 settling pond [T3]. Karena itu jumlah total titik pasang dan nilai pasar dalam rupiah tidak dihitung.

### 10.2 Risiko yang Dihindari

| Risiko | Ketentuan | Besaran |
| :-- | :-- | :-- |
| Denda melampaui baku mutu | Dikenakan bersamaan dengan paksaan pemerintah untuk perbuatan yang melampaui baku mutu air limbah (Permen LH/BPLH 6/2026 Pasal 43 huruf c [R10]; PP 22/2021 Pasal 514 [R6]) | Rumus Lampiran VII [R10]; paling banyak Rp3 miliar per pelanggaran |
| Paksaan pemerintah | Dapat berupa penghentian sementara kegiatan atau penutupan saluran pembuangan (UU 32/2009 Pasal 80 [R15]) | Kerugian produksi bergantung tambang (tidak dihitung) |
| Pidana | UU 32/2009 Pasal 100 [R15], disesuaikan UU 1/2026 [R16]: hanya bila sanksi sebelumnya tidak dipatuhi atau pelanggaran berulang | Denda kategori III [R17]; ketentuan korporasi perlu dikonfirmasi ahli hukum |

Rumus denda. Denda melampaui baku mutu = UBP × TD × W, dengan UBP (kg/hari) = (konsentrasi aktual − baku mutu) / 1.000 × debit, TD = tarif per kg, dan W = lama pelanggaran [R9, R10]. Untuk pH, denda = TD × debit × W. W adalah lama sebenarnya bila pelanggaran diketahui dari data pemantauan terus-menerus, dan 30 hari bila diketahui dari swapantau atau contoh uji pengawas [R10]. Karena Fe dan Mn tidak dipantau SPARING, pelanggaran keduanya hampir selalu diketahui dari uji lab, sehingga dihitung 30 hari.

| Parameter | Tarif [R9, R10] |
| :-- | --: |
| TSS | Rp20.000/kg |
| Fe, Mn | Rp350.000/kg per parameter |
| pH < 3 atau > 11,99 | Rp40.000/m³ |
| pH 3–3,99 atau 11–11,99 | Rp30.000/m³ |
| pH 4–4,99 atau 10–10,99 | Rp20.000/m³ |
| pH 5–5,99 atau > 9–9,99 | Rp10.000/m³ |

Contoh perhitungan (ilustrasi hipotetis, titik penaatan 5.000 m³/hari; `docs/estimasi-biaya.md` §3.1):

| Kasus | Perhitungan | Denda |
| :-- | :-- | --: |
| Fe 10 mg/L dari swapantau (W = 30) | (10 − 7) / 1.000 × 5.000 = 15 kg/hari; 15 × Rp350.000 × 30 | Rp157.500.000 |
| Mn 14 mg/L dari swapantau (W = 30; Mn skenario S2) | (14 − 4) / 1.000 × 5.000 = 50 kg/hari; 50 × Rp350.000 × 30 | Rp525.000.000 |
| TSS 600 mg/L, 1 hari data SPARING (W = 1) | (600 − 400) / 1.000 × 5.000 = 1.000 kg; 1.000 × Rp20.000 | Rp20.000.000 per hari |
| pH 4,5, 1 hari data SPARING (W = 1) | Rp20.000/m³ × 5.000 m³ | Rp100.000.000 per hari |

Contoh ini bukan kasus nyata; denda sebenarnya bergantung pada hasil uji, debit, dan lama pelanggaran. Perbedaan W membuat satu temuan Mn dari swapantau lebih mahal daripada lima hari pH 4,5 yang terekam SPARING.

### 10.3 Estimasi CAPEX (Satu Titik Penaatan, Indikatif)

Komponen: sensor pH (opsi dua elektroda), turbiditas dengan wiper, konduktivitas, pengukur debit (flume + ultrasonik), sensor muka air, kamera, pintu sorong bermotor, unit kapur (silo + pompa/pengumpan), pompa flokulan dan asam, pompa resirkulasi, komputer edge.

| Opsi | Isi | Total (termasuk instalasi 20 %, ASUMSI) |
| :-- | :-- | --: |
| A. Marketplace | Sensor dan aktuator tanpa merek atau merek Tiongkok dari Tokopedia, pintu sorong bengkel lokal, PLC lokal, mini PC | ±Rp180,8 juta – Rp238,6 juta |
| B. Merek industri | Endress+Hauser (pH, turbiditas, konduktivitas, transmitter, radar level), Parshall flume FRP, Grundfos, Siemens, Rotork, Tsurumi. Harga E+H, flume, Grundfos, dan IPC Siemens adalah harga distributor AS yang dikonversi pada USD 1 = Rp18.250,53 (kurs ExchangeRate-API, bukan kurs BI), belum bea masuk dan PPN; sisanya listing reseller dalam negeri | ±Rp785,0 juta – Rp875,7 juta |

*Sumber: `docs/estimasi-biaya.md` §1 dan §1b, harga listing 13 November 2026.* Komponen terbesar opsi A adalah pompa resirkulasi (±31–35 % subtotal); opsi B adalah sensor turbiditas (±19–21 %) dan flume (±14–16 %).

Belum termasuk: pekerjaan sipil KP4 dan dudukan gerbang, Parshall flume rupiah (opsi A), pompa slurry kapur (kedua opsi), bak air bersih, bak larutan (kapur, asam, flokulan) dan bak pencampur (§4.5; ukuran dan harga belum dihitung), pintu sorong merek industri (opsi B, harga tidak terbit), logger SPARING, PPN, dan ongkos kirim. Harga yang tidak dipublikasikan vendor ditulis "Hubungi kami" apa adanya (mis. sensor turbiditas industri [T23]). Tambang yang sudah memasang SPARING mungkin dapat memakai bersama sensor pH, TSS, dan debitnya lewat Open API atau Modbus [R4]; hal ini belum diperiksa.

### 10.4 Biaya per Kejadian

| Butir | Biaya per batch KP4 2.000 m³ |
| :-- | --: |
| Kapur Ca(OH)₂ S1: ±0,31 kg/m³ × 2.000 m³ = 620 kg × Rp8.800–15.120/kg (karungan eceran) | Rp5,46 juta – Rp9,37 juta |
| *Pembanding: kapur untuk kejadian 30 menit pada 5.000 m³/hari (±104 m³, §4.3) = ±32 kg* | *Rp0,28 juta – Rp0,49 juta* |
| Flokulan anionik 2 mg/L (ASUMSI) = 4 kg × Rp48.500–123.000/kg | Rp0,19 juta – Rp0,49 juta |
| Uji lab Fe + Mn per sampel (tarif PNBP [G17]) | Rp100.000 |
| Lumpur kering ±0,46 kg/m³ = 920 kg | biaya angkut/penimbunan belum diverifikasi |

*Sumber: `docs/estimasi-biaya.md` §2.1; kapur dan lumpur dari §6.4.* Biaya kapur sebanding dengan volume yang ditahan (±Rp2.700–4.700 per m³). Tabel memakai KP4 penuh 2.000 m³ sebagai batas atas per batch; kejadian pendek pada debit normal jauh lebih kecil (§4.3). Harga kapur curah per ton, asam, listrik pompa, dan tenaga kerja belum dihitung.

### 10.5 Potensi Jasa

1. Penjualan dan pemasangan sistem per titik penaatan (CAPEX dibayar pemegang izin), disesuaikan dengan debit rancangan dan debit hujan (§4.3).
2. Layanan berkala: kalibrasi TSS–turbiditas dan ambang pemicu terhadap hasil lab, perawatan sensor, pembaruan model deteksi.
3. Layanan uji Fe/Mn per batch dan sampel harian bersama laboratorium terakreditasi.
4. Integrasi dengan layanan SPARING yang sudah ada, sehingga satu penyedia menangani pelaporan dan pencegahan. Kerja sama seperti ini belum ada.

Harga layanan berkala belum ditetapkan.

### 10.6 Kelayakan dan Data yang Masih Dibutuhkan

Masa balik modal belum dapat dihitung karena frekuensi kejadian yang akan menjadi pelanggaran di satu titik penaatan tidak diketahui. Petunjuk lapangan yang ada berasal dari satu tambang per sumber: TSS outlet melampaui baku mutu provinsi pada 3 dari 31 hari, semuanya saat hujan [T1]; pH outlet di bawah 6 pada 10 dari 30 hari sebelum pengapuran dibenahi [T6]. Tabel berikut hanya menunjukkan orde besaran bila setiap kejadian yang ditahan seandainya menjadi pelanggaran berdenda.

| Kejadian per tahun | Biaya kapur per tahun | Denda yang dihindari bila tiap kejadian = satu temuan Fe 10 mg/L |
| --: | --: | --: |
| 1 | Rp5,5 – 9,4 juta | Rp157,5 juta |
| 4 | Rp21,8 – 37,5 juta | Rp630 juta |
| 12 | Rp65,5 – 112,5 juta | Rp1,89 miliar |

*Biaya kapur dari `docs/estimasi-biaya.md` §2.2, dengan asumsi tiap kejadian mengisi KP4 penuh 2.000 m³ (batas atas; kejadian 30 menit ±104 m³ hanya ±5 % dari biaya itu); denda = jumlah kejadian × contoh Fe §10.2.* Satu temuan Fe hampir setara dengan batas bawah CAPEX opsi A (±Rp181 juta); satu temuan Mn (Rp525 juta) melebihi opsi A tetapi di bawah opsi B (±Rp785–876 juta). Apakah tiap kejadian yang ditahan benar akan menjadi temuan berdenda tidak diketahui, sehingga tabel ini bukan perhitungan masa balik modal.

Data yang masih dibutuhkan:
- Frekuensi kejadian per titik penaatan. Direncanakan wawancara 2–3 pengelola air tambang (masukan mentor).
- Biaya pekerjaan sipil KP4 dan harga lokal pintu sorong bermotor.
- Kerugian produksi bila dikenai paksaan pemerintah.
- Kemungkinan memakai bersama sensor SPARING yang sudah terpasang.

### 10.7 Ringkasan Biaya dan Manfaat yang Sudah Diketahui

Ringkasan biaya terhadap manfaat. Semua angka berasal dari subbab sebelumnya; denda adalah contoh hipotetis, bukan kasus nyata.

| Butir | Biaya | Manfaat atau risiko yang dihindari | Sumber |
| :-- | --: | :-- | :-- |
| Purwarupa proyek ini (sepenuhnya virtual) | Rp420.000 | Logika gerbang, olah, dan verifikasi diuji pada 11 skenario tanpa membeli perangkat atau bahan kimia | §5, §6.4 |
| Perangkat satu titik penaatan (opsi A, marketplace) | ±Rp180,8–238,6 juta, sekali | Batas bawahnya hampir setara satu temuan Fe 10 mg/L (Rp157,5 juta); seluruhnya di bawah satu temuan Mn 14 mg/L (Rp525 juta); denda melampaui baku mutu paling banyak Rp3 miliar per pelanggaran | §10.2, §10.3 |
| Proksi Fe/Mn dari sensor murah dan kamera | Termasuk opsi A | Pemicu uji lab Fe/Mn tanpa analyzer kolorimetri daring, yang harganya tidak dipublikasikan vendor | §2.1, [T26] |
| Dosis kapur per batch dari jar-test | Kapur ±Rp2.700–4.700 per m³ yang ditahan: ±Rp0,28–0,49 juta untuk kejadian 30 menit (±104 m³), sampai ±Rp5,5–9,4 juta bila KP4 penuh 2.000 m³; lab Fe + Mn Rp100.000 per sampel | Kapur hanya dipakai untuk air yang ditahan di KP4, dengan dosis dari jar-test batch itu, bukan takaran tetap | §4.3, §10.4 |
| Manfaat lingkungan (di simulator) | – | AAT pH 2,57 (S1) ditahan dengan 0,00 m³ air tidak memenuhi baku mutu yang lolos ke sungai | §6.4 |

Batasan: masa balik modal belum dapat dihitung karena frekuensi kejadian per titik penaatan belum diketahui (§10.6); CAPEX belum memuat pekerjaan sipil, bak larutan, dan PPN; manfaat lingkungan berasal dari simulator, bukan pengukuran lapangan.

### 10.8 Manfaat dan Keterlibatan Masyarakat (Rencana)

Pihak yang paling terdampak oleh air tambang yang lolos adalah masyarakat hilir yang memakai air sungai. Manfaat langsungnya: air yang tidak memenuhi baku mutu ditahan sebelum masuk sungai, termasuk Fe dan Mn yang tidak dipantau SPARING (§2.1). Perlu dicatat bahwa baku mutu outlet (Fe 7, Mn 4 mg/L) jauh di atas batas air sungai atau air bersih (Fe 0,3, Mn 0,1 mg/L), sehingga air yang lolos baku mutu outlet pun belum tentu aman dipakai langsung warga.

Semua butir di bawah ini adalah **rencana**. Belum ada mitra, desa, sekolah, atau perusahaan yang dihubungi, dan belum ada kesepakatan.

| Rencana | Peran masyarakat atau komunitas | Kaitan dengan sistem |
| :-- | :-- | :-- |
| Papan informasi dan dashboard publik ringkas | Warga dan pemerintah desa dapat melihat status gerbang dan riwayat kejadian penahanan | Ringkasan dari log kejadian (§4.10); bukan data kepatuhan resmi |
| Kanal laporan warga hilir | Warga mengirim laporan dan foto bila air sungai tampak oranye atau keruh | Laporan memicu sampel Fe/Mn tambahan, menutup sebagian celah pemicu logam (§4.4, §8) |
| Teknisi lokal | SMK atau politeknik setempat dilatih merawat sensor, membersihkan kamera dan rambu duga, serta membantu kalibrasi TSS–turbiditas (≥ 20 pasang sampel, §4.11) | Perawatan sensor adalah syarat keandalan L1/L2 |
| Laboratorium daerah | Laboratorium lingkungan setempat menguji Fe/Mn per batch dan sampel harian | Jeda lab menentukan kebutuhan KP4 (§4.3) |
| Pendanaan lewat PPM | Pemegang IUP/IUPK wajib menyusun rencana induk pengembangan dan pemberdayaan masyarakat (PPM) di sekitar WIUP; sejak PP 39/2025, rencana induk itu mengacu pada cetak biru PPM gubernur, dijabarkan dalam program tahunan di RKAB, dan dikonsultasikan dengan pihak terkait termasuk masyarakat adat [R18]; pelatihan teknisi dan kanal laporan warga dapat diusulkan sebagai bagian program itu | Kesesuaian dengan cetak biru PPM provinsi belum diperiksa |
| Kode terbuka | Kampus dan komunitas dapat memakai, menguji, dan mengembangkan simulator | Repositori direncanakan dibuka publik setelah proposal final |

Indikator yang diusulkan bila dijalankan: jumlah laporan warga yang ditindaklanjuti dengan uji lab, waktu tanggap laporan, dan jumlah teknisi lokal yang terlatih. Indikator ini belum diukur.

---

## 11. Tim dan Pembagian Peran

Pembagian tugas mengikuti rencana kerja tim (slide *Next steps* pada dek brainstorming).

| Anggota | Tanggung jawab |
| :-- | :-- |
| Titanio Yudista | Daftar aset 3D (kolam bertingkat, saluran keluar, gerbang outlet, rambu duga, silo kapur, pompa); simulator inti (kimia AAT, pengapuran, pengendapan), interlock, aturan pemicu Fe/Mn, dan dashboard ujung-ke-ujung, termasuk demo empat bejana (S11); pemodelan aset di Blender (via mcp-for-blender) dan ekspor glTF ke Three.js; desain dan prototipe antarmuka operator di Figma (§4.12) |
| Muhammad Wildan Irsyadulloh | Penghubung *state* simulator ke animasi 3D (gerbang, warna air, muka air KP4, pompa) lewat WebSocket; render citra rambu duga dengan variasi kondisi air dan cahaya untuk data latih kamera; wawancara operator IPAL untuk menguji prototipe antarmuka (§4.12) |

---

## Daftar Rujukan

Nomor [T] mengikuti nomor di komentar kode sumber; nomor yang tidak muncul tidak dikutip di proposal ([T9] dan [T21] sama dengan [R5] dan [R11]; [G13] dan [G16] tidak dipakai lagi). Sesuai ketentuan panitia (referensi terbit maksimal 5 tahun terakhir), rujukan dibagi tiga: rujukan pustaka terbit 2022–2026, dasar hukum yang masih berlaku, dan rujukan teknis dasar yang lebih tua. Rujukan teknis dasar tetap dicantumkan karena klaim di naskah bersandar padanya; menghapusnya akan membuat klaim itu tanpa sumber. Deck yang diserahkan hanya memuat rujukan pustaka 2022–2026.

**Rujukan pustaka (terbit 2022–2026; halaman web tanpa tanggal terbit dihitung dari tanggal akses November 2026)**

- **[R12]** Kementerian ESDM, Siaran Pers No. 008.Pers/04/SJI/2025, "Kinerja Sektor ESDM 2024", 3 Februari 2025. https://www.esdm.go.id/id/media-center/arsip-berita/kinerja-sektor-esdm-2024-lampui-target-penuhi-kebutuhan-domestik-dan-tingkatkan-ketahanan-energi-
- **[R13]** Kementerian ESDM, Siaran Pers No. 002.Pers/04/SJI/2026, "Capaian Positif Tahun 2025", 9 Januari 2026. https://www.esdm.go.id/id/media-center/arsip-berita/capaian-positif-tahun-2025-negara-hadir-penuhi-kebutuhan-energi-masyarakat
- **[R14]** Indonesian Mining Association (mengutip Bloomberg Technoz, data Kementerian ESDM), "ESDM: IUP Mineral dan Batu Bara Capai 4.252 per November 2025", 5 Desember 2025. https://ima-api.org/esdm-iup-mineral-dan-batu-bara-capai-4-252-per-november-2025/
- **[R19]** APBI-ICMA (mengutip Bloomberg Technoz). (2026, 29 Maret). Relaksasi berakhir 31 Maret, ESDM restui 580 RKAB batu bara. https://apbi-icma.org/media-article/relaksasi-berakhir-31-maret-esdm-restui-580-rkab-batu-bara (berita; Dirjen Minerba: sekitar 580 RKAB perusahaan batu bara disetujui per 27 Maret 2026; tangkapan layar 20 November 2026 di `docs/references/`)
- **[T1]** Azhari, P. S., Rande, S. A., & Adnyano, A. A. I. A. (2023). Study of Total Suspended Solid (TSS) Reduction in Coal Mine Water Management in Block III of PT. Antang Gunung Meratus. *Journal of Applied Sciences, Management and Engineering Technology*, 4(2), 86–93. https://pdfs.semanticscholar.org/a51b/8092b66f03fa51ddc71fa27713cad35109d7.pdf (Tabel 2: debit 3,0 m³/s dan TSS 1.067 mg/L pada 20–22 Juli 2022, tercatat identik tiga hari; penyebab lonjakan tidak dinyatakan)
- **[T2]** Naufal, R., & Asrifah, R. D. (2026). Efektivitas Pengolahan Aktif-Pasif Kapur dan Wetland terhadap Parameter pH dan Mangan Air Asam Tambang. *KURVATEK*, 11(1), 101–110. https://doi.org/10.33579/krvtk.v11i1.6439 ; PDF: https://journal.itny.ac.id/index.php/krvtk/article/download/6439/2266/18634
- **[T3]** Maulida, S. A., & Purwanti, I. F. (2023). Kajian Pengolahan Air Asam Tambang Industri Pertambangan Batu Bara dengan Constructed Wetland. *Jurnal Teknik ITS*, 12(1). https://pdfs.semanticscholar.org/3452/37d20e0b3cce6523db6bae4963737f941737.pdf
- **[T4]** Magdalena, H., Sitepu, A. A., & Winarno, A. (2024). Studi Penurunan Konsentrasi Air Limbah Penambangan Batubara pada Sump Pit A2 di PT. Indomining, Sanga-Sanga. *Jurnal Chemurgy*, 8(1), 17–26. https://e-journals.unmul.ac.id/index.php/TK/article/download/10675/pdf
- **[T5]** Perly, R., Cahyono, Y. D. G., & Sari, A. S. (2024). Evaluasi Pengelolaan Buangan Air Asam Tambang Berdasarkan pH dan TSS pada Settling Pond 04 Pit AJE Blok Central PT. Angsana Jaya Energi Kabupaten Tanah Bumbu Kalimantan Selatan. *Jurnal Pertambangan dan Lingkungan*, 5(2), 72–80. https://doi.org/10.31764/jpl.v5i2.25908
- **[T6]** Rahmi, H., Nelvi, A., & Situmorang, B. (2023). Pengaruh Fly Ash dan Kapur Tohor terhadap Kualitas Air Asam Tambang (pH dan TSS) di PT. Bara Prima Pratama. *E-Journal Teknologi Infrastruktur*, 2(1). https://jurnal.upb.ac.id/index.php/ft/article/download/356/314/770
- **[T7]** Sukamto, P., Widodo, S., Nawir, A., & Thamsi, A. B. (2023). Pemantauan dan Pengelolaan Air pada Tambang Batubara PT Bukit Makmur Mandiri Utama Kabupaten Berau Provinsi Kalimantan Timur. *Journal of Mining Insight*, 1(1), 1–7. https://doi.org/10.58227/jmi.v1i1.32
- **[T8]** Sairuddin, R. M., Rachmanto, T. A., & Maulana, A. D. (2026). Analisis Efektivitas Settling Pond dalam Menurunkan Mutu Air Limbah Tambang Bijih Bauksit. *Jati Emas*, 10(2). https://pdis-jatim.or.id/index.php/jatiemas/article/download/509/303 (tambang bauksit; dipakai hanya sebagai pembanding pengendapan TSS)
- **[T22]** Hach. *Solitax sc Turbidity & Suspended Solids Sensors*, lembar data DOC053.53.35118 (rev. 2025). https://cdn.hach.com/7FYZVWYB/at/sr4bggrc2nbjgh595tmbfhg7/DOC0535335118-Solitax_sc.pdf
- **[T23]** Hach, halaman produk Solitax ts-line sc LXV423.99.10100 (harga "Contact Us"), diakses November 2026. https://www.hach.com/p-solitax-ts-line-sc-turbidity-0001-4000-ntu-and-suspended-solids-0001-50-gl-immersion-probe-with-wiper-pvc/LXV423.99.10100
- **[T26]** Hach, halaman produk EZ1024sc Iron Colorimetric Analyzer, diakses November 2026. https://www.hach.com/p-ez1024sc-iron-colorimetric-analyzer-1-stream-4x-ma-output/EZ1024.9700140T
- **[T27]** Droujko, J., & Molnar, P. (2022). Open-source, low-cost, in-situ turbidity sensor for river network monitoring. *Scientific Reports*, 12, 10341. https://doi.org/10.1038/s41598-022-14228-4
- **[G2]** Supriyanto, A. S., Husni, A., & Nursani, R. (2025). Analisis Pengendalian Air Asam Tambang Menggunakan Kapur Tohor pada KPL AL-14 (Taman) Site Tambang Air Laya PT Bukit Asam Tbk. *Blantika: Multidisciplinary Journal*, 3(12), 1856–1874. https://doi.org/10.57096/blantika.v3i12.471 (teks lengkap dibaca: biaya aktual Rp381,6 juta/bulan, ideal Rp224,64 juta/bulan)
- **[G4]** Hansen, B. D., Hansen, T. B., Moeslund, T. B., dkk. (2022). Data-Driven Drift Detection in Real Process Tanks: Bridging the Gap between Academia and Practice. *Water*, 14(6), 926. https://doi.org/10.3390/w14060926
- **[G5]** ONNX Runtime (Microsoft), dokumentasi dan repositori, diakses November 2026. https://onnxruntime.ai/ ; https://github.com/microsoft/onnxruntime
- **[G8]** three.js, repositori dan dokumentasi, diakses November 2026. https://github.com/mrdoob/three.js
- **[G9]** ahujasid/mcp-for-blender (GitHub), lisensi MIT; diperiksa 6 November 2026 (versi 2.2.7). https://github.com/ahujasid/mcp-for-blender
- **[G10]** PT SUCOFINDO, halaman layanan Pengujian dan Analisis serta Konsultasi (SPARING), diakses 11 November 2026. https://sucofindo.co.id/id/layanan/pengujian-dan-analisis ; https://sucofindo.co.id/id/layanan/konsultasi
- **[G11]** Antara News, "KLHK dipisah jadi dua kementerian baru", Oktober 2024. https://kalbar.antaranews.com/berita/602469/klhk-dipisah-jadi-dua-kementerian-baru
- **[G12]** Toh Arlim, M., Sukaridhoto, S., Al Rasyid, M. U. H., Fajrianti, E. D., Saifullah, F., & Hidayat, W. N. (2026). Development of an Automated Jar Testing System Based on the Internet of Things (IoT) with 3D Web Visualization. *JITEKI*, 12(1), 46–61. https://doi.org/10.26555/jiteki.v12i1.32077
- **[G14]** Chavhan, N., Bhattad, R., Khot, S., dkk. (2025). APAH: An autonomous IoT driven real-time monitoring system for industrial wastewater. *Digital Chemical Engineering*. https://doi.org/10.1016/j.dche.2025.100217
- **[G15]** Bo, L., Liu, Y., Zhang, Z., Zhu, D., & Wang, Y. (2022). Research on an Online Monitoring System for Efficient and Accurate Monitoring of Mine Water. *IEEE Access*, 10, 18743–18756. https://doi.org/10.1109/ACCESS.2022.3151244
- **[G17]** Balai Laboratorium Kesehatan Masyarakat Palembang, halaman tarif layanan (tarif PNBP; parameter Fe dan Mn, waktu analisis paket air limbah 10 hari kerja), diakses November 2026. https://labkesmas-palembang.go.id/tarif_layanan
- **[G20]** Pinnacle Hire. (t.t.). Automated Lime Dosing Unit LDU-50, diakses November 2026. https://www.pinnaclehire.com.au/product/automated-lime-dosing-unit-ldu-50/ (halaman vendor)
- **[G21]** Reynolds Bauhm. (t.t.). pH correction for mining, diakses November 2026. https://reynoldsbauhm.co.uk/ph-mining (halaman vendor)
- **[G22]** Hach. (t.t.). EZ Series Manganese Analysers (EZ1025sc, EZ2725sc), diakses November 2026. https://my.hach.com/ez-series-analysers/ez-series-manganese-analysers/family?productCategoryId=59429629660 (halaman vendor)
- **[G23]** Hach. (t.t.). Claros Process Management, diakses November 2026. https://uk.hach.com/digital-solutions/claros/solutions/process-management (halaman vendor)
- **[G24]** Cetaqua. (t.t.). DeepFlow monitors water quality using artificial intelligence, diakses November 2026. https://www.cetaqua.com/en/deepflow-monitors-water-quality-using-artificial-intelligence/
- **[G27]** CN Utility Model 215559231 U. *Automatic dosing flow control device for underground coal mine wastewater treatment*. https://patents.google.com/patent/CN215559231U/en
- **[G28]** PT Amman Mineral Nusa Tenggara (Inventor: Subhan, M., Firmansyah, Ridwan, A., Budianto, & Paramita, A. N. O.). (2023). *Sistem Pengatur Aliran Air Asam Tambang pada Daerah Reklamasi*. Paten Sederhana Indonesia IDS000006893 B, diberi 10 November 2023 (Permohonan S00202303920; pengumuman 2023/S/01492). Salinan: `docs/references/paten/S00202303920-B-IDS000006893.pdf`
- **[G29]** PT Jorong Barutama Greston (Inventor: Suwondo, Damali, M., Siregar, E. W., & Rakhman, R.). (2022). *Sistem Pencampuran Kapur Bertenaga Surya untuk Pengolahan Air Asam Tambang*. Permohonan Paten Sederhana Indonesia S00202203994 A, IPC B01F 7/12 (pengumuman 2022/S/00591). Salinan: `docs/references/paten/S00202203994-A.pdf`
- **[G31]** Politeknik Negeri Semarang (Inventor: Suharjono, A., dkk.). (2026). *Sistem Pemantauan Kualitas Air Limbah dengan Pendukung Keputusan Terintegrasi Berbasis Artificial Intelligence of Things (AIoT)*. Paten Sederhana Indonesia IDS000013392 B, diberi 12 Mei 2026 (Permohonan S00202513265; pengumuman 2025/S/04860). Salinan: `docs/references/paten/S00202513265-B-IDS000013392.pdf`
- **[G32]** Politeknik Elektronika Negeri Surabaya (Inventor: Sukaridhoto, S., Rante, H., Hardiansyah, F. F., Widyatmoko, N., Toh-Arlim, M., & Saifullah, F.). (2025). *Sistem Otomatisasi Jar Testing Berbasis Internet of Things (IoT) untuk Pengujian Efektivitas Koagulan dalam Pengolahan Air*. Paten Sederhana Indonesia IDS000011795 B, diberi 12 November 2025 (Permohonan S00202412587; pengumuman 2024/S/06280). Salinan: `docs/references/paten/S00202412587-B-IDS000011795.pdf`

**Dasar hukum (regulasi yang masih berlaku; bukan rujukan pustaka)**

- **[R1]** Keputusan Menteri Negara Lingkungan Hidup No. 113 Tahun 2003 tentang Baku Mutu Air Limbah bagi Usaha dan atau Kegiatan Pertambangan Batu Bara (Pasal 1, 2, 8, 10; Lampiran I–II). Salinan non-resmi: http://komara.weebly.com/uploads/6/5/3/7/6537907/f_kepmen_lh_113_2003_baku_mutu_air_limbah_pertambangan_batu_bara.pdf ; metadata: https://jdih.bandung.go.id/home/produk-hukum/peraturan-perundang-undangan-pusat/14376 . Angka baku mutu yang sama tercantum di Lampiran II.A Permen LHK 5/2022 [R5] (sumber resmi). (regulasi)
- **[R2]** Peraturan Menteri LHK No. P.93/MENLHK/SETJEN/KUM.1/8/2018 tentang Pemantauan Kualitas Air Limbah secara Terus Menerus dan Dalam Jaringan bagi Usaha dan/atau Kegiatan (Pasal 2, 5, 7, 12, 14; Lampiran I). https://peraturan.go.id/files/bn1236-2018.pdf (regulasi)
- **[R3]** Peraturan Menteri LHK No. P.80/MENLHK/SETJEN/KUM.1/10/2019 tentang Perubahan atas P.93/2018 (Pasal 1 angka 13, Pasal 2, Pasal 5; Lampiran II–III). https://peraturan.bpk.go.id/Download/156879/Permen%20LHK%20Nomor%20%2080%20Tahun%202019.pdf (regulasi)
- **[R4]** Keputusan Menteri LH/Kepala BPLH No. 3441 Tahun 2025 tentang Standar Sistem Pemantauan Air Limbah secara Terus Menerus dan Dalam Jaringan untuk Pemantauan Titik Penaatan Air Limbah, ditetapkan 23 Desember 2025 (Lampiran I butir 6.2.3, 6.2.6, 6.2.9; Lampiran II). Salinan diberikan mentor pada Checkpoint 2 dan disimpan di `docs/references/`; angka yang dikutip (interval 2 menit, kirim per jam, akurasi pH ±0,05, TSS dan debit ±10 %, waktu respons ≤ 60 detik, data harian 100 % atau 24 data) sudah dicocokkan dengan salinan itu. Per November 2026 teks resminya belum ditemukan di JDIH KLH/BPLH.
- **[R5]** Peraturan Menteri LHK No. 5 Tahun 2022 tentang Pengolahan Air Limbah bagi Usaha dan/atau Kegiatan Pertambangan dengan Menggunakan Metode Lahan Basah Buatan (Pasal 2, 6, 12, 13; Lampiran I; Lampiran II.A). https://peraturan.bpk.go.id/Download/204994/permen%20LHK%20No.%205%20Tahun%202022.pdf
- **[R6]** Peraturan Pemerintah No. 22 Tahun 2021 tentang Penyelenggaraan Perlindungan dan Pengelolaan Lingkungan Hidup (Pasal 138 ayat (2) huruf g dan h, 514, 528). https://peraturan.bpk.go.id/Details/161852/pp-no-22-tahun-2021 (regulasi)
- **[R7]** JDIH BPK, Permen LH/BPLH No. 12 Tahun 2025 (baku mutu air limbah sektor lain; bukan aturan SPARING). https://peraturan.bpk.go.id/Details/345623/permen-lhbplh-no-12-tahun-2025
- **[R8]** Peraturan Menteri LH/Kepala BPLH No. 7 Tahun 2025 tentang Program Penilaian Peringkat Kinerja Perusahaan dalam Pengelolaan Lingkungan Hidup (PROPER), Lampiran I hlm. 40–42. https://jdih.kemenlh.go.id/admin/storage/dokumen_hukum/68d3f69e60868.pdf
- **[R9]** Peraturan Pemerintah No. 36 Tahun 2024 tentang Jenis dan Tarif atas Jenis PNBP yang Berlaku pada Kementerian LHK (Pasal 9; Penjelasan Pasal 9; Lampiran XII.A). https://sipnbp.phl.kehutanan.go.id/v2/peraturan/PP_Nomor_36_Tahun_2024.pdf
- **[R10]** Peraturan Menteri LH/Kepala BPLH No. 6 Tahun 2026 tentang Pengawasan dan Sanksi Administratif Bidang Lingkungan Hidup (Pasal 43, 44, 46; Lampiran VII), berlaku 15 Juni 2026. https://peraturan.bpk.go.id/Details/351291/permen-lhbplh-no-6-tahun-2026
- **[R11]** Keputusan Menteri ESDM No. 1827 K/30/MEM/2018 tentang Pedoman Pelaksanaan Kaidah Teknik Pertambangan yang Baik (Lampiran II; Lampiran V huruf D angka 2 huruf g angka 3) dan huruf m), dicabut sebagian oleh Kepmen ESDM No. 111.K/MB.01/MEM.B/2024 (hanya Lampiran VI huruf D angka 4, pembukaan kembali area reklamasi; lampiran yang dikutip di sini tetap berlaku). https://jdih.esdm.go.id/dokumen/view?id=1805 ; https://jdih.esdm.go.id/dokumen/view?id=2443 (regulasi)
- **[R15]** Undang-Undang No. 32 Tahun 2009 tentang Perlindungan dan Pengelolaan Lingkungan Hidup (Pasal 80, 100). https://peraturan.bpk.go.id/Details/38771/uu-no-32-tahun-2009 (regulasi)
- **[R16]** Undang-Undang No. 1 Tahun 2026 tentang Penyesuaian Pidana (Lampiran I nomor 70). https://peraturan.bpk.go.id/Details/337869/uu-no-1-tahun-2026
- **[R17]** Undang-Undang No. 1 Tahun 2023 tentang Kitab Undang-Undang Hukum Pidana (Pasal 79). https://peraturan.bpk.go.id/Details/234935/uu-no-1-tahun-2023
- **[R18]** Peraturan Pemerintah No. 96 Tahun 2021 tentang Pelaksanaan Kegiatan Usaha Pertambangan Mineral dan Batubara (Pasal 179, 181), Pasal 179 sebagaimana diubah dengan Peraturan Pemerintah No. 39 Tahun 2025. https://pasal.id/peraturan/pp/pp-no-96-tahun-2021/pasal-179 ; https://peraturan.bpk.go.id/Download/393131/PP%20Nomor%2039%20Tahun%202025.pdf

**Rujukan teknis dasar (terbit sebelum 2022 atau tanpa tanggal; di luar batas 5 tahun, bukan rujukan pustaka deck)**

- **[T14]** SENES Consultants (1994). *Acid Mine Drainage – Status of Chemical Treatment and Sludge Management Practices*. MEND Report 3.32.1. https://mend-nedem.org/wp-content/uploads/3321.pdf (klasik)
- **[T15]** Stumm, W., & Lee, G. F. (1961). Oxygenation of Ferrous Iron. *Industrial and Engineering Chemistry*, 53(2), 143–146. https://www.gfredlee.com/SurfaceWQ/StummOxygenFerrous.pdf (klasik)
- **[T16]** Parkhurst, D. L., & Appelo, C. A. J. PHREEQC Version 3 manual, Example 9 (laju Singer & Stumm 1970). https://water.usgs.gov/water-resources/software/PHREEQC/documentation/phreeqc3-html/phreeqc3-71.htm ; sumber primer: Singer, P. C., & Stumm, W. (1970). *Science*, 167, 1121–1123. https://doi.org/10.1126/science.167.3921.1121 (klasik; semi-terverifikasi)
- **[T17]** Balintova, M., & Petrilakova, A. (2011). Study of pH Influence on Selective Precipitation of Heavy Metals from Acid Mine Drainage. *Chemical Engineering Transactions* (PRES'11). https://skoge.folk.ntnu.no/prost/proceedings/pres2011-and-icheap10/PRES11/217Balintova.pdf (klasik)
- **[T20]** Opitz, J., Alte, M., Bauer, M., & Peiffer, S. (2020). Quantifying iron removal efficiency of a passive mine water treatment system using turbidity as a proxy for (particulate) iron. *Applied Geochemistry*, 122, 104731. https://doi.org/10.1016/j.apgeochem.2020.104731 (klasik: sumber primer koefisien Fe partikulat–kekeruhan yang dipakai model S4; hanya abstrak dibaca)
- **[T24]** Hach. *pHD sc Digital Differential pH/ORP Sensors User Manual*, DOC023.52.03251 (Table 1). https://cdn.hach.com/7FYZVWYB/at/bmwq3hc7qv8t8xx8ms5m95/DOC0235203251Jun05.pdf (manual 2005, klasik)
- **[T28]** Christenson, H., Pope, J., Trumm, D., Uster, B., Newman, N., & Young, M. (2016). Manganese removal from New Zealand coal mine drainage using limestone leaching beds. *Proceedings IMWA 2016, Mining Meets Water – Conflicts and Solutions*, Freiberg. https://www.imwa.info/docs/imwa_2016/IMWA2016_Christenson_74.pdf (klasik)
- **[T29]** Watzlaf, G. R. (1990). Chemical inactivation of manganese in mine drainage (pelarutan kembali endapan Mn pada pH 8,5). West Virginia Surface Mine Drainage Task Force Symposium. https://www.wvmdtaskforce.com/wp-content/uploads/2015/12/90-watzlaf.pdf
- **[G1]** Bureau of Indian Standards, IS 3025 (Part 50):2001 (Reaffirmed 2006), Methods of Sampling and Test for Water and Waste Water — Part 50: Jar Test. https://archive.org/download/gov.law.is.3025.50.2001/is.3025.50.2001.pdf (standar)
- **[G3]** Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation Forest. *Proceedings of the 8th IEEE International Conference on Data Mining*, 413–422. https://doi.org/10.1109/ICDM.2008.17 (klasik)
- **[G6]** aqion, "Table of Diffusion Coefficients" (konduktivitas molar batas Λ⁰ pada 25 °C; nilai dari phreeqc.dat dan Vanýsek, P. (1992), "Equivalent Conductivity of Electrolytes in Aqueous Solution", *CRC Handbook of Chemistry and Physics*). https://www.aqion.de/site/diffusion-coefficients (sumber primer klasik)
- **[G7]** OASIS (2014). *MQTT Version 3.1.1*, OASIS Standard. https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/mqtt-v3.1.1.html (standar)
- **[G18]** Atlantic Pumps. (t.t.). Automated dewatering with turbidity monitoring (EnviroHub/Senteos di kuari Cemex). https://atlanticpumps.co.uk/case-study/automated-dewatering-turbidity/ (studi kasus vendor)
- **[G19]** Puslitbang tekMIRA, Kementerian ESDM. (2021). *Leaflet SPARING* (RTU pH, TSS, debit; daftar pemasangan). https://nas.tekmira.esdm.go.id/share.cgi/Leaflet%20Sparing%202021.pdf?ep=&fid=c8fe8e323fe74cc5928a2a3240bf4b30&open=normal&ssid=c8fe8e323fe74cc5928a2a3240bf4b30 (brosur instansi)
- **[G25]** US Patent 6,932,909 B2. *Method of treating mine drainage*. https://patents.google.com/patent/US6932909B2/en
- **[G26]** US Patent 8,834,725 B2. *Method for treating acid mine drainage*. https://patents.google.com/patent/US8834725B2/en
- **[G30]** Kemira Oyj (Inventor: Joensuu, I., Mäki, A., Piironen, M., & Halttunen, S.). (2021). *Pengukuran dan Pengontrolan Bahan Organik dalam Aliran Air Limbah*. Permohonan Paten Indonesia P00202103907 A (penerimaan 14 November 2019, prioritas FI 20185963 tanggal 14 November 2018; pengumuman 2021/PID/08702). Salinan: `docs/references/paten/P00202103907-A.pdf`
