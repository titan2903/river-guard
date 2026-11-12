# PROPOSAL PROYEK INOVASI IoT & EDGE AI

## RIVER-GUARD: Gerbang Titik Buang Air Limbah Tekstil Berbasis Sensor Multimodal, Edge AI, dan Jar-Test Otomatis

*Purwarupa sepenuhnya virtual: simulator fisika-kimia, node sensor IoT virtual, dan visualisasi 3D, tanpa perangkat fisik*

---

## 1. Ringkasan Eksekutif

Industri tekstil, termasuk batik dan pencelupan, menghasilkan air limbah yang tidak hanya bermasalah pada pH, tetapi juga pada **warna**. Baku mutu air limbah tekstil yang berlaku membatasi warna pada **200 Pt-Co** [R2]. Namun, parameter wajib Sistem Pemantauan Kualitas Air Limbah secara Terus Menerus dan Dalam Jaringan (SPARING) untuk industri tekstil hanya **pH, COD, TSS, amonia (NH₃-N), dan debit** [R1]. Artinya, ada parameter baku mutu yang tidak dipantau secara kontinu. Selain itu, SPARING berorientasi pada **pelaporan** dengan resolusi pemantauan 1 jam [R1]. SPARING tidak dirancang untuk **mencegah** air limbah yang gagal olah keluar dari titik buang. Singkatnya: **SPARING mencatat pelanggaran, RIVER-GUARD mencegahnya** (§2.1).

**RIVER-GUARD** mengusulkan lapis pencegahan tambahan di titik buang (*outfall*) IPAL milik pabrik. Sistem ini ditujukan untuk kejadian **tidak disengaja** seperti gangguan proses (*process upset*), kebocoran bahan kimia, atau kesalahan operasi IPAL. Cara kerjanya:

1. **Membaca** air limbah secara multimodal: sensor pH, konduktivitas/TDS, turbiditas, suhu, debit, dan COD *online* (estimasi), sensor warna spektral (estimasi Pt-Co, ditambah kanal spektral untuk mengenali corak yang berbeda dari standar Pt-Co), serta kamera untuk tutupan busa.
2. **Mengalihkan** aliran ke tangki karantina ketika salah satu parameter keluar dari batas aman. Keputusan ini dibuat oleh **interlock deterministik** sebagai lapis keselamatan utama, ditambah **Edge AI** sebagai lapis deteksi tambahan.
3. **Mengolah** air di tangki karantina melalui netralisasi dan koagulasi. Dosis ditentukan dengan **jar-test otomatis**, bukan ditebak dari pH saja, karena kebutuhan bahan penetral sangat bergantung pada kapasitas penyangga air limbah.
4. **Memverifikasi** sebelum air dilepas. Jika air memenuhi baku mutu, air dilepas ke sungai. Jika tidak, air **dikembalikan ke inlet IPAL**.

Karena keterbatasan anggaran dan keselamatan (tidak mungkin menguji dengan limbah industri sungguhan), purwarupa dibangun **sepenuhnya virtual**: **simulator berbasis persamaan fisika-kimia**, **node sensor IoT virtual** yang mengirim data melalui MQTT, dan visualisasi 3D. Tidak ada perangkat fisik. Skema *topic/payload* MQTT dirancang sama dengan yang akan dipakai perangkat fisik, sehingga pada tahap lanjutan sumber data dapat diganti ke sensor nyata tanpa mengubah dashboard dan modul AI.

**Hasil awal di simulator (§6.4).** Di bawah asumsi model, lonjakan asam kuat pH 2 dialihkan sehingga tidak ada air tidak memenuhi baku mutu yang lolos ke sungai (0 m³ pada jarak sensor–gerbang 31 m). Jar-test otomatis melepas batch air ber-penyangga 57–174 menit lebih cepat daripada kontrol PID (uji berpasangan Wilcoxon, bermakna), sedangkan dosis yang ditebak ML dari sensor saja berlebihan (pH tangki sampai ±12,3). Edge AI menangkap zat warna biru di bawah ambang interlock, busa, dan sensor pH macet. Pada kebijakan dasar, 2,0% batch yang tidak memenuhi baku mutu tetap dilepas, terutama karena galat uji lab. Dengan margin pada hasil lab, batas TSS yang lebih ketat, dan uji lab untuk semua parameter, lepas palsu turun ke 2 dari 14.490 batch, tetapi dua dari tiga batch yang sebenarnya memenuhi ikut ditahan; target nol mutlak belum tercapai. Deteksi drift sensor pH menjadi andal setelah memakai elektroda pH kedua. Semua hasil ini belum divalidasi dengan perangkat atau limbah nyata.

Rincian ide inovasi dan keunikannya dijelaskan di §9. Pengguna, pembayar, estimasi biaya, dan risiko sanksi yang dicegah dibahas di §10.

Luaran proyek:
1. **Purwarupa**: simulator RIVER-GUARD (model fisika-kimia + node sensor virtual + visualisasi 3D).
2. **Sistem aplikasi**: *Command Center Dashboard* (telemetri, status gerbang, status tangki, log kejadian).
3. **Metode**: arsitektur proteksi berlapis (interlock + Edge AI) dan prosedur dosing berbasis jar-test otomatis, **dibandingkan terhadap baseline** konvensional.

---

## 2. Latar Belakang dan Rumusan Masalah

### 2.1 Latar Belakang

**a. Regulasi dan celah pemantauan.**
- Permen LHK No. P.93/MENLHK/SETJEN/KUM.1/8/2018 sebagaimana diubah dengan Permen LHK No. P.80/MENLHK/SETJEN/KUM.1/10/2019 mewajibkan SPARING bagi sejumlah sektor, termasuk **industri tekstil dengan debit ≥ 1.000 m³/hari** [R1].
- Parameter SPARING untuk tekstil adalah pH, COD, TSS, amonia (NH₃-N), dan debit, dengan pemantauan setiap 1 jam dan data harian dianggap sahih bila minimal 85% atau 20 data pembacaan sah [R1].
- Baku mutu air limbah tekstil kini diatur dalam **Permen LH/BPLH No. 12 Tahun 2025**, yang mencabut ketentuan tekstil pada Permen LH No. 5/2014 jo. Permen LHK P.16/2019 [R2]. Baku mutu tersebut mencakup antara lain pH 6–9, COD 115–150 mg/L, TSS 30–50 mg/L (tergantung debit), dan **warna 200 Pt-Co** [R2]. Peraturan ini berlaku sejak diundangkan pada 9 September 2025, tetapi usaha tekstil yang sudah memiliki Persetujuan Lingkungan dan/atau SPPL diberi waktu paling lama 2 tahun untuk menyesuaikan diri (Pasal 4) [R2]. Sampai sekitar September 2027, sebagian pabrik masih bisa berada dalam masa penyesuaian.
- **Warna termasuk baku mutu tetapi tidak termasuk parameter SPARING tekstil.** Di sinilah kamera berguna sebagai sensor tambahan berbiaya rendah.
- Sejak Oktober 2024, urusan lingkungan hidup ditangani oleh **Kementerian Lingkungan Hidup/Badan Pengendalian Lingkungan Hidup (KLH/BPLH)**, terpisah dari Kementerian Kehutanan [R3]. Proposal ini merujuk ke nomenklatur tersebut.

**Pembeda dari SPARING: mencatat vs mencegah.** SPARING mengukur pH, COD, TSS, amonia, dan debit, dengan pemantauan setiap 1 jam untuk pelaporan kepatuhan [R1]. Ketika SPARING mencatat nilai di atas baku mutu, air tersebut **sudah keluar** ke badan air; catatan itu menjadi bukti pelanggaran, bukan pencegahnya. RIVER-GUARD bekerja di titik buang **sebelum** gerbang: pembacaan sensor diputuskan dalam hitungan detik, aliran yang tidak aman dialihkan ke tangki karantina, diolah, lalu diverifikasi sebelum dilepas atau dikembalikan ke inlet IPAL. RIVER-GUARD juga membaca warna, yang termasuk baku mutu tetapi tidak dipantau SPARING tekstil. RIVER-GUARD **melengkapi**, tidak menggantikan, SPARING: kewajiban SPARING tetap berlaku, dan data RIVER-GUARD tidak dimaksudkan sebagai data kepatuhan resmi.

**b. Keterbatasan sensor celup.**
- Sensor pH tidak melihat warna dan busa. Air limbah pewarna bisa ber-pH netral tetapi tetap melampaui baku mutu warna.
- Elektroda pH rentan *fouling* (tertutup lendir, kerak, atau biofilm). Besarnya pengaruh fouling bergantung pada kondisi lapangan, sehingga di simulator dimodelkan sebagai variabel. Sensor kotor tidak selalu rusak total; ia bisa **lambat** dan **menyimpang**. Ini sulit dideteksi dengan pemeriksaan rentang nilai sederhana.

**c. Kebutuhan bahan penetral tidak dapat ditentukan dari pH saja.**
Dua air limbah dengan pH yang sama bisa memerlukan dosis NaOH yang sangat berbeda. Contoh perhitungan kesetimbangan (bukan data lapangan):
- Larutan HCl pH 3 → perlu ±1 mmol NaOH per liter untuk mencapai pH 7.
- Larutan asam asetat (pKa 4,76) pH 3 → konsentrasi total ±58 mmol/L, sehingga perlu **±58 mmol NaOH per liter**, sekitar 58 kali lebih banyak.

Karena kapasitas penyangga tidak diukur oleh sensor pH, model yang memprediksi dosis hanya dari pH akan gagal pada air limbah yang komposisinya berubah-ubah. Praktik pengolahan air menyelesaikan masalah ini dengan **jar-test**, yaitu menguji beberapa dosis pada sampel kecil lalu memilih dosis terendah yang memberi hasil memadai [R6].

**d. Koagulasi memerlukan pengendalian pH, tetapi PAC lebih toleran daripada tawas.**
Literatur menunjukkan PAC (*polyaluminium chloride*) umumnya mengonsumsi alkalinitas lebih sedikit dan menurunkan pH lebih sedikit dibanding tawas. Zona kerja PAC (netralisasi muatan dan *sweep coagulation*) juga lebih lebar dalam rentang dosis dan pH [R4, R5]. pH optimum tetap bergantung pada matriks air, sehingga perlu ditentukan lewat jar-test, bukan ditetapkan di muka.

### 2.2 Rumusan Masalah

1. **(Ketepatan keputusan)** Seberapa tepat gerbang titik buang memutuskan **lepas atau tahan**? Diukur sebagai laju **salah lepas** (air tidak memenuhi baku mutu tetapi dilepas), laju **salah tahan** (air memenuhi baku mutu tetapi ditahan), dan volume air tidak memenuhi baku mutu yang lolos per kejadian, terhadap jarak sensor–gerbang, waktu respons sensor, galat sensor, dan margin keputusan.
2. **(Kelayakan)** Berapa kapasitas tangki karantina, waktu siklus, kebutuhan bahan kimia, dan perkiraan biaya operasional (bahan kimia, uji laboratorium, pengelolaan sisa pereaksi B3) yang dibutuhkan IPAL tekstil kecil–menengah (debit 100–1.200 m³/hari), baik dengan laboratorium di lokasi maupun laboratorium luar? Apakah dosing berbasis **jar-test otomatis + umpan balik** menekan pemakaian bahan kimia dan waktu siklus dibanding kontrol PID biasa pada air limbah dengan kapasitas penyangga bervariasi?
3. **(Pendukung)** Apakah deteksi multimodal (sensor + kamera) dengan Edge AI **mendeteksi lebih cepat dan/atau lebih andal** dibanding interlock ambang tetap, terutama untuk kasus busa, warna yang tidak wajar tetapi di bawah ambang, dan sensor yang mengalami *drift* atau macet?

Komposisi ini mengikuti masukan mentor Checkpoint 2: satu pertanyaan tentang ketepatan keputusan dan satu tentang kelayakan menjadi inti, sedangkan nilai tambah Edge AI menjadi pertanyaan pendukung. Metrik pengolahan yang disarankan mentor, yaitu **waktu sampai memenuhi kriteria lepas** dan **persentase batch yang lolos pada siklus olah pertama**, diukur dalam RQ2 (§6.2). RQ3 tetap menjadi pertanyaan pendukung tentang nilai tambah Edge AI.

### 2.3 Ruang Lingkup dan Batasan

- **Pengguna sasaran:** operator IPAL industri tekstil. Sistem ditujukan untuk kejadian **tidak disengaja**. Deteksi pembuangan ilegal yang disengaja (*illicit discharge*) memerlukan pemantauan independen di badan sungai dan **di luar ruang lingkup** proposal ini.
- **Lingkungan pengujian:** sepenuhnya di simulator. **Tidak ada perangkat fisik dan tidak ada pengujian dengan limbah industri sungguhan.** Parameter model diambil dari literatur dan dinyatakan sebagai asumsi (§4.7).
- **Parameter yang tidak diukur langsung:** BOD, logam (krom), fenol, sulfida, amonia, serta minyak dan lemak tidak diukur oleh sensor yang dimodelkan; COD hanya diestimasi oleh sensor *online*. Amonia termasuk parameter SPARING tekstil [R1], tetapi tidak dimodelkan sebagai sensor di purwarupa ini. Pada simulator, nilainya berasal dari model. Pada penerapan nyata, parameter tersebut diperiksa berkala oleh laboratorium, dan batch yang hasil sensornya mendekati ambang memerlukan **verifikasi laboratorium (*grab sample*)** sebelum dilepas (§4.4).
- **Hasil evaluasi pada simulator** menunjukkan kinerja relatif terhadap baseline **di bawah asumsi model**, bukan jaminan kinerja di lapangan.
- **Kalibrasi sensor warna** hanya berlaku untuk zat warna yang dimodelkan (§4.7). Tanpa sampel zat warna nyata dari pabrik, tidak ada kalibrasi terhadap pengukuran laboratorium.

---

## 3. Tujuan dan Luaran

| Luaran | Wujud | Indikator capaian (terukur) |
| :-- | :-- | :-- |
| **1. Purwarupa** | Simulator RIVER-GUARD: model hidraulik saluran, kesetimbangan pH dengan penyangga, koagulasi/pengendapan, node sensor virtual, dan visualisasi 3D | Persamaan dan asumsi model terdokumentasi; visualisasi ≥ 30 FPS pada laptop uji (spesifikasi dicantumkan); node sensor virtual mengirim data lewat broker MQTT |
| **2. Sistem aplikasi** | *Command Center Dashboard* berbasis web | Menampilkan telemetri, status gerbang, isi tangki, dan log kejadian; sumber data dapat diganti (simulator ↔ perangkat fisik) tanpa perubahan kode karena skema MQTT sama |
| **3. Metode** | Arsitektur proteksi berlapis + dosing jar-test otomatis | Hasil perbandingan terhadap baseline pada set skenario uji (§6), dilaporkan beserta batasannya |

---

## 4. Arsitektur dan Metodologi

### 4.1 Tata Letak Sistem

```mermaid
flowchart LR
    IPAL["IPAL pabrik"] --> S["Titik ukur S<br/>sensor + kamera"]
    S -->|"saluran sepanjang L"| G{"Gerbang 3-arah G"}
    G -->|normal| R["Sungai"]
    G -->|alih| T["Tangki karantina T"]
    T --> P["Netralisasi + koagulasi<br/>(dosis dari jar-test)"]
    P --> V{"Verifikasi<br/>kriteria lepas"}
    V -->|lolos| R
    V -->|gagal| IPAL
```

### 4.2 Menentukan Jarak Sensor ke Gerbang (Pengganti Klaim "< 100 ms")

Waktu inferensi AI di CPU hanya beberapa milidetik dan **bukan** faktor pembatas. Faktor pembatasnya adalah waktu respons sensor, interval pengukuran, dan waktu gerak pintu. Selama waktu tersebut air terus mengalir, sehingga titik ukur harus ditempatkan cukup jauh di hulu gerbang:

```
L_min = v × (t_sensor + t_sampling + t_proses + t_konfirmasi + t_aktuasi)
```

| Simbol | Arti | Nilai di simulator |
| :-- | :-- | :-- |
| v | Kecepatan aliran di saluran | Variabel uji |
| t_sensor | Waktu respons sensor (t90) | Variabel; diperpanjang untuk mensimulasikan elektroda kotor |
| t_sampling | Interval pengukuran | 1 s (pengukuran internal; berbeda dengan interval pelaporan SPARING 1 jam) |
| t_proses | Inferensi + komunikasi MQTT | Diukur langsung (p95) |
| t_konfirmasi | Waktu konfirmasi deteksi sebelum gerbang bergerak (mis. beberapa pembacaan berturut-turut agar tidak memicu *false alarm*) | Variabel; lebih panjang untuk deteksi L2 berbasis kamera |
| t_aktuasi | Waktu pintu menutup penuh | Variabel; diambil dari datasheet aktuator yang dipilih |

*Contoh dengan asumsi:* v = 0,8 m/s, t_sensor = 15 s, t_sampling + t_proses ≈ 1 s, t_konfirmasi = 3 s, t_aktuasi = 20 s → L_min ≈ 31 m. Jika jarak tersebut tidak tersedia, alternatifnya adalah **bak penahan (*holding sump*)** yang waktu tinggalnya ≥ total waktu tunda.

Metrik utama proteksi bukan "latensi", melainkan **volume air tidak memenuhi baku mutu yang lolos ke sungai per kejadian** sebagai fungsi L dan t_sensor (lihat §6). Uji yang bermakna adalah saat kondisi **menyimpang dari asumsi desain**, misalnya t_sensor sebenarnya membesar karena fouling, atau deteksi baru terjadi di L2. Simulator memungkinkan analisis sensitivitas ini.

### 4.3 Kapasitas Tangki Karantina

```
V_tangki ≥ Q_maks × t_kejadian_maks + V_sedang_diolah
t_siklus = t_olah + t_verifikasi
V_tunggu = Q × t_keputusan
```

*Contoh dengan asumsi:* pabrik berdebit 1.200 m³/hari (= 50 m³/jam; kategori > 1.000 m³/hari, wajib SPARING) yang mengalami kejadian 30 menit memerlukan **±25 m³** hanya untuk menampung satu kejadian. Selama satu siklus (pengadukan + flokulasi + pengendapan + verifikasi), tangki tidak bisa menampung kejadian berikutnya.

*Contoh menunggu hasil laboratorium:* jika gerbang tetap mengalihkan aliran sampai hasil COD laboratorium keluar (t_keputusan ≈ 3 jam), volume yang ditahan adalah 50 m³/jam × 3 jam = **150 m³** pada debit 1.200 m³/hari, atau ±12,5 m³ pada debit 100 m³/hari. Karena itu uji laboratorium hanya dipakai untuk batch di zona abu-abu (§4.4), dan kebutuhan tangki terhadap debit dianalisis dalam RQ2 (kelayakan). Jika sampel dikirim ke laboratorium luar, hasilnya biasanya baru keluar dalam hitungan hari (masukan mentor Checkpoint 2), sehingga batch zona abu-abu tertahan jauh lebih lama; kasus ini juga dianalisis dalam RQ2.

**Ukuran tangki menurut sumber hasil COD.** Ada dua cara kerja gerbang. (a) Gerbang hanya mengalihkan saat kejadian; isi tangki diverifikasi setelahnya, sehingga waktu verifikasi memperpanjang siklus, bukan volume. (b) Setiap batch ditahan sampai keputusan; volume = debit × waktu sampai keputusan. Waktu keputusan dengan COD sensor *online* diambil ±3 menit: waktu respons alat SPARING ≤ 60 detik dan data dikirim setiap 2 menit [R19]; pembulatannya asumsi. Lab luar 2 hari adalah asumsi untuk "hitungan hari". Nilai tanpa cadangan:

| Debit | (a) Kejadian 30 menit | (b) COD sensor *online* ±3 menit | (b) COD lab di lokasi 3 jam | (b) COD lab luar 2 hari |
| :-- | --: | --: | --: | --: |
| 100 m³/hari | 2,2 m³ | 0,2 m³ | 12,5 m³ | 200 m³ |
| 500 m³/hari | 10,8 m³ | 1,0 m³ | 62,5 m³ | 1.000 m³ |
| 1.000 m³/hari | 21,6 m³ | 2,1 m³ | 125 m³ | 2.000 m³ |
| 1.200 m³/hari | 25,9 m³ | 2,5 m³ | 150 m³ | 2.400 m³ |

Kolom (a) memakai Q × (30 menit + ±65 detik jeda deteksi, aktuasi, dan masa tahan gerbang, hasil simulator). Pada cara (b), aliran tidak berhenti selama uji, sehingga tangki pengisian dan tangki uji harus terpisah; jumlah dan ukurannya belum dihitung. COD sensor *online* hanya estimasi (galat dan bias warna, §4.7), sehingga batch zona abu-abu tetap memerlukan lab. Tabel ini dihasilkan ulang oleh `python -m riverguard_sim.evaluasi keputusan`.

**Waktu verifikasi menentukan siklus.** Tidak semua parameter baku mutu bisa diperiksa sebelum air dilepas:

| Kelompok parameter | Contoh | Peran sebelum pelepasan |
| :-- | :-- | :-- |
| Terukur sensor (menit) | pH, suhu, warna (sensor spektral), turbiditas/TSS (perkiraan), COD (estimasi sensor *online*; akurasi minimum sensor COD SPARING ±10% [R19], dapat terganggu warna zat celup) | Syarat lepas dengan margin k (§4.4) |
| Uji laboratorium cepat (jam) | COD metode refluks tertutup spektrofotometri: digestasi 2 jam pada 150 °C [R18], ditambah pendinginan dan pembacaan; total ±2,5–3 jam bila diuji di lokasi, atau hitungan hari bila dikirim ke laboratorium luar. Sisa pereaksi menjadi limbah B3 | Hanya untuk batch di zona abu-abu (§4.4); menambah t_verifikasi |
| Uji laboratorium berkala | BOD₅ (inkubasi 5 hari), amonia (juga dipantau SPARING [R1]), fenol, krom, sulfida, minyak dan lemak | **Bukan** syarat lepas per batch; dipantau berkala oleh laboratorium |

Pembagian ini mengikuti masukan mentor Checkpoint 2 dan tetap merupakan asumsi desain yang perlu dikonfirmasi dengan laboratorium lingkungan dan regulator. Sensor COD *online* virtual dikalibrasi berkala terhadap hasil laboratorium virtual, meniru ketentuan kalibrasi internal SPARING minimal sebulan sekali [R19]. t_verifikasi dimasukkan ke t_siklus, sehingga memengaruhi seberapa sering tangki penuh (S7).

**Batas estimasi COD *online*.** Estimasi COD dari absorbansi UV sudah diuji pada limbah tekstil, tetapi ada tiga batas yang memengaruhi desain gerbang:

- **Rentang validasi.** Pada limbah *printing* dan *dyeing*, estimasi COD dari spektrum UV divalidasi terhadap metode dikromat hanya pada COD 0–360 mg/L dan pH 2,45–9,22. Akurasinya dipengaruhi besar COD, pH, dan padatan tersuspensi [R36]. Ambang lepas COD (97,8–127,5 mg/L) masih di dalam rentang itu. Batch karantina ber-COD tinggi dan limbah pencelupan reaktif ber-pH di atas 9,2 berada di luar rentang, sehingga pemasangan nyata memerlukan kalibrasi lokal terhadap hasil lab di tiap pabrik, pengenceran untuk batch ber-COD tinggi, dan kompensasi kekeruhan.
- **Satu panjang gelombang vs spektrum penuh.** Untuk limbah pewarna, kalibrasi *partial least squares* (PLS) atas spektrum UV-Vis penuh dikembangkan karena metode satu panjang gelombang seperti UV254 kurang memadai [R37]. Simulator saat ini memodelkan sensor COD dengan galat ±10% ditambah bias warna (§4.7). Asumsi ini belum diuji dengan data nyata. Untuk pemasangan nyata, probe UV-Vis spektral dengan kalibrasi PLS lebih sesuai daripada sensor UV254 tunggal.
- **COD yang tidak terbaca UV.** Kanji dan PVA dari proses penganjian (*sizing*) menyerap UV sangat lemah, sehingga bagian COD ini tidak terbaca oleh estimasi UV maupun UV-Vis. Pada pabrik dengan proses penganjian atau penghilangan kanji (*desizing*), porsi COD ini perlu dipastikan lewat uji lab berkala, dan margin k untuk COD mungkin perlu lebih ketat.

**Skenario tangki hampir penuh** (mis. > 80%): alarm ke operator, sinyal permintaan pengurangan debit/penghentian proses ke pabrik, dan pencatatan kejadian. Sistem **tidak** melepas air belum terolah ke sungai demi mengosongkan tangki.

### 4.4 Logika Proteksi Berlapis

| Lapis | Implementasi | Fungsi |
| :-- | :-- | :-- |
| **L0 — Fail-safe** | Posisi default gerbang = **alih ke karantina** jika daya hilang, *heartbeat* MQTT putus > N detik (N = 3 s, asumsi desain), atau proses edge mati (*watchdog*) | Kegagalan sistem tidak berujung pada pelepasan ke sungai |
| **L1 — Interlock deterministik** | Ambang tetap pada pH, suhu, turbiditas, dan indeks warna, terpisah dari model AI | Lapis keselamatan utama; sederhana dan dapat diaudit |
| **L2 — Edge AI** | Klasifikasi warna/busa (kamera), deteksi anomali multivariat, deteksi *drift* sensor | Menangkap kasus yang tidak terdeteksi ambang tetap L1 (mis. busa, warna di bawah ambang tetapi tidak wajar, sensor macet) |

AI **tidak menggantikan** interlock; AI menambah cakupan deteksi. Keputusan alih = L0 **ATAU** L1 **ATAU** L2.

**Tiga jenis ambang yang berbeda fungsi** (nilai baku mutu dari [R2]):

| Ambang | Fungsi | Nilai |
| :-- | :-- | :-- |
| Ambang alih (L1) | Kapan air ditahan | pH < 6,3 atau > 8,7 (margin 0,3 dari baku mutu 6–9; **asumsi desain**, dapat disetel) ; suhu > 38 °C [R2]; turbiditas/indeks warna di atas ambang hasil kalibrasi |
| Setpoint proses | Target di tangki karantina | pH optimum koagulasi **hasil jar-test** batch tersebut |
| Kriteria lepas | Kapan air boleh ke sungai | Baku mutu acuan untuk IPAL sistem tersendiri [R2]: pH 6–9, suhu ≤ 38 °C, warna ≤ 200 Pt-Co; COD ≤ 150 / 125 / 115 mg/L dan TSS ≤ 50 / 40 / 30 mg/L untuk debit < 100 / 100–1.000 / > 1.000 m³/hari. **Lepas** hanya jika semua parameter gerbang (hasil sensor) ≤ k × baku mutu, dengan k = 0,8–0,9 (untuk pH: di dalam rentang dengan margin). **Zona abu-abu** (k × baku mutu < nilai ≤ baku mutu): air tetap ditahan dan sampel diuji laboratorium. **Di atas baku mutu:** olah ulang atau kembali ke inlet IPAL. Di simulator diperiksa dengan **jeda dan galat ukur** sesuai kelompok parameter (§4.3), bukan dari *ground truth* langsung |

Nilai k adalah asumsi desain dari masukan mentor Checkpoint 2. k yang lebih kecil menurunkan salah lepas, tetapi menaikkan salah tahan dan beban laboratorium; trade-off ini diukur pada RQ1 (§6.2). Lampiran I [R2] tidak menyebut kelas untuk debit tepat 100 atau 1.000 m³/hari; di simulator debit tersebut memakai kelas yang lebih ketat (asumsi).

**Gerbang per batch dan verifikasi berkala beserta margin keamanan.** Tabel ini sama dengan logika verifikasi di simulator (`verifikasi.py`) pada k = 0,85. Margin keamanan = selisih antara batas lepas langsung dan baku mutu: 15% untuk parameter berbatas atas, 0,3 satuan pH di kedua sisi.

| Parameter | Baku mutu [R2] | Lepas langsung (margin) | Zona abu-abu: tahan + uji lab | Tolak: olah ulang / kembali ke inlet IPAL | Diukur dengan | Waktu hasil |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| pH | 6–9 | 6,3–8,7 (±0,3) | 6,0–6,3 atau 8,7–9,0 | < 6 atau > 9 | Sensor pH | Detik |
| Suhu | ≤ 38 °C | ≤ 32,3 °C (15%) | 32,3–38 °C | > 38 °C | Sensor suhu | Detik |
| Warna | ≤ 200 Pt-Co | ≤ 170 Pt-Co (15%) | 170–200 Pt-Co | > 200 Pt-Co | Sensor spektral (estimasi, §4.11) | Detik |
| COD | ≤ 150 / 125 / 115 mg/L | ≤ 127,5 / 106,3 / 97,8 mg/L (15%) | Sampai baku mutu | Di atas baku mutu | Sensor *online* (estimasi); konfirmasi lab | Menit; lab 2,5–3 jam |
| TSS | ≤ 50 / 40 / 30 mg/L | ≤ 42,5 / 34 / 25,5 mg/L (15%) | Sampai baku mutu | Di atas baku mutu | Perkiraan dari turbiditas; konfirmasi lab | Menit; lab (di simulator: jeda sama dengan COD) |
| BOD₅, amonia, fenol, krom, sulfida, minyak dan lemak | Sesuai Lampiran I [R2] | **Bukan syarat lepas per batch** | – | – | Laboratorium berkala | BOD₅ 5 hari; lainnya bergantung metode |

Tiga nilai COD dan TSS berlaku untuk debit < 100 / 100–1.000 / > 1.000 m³/hari. Hasil lab dibandingkan langsung dengan baku mutu tanpa margin. Pada simulator, kebijakan ini masih menghasilkan lepas palsu ±2% pada batch yang sangat dekat baku mutu, karena hasil lab juga bergalat (RQ1, §6.2). Frekuensi uji berkala belum ditetapkan di proposal ini; frekuensinya perlu disepakati dengan laboratorium dan disesuaikan dengan persetujuan teknis pembuangan air limbah pabrik.

### 4.5 Pengolahan di Tangki Karantina: Jar-Test Otomatis

Tujuannya menentukan dosis **untuk batch yang sedang ditahan**, bukan menebak dari pH.

1. **Titrasi sampel kecil.** Sub-sampel (mis. 0,5–1 L) dititrasi bertahap dengan NaOH atau H₂SO₄ encer sambil diukur pH-nya, sehingga diperoleh **kurva titrasi batch tersebut**. Dosis penetral untuk tangki = hasil titrasi × (V_tangki / V_sampel).
2. **Jar-test koagulan.** Beberapa dosis PAC diuji pada sub-sampel yang sudah dinetralkan. Kamera menilai pembentukan flok, lalu turbiditas dan indeks warna diukur setelah pengendapan. Dosis yang dipilih adalah **dosis terendah yang memenuhi target** [R6].
3. **Eksekusi di tangki dengan umpan balik.** Dosis hasil jar-test diberikan sebagai dosis awal (*feedforward*), lalu dikoreksi bertahap oleh pengendali umpan balik: dosis kecil, aduk, tunggu, ukur. Langkah ini menangani selisih antara sampel dan isi tangki.
4. **Pengadukan dirancang dengan gradien kecepatan G, bukan RPM.** Nilai tipikal dari literatur: pengadukan cepat G ≈ 600–1.000 s⁻¹ selama puluhan detik; flokulasi bertahap dengan G menurun (mis. 80 → 40 → 20 s⁻¹) selama ±10–30 menit [R7, R8]. RPM aktual dihitung dari geometri tangki dan impeller.
5. **Pengendapan dan verifikasi.** Waktu endap ditentukan dari hasil jar-test (di simulator: variabel, diuji sensitivitasnya). Setelah itu kriteria lepas (§4.4) diperiksa. Jika gagal, air dikembalikan ke inlet IPAL.

**Peran ML di sini terbatas dan jujur:** model regresi boleh dipakai untuk **mempersingkat jar-test** (mengusulkan rentang dosis awal dari fitur sensor + kurva titrasi parsial). Model ini dievaluasi terhadap jar-test penuh dan PID biasa (§6).

**Batasan koagulasi:** koagulasi terutama menyisihkan fraksi tersuspensi dan koloid. Fraksi terlarut, termasuk sebagian pewarna dan COD terlarut, tidak tersisihkan seefektif itu. Karena itu ada jalur **kembali ke IPAL**: tangki karantina adalah penahan darurat, bukan pengganti IPAL.

**Lumpur** hasil koagulasi dikumpulkan dan dikelola sesuai ketentuan pengelolaan limbah dalam PP No. 22 Tahun 2021 [R17]. Klasifikasinya (B3/non-B3) perlu dipastikan berdasarkan lampiran peraturan tersebut dan karakteristik lumpur. Sisa pereaksi uji COD laboratorium juga menjadi limbah B3 (masukan mentor Checkpoint 2) dan masuk ke perkiraan biaya operasional (RQ2).

**Bahan kimia yang dimodelkan:** NaOH (basa), H₂SO₄ encer (asam), PAC (koagulan). Karena purwarupa virtual, tidak ada penanganan bahan kimia oleh tim.

### 4.6 Modul Deteksi (Edge AI)

Setiap modul **wajib dibandingkan dengan baseline sederhana**. Model yang lebih kompleks hanya dipertahankan jika terbukti lebih baik pada set uji.

| Modul | Metode utama | Baseline pembanding | Catatan kejujuran |
| :-- | :-- | :-- | :-- |
| **CV — warna & busa** | Segmentasi ruang warna HSV/LAB + morfologi (OpenCV) pada ROI saluran; klasifier ringan bila perlu | Ambang indeks warna tetap (L1) | Kamera **tidak** mengukur Pt-Co secara langsung. Di simulator, warna air dirender dari nilai warna model, lalu indeks warna dipetakan ke skala Pt-Co dengan kurva asumsi. Pemetaan ini **belum tervalidasi pada kamera nyata**. Menurut APHA 2120, metode Pt-Co ditujukan untuk air yang warnanya berasal dari bahan alami dan tidak berlaku untuk sebagian besar air limbah industri berwarna pekat, sedangkan metode ADMI mengukur warna tanpa bergantung pada corak [R20]. Karena itu keputusan warna memakai sensor spektral virtual (§4.8); kamera dipakai untuk busa dan sebagai pembanding. Uji memakai render dengan variasi pencahayaan dan sudut. YOLO hanya ditambahkan jika metode klasik terbukti tidak cukup; perhatikan lisensi Ultralytics (AGPL-3.0). |
| **Deteksi anomali multivariat** | Isolation Forest / autoencoder kecil pada fitur pH, konduktivitas, turbiditas, suhu, debit, indeks warna | Ambang tetap per parameter (L1) | Nilai tambah diukur dari kasus yang tidak tertangkap L1 dan dari *false alarm*. |
| **Deteksi *drift*/fouling sensor** | Konsistensi silang antar-sensor + pemantauan **waktu respons** terhadap perubahan bertahap | Aturan laju perubahan + rentang nilai | Waktu respons diukur dari reaksi sensor virtual terhadap perubahan bertahap; ambang "respons melambat" ditetapkan dari data simulator. |
| ***Soft-sensor* COD (opsional, P2)** | Regresi (mis. Random Forest/XGBoost) dari sensor murah + indeks warna | Regresi linear | Literatur menunjukkan estimasi COD dari pengukuran *inline* standar layak tetapi tidak sempurna [R9]. Tanpa data COD nyata dari pabrik, modul ini **hanya mendemonstrasikan pipeline**, dan hasilnya tidak dipakai sebagai dasar keputusan lepas. |

**Deployment edge.** Model diekspor ke ONNX dan dijalankan dengan ONNX Runtime di dalam container dengan batas sumber daya eksplisit (mis. `--cpus=1 --memory=1g`). Yang dilaporkan adalah latensi p50/p95 aktual. Tidak ada klaim kesetaraan dengan perangkat industri tertentu tanpa pengujian di perangkat tersebut.

### 4.7 Data dan Simulator

**Simulator fisika-kimia (Python)** adalah inti purwarupa. Visualisasi 3D hanya menampilkan state simulator ini.
- **Hidraulika:** aliran *plug-flow* sederhana di saluran sepanjang L dengan kecepatan v; gerbang dengan waktu aktuasi terbatas.
- **pH:** kesetimbangan muatan dengan asam kuat + asam lemah penyangga (jenis dan konsentrasi divariasikan per skenario), sehingga kurva titrasi berbeda per batch.
- **Koagulasi/pengendapan:** model semi-empiris sederhana (penyisihan turbiditas/warna sebagai fungsi dosis, pH, dan waktu). Parameternya **diambil dari data jar-test yang sudah terbit** [R4, R5, R13] dan dinyatakan sebagai asumsi, disertai analisis sensitivitas.
- **Sensor virtual:** derau, *drift*, dan waktu respons orde-1 yang bisa memburuk (fouling).
- **Warna:** setiap zat warna diberi kurva koefisien absorpsi dari data terbit. Data awal: Reactive Black 5 (zat warna reaktif tekstil, hitam; data tersedia dalam campuran air–metanol), metilen biru (biru), dan metil jingga (jingga) [R22]. Ketiganya dipilih untuk mewakili corak yang berbeda, bukan zat warna pabrik tertentu. Absorbansi campuran dihitung dengan Hukum Beer–Lambert. Nilai Pt-Co acuan dihitung dari spektrum model pada satu panjang gelombang (455 nm), mengikuti metode spektrofotometri SNI 6989.80:2011 (450–465 nm, kurva kalibrasi linear terhadap larutan standar Pt-Co) [R23]; APHA 2120 (1992) hanya memuat metode Pt-Co secara visual [R20]. Faktor kalibrasi (absorbansi per unit Pt-Co) di simulator masih **asumsi** dan perlu diganti dengan hasil pengukuran larutan standar Pt-Co di laboratorium. Indeks bergaya ADMI memerlukan tabel bobot spektrofotometri dan acuan putih (APHA 2120 bagian ADMI; Allen dkk. 1973) yang belum diperoleh, sehingga indeks ini belum dihitung sampai sumber tersebut tersedia. Dengan nilai acuan ini, galat estimasi sensor warna dapat diukur langsung.
- **COD:** nilai COD berasal dari model. Sensor COD *online* virtual memberi estimasi dengan galat ±10% (akurasi minimum sensor COD SPARING [R19]) ditambah bias akibat warna; hasil laboratorium virtual diberi jeda ±3 jam (§4.3).
- **Ketidaksesuaian sampel–tangki:** sub-sampel jar-test diberi galat pengambilan sampel, pencampuran tangki tidak sempurna, derau pH saat titrasi, dan jeda antara titrasi dan dosing. Tanpa ini, jar-test di simulator akan "mengetahui" isi tangki dengan sempurna dan perbandingannya dengan PID menjadi tidak adil.

**Tabel parameter simulator.** Semua nilai bertanda "asumsi" belum berasal dari data pabrik dan diuji sensitivitasnya bila memengaruhi keputusan.

| Kelompok | Parameter | Nilai / rentang | Distribusi | Sumber |
| :-- | :-- | :-- | :-- | :-- |
| Saluran & gerbang | Panjang L, kecepatan v, waktu aktuasi | 31 m (uji 10–45 m), 0,8 m/s, 20 s | Tetap per run | Contoh desain §4.2 (asumsi) |
| Debit | Q; derau sensor debit | 1.200 m³/hari (uji 50–3.000); σ 12 m³/hari | Tetap; Gauss | Contoh §4.3; derau asumsi |
| Air normal | pH; turbiditas; zat warna MO; suhu; garam latar; COD; TSS | 7,5 ± 0,3; 20 ± 6 NTU; 0,8 ± 0,2 µmol/L (±70 Pt-Co); 28 ± 1,5 °C; 10 mmol/L ± 15%; 70 mg/L; 18 mg/L | Jumlah tiga sinusoid berperiode 1–8 jam, fase acak per *seed* (S9) | Asumsi, di bawah 0,8 × baku mutu [R2] |
| Kimia | pKa penyangga, Kw; konduktivitas molar batas Λ⁰ | Nilai 25 °C | Tetap | Buku teks (CRC); aqion/phreeqc.dat; tanpa koreksi kekuatan ion (asumsi) |
| Skenario | S1: pH 2 selama 10 menit; S2: S1 + fosfat 50 mmol/L; alkalinitas karbonat 2 mmol/L | Tetap | Tetap | Asumsi (§6.1) |
| Batch dosing | Fosfat, asetat, karbonat, pH awal | Latih: 0–30, 0–10, 0,5–4 mmol/L, pH 2–5. Uji di luar rentang: fosfat 30–60, asetat 10–20 mmol/L. Uji jenis lain: asam format 5–30 mmol/L | Seragam | Asumsi |
| Batch RQ1 | COD, TSS, warna; pH; suhu | 0,5–1,2 × baku mutu; 5,8–9,2; 26–40 °C; campuran MO/RB5/MB acak | Seragam, independen; sengaja padat di sekitar baku mutu | Asumsi |
| Warna | Koefisien absorpsi ε(λ) MO, MB, RB5; Pt-Co acuan | Grid 380–780 nm; A(455 nm) / faktor skala | Tetap | [R22]; SNI 6989.80 [R23]; faktor skala asumsi (perlu standar Pt-Co) |
| Sensor spektral | 8 kanal (pusat 415–680 nm, FWHM 26–52 nm); derau transmitansi | Sesuai datasheet; σ 0,002 | Bentuk kanal Gauss; derau Gauss | [R21]; bentuk kanal dan derau asumsi |
| Sensor pH | t90; derau saluran / tangki; *drift*, fouling, macet | 15 s; σ 0,02 / 0,05; per skenario | Orde-1; Gauss | t90 contoh §4.2; [R10]; derau asumsi |
| Sensor lain | Suhu σ 0,1 °C (tangki 0,2); turbiditas σ 0,5 NTU; konduktivitas σ 5 µS/cm, t90 10 s | – | Gauss | Asumsi |
| COD *online* | Galat relatif; bias warna | σ 5% (±10% = 2σ); 0,02 mg/L per Pt-Co | Gauss; linear | Akurasi SPARING [R19]; bias asumsi |
| TSS | Perkiraan dari turbiditas, galat relatif | σ 15% | Gauss | Asumsi (belum ada korelasi TSS–NTU) |
| Lab virtual | Jeda; galat relatif | 2,5–3 jam; σ 5% (pembanding 2%) | Seragam; Gauss | Digestasi 2 jam [R18]; galat asumsi |
| Koagulasi PAC | Fraksi turbiditas tersisa f(dosis, pH); konsumsi alkalinitas; fraksi zat warna dan COD partikulat yang tersisih | Data jar-test terbit; 0,3 dan 0,4 | Interpolasi; tetap | [R5], [R4]; dua fraksi terakhir asumsi |
| Jar-test & dosing | Galat sampel–tangki; derau pH; laju dosis maks; waktu campur | σ 5% (S10: 15%); σ 0,03; 2 mmol/L per menit; τ 120 s | Gauss; tetap | Asumsi |
| Citra kamera | Intensitas cahaya; rona; geser kamera; tutupan busa | Latih 0,7–1,3; uji 0,4–0,7 dan 1,3–1,6; geser latih 0–0,3 m, uji 0,3–0,6 m; busa 0,05–0,6 pada 50% citra | Seragam | Asumsi (uji di luar rentang latih) |

**Pencegahan validasi sirkular:**
- Set uji dibangkitkan dengan **rentang parameter yang tidak digunakan saat pelatihan** (jenis penyangga, tingkat derau, pencahayaan kamera, tingkat fouling).
- Set uji memakai komposisi kimia yang tidak dipakai saat merancang pengendali (mis. jenis asam lemah lain atau penyangga ganda).
- Semua asumsi model dicantumkan, dan hasil dibaca sebagai "kinerja di bawah asumsi ini".

### 4.8 Node Sensor IoT Virtual (Pengganti Perangkat Fisik)

Setiap titik ukur diwakili oleh proses perangkat lunak yang berperilaku seperti node IoT: membaca nilai dari simulator, menambahkan karakteristik sensor, lalu mengirim data lewat MQTT. Interlock L1 dijalankan di node ini, terpisah dari model AI.

| Sensor virtual | Perilaku yang dimodelkan | Acuan karakteristik |
| :-- | :-- | :-- |
| pH | Derau, *drift*, waktu respons orde-1 yang memburuk karena fouling, nilai macet | Sensor pH analog kelas lab (mis. DFRobot SEN0161-V2 [R10]) |
| Konduktivitas/TDS | Derau, kompensasi suhu | Sensor TDS analog (mis. DFRobot SEN0244 [R12]) |
| Turbiditas | Derau, nilai relatif | Sensor turbiditas analog |
| Suhu | Derau kecil | Sensor suhu digital |
| Warna (spektral) | Spektrum model dibaca pada 8 kanal cahaya tampak (pusat 415–680 nm) dengan lebar pita sesuai datasheet, ditambah derau dan *drift*; keluaran estimasi Pt-Co (kepatuhan); indeks bergaya ADMI belum dihitung (§4.11) | Sensor spektral 8 kanal (mis. ams AS7341 [R21]) |
| COD *online* | Estimasi dengan galat ±10% dan bias warna; dikalibrasi berkala terhadap hasil laboratorium virtual | Spesifikasi akurasi sensor COD SPARING [R19] |
| Kamera | Citra render dengan variasi pencahayaan dan busa | Webcam/kamera ESP32 |
| Gerbang 3-arah | Waktu aktuasi terbatas, posisi default "alih" | Aktuator katup |

Topic dan payload MQTT ditetapkan sama dengan yang akan dipakai perangkat fisik, sehingga dashboard dan modul AI tidak membedakan sumber data. Validasi dengan perangkat fisik adalah **pekerjaan lanjutan** di luar proyek ini.

### 4.9 Visualisasi 3D dan Peran MCP

- Scene 3D (saluran, gerbang, tangki, pompa dosing) ditampilkan di web menggunakan Three.js / React Three Fiber. Animasi digerakkan oleh state simulator melalui WebSocket.
- **Demo tiga tangki pembanding (S11):** tiga tangki berdampingan berisi air ber-penyangga pH netral, air bersih, dan air ber-pH mendekati netral yang mengandung surfaktan dan zat warna. Scene menampilkan pembacaan sensor dan keputusan gerbang tiap tangki. Demo ini adalah versi virtual dari usulan mentor Checkpoint 2 (tiga wadah fisik).
- **MCP (Model Context Protocol) dipakai hanya sebagai alat bantu produktivitas saat membuat aset**, bukan sebagai komponen runtime ataupun sumber akurasi fisika. `mcp-for-blender` (sebelumnya bernama `blender-mcp`; open-source berlisensi MIT) memungkinkan LLM menjalankan skrip Python di Blender untuk membangun geometri [R11]. Alat ini mengirim catatan pemakaian anonim kecuali dimatikan dengan variabel lingkungan `DISABLE_TELEMETRY=true` [R11]. Untuk Three.js, terdapat beberapa server MCP komunitas dengan kematangan beragam; pemilihannya dilakukan setelah uji coba.
- **Rencana cadangan:** jika alat MCP tidak stabil, aset dibuat dengan skrip `bpy` biasa atau primitif Three.js. Aset sederhana sudah cukup untuk tujuan proyek.
- Efek visual flok dan perubahan warna adalah **representasi** state simulator, bukan simulasi fisika partikel.

### 4.10 Arsitektur Perangkat Lunak

```mermaid
flowchart LR
    SIM["Simulator Python"] --> MQ["MQTT<br/>(Mosquitto)"]
    ESP["Node sensor virtual"] --> MQ
    MQ --> EDGE["Edge container<br/>interlock + model ONNX"]
    EDGE --> CMD["Perintah gerbang / dosing"]
    MQ --> API["Backend FastAPI"]
    API -->|WebSocket| UI["Dashboard React<br/>+ scene 3D"]
    API --> LOG[("Log kejadian<br/>SQLite/CSV")]
```

Alur keputusan proteksi berlapis (§4.4):

```mermaid
flowchart TD
    D["Data sensor + kamera"] --> L0{"L0: daya/heartbeat/<br/>watchdog OK?"}
    L0 -->|tidak| ALIH["Alih ke tangki karantina"]
    L0 -->|ya| L1{"L1: interlock ambang<br/>terlampaui?"}
    L1 -->|ya| ALIH
    L1 -->|tidak| L2{"L2: Edge AI deteksi<br/>warna/busa/anomali/drift?"}
    L2 -->|ya| ALIH
    L2 -->|tidak| NORMAL["Alirkan ke sungai"]
    ALIH --> TK{"Tangki > 80%?"}
    TK -->|ya| ALARM["Alarm operator +<br/>permintaan kurangi debit"]
```


### 4.11 Metode Pengukuran Warna

**Mengapa Pt-Co tetap dipakai.** Baku mutu warna air limbah tekstil dinyatakan dalam satuan Pt-Co (200 Pt-Co) [R2], sehingga keputusan kepatuhan harus dilaporkan dalam satuan ini. Nilai Pt-Co acuan dihitung secara spektrofotometri pada 455 nm, mengikuti SNI 6989.80:2011 (450–465 nm, kurva kalibrasi linear terhadap larutan standar Pt-Co) [R23].

**Mengapa perlu pendekatan spektral.** Skala Pt-Co dirancang untuk warna kuning–cokelat dari bahan alami dan tidak berlaku untuk sebagian besar air limbah industri berwarna pekat [R20]. Zat warna biru seperti metilen biru hampir tidak menyerap di 455 nm: pada skenario S3, air yang jelas biru hanya bernilai ±84 Pt-Co, di bawah ambang L1 160 Pt-Co. Karena itu sensor membaca 8 kanal cahaya tampak (415–680 nm) [R21]. Keluarannya estimasi Pt-Co untuk kepatuhan, sedangkan kanal lengkapnya dipakai L2 untuk mendeteksi corak yang tidak wajar. Indeks bergaya ADMI memerlukan tabel bobot dan acuan putih (APHA 2120 bagian ADMI) yang belum diperoleh, sehingga **belum dihitung**.

**Rencana kalibrasi (tahap lanjut, belum dilakukan; memerlukan sampel dan alat fisik):**

| Langkah | Bahan | Rentang | Jumlah sampel | Keluaran |
| :-- | :-- | :-- | :-- | :-- |
| 1. Skala Pt-Co | Larutan standar Pt-Co 500 dan pengencerannya, diukur dengan spektrofotometer laboratorium | 0–500 Pt-Co | ≥ 5 titik konsentrasi | Faktor absorbansi per unit Pt-Co pada 455 nm, menggantikan faktor asumsi di simulator; linearitas mengacu batas r ≥ 0,995 untuk alat SPARING [R19] |
| 2. Kurva per zat warna | Zat warna yang benar-benar dipakai pabrik, masing-masing dilarutkan | ±40–300 Pt-Co (memotong ambang 160 dan 200 Pt-Co) | ≥ 20 per zat warna | Pembacaan sensor spektral vs Pt-Co spektrofotometer; galat dan bias per zat warna |
| 3. Validasi | Sampel campuran dan sampel air limbah nyata yang tidak dipakai di langkah 2 | Sesuai sampel | ≥ 20 | Galat estimasi dan kesesuaian keputusan lolos/abu-abu/gagal |

**Uji virtual yang sudah dilakukan.** Langkah 2 diulang secara virtual pada 20 konsentrasi per zat warna (MO, RB5, MB). Bias estimasi Pt-Co berbeda tanda per zat warna, karena Pt-Co diestimasi dari interpolasi kanal 445 dan 480 nm (hasil di dokumen hasil evaluasi). Ini menjadi alasan kalibrasi dilakukan per zat warna.

**Batasan.**
- Kalibrasi hanya berlaku untuk zat warna yang dikalibrasi. Zat warna baru atau campuran yang berbeda memerlukan kalibrasi ulang.
- Di simulator, kekeruhan tidak memengaruhi pembacaan spektral (asumsi). Di lapangan, partikel tersuspensi ikut melemahkan cahaya, sehingga kemungkinan diperlukan penyaringan sampel atau koreksi blanko.
- Hasil virtual tidak menggantikan validasi dengan sampel nyata.

---

## 5. Rencana Anggaran dan Perangkat

**Perangkat lunak** (seluruhnya open-source / gratis): Python, OpenCV, scikit-learn, XGBoost, ONNX Runtime, Eclipse Mosquitto, FastAPI, Docker, React, Three.js, Blender.

| No | Komponen | Keterangan | Estimasi biaya (IDR) |
| :-- | :-- | :-- | :-- |
| 1 | Perangkat lunak | Open-source | 0 |
| 2 | Laptop pengembangan | Milik tim (spesifikasi dicantumkan untuk acuan FPS & latensi) | 0 |
| 3 | Virtual Private Server | Untuk deployment simulasi 3D | 95.000 |
| 4 | Langganan/API LLM untuk MCP | **Opsional.** Hanya mempercepat pembuatan aset 3D; proyek tetap bisa selesai tanpa ini | 325.000 |
| | **Total** | | **420.000** |

*Karena purwarupa sepenuhnya virtual, tidak ada pembelian perangkat keras atau bahan kimia. Biaya no. 3 dan 4 sesuai paket yang benar-benar dipakai, dengan bukti tagihan.*

---

## 6. Skenario Uji dan Metrik Evaluasi

### 6.1 Skenario Uji

| No | Skenario | Yang diuji |
| :-- | :-- | :-- |
| S1 | Lonjakan asam kuat (mis. pH 2, 10 menit) | Proteksi L1, volume lolos vs L |
| S2 | Lonjakan asam lemah ber-penyangga dengan pH awal sama dengan S1 | Dosing: jar-test vs PID vs ML |
| S3 | Air limbah berwarna pekat, pH netral | Nilai tambah kamera dibanding sensor celup saja (ambang pH tidak mendeteksi) |
| S4 | Busa deterjen | Deteksi busa |
| S5 | *Drift* sensor pH perlahan / respons melambat (fouling) | Deteksi drift sebelum terjadi salah baca |
| S6 | Sensor pH macet (nilai beku) | Konsistensi silang |
| S7 | Kejadian lebih lama dari kapasitas tangki | Penanganan tangki penuh |
| S8 | Koneksi MQTT putus / proses edge mati | Fail-safe L0 |
| S9 | Kondisi normal berkepanjangan (mis. 7 hari simulasi) | Tingkat *false alarm* |
| S10 | Model menyimpang dari asumsi desain: t_sensor sebenarnya 1,5× dan 2× nilai desain; galat sampel–tangki diperbesar | Ketahanan proteksi dan dosing di luar asumsi |
| S11 | Tiga air pembanding: (A) air ber-penyangga pH netral, (B) air bersih, (C) air ber-pH mendekati netral dengan surfaktan dan zat warna | Pembacaan tiap air berbeda; B lolos, C ditahan oleh L1 karena warna (pada komposisi asumsi ini turbiditas C di bawah ambang L1 dan busa tidak dipakai L1), A lolos tetapi kurva titrasinya menunjukkan kebutuhan dosis jauh lebih besar bila diolah. Komposisi tiap air dinyatakan sebagai asumsi |

### 6.2 Metrik

| Area | Metrik | Target / kriteria |
| :-- | :-- | :-- |
| Proteksi | Volume air tidak memenuhi baku mutu yang lolos per kejadian, sebagai kurva terhadap L, t_sensor, dan lapis yang mendeteksi (L1/L2) | Pada kondisi desain, volume lolos harus 0 L (uji kewajaran implementasi). **Metrik utama** adalah kurva volume lolos pada S5 dan S10 (t_sensor > desain), dilaporkan apa adanya |
| Ketepatan keputusan (RQ1) | Laju salah lepas dan salah tahan per batch terhadap margin k dan galat sensor; acuan: nilai sebenarnya di simulator. Disajikan sebagai **confusion matrix** keputusan lepas/tahan (jumlah batch) dengan metrik **lepas palsu** | Target: **nol lepas palsu** (masukan mentor). Bila tidak tercapai, dilaporkan apa adanya beserta trade-off terhadap salah tahan dan jumlah uji laboratorium |
| Kelayakan (RQ2) | V_tangki yang dibutuhkan, t_siklus, bahan kimia per m³, dan perkiraan biaya operasional (bahan kimia, uji laboratorium, pengelolaan sisa pereaksi B3) pada debit 100–1.200 m³/hari, untuk t_keputusan ±3 menit (COD sensor *online*), ±3 jam (laboratorium di lokasi), dan ≥ 1 hari (laboratorium luar); **persentase batch lolos siklus pertama** dan waktu sampai memenuhi kriteria lepas | Dilaporkan sebagai tabel/kurva; harga dicantumkan sumbernya. Biaya konstruksi tangki dilaporkan terutama sebagai volume yang dibutuhkan, karena sangat bergantung pada lokasi; estimasi rupiah perangkat (harga listing) ada di §10 |
| Fail-safe | Posisi gerbang saat S8 | 100% alih ke karantina (kriteria lulus/gagal) |
| Deteksi | *Time-to-detect*, *missed detection rate*, *false alarm*/hari | Dibandingkan dengan baseline L1 saja; L2 dianggap bernilai jika menangkap S4–S6 yang terlewat L1 **tanpa** menaikkan false alarm secara tidak wajar. Ambang model ditetapkan dari data validasi sebelum pengujian dan tidak disetel ulang setelah melihat hasil; batas numerik alarm salah tidak ditetapkan, sehingga alarm salah dilaporkan apa adanya (§6.4) |
| Drift | Waktu dari awal drift sampai terdeteksi; akurasi membedakan drift vs kejadian nyata | Dibandingkan baseline aturan |
| Dosing | pH akhir, jumlah *overshoot*, total bahan kimia, waktu sampai memenuhi kriteria lepas | Jar-test + umpan balik vs PID vs PID + *feedforward* konduktivitas vs ML-only, pada batch dengan kapasitas penyangga berbeda dan galat sampel–tangki (S10) |
| CV | Presisi/recall/F1 deteksi warna & busa; galat indeks warna terhadap nilai warna model | Pada render dengan variasi pencahayaan yang tidak dipakai saat pelatihan; *domain gap* ke kamera nyata dinyatakan sebagai batasan |
| Warna (spektral) | Galat estimasi Pt-Co terhadap nilai acuan dari spektrum model, per zat warna (indeks bergaya ADMI belum dihitung, §4.11) | Dilaporkan per zat warna; hanya berlaku untuk zat warna yang dimodelkan |
| Tangki | Utilisasi maksimum pada S7 | Alarm berbunyi sebelum penuh |
| Edge | Latensi inferensi p50/p95 pada container terbatas | Dilaporkan apa adanya beserta batas CPU/RAM |
| Visualisasi | FPS pada laptop uji | ≥ 30 FPS (spesifikasi laptop dicantumkan) |

Setiap skenario dijalankan **20 kali dengan *random seed* berbeda** (jumlah ditetapkan sebelum pengujian); hasil diringkas sebagai median dan rentang antarkuartil, bukan satu angka terbaik. Metode yang dibandingkan dijalankan pada batch dan *seed* yang sama, sehingga perbedaannya diuji **berpasangan** (uji Wilcoxon signed-rank) dengan koreksi Bonferroni untuk banyak perbandingan. Hasil negatif, misalnya model AI tidak lebih baik dari baseline, tetap dilaporkan.

### 6.3 Empat Lapis Pengujian

Validasi simulator tidak memakai limbah nyata (masukan mentor Checkpoint 2). Hasilnya hanya membuktikan **logika sistem di bawah asumsi model**, bukan kinerja lapangan.

| Lapis | Isi | Kriteria |
| :-- | :-- | :-- |
| 1. Parameter dari literatur | Setiap parameter model punya rentang, distribusi, dan sumber (tabel parameter, §4.7); yang tidak bersumber ditandai asumsi | Tidak ada parameter tanpa sumber atau tanda asumsi |
| 2. Simulasi kondisi realistis | Derau, *drift*, fouling, sensor macet, variasi debit dan air normal, galat sampel–tangki (S1–S10) | Metrik §6.2, 20 *seed* per skenario |
| 3. Sampel buatan bernilai diketahui | Minimal 20 sampel per parameter dengan nilai sebenarnya diketahui, dibaca model sensor (analog virtual uji bench larutan standar KHP dan larutan zat warna). Uji bench fisik direncanakan sebagai tahap lanjut (§4.11) | Galat dan kesesuaian kelas lolos/abu-abu/gagal; tidak ada sampel gagal yang terbaca lolos |
| 4. Keputusan tahan/lepas | Confusion matrix keputusan terhadap nilai sebenarnya simulator (RQ1) | Nol lepas palsu |

### 6.4 Hasil Evaluasi Awal

Semua angka di bawah ini adalah kinerja **di bawah asumsi model simulator**, bukan kinerja lapangan. Kecuali disebut lain, tiap skenario dijalankan dengan 20 *seed* dan diringkas sebagai median. Rentang antarkuartil, tabel lengkap, dan perintah untuk mereproduksi setiap angka ada di dokumen pendamping `docs/hasil-evaluasi.md` di repositori proyek.

**RQ1: ketepatan keputusan.** Keputusan gerbang diuji pada 4.000 batch acak (1.083 memenuhi baku mutu, 2.917 tidak). Sebarannya sengaja dibuat padat di sekitar baku mutu, sehingga persentase di bawah ini tidak boleh dibaca sebagai laju kejadian di lapangan. Galat yang diasumsikan (simpangan baku): COD *online* 5% (setara ±10% pada 2σ, §4.7), TSS 15%, dan hasil lab 5%.

| k | Batch zona abu-abu | Lepas palsu | Tahan palsu |
| :-- | :-- | --: | --: |
| 0,8 | Diuji lab | 51 (1,75%) | 304 (28,1%) |
| 0,8 | Langsung ditolak | 2 (0,07%) | 1.023 (94,5%) |
| 0,85 | Diuji lab | 59 (2,02%) | 294 (27,1%) |
| 0,85 | Langsung ditolak | 7 (0,24%) | 929 (85,8%) |
| 0,9 | Diuji lab | 74 (2,54%) | 305 (28,2%) |
| 0,9 | Langsung ditolak | 19 (0,65%) | 792 (73,1%) |

Persentase lepas palsu dihitung dari batch yang sebenarnya tidak memenuhi baku mutu, dan tahan palsu dari batch yang sebenarnya memenuhi.

- **Target nol lepas palsu belum tercapai** pada kebijakan dasar di tabel ini. Kebijakan yang paling dekat (2 dari 2.917) menahan 94,5% batch yang sebenarnya memenuhi.
- Sebagian besar lepas palsu berasal dari uji lab: hasil lab bergalat 5% dibandingkan langsung dengan baku mutu tanpa margin, sehingga batch yang kadarnya sangat dekat baku mutu bisa lolos. Sisanya berasal dari estimasi TSS (galat 15%) yang dilepas langsung tanpa lab. Menurunkan galat lab menjadi 2% hanya menurunkan lepas palsu dari 2,02% ke 1,75% (k = 0,85).
- Kebijakan tambahan diuji pada seed yang tidak dipakai saat memilih kebijakan (5 × 4.000 batch). Margin hasil lab 0,9 × baku mutu, k khusus TSS 0,7 (batas lepas langsung lebih ketat untuk estimasi yang paling bergalat), dan lab menguji semua parameter (bukan hanya yang di zona abu-abu) menurunkan lepas palsu dari 282 menjadi 2 dari 14.490 batch, atau 1 dengan uji duplo. Harganya, tahan palsu naik dari 27,7% ke ±66%. Untuk lepas palsu yang setara, ini masih lebih baik daripada menolak semua batch zona abu-abu tanpa lab (tahan palsu 93,6%). Target nol mutlak belum tercapai, dan margin serta k TSS adalah asumsi desain.
- Pada lonjakan asam kuat pH 2 (S1), L1 mendeteksi 20/20 dalam 0,1 menit, dan volume tidak memenuhi baku mutu yang lolos ke sungai **0 m³** pada jarak sensor–gerbang 31 m, juga saat waktu respons sensor diperlambat sampai 5 kali. Tanpa kendali, 8,33 m³ lolos. Kurva volume lolos untuk *drift* sensor (S5) belum dihitung; untuk S5 yang dilaporkan adalah tingkat deteksi (tabel RQ3).
- Pada 20 sampel virtual bernilai diketahui per parameter (pH, suhu, TSS, COD, dan warna untuk tiga zat warna), tidak ada sampel "gagal" yang terbaca "lolos". Bias estimasi warna berbeda tanda per zat warna (−4,6 Pt-Co untuk metil jingga, +7,5 Pt-Co untuk metilen biru), sehingga kalibrasi perlu dilakukan per zat warna.

**RQ2: kelayakan.** Ukuran tangki untuk tiap sumber hasil COD ada di §4.3.

- **Lolos siklus pertama.** Air S1 (asam kuat), S2 (asam lemah ber-penyangga), dan S3 (zat warna biru) lolos pada siklus pertama 20/20. Air S11-C (surfaktan dan zat warna) hanya 4/20, dan keempat batch itu adalah lepas palsu akibat galat lab; 16/20 dikembalikan ke inlet IPAL. Komposisi air hanya empat jenis dan semuanya asumsi, sehingga persentase untuk air pabrik belum dapat dihitung.
- **Waktu sampai lepas.** Pada S2, jar-test dengan umpan balik melepas batch setelah 86,0 menit, sedangkan PID setelah 259,6 menit.
- **Uji berpasangan.** Semua metode dosing dijalankan pada batch dan *seed* yang sama, lalu dibandingkan dengan uji Wilcoxon *signed-rank* dan koreksi Bonferroni (40 uji, batas p = 0,00125). Jar-test lebih cepat daripada PID pada air ber-penyangga fosfat/asetat, 57–174 menit per batch, dan selisih ini bermakna. PID lebih cepat 19,6 menit pada asam kuat tanpa penyangga, tetapi pH tangki melampaui target (pH maksimum median 9,5). Selisih bahan kimia jar-test dan PID kecil (1–4 mmol/L).
- **Hasil negatif ML.** Dosis yang ditebak dari sensor saja, baik dengan model linear maupun ML, berlebihan pada asam kuat (pH tangki naik sampai ±12,3) dan pada jenis penyangga yang tidak ada di data latih (±11,7). Dalam bentuk ini, ML belum aman menggantikan jar-test.

**RQ3: nilai tambah Edge AI (L2).**

| Kasus | L2 (Edge AI) | Pembanding |
| :-- | :-- | :-- |
| Zat warna biru di bawah ambang L1 (S3) | Terdeteksi 20/20 dalam 0,1 menit | L1: 0/20 |
| Busa (S4) | F1 0,90; pada demo *live* gerbang dialihkan 1,26 detik setelah busa muncul | L1 tidak punya sensor busa |
| Sensor pH macet (S6) | Terdeteksi 20/20 dalam 0,6 menit | Cek rentang + laju perubahan: 0/20 |
| *Drift* sensor pH (S5) | Satu elektroda: 20/20 pada air berkonduktivitas konstan, hanya 1–3/20 pada air yang bervariasi alami. Dengan elektroda pH kedua: 20/20 pada air bervariasi (24–42 menit) | Cek rentang + laju perubahan: 0/20 |
| Alarm salah, air normal 7 hari (S9) | Satu elektroda: 4 dari 20 run (maks 0,14 per hari), seluruhnya dari aturan drift. Dengan elektroda pH kedua: 0 dari 20 run | L1: 0/20 run |

Latensi L2 per pesan telemetri ±1 ms pada container terbatas 1 CPU dan 1 GiB, dengan memori puncak ±124 MiB. Fail-safe L0 mengalihkan gerbang 3–4,5 detik setelah telemetri berhenti. Scene 3D berjalan 60 FPS pada 1920×1080 di laptop uji (target ≥ 30 FPS).

**Batasan hasil.** Tidak ada validasi dengan perangkat atau limbah nyata; uji bench KHP dan larutan zat warna (n ≥ 20) serta validasi warna dengan sampel nyata masih rencana (§4.11). Citra untuk CV adalah hasil render tanpa hamburan, pantulan, atau derau kamera. Model anomali L2 tidak menandai lonjakan pH 2 yang jauh di luar data latih; kejadian besar seperti itu ditangani L1.

---

## 7. Jadwal (8 Minggu)

Prinsip: sistem **berjalan ujung-ke-ujung sejak minggu ke-2** (meski sederhana), lalu ditingkatkan bertahap. Integrasi tidak ditumpuk di akhir.

| Minggu | Kegiatan | Prioritas |
| :-- | :-- | :-- |
| 1 | Simulator inti (hidraulika + pH dengan penyangga); broker MQTT; skema *topic/payload*; node sensor virtual | P0 |
| 2 | Interlock L1 + fail-safe L0; dashboard 2D minimal; **demo ujung-ke-ujung pertama** (S11: tiga air pembanding) | P0 |
| 3 | Model koagulasi semi-empiris dari data literatur; model verifikasi dengan jeda dan galat (zona abu-abu + laboratorium virtual); sensor warna spektral dan COD *online* virtual; scene 3D dasar | P0/P1 |
| 4 | Prosedur jar-test otomatis + pengendali umpan balik di simulator; baseline PID; galat sampel–tangki; generator citra dari scene 3D | P0/P1 |
| 5 | Modul CV (HSV) dan deteksi anomali/drift; ekspor ONNX; uji container terbatas | P1 |
| 6 | ML usulan dosis awal; perbandingan terhadap baseline; (opsional) soft-sensor COD, YOLO | P1/P2 |
| 7 | Eksekusi skenario S1–S11; analisis sensitivitas L, t_sensor, margin k, dan kapasitas tangki terhadap debit | P0 |
| 8 | Poles dashboard & visual 3D; dokumentasi persamaan, asumsi, hasil, dan batasan | P0 |

**Prioritas:** P0 = wajib ada agar proyek dianggap selesai; P1 = penting; P2 = dikerjakan jika waktu cukup (soft-sensor COD, YOLO, WebGIS multi-titik, aset 3D detail via MCP).

**Inti P0 adalah RQ1 (ketepatan keputusan) dan RQ2 (kelayakan, termasuk perbandingan dosing).** RQ3 (nilai tambah Edge AI) berstatus P1.

**Kriteria minimum selesai:** simulator menjalankan S1, S2, S7, S8, S10, dan S11 ujung-ke-ujung; L0/L1 dan jar-test + umpan balik berjalan; laju salah lepas/salah tahan, kebutuhan tangki terhadap debit, dan perbandingan dosing terhadap baseline PID selesai dan dilaporkan; dashboard menampilkan status gerbang dan tangki.

---

## 8. Analisis Risiko

| Risiko | Dampak | Mitigasi |
| :-- | :-- | :-- |
| Model simulator tidak mewakili kondisi nyata | Hasil tidak dapat digeneralisasi | Parameter dari literatur; analisis sensitivitas; uji pada rentang parameter di luar data latih (S10); batasan dinyatakan |
| Tidak ada validasi dengan perangkat atau limbah nyata | Klaim kinerja hanya berlaku di bawah asumsi model | Semua hasil dibaca sebagai "kinerja di bawah asumsi"; skema MQTT siap untuk perangkat fisik; validasi fisik dicatat sebagai pekerjaan lanjutan |
| Data spektrum zat warna terbatas | Sensor warna hanya berlaku untuk zat warna yang dimodelkan | Mulai dari tiga zat warna berdata terbit [R22]; batasan dinyatakan; zat warna lain ditambahkan bila datanya ditemukan |
| Alat MCP tidak stabil | Pembuatan aset 3D terlambat | Rencana cadangan skrip `bpy`/primitif Three.js; aset 3D berstatus P1, bukan P0 |
| Scope melebar | Jadwal molor | Disiplin P0/P1/P2; demo ujung-ke-ujung sejak minggu 2 |
| Lepas palsu akibat galat uji lab | 2,0% batch yang tidak memenuhi baku mutu tetap dilepas (§6.4) | Margin hasil lab 0,9 × baku mutu, k TSS 0,7, dan lab menguji semua parameter: lepas palsu 1–2 dari 14.490 di simulator, dengan tahan palsu ±66% (§6.4); nilai margin perlu dikonfirmasi dengan laboratorium |
| Deteksi *drift* sensor pH lemah pada air yang bervariasi | *Drift* hanya terdeteksi pada 1–3 dari 20 run dengan satu elektroda; L1 dapat salah baca | Elektroda pH kedua: 20/20 terdeteksi dan 0/20 alarm salah di simulator (§6.4); belum diterapkan di node live dan belum masuk estimasi biaya; kalibrasi berkala tetap diperlukan |
| Model dosis ML dipakai di luar data latihnya | Dosis berlebihan; pH tangki sampai ±12,3 (§6.4) | Dosis tetap ditentukan jar-test penuh + umpan balik; ML tidak dipakai untuk menggantikan jar-test |
| Akurasi sensor warna murah belum terverifikasi | Estimasi Pt-Co bias, dengan arah bias berbeda per zat warna (§6.4) | Kalibrasi per zat warna dengan larutan standar Pt-Co dan ≥ 20 sampel zat warna pabrik (§4.11); alternatif probe UV-Vis industri (§10.3) |

---

## 9. Ide Inovasi, Keunikan, dan Posisi terhadap Sistem yang Ada

### 9.1 Ide Inovasi (Solusi yang Dikembangkan)

RIVER-GUARD adalah **lapis pencegahan di titik buang IPAL industri tekstil**. Sistem ini tidak hanya mencatat kualitas air limbah, tetapi juga **bertindak** sebelum air keluar ke sungai. Siklus kerjanya:

```mermaid
flowchart LR
    A["Baca<br/>sensor + kamera"] --> B{"Memenuhi<br/>batas aman?"}
    B -->|ya| R["Lepas ke sungai"]
    B -->|tidak| C["Alihkan ke<br/>tangki karantina"]
    C --> D["Jar-test otomatis<br/>tentukan dosis batch"]
    D --> E["Netralisasi + koagulasi<br/>dengan umpan balik"]
    E --> F{"Verifikasi<br/>baku mutu"}
    F -->|lolos| R
    F -->|gagal| G["Kembali ke inlet IPAL"]
```

Solusi ini diwujudkan sebagai **purwarupa virtual**: simulator fisika-kimia yang menggerakkan visualisasi 3D proses (saluran, gerbang, tangki, pompa dosing, flok), ditambah dashboard pemantauan dan modul Edge AI.

### 9.2 Keunikan

Keunikan RIVER-GUARD terletak pada **gabungan** komponen-komponen berikut. Sebagian komponen sudah dikenal dalam praktik IPAL (jar-test, interlock, kolam penahan darurat). Kebaruannya ada pada integrasi dan otomasinya untuk konteks titik buang tekstil.

| No | Keunikan | Dasar / alasan |
| :-- | :-- | :-- |
| 1 | **Preventif, bukan hanya pelaporan.** Air yang tidak memenuhi batas aman ditahan sebelum keluar, bukan sekadar dicatat. | SPARING berorientasi pada pelaporan dengan pemantauan setiap 1 jam [R1] |
| 2 | **Menutup celah parameter warna.** Sensor warna spektral memberi estimasi Pt-Co untuk kepatuhan, dan kanal spektralnya dipakai L2 untuk mendeteksi corak yang jauh berbeda dari larutan standar Pt-Co (indeks bergaya ADMI belum dihitung); kamera menambah deteksi busa. Di simulator keduanya virtual dan belum divalidasi pada alat nyata. | Warna (200 Pt-Co) termasuk baku mutu tekstil [R2], tetapi tidak termasuk parameter SPARING tekstil (pH, COD, TSS, NH₃-N, debit) [R1]; metode Pt-Co tidak berlaku untuk sebagian besar air limbah industri berwarna pekat [R20] |
| 3 | **Dosis ditentukan per batch lewat jar-test otomatis**, bukan ditebak dari pH. | Kebutuhan penetral bergantung pada kapasitas penyangga; pada pH 3 yang sama, asam asetat butuh ±58× NaOH dibanding HCl (§2.1c). Jar-test adalah metode standar penentuan dosis koagulan dan pH koagulasi, dan perlu diulang setiap kali komposisi air limbah berubah [R6]; di sini diotomatisasi dan dihubungkan langsung ke tangki karantina. |
| 4 | **Proteksi berlapis: AI sebagai lapis tambahan, bukan pengganti.** Fail-safe (L0) dan interlock deterministik (L1) tetap menjadi lapis keselamatan utama; Edge AI (L2) menambah cakupan deteksi. | Model AI bisa salah atau mati; posisi default gerbang adalah "alih ke karantina" (§4.4) |
| 5 | **Memantau kesehatan sensor, bukan hanya nilainya.** Deteksi drift/fouling lewat konsistensi silang antar-sensor dan perubahan waktu respons elektroda. | Fouling dapat memperlambat dan menggeser pembacaan elektroda; perilakunya dimodelkan dan diuji pada skenario S5–S6 (§6.1) |
| 6 | **Desain diturunkan dari fisika sistem.** Jarak sensor–gerbang (L_min) dan volume tangki dihitung dari waktu respons sensor, waktu aktuasi, dan debit. Metrik utamanya adalah volume yang lolos ke sungai, bukan "latensi AI". | §4.2, §4.3 |
| 7 | **Jalur kembali ke IPAL.** Air karantina yang tetap gagal baku mutu setelah diolah tidak dilepas, tetapi dikembalikan ke inlet IPAL. | Koagulasi tidak menyisihkan semua fraksi terlarut (§4.5) |
| 8 | **Scene 3D sebagai penghasil data, bukan hanya tampilan.** Visualisasi 3D proses sudah ada pada karya lain [R13]; di sini scene yang sama juga dipakai untuk merender citra latih dan uji modul CV, sehingga skenario berbahaya (shock asam, tangki penuh, sensor rusak) bisa diuji tanpa limbah nyata. | Skenario S1–S10 (§6.1) |

### 9.3 Perbandingan dengan Pendekatan yang Ada

| Aspek | Pemantauan kontinu (SPARING) | Pengalihan berbasis ambang saja | **RIVER-GUARD** |
| :-- | :-- | :-- | :-- |
| Tujuan utama | Pelaporan kepatuhan | Menahan air di luar ambang | Menahan, mengolah, memverifikasi, lalu melepas atau mengembalikan ke IPAL |
| Parameter warna & busa | Tidak termasuk parameter tekstil [R1] | Umumnya tidak | Ya: warna via sensor spektral (Pt-Co + deteksi corak lewat kanal spektral), busa via kamera; belum divalidasi pada alat nyata |
| Penanganan sensor kotor/drift | Bergantung pada jaminan mutu & perawatan alat [R1] | Cek rentang nilai | Konsistensi silang + pemantauan waktu respons |
| Penentuan dosis penetral | Tidak dalam lingkup | Tidak dalam lingkup / dosis tetap | Jar-test otomatis per batch + umpan balik |
| Bukti kinerja | Data pemantauan | — | Dibandingkan terhadap baseline pada skenario uji (§6) |

**Karya sejenis terdekat.** Setiap komponen RIVER-GUARD sudah pernah dikembangkan secara terpisah. Tabel berikut menunjukkan karya yang paling dekat dan perbedaannya. Ringkasan berasal dari abstrak; rincian pencarian ada di dokumen Tinjauan Pustaka RIVER-GUARD.

| Karya | Yang sudah dilakukan | Perbedaan RIVER-GUARD |
| :-- | :-- | :-- |
| Jar-test otomatis IoT + 3D web [R13] | ESP32, sensor turbiditas/TDS/pH, motor loop tertutup, MQTT, visualisasi 3D Three.js; air baku PDAM (alum) | Air limbah tekstil di tangki karantina; titrasi kapasitas penyangga + uji dosis PAC; hasil jadi *feedforward* pengendali. Catatan: [R13] perangkat fisik tervalidasi, sedangkan RIVER-GUARD sepenuhnya virtual |
| Pemantauan outlet ETP tekstil [R14] | IoT + CNN video (status ETP) + kolorimetri warna air di luar outlet | Warna diestimasi ke Pt-Co lalu dipakai untuk keputusan gerbang, bukan hanya pemantauan |
| APAH, IoT limbah industri [R15] | Sensor multi-parameter, katup otomatis, peringatan real-time; uji di 4 IPAL (termasuk tekstil) | Siklus karantina → olah → verifikasi → lepas/kembali ke inlet |
| Kontrol pH adaptif limbah batik [R16] | Simulasi MRAC vs PI pada CSTR; MRAC lebih cepat, hemat penetral 0,61% | RIVER-GUARD memakai PID + *feedforward* jar-test; [R16] menjadi pembanding, bukan pesaing |

RIVER-GUARD **melengkapi**, tidak menggantikan, SPARING maupun alat ukur tersertifikasi. Data RIVER-GUARD tidak dimaksudkan sebagai data kepatuhan resmi.

### 9.4 Batas Klaim Kebaruan

- Proposal ini **tidak mengklaim** sebagai sistem pertama di Indonesia atau di dunia; klaim seperti itu memerlukan penelusuran paten dan basis data yang lebih luas.
- Tinjauan pustaka awal (OpenAlex, 3 November 2026) menemukan bahwa setiap komponen sudah ada secara terpisah: pemantauan IoT dengan katup otomatis [R15], pemantauan warna air di outlet ETP tekstil berbasis citra [R14], jar-test otomatis dengan visualisasi 3D web [R13], dan kontrol pH adaptif untuk limbah batik [R16]. Penelusuran lanjutan (12 November 2026) menemukan sistem jar-test otomatis berbasis PLC Siemens S7-1200 untuk pengolahan air minum yang menjalankan pengisian, koreksi pH, pengadukan, dosis koagulan dan flokulan, pengendapan, hingga pengambilan sampel tanpa campur tangan manusia [R38]. **Jar-test otomatis, kamera warna, dan kontrol pH adaptif masing-masing bukan kebaruan proyek ini.**
- Dalam pencarian tersebut tidak ditemukan karya yang menggabungkan pengalihan ke tangki karantina, jar-test per batch yang memperhitungkan kapasitas penyangga, estimasi warna yang dipetakan ke baku mutu Pt-Co, dan pemantauan kesehatan sensor sebagai satu gerbang titik buang IPAL tekstil. Kebaruan RIVER-GUARD dibatasi pada **integrasi** tersebut.
- Hasil pengujian (§6.4) menunjukkan nilai tambah modul AI tidak sama di setiap kasus. Edge AI menangkap kasus yang terlewat L1 (zat warna biru di bawah ambang, busa, sensor pH macet), tetapi deteksi drift dengan satu elektroda lemah pada air yang bervariasi dan menimbulkan alarm salah pada 4 dari 20 run; dengan elektroda pH kedua, drift terdeteksi 20/20 tanpa alarm salah di simulator. Dosis yang ditebak ML dari sensor saja tidak lebih baik daripada jar-test dan berlebihan di luar data latih. Hasil negatif ini tetap dilaporkan.
- Batasan tinjauan: hanya judul dan abstrak; belum mencakup Scopus, IEEE Xplore, Garuda/SINTA, basis paten, dan pedoman desain kolam penahan darurat IPAL.

---

## 10. Model Bisnis dan Jasa

Bab ini menjawab masukan mentor Checkpoint 2 bahwa kelemahan utama proposal ada pada nilai bisnis. Semua harga adalah **harga listing marketplace atau vendor pada 11 November 2026**, bukan penawaran resmi, dan belum termasuk PPN, ongkos kirim, instalasi, serta pekerjaan sipil. Rincian dan tautan setiap harga ada di dokumen pendamping `docs/estimasi-biaya.md` di repositori proyek.

### 10.1 Pengguna, Pembayar, dan Nilai

| Pihak | Peran | Kepentingan |
| :-- | :-- | :-- |
| Operator IPAL pabrik tekstil kecil–menengah (100–1.200 m³/hari) | **Pengguna** | Peringatan dan pengalihan otomatis saat *upset*; prosedur dosis per batch; log kejadian |
| Pemilik/manajemen pabrik (penanggung jawab usaha) | **Pembayar** | Sanksi administratif dikenakan kepada penanggung jawab usaha dan/atau kegiatan [R27]; menghindari denda, penghentian produksi, dan gugatan |
| Laboratorium terakreditasi | Mitra jasa | Uji batch zona abu-abu, uji berkala, kalibrasi sensor terhadap hasil lab |
| Penyedia jasa SPARING dan pengujian lingkungan | Mitra jasa / kanal | Sebagai contoh, SUCOFINDO mencantumkan layanan pengujian air limbah dan konsultasi SPARING di situs resminya [R33] |
| Regulator (KLH/BPLH, DLH) | Bukan pembayar | Data RIVER-GUARD **bukan** data kepatuhan resmi; kewajiban SPARING tetap berlaku |

**Nilai yang dijual adalah pencegahan.** SPARING mencatat pelanggaran setelah air keluar (§2.1). RIVER-GUARD mengurangi kemungkinan air yang tidak memenuhi baku mutu keluar sama sekali. Nilai ekonominya adalah risiko sanksi yang dihindari (§10.2), sebanding dengan biaya sistem (§10.3) dan biaya per kejadian (§10.4).

### 10.2 Risiko yang Dihindari

| Risiko | Ketentuan | Besaran |
| :-- | :-- | :-- |
| Denda administratif | Dikenakan **bersamaan** dengan paksaan pemerintah untuk perbuatan yang melampaui Baku Mutu Air Limbah, tanpa didahului teguran (Permen LH/BPLH 6/2026 Pasal 43 huruf c [R27]; PP 22/2021 Pasal 514 [R26]) | Rumus Lampiran VII [R27]; paling banyak Rp3 miliar per pelanggaran (Pasal 44 ayat (2)) |
| Paksaan pemerintah | Dapat berupa penghentian sementara kegiatan produksi, penutupan saluran pembuangan air limbah, atau penghentian sementara usaha (Pasal 40 ayat (3) [R27]; UU 32/2009 Pasal 80 [R24]) | Kerugian produksi bergantung pada pabrik (tidak dihitung) |
| Pembekuan / pencabutan izin | Bila paksaan pemerintah tidak dilaksanakan atau denda tidak dilunasi (Pasal 56 [R27]) | – |
| Pidana | UU 32/2009 Pasal 100 [R24], disesuaikan UU 1/2026 [R28]: penjara paling lama 3 tahun dan/atau denda paling banyak kategori III; hanya bila sanksi administratif tidak dipatuhi atau pelanggaran berulang (ayat (2)) | Kategori III = Rp50 juta [R29]; ketentuan korporasi perlu dikonfirmasi ahli hukum |
| Gugatan perdata | Kasus pabrik tekstil: PT Kamarga Kurnia Textile Industry, Cimahi [R30]; PT Soedali Sejahtera, Pasuruan, yang sebelumnya tidak menjalankan sepenuhnya sanksi administratif DLH [R31] | Ganti rugi Rp4,25 miliar (2020) dan Rp48,03 miliar (2024, dalam proses banding) |

**Dasar rumus denda.** Rumus yang sama dengan Lampiran VII [R27] juga ditetapkan di tingkat peraturan pemerintah, yaitu PP 36/2024 tentang Jenis dan Tarif atas Jenis PNBP. Pasal 9 PP tersebut menetapkan denda = ((A − B) × C × D) × TD untuk parameter berbasis beban, dan C × D × TD untuk warna, coliform, pH, dan suhu, dengan A = konsentrasi aktual, B = baku mutu, C = debit, dan D = lama pelanggaran. Tarifnya tercantum di Lampiran XII.A.1 [R35]. Tarif warna bertingkat menurut hasil uji:

| Warna hasil uji | Tarif denda |
| :-- | --: |
| > 200 s.d. 600 Pt-Co | Rp12.500/m³ |
| > 600 s.d. 1.000 Pt-Co | Rp25.000/m³ |
| > 1.000 s.d. 1.400 Pt-Co | Rp37.500/m³ |
| > 1.400 Pt-Co | Rp50.000/m³ |

**Contoh perhitungan denda (hipotetis).** Rumus Lampiran VII [R27]: untuk COD, denda = (konsentrasi aktual − baku mutu) / 1000 × debit × Rp50.000/kg × W; untuk warna 200–600 Pt-Co, denda = Rp12.500/m³ × debit × W. W = 30 hari bila pelanggaran ditemukan dari contoh uji pengawas, atau lama pelanggaran sebenarnya bila dari data pemantauan terus-menerus. Pada IPAL 1.200 m³/hari dengan COD 200 mg/L (baku mutu 115) dan warna 400 Pt-Co:

| Parameter | Perhitungan | Denda |
| :-- | :-- | --: |
| COD | 102 kg/hari × Rp50.000 × 30 hari | Rp153.000.000 |
| Warna | Rp12.500 × 1.200 m³/hari × 30 hari | Rp450.000.000 |
| **Total** | | **Rp603.000.000** |

Contoh ini menunjukkan bahwa **warna**, parameter yang tidak dipantau SPARING tekstil, dapat menjadi komponen denda terbesar. Contoh ini memakai tingkat tarif terendah. Bila warna yang terukur 800 Pt-Co, tarifnya menjadi Rp25.000/m³ dan denda warna pada debit serta lama yang sama menjadi Rp900.000.000. Angka ini bukan kasus nyata; dalam satu kejadian nyata denda bergantung pada hasil uji, debit, dan lama pelanggaran.

### 10.3 Estimasi CAPEX (Satu Titik Buang, Indikatif)

Untuk debit 1.200 m³/hari dengan tangki untuk satu kejadian 30 menit (±25 m³, §4.3):

| Komponen | Rentang harga listing |
| :-- | --: |
| Tangki karantina 25–30 m³ (FRP atau PE) | Rp85 juta – Rp148 juta |
| Sensor *online*: pH, konduktivitas, turbiditas, suhu, COD UV254, warna spektral AS7341, flowmeter DN100 | Rp101 juta – Rp169 juta |
| Jar tester 6 spindle (manual, sebagai pendekatan) dan 3 pompa dosing | Rp34 juta – Rp56 juta |
| Komputer edge dan kamera | Rp4 juta – Rp6 juta |
| **Subtotal komponen berharga rupiah** | **±Rp224 juta – Rp379 juta** |
| Gerbang 3-arah DN100 elektrik (*flanged*) | US$2.124,78 (vendor luar negeri; tidak dikonversi) |

**Belum termasuk:** pekerjaan sipil dan perpipaan, pompa pengosongan, panel listrik, rumah dan pembersih sensor, instalasi, PPN, dan ongkos kirim. Jar-test otomatis belum tersedia sebagai produk jadi, sehingga harga jar tester manual dipakai sebagai pendekatan. Pabrik berdebit ≥ 1.000 m³/hari sudah wajib memasang SPARING [R1]; apakah sensornya dapat dipakai bersama oleh gerbang belum diperiksa. Bila gerbang menahan setiap batch sampai hasil lab 3 jam, tangki menjadi ±150 m³ (§4.3), dan harganya tidak ditemukan.

**Opsi perangkat merek industri.** Tabel di atas memakai komponen marketplace, sebagian di antaranya kelas hobi (sensor warna AS7341, kamera ESP32-CAM). Bila dihitung ulang dengan perangkat merek industri yang lazim di IPAL, subtotal yang sama menjadi **±Rp1,25 miliar – Rp1,47 miliar**, sekitar 3,9–5,6 kali opsi marketplace. Perangkat yang dihitung: Endress+Hauser untuk pH, konduktivitas, turbiditas, transmitter, dan flowmeter DN100; probe UV-Vis WTW CarboVis 705 IQ TS Co yang melaporkan COD, TSS, dan warna Pt-Co (menggantikan sensor UV254 dan AS7341); pompa dosing Grundfos DDA; PLC Siemens S7-1200 dan PC industri Siemens; jar tester Phipps & Bird; dan tangki yang sama. Komponen termahal adalah probe UV-Vis (±Rp507 juta, 34–41% dari subtotal).

Harga ini adalah harga listing distributor di AS dan Eropa pada 11 November 2026, dikonversi dengan kurs tengah transaksi Bank Indonesia hari itu (USD 1 = Rp18.059,00; EUR 1 = Rp20.300,13), dan sudah termasuk biaya tambahan 8,4% dari Endress+Hauser. Belum termasuk bea masuk, PPN, ongkos kirim internasional, controller dan kabel probe UV-Vis, serta gerbang 3-arah kelas air limbah, yang harganya harus diminta dari vendor. Harga distributor Indonesia untuk perangkat ini tidak ditemukan. Subtotal ini lebih besar dari contoh denda satu pelanggaran (Rp603 juta, §10.2), tetapi masih di bawah batas denda Rp3 miliar per pelanggaran. Rincian dan tautan setiap harga ada di `docs/estimasi-biaya.md` bagian 1b.

### 10.4 Biaya per Kejadian

| Butir | Biaya per batch 25 m³ |
| :-- | --: |
| Penetral S1 (asam kuat pH 2): 11,8 kg NaOH (hasil simulator), NaOH Rp16.400–27.840/kg | ±Rp194.000 – Rp329.000 |
| Penetral S2 (asam lemah ber-penyangga): 73,3 kg NaOH | ±Rp1,2 juta – Rp2,0 juta |
| Uji COD laboratorium untuk batch zona abu-abu, per sampel [R34] | Rp37.000 – Rp120.000 |

PAC, listrik, tenaga kerja, dan pengelolaan lumpur belum dihitung.

### 10.5 Potensi Jasa

1. **Penjualan dan pemasangan sistem** (CAPEX dibayar pabrik), disesuaikan dengan debit dan durasi kejadian (§4.3).
2. **Layanan berkala**: kalibrasi sensor terhadap hasil laboratorium (meniru ketentuan kalibrasi internal SPARING minimal sebulan sekali [R19]), perawatan sensor, dan pembaruan model deteksi.
3. **Layanan verifikasi laboratorium** untuk batch zona abu-abu dan uji berkala (BOD₅, amonia, fenol, krom, sulfida, minyak dan lemak), bekerja sama dengan laboratorium terakreditasi.
4. **Integrasi dengan layanan SPARING** yang sudah ada di pasar, sehingga satu penyedia menangani pelaporan (SPARING) dan pencegahan (RIVER-GUARD). Ini peluang, bukan kerja sama yang sudah ada.

Harga layanan berkala belum ditetapkan.

### 10.6 Kelayakan dan Data yang Masih Dibutuhkan

Biaya perangkat opsi marketplace ±Rp224–379 juta (di luar gerbang dan pekerjaan sipil) berada pada orde yang sama dengan **satu** contoh denda administratif di atas (Rp603 juta). Dengan perangkat merek industri (±Rp1,25–1,47 miliar, §10.3), biaya perangkat sekitar 2–2,4 kali contoh denda tersebut, tetapi masih di bawah batas denda Rp3 miliar per pelanggaran. Biaya penetral per kejadian hanya ratusan ribu sampai ±Rp2 juta. Namun **masa balik modal belum dapat dihitung**, karena bergantung pada data yang belum dimiliki:
- **Frekuensi *upset*** di IPAL tekstil kecil–menengah. Direncanakan wawancara 2–3 operator IPAL (masukan mentor).
- Biaya pekerjaan sipil, perpipaan, dan harga lokal gerbang DN100–DN150.
- Kerugian akibat penghentian produksi bila dikenai paksaan pemerintah.
- Kemungkinan memakai bersama sensor SPARING yang sudah terpasang.

Tanpa data tersebut, bab ini hanya menunjukkan **orde besaran** biaya dan risiko, bukan kelayakan finansial.

---

## 11. Tim dan Pembagian Peran

Pembagian tugas mengikuti rencana kerja tim (slide *Next steps* pada dek brainstorming).

| Anggota | Tanggung jawab |
| :-- | :-- |
| Titanio Yudista | Daftar aset 3D (saluran *outfall*, gerbang 3-arah, tangki karantina, pompa dosing, impeller); simulator inti, interlock, dan dashboard ujung-ke-ujung, termasuk demo tiga air pembanding (S11); pemodelan aset di Blender (via mcp-for-blender) dan ekspor glTF ke Three.js; sensor warna spektral 8 kanal (Pt-Co), COD *online* virtual, dan aturan lepas k × baku mutu |
| Muhammad Wildan Irsyadulloh | Penghubung *state* simulator ke animasi 3D (gerbang, warna air, flok, level tangki) lewat WebSocket; render citra variasi kondisi air dari scene 3D untuk data latih CV |

---

## Daftar Rujukan

- **[R1]** Peraturan Menteri LHK No. P.93/MENLHK/SETJEN/KUM.1/8/2018 tentang Pemantauan Kualitas Air Limbah secara Terus Menerus dan Dalam Jaringan bagi Usaha dan/atau Kegiatan (Berita Negara 2018 No. 1236), Pasal 2, Pasal 7, dan Lampiran. https://peraturan.go.id/files/bn1236-2018.pdf — diubah dengan Permen LHK No. P.80/MENLHK/SETJEN/KUM.1/10/2019 (ditetapkan 18 Oktober 2019), Lampiran II (parameter per usaha/kegiatan) dan Lampiran III. https://peraturan.bpk.go.id/Download/156879/Permen%20LHK%20Nomor%20%2080%20Tahun%202019.pdf
- **[R2]** Peraturan Menteri Lingkungan Hidup/Kepala BPLH No. 12 Tahun 2025 tentang Baku Mutu Air Limbah bagi Usaha dan/atau Kegiatan Tekstil, ditetapkan 4 September 2025, Pasal 4 dan Lampiran I; diundangkan 9 September 2025 (BN 2025 No. 679). https://peraturan.bpk.go.id/Details/345623/permen-lhbplh-no-12-tahun-2025 ; salinan: https://wasdal.jakarta.go.id/asset/files/portal//Permen%20LH%20No%2012%20Tahun%202025%20tentang%20Baku%20Mutu%20Air%20Limbah%20bagi%20Usaha%20dan%20atau%20Kegiatan%20Tekstil.pdf
- **[R3]** Antara News, "KLHK dipisah jadi dua kementerian baru", Oktober 2024. https://kalbar.antaranews.com/berita/602469/klhk-dipisah-jadi-dua-kementerian-baru
- **[R4]** Seneda, R. M., Garcia, G. F., & Reis, A. G. dos (2021). "Flocculation kinetics: a comparative study on the use of polyaluminium chloride with high and low basicity and alum". *Engenharia Sanitária e Ambiental*, 26(2), 283–290. https://doi.org/10.1590/S1413-415220190297
- **[R5]** Wei, N., Zhang, Z., Liu, D., dkk. (2015). "Coagulation behavior of polyaluminum chloride: Effects of pH and coagulant dosage". *Chinese Journal of Chemical Engineering*, 23(6), 1041–1046. https://doi.org/10.1016/j.cjche.2015.02.003
- **[R6]** Bureau of Indian Standards, IS 3025 (Part 50):2001 (Reaffirmed 2006), "Methods of Sampling and Test (Physical and Chemical) for Water and Waste Water — Part 50: Jar Test (Coagulation Test)". https://archive.org/download/gov.law.is.3025.50.2001/is.3025.50.2001.pdf
- **[R7]** Virginia Administrative Code 12VAC5-590-871 (nilai tipikal G dan T untuk pengadukan cepat & flokulasi). https://law.lis.virginia.gov/admincode/title12/agency5/chapter590/section871/
- **[R8]** PNWS-AWWA, "Chemical Mixing: Nothing but a G Thing". https://pnws-awwa.org/wp-content/uploads/2024/06/Chemical-Mixing-Nothing-but-a-G-Thing.pdf
- **[R9]** Kern, P., Wolf, C., Gaida, D., dkk. (2014). "COD and NH4-N estimation in the inflow of Wastewater Treatment Plants using Machine Learning Techniques". *2014 IEEE International Conference on Automation Science and Engineering (CASE)*, 812–817. https://doi.org/10.1109/COASE.2014.6899419
- **[R10]** DFRobot SEN0161-V2 Gravity Analog pH Sensor/Meter Kit V2, Rapid Online. https://rapidonline.com/dfrobot-sen0161-v2-gravity-analog-ph-sensor-meter-kit-v2-75-0269
- **[R11]** ahujasid/mcp-for-blender (GitHub), lisensi MIT; sebelumnya bernama blender-mcp (paket PyPI `blender-mcp` kini pembungkus `mcp-for-blender`). Diperiksa 6 November 2026 (versi 2.2.7). https://github.com/ahujasid/mcp-for-blender
- **[R12]** Gravity Analog TDS Sensor/Meter (SEN0244), The Pi Hut. https://thepihut.com/products/gravity-analog-tds-sensor-meter-for-arduino
- **[R13]** Toh-arlim, M., Sukaridhoto, S., Al Rasyid, M. U. H., dkk. (2026). "Development of an Automated Jar Testing System Based on the Internet of Things (IoT) with 3D Web Visualization". *JITEKI* (Universitas Ahmad Dahlan). https://journal.uad.ac.id/index.php/JITEKI/article/view/32077 (DOI 10.26555/jiteki.v12i1.32077 belum terdaftar saat diperiksa)
- **[R14]** Mridha, M. J. H., Hossain, M. S., Imran, S. M., dkk. (2025). "Real-Time ETP Outlet Monitoring Framework Leveraging Environmental IoT, Colorimetry, and Learning Theory". *IEEE Access*. https://doi.org/10.1109/ACCESS.2025.3576826
- **[R15]** Chavhan, N., Bhattad, R., Khot, S., dkk. (2025). "APAH: An autonomous IoT driven real-time monitoring system for industrial wastewater". *Digital Chemical Engineering*. https://doi.org/10.1016/j.dche.2025.100217
- **[R16]** Nazuwatussya'diyah, Ekawati, E., & Pradipta, J. (2026). "Model Reference Adaptive Control for pH Neutralization in Batik Wastewater Treatment". *Jurnal Otomasi Kontrol dan Instrumentasi*, 18(1). https://doi.org/10.5614/joki.2026.18.1.4
- **[R17]** Peraturan Pemerintah No. 22 Tahun 2021 tentang Penyelenggaraan Perlindungan dan Pengelolaan Lingkungan Hidup. https://peraturan.bpk.go.id/Details/161852/pp-no-22-tahun-2021
- **[R18]** Badan Standardisasi Nasional, SNI 6989.2:2019, "Air dan air limbah – Bagian 2: Cara uji kebutuhan oksigen kimiawi (*chemical oxygen demand*/COD) dengan refluks tertutup secara spektrofotometri".
- **[R19]** Keputusan Menteri Lingkungan Hidup/Kepala BPLH No. 3441 Tahun 2025 tentang Standar Sistem Pemantauan Air Limbah secara Terus Menerus dan Dalam Jaringan untuk Pemantauan Titik Penaatan Air Limbah, ditetapkan 23 Desember 2025, Lampiran (spesifikasi sensor dan kalibrasi internal). Salinan diberikan mentor pada Checkpoint 2.
- **[R20]** APHA, AWWA, & WEF, *Standard Methods for the Examination of Water and Wastewater*, Method 2120 Color (edisi 1992). https://law.resource.org/pub/us/cfr/ibr/002/apha.method.2120.1992.html
- **[R21]** ams OSRAM, "AS7341 11-Channel Multi-Spectral Digital Sensor", Datasheet DS000504 v3-00 (2020). https://look.ams-osram.com/m/24266a3e584de4db/original/AS7341-DS000504.pdf
- **[R22]** Ahmed, T. (2022). "Spectrochemical data of the dyes EBT, MB, MO and RB5" (spektrum UV-Vis dan koefisien absorpsi; data mentah tersedia di Codeberg). https://solarchemist.se/2022/08/06/spectrochemical-properties-dyes/
- **[R23]** Badan Standardisasi Nasional, SNI 6989.80:2011, "Air dan air limbah – Bagian 80: Cara uji warna secara spektrofotometri".
- **[R24]** Undang-Undang No. 32 Tahun 2009 tentang Perlindungan dan Pengelolaan Lingkungan Hidup (Pasal 80, 100). https://peraturan.bpk.go.id/Details/38771/uu-no-32-tahun-2009
- **[R25]** Undang-Undang No. 6 Tahun 2023 tentang Penetapan Perppu No. 2 Tahun 2022 tentang Cipta Kerja menjadi Undang-Undang (Pasal 22: Pasal 82A–82C UU 32/2009). https://peraturan.bpk.go.id/Details/246523/uu-no-6-tahun-2023
- **[R26]** Peraturan Pemerintah No. 22 Tahun 2021 tentang Penyelenggaraan Perlindungan dan Pengelolaan Lingkungan Hidup (Pasal 514, 517). https://peraturan.bpk.go.id/Details/161852/pp-no-22-tahun-2021
- **[R27]** Peraturan Menteri Lingkungan Hidup/Kepala BPLH No. 6 Tahun 2026 tentang Pengawasan dan Sanksi Administratif Bidang Lingkungan Hidup (Pasal 38–46, 56; Lampiran VII), mencabut Permen LHK No. 14 Tahun 2024. https://peraturan.bpk.go.id/Details/351291/permen-lhbplh-no-6-tahun-2026
- **[R28]** Undang-Undang No. 1 Tahun 2026 tentang Penyesuaian Pidana (Lampiran I nomor 70). https://peraturan.bpk.go.id/Details/337869/uu-no-1-tahun-2026
- **[R29]** Undang-Undang No. 1 Tahun 2023 tentang Kitab Undang-Undang Hukum Pidana (Pasal 79). https://peraturan.bpk.go.id/Details/234935/uu-no-1-tahun-2023
- **[R30]** Jabar Ekspres (26 Februari 2020), "Pabrik tekstil di Cimahi terbukti buang limbah, PN Bale Bandung putuskan bayar ganti rugi Rp4,2 miliar". https://jabarekspres.com/berita/2020/02/26/pabrik-tekstil-di-cimahi-terbukti-buang-limbah-pn-bale-bandung-putuskan-bayar-ganti-rugi-rp-42-miliar/
- **[R31]** Radar Bromo (21 September 2024), "Pabrik tekstil di Pandaan disanksi bayar Rp48 miliar setelah divonis cemari lingkungan"; Mongabay Indonesia (3 Oktober 2024). https://radarbromo.jawapos.com/pandaan/1005110883/pabrik-tekstil-di-pandaan-disanksi-bayar-rp-48-miliar-setelah-divonis-cemari-lingkungan ; https://www.mongabay.co.id/2024/10/03/cemari-lingkungan-perusahaan-tekstil-di-pasuruan-dihukum-rp48-miliar-kasus-lainnya/
- **[R32]** Mongabay Indonesia (31 Oktober 2025), "Setahun Kementerian Lingkungan: penegakan hukum, industri nikel jadi sorotan". http://mongabay.co.id/2025/10/31/setahun-kementerian-lingkungan-penegakan-hukum-industri-nikel-jadi-sorotan/
- **[R33]** PT SUCOFINDO, halaman layanan Pengujian dan Analisis serta Konsultasi (Sparing), diakses 11 November 2026. https://sucofindo.co.id/id/layanan/pengujian-dan-analisis ; https://sucofindo.co.id/id/layanan/konsultasi
- **[R34]** Tarif uji COD air limbah: BTAM Cipta Karya Kementerian PUPR, https://btamciptakarya.pu.go.id/daftarlayanan/3 ; Balai Labkesmas Palembang (tarif PNBP, PMK 45/2024), https://labkesmas-palembang.go.id/tarif_layanan (diakses 11 November 2026).
- **[R35]** Peraturan Pemerintah No. 36 Tahun 2024 tentang Jenis dan Tarif atas Jenis Penerimaan Negara Bukan Pajak yang Berlaku pada Kementerian Lingkungan Hidup dan Kehutanan (Pasal 9; Lampiran XII.A.1). https://sipnbp.phl.kehutanan.go.id/v2/peraturan/PP_Nomor_36_Tahun_2024.pdf
- **[R36]** Kong, H., & Wu, H. (2009). "A Rapid Determination Method of Chemical Oxygen Demand in Printing and Dyeing Wastewater Using Ultraviolet Spectroscopy". *Water Environment Research*, 81(11), 2381–2386. https://doi.org/10.2175/106143009X426059
- **[R37]** Mai, W., Zhang, J.-F., Zhao, X.-M., Li, Z., & Xu, Z.-W. (2017). "Partial Least Squares Regression Calibration of an Ultraviolet-Visible Spectrophotometer for Measurements of Chemical Oxygen Demand in Dye Wastewater". *Journal of Applied Spectroscopy*, 84(5), 804–810. https://doi.org/10.1007/s10812-017-0548-6
- **[R38]** Calderón, A., & González, I. (2017). "Some Hardware and Instrumentation Aspects of the Development of an Automation System for Jar Tests in Drinking Water Treatment". *Sensors*, 17(10), 2305. https://doi.org/10.3390/s17102305
