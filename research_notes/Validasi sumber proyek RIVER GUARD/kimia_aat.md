# Kimia dan praktik pengolahan Air Asam Tambang (AAT) batubara: validasi asumsi RIVER-GUARD

## 1. pH yang dibutuhkan untuk mengendapkan Mn(II) dengan kapur; apakah Fe sudah lepas pada pH ~7–8?

### Takeaway
Literatur mendukung asumsi bahwa Mn butuh pH tinggi. Ambang yang umum dikutip adalah pH >9 sampai ~10, dan pH 10.5 disebut "kadang diperlukan untuk penyisihan Mn yang sempurna". Jadi target pH 10.5 memang di ujung konservatif dan wajar diberi label ASUMSI. Fe(III) sudah mengendap mulai pH ~3.5. Fe(II) baru mengendap pada pH >8.5 kecuali dioksidasi lebih dulu (aerasi), lalu cukup dinaikkan ke pH 6–7.

### Cited Findings
- Ferric iron (Fe3+) mengendap pada pH sekitar 3.5 sebagai "yellow boy" berwarna kuning-oranye. Ferrous iron (Fe2+) baru membentuk Fe(OH)2 pada pH >8.5. Cara yang lebih efisien adalah aerasi dulu (Fe2+ menjadi Fe3+), lalu menaikkan pH ke 6–7. — [Lehigh EnviroSci, AMD: Overview of chemicals (teksnya mirip uraian Skousen)](https://ei.lehigh.edu/envirosci/enviroissue/amd/links/chem1.html)
- Sumber yang sama: jika Fe < 4× Mn, Mn tidak ikut tersisihkan lewat ko-presipitasi dan dibutuhkan pH >9. "Sometimes a pH of 10.5 is necessary for complete removal of manganese." Pernyataan yang hampir sama ada di paten AS 7115201 dan 6932909. — [Lehigh](https://ei.lehigh.edu/envirosci/enviroissue/amd/links/chem1.html); [US 7115201](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7115201)
- Skousen menyebut Fe3+ mengendap ketika air mencapai pH ≥3.5. — [Skousen, Passive Treatment Systems… (WV Mine Drainage Task Force)](https://www.wvmdtaskforce.com/wp-content/uploads/2015/12/95-skousen.pdf)
- Aguiar et al. (WIT Press 2010): kapur maupun batu kapur efektif menyisihkan Mn pada pH >10. Mn turun di bawah 1.0 mg/L pada pH 10.0 dengan kapur (pH 9.1 dengan batu kapur), dan volume lumpur dari kapur 50% lebih kecil. — [WIT Press](https://www.witpress.com/elibrary/wit-transactions-on-ecology-and-the-environment/135/21084)
- Paten AS 6139753: netralisasi kapur butuh pH ≥10 agar Mn turun di bawah 3 ppm. Skema bertahap yang diusulkan: batu kapur dan aerasi pada pH 5–6, lalu kapur pada pH 9–10. — [US 6139753](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6139753)
- Pengendapan penuh Mn(OH)2 butuh pH ~11 dengan konsumsi kapur yang besar, dan air olahan pH >10 tidak bisa langsung dibuang tanpa penyesuaian pH (Ladeira & Gonçalves 2008, dikutip dalam ikhtisar). — [ScienceDirect Topics: Manganese Removal](https://www.sciencedirect.com/topics/engineering/manganese-removal)
- Lovett: pH 10 pada larutan akhir tidak mutlak diperlukan. Yang dibutuhkan adalah zona lokal pH 9–10 dan waktu reaksi yang cukup. — [Lovett, Removal of Mn from AMD](https://www.wvmdtaskforce.com/wp-content/uploads/2015/12/92-lovett.pdf)
- Watzlaf: endapan Mn yang baru terbentuk mulai larut kembali pada pH 8.5. Ini relevan untuk langkah "turunkan kembali ke pH 8.5": lumpur Mn harus sudah dipisahkan sebelum pH diturunkan. — [Watzlaf, Chemical stability of Mn and Fe](https://www.wvmdtaskforce.com/wp-content/uploads/2015/12/90-watzlaf.pdf)
- Contoh Indonesia, jar test Supriyanto et al. (2025) di KPL AL-14 PT Bukit Asam: pH awal 5.20, Mn awal hanya 0.41 mg/L. Dengan CaO 0.1/0.2/0.3/0.4/0.5 g/L, pH naik ke 7.21/8.32/9.26/10.45/11.35, Mn turun ke 0.467/0.414/0.384/0.315/0.281 mg/L, dan Fe turun dari 0.58 ke 0.13 mg/L. Dosis yang dipilih adalah 0.1 g/L karena pH di atas 9 melanggar baku mutu. — [Supriyanto, Husni & Nursani 2025, Blantika 3(12)](https://blantika.publikasiku.id/index.php/bl/article/download/471/617)
- Kasus pH 7–8: di Motokura Mine (Jepang), Mn tersisihkan pada pH ~7–8 lewat aktivitas biologis di lapisan batu kapur. Residu MnO2 juga menyisihkan Mn dari 140 ke <1 mg/L pada pH 6.8–7.2. — [PMC7708634](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7708634/); [WIT Press](https://www.witpress.com/elibrary/wit-transactions-on-ecology-and-the-environment/135/21084)

### Inferences
- Target pH 10.5 bisa dipertahankan sebagai ASUMSI konservatif (batas atas yang dikutip literatur). Penulisannya sebaiknya "pH 9.5–10.5 tergantung rasio Fe:Mn, ditetapkan lewat jar test", bukan nilai tetap.
- Contoh "AAT setengah ternetralisasi pH 6.5 masih Mn 14 mg/L" konsisten secara kimia. Mn larut sampai pH ~9, dan Mn inlet 13.95 mg/L tercatat di KPL 39 PT Indominco (bagian 3).
- Contoh "air oranye pH 7, Fe 7.39 mg/L" juga konsisten. Pada pH 7, Fe(III) seharusnya sudah mengendap, sehingga Fe 7.39 mg/L kemungkinan besar Fe total yang tersuspensi sebagai flok Fe(OH)3. Sensor celup pH/EC/kekeruhan tidak bisa membedakan ini dari partikel tanah biasa.
- Langkah "kembali ke pH 8.5" berisiko melarutkan kembali Mn jika lumpur belum diendapkan atau disaring (Watzlaf). Urutan proses perlu menyebut tahap pemisahan padatan sebelum pH diturunkan.

### Gaps
- Bab kimia Skousen & Ziemkiewicz (1996) yang asli tidak berhasil diakses langsung. Kutipan pH 10.5 di atas berasal dari halaman Lehigh dan teks paten.
- Belum ditemukan studi Indonesia yang menguji kapur sampai pH 10–10.5 pada AAT ber-Mn tinggi (>10 mg/L). Data Supriyanto hanya untuk Mn awal <0.5 mg/L.

## 2. Apakah EC kredibel sebagai proxy logam/sulfat? Studi deteksi oker Fe(OH)3 dengan kamera atau kekeruhan

### Takeaway
EC adalah proxy yang cukup kuat untuk sulfat di air yang jelas terdampak AAT (r ~0.9). Untuk logam, EC hanya berguna selama pH masih dalam rentang di mana logam itu larut, dan butuh regresi lokal. Di lokasi dengan AAT lemah, korelasinya bisa hilang. Untuk kamera, tidak ditemukan studi lapangan yang memakai citra RGB langsung untuk mendeteksi "yellow boy" di saluran outlet. Yang ada adalah kolorimetri Fe berbasis kamera ponsel di laboratorium, dengan peringatan bahwa RGB bergantung pada perangkat dan pencahayaan.

### Cited Findings
- Gray (1996): sulfat dan konduktivitas adalah indikator AAT yang baik dan, tidak seperti pH, tetap sensitif walaupun sudah sangat terencerkan. Konduktivitas bisa memprediksi sulfat lewat regresi, dan prediksi paling akurat bila persamaannya khusus untuk rentang EC atau sumber AAT tertentu. Estimasi logam dari EC hanya mungkin bila pH berada dalam rentang kelarutan logam tersebut. — [Gray 1996, Springer](https://link.springer.com/article/10.1007/BF00766705)
- Valente et al. (2013): di sungai terdampak AAT, korelasi EC–SO4 = 0.90 dan Cd–EC = 0.895. Model neuro-fuzzy dengan input pH, EC dan sulfat memprediksi Fe, Mn, Cu, Zn, Cd dan As. — [J. Geochem. Explor.](https://www.sciencedirect.com/science/article/abs/pii/S0375674212001471)
- Studi satu dekade di Brasil: korelasi EC/pH lapangan dengan SO4, Fe, Mn dan Al laboratorium signifikan hanya pada kelompok air terdampak AAT, tidak pada air yang tidak terdampak. Regresi sulfat–EC menjadi prediktor terbaik dan juga menangkap perubahan saat badai. — [PubMed 38194202](https://pubmed.ncbi.nlm.nih.gov/38194202)
- Kontra: pada tailing emas/perak, EC real-time tidak berkorelasi dengan sulfat di hilir (r = 0.051), tetapi pelepasan asam dan sulfat di sana sangat kecil. — [Minerals 11:1436 (2021)](https://doi.org/10.3390/min11121436)
- Air AAT bisa tampak jernih bila Fe masih larut (pH rendah). Warna kuning-oranye baru muncul saat Fe mengendap. — [WVU Extension](https://extension.wvu.edu/natural-resources/acid-mine-drainage/about-acid-mine-drainage/visual-sensory-characteristics-of-acid-mine-drainage)
- Kolorimetri Fe dengan kamera, pemindai dan ponsel: nilai RGB tidak setara antarperangkat tanpa manajemen warna. Hasil membaik setelah dikonversi ke ruang warna seragam. — [Food Chem. 2018, ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0308814618315796)
- Sensor kolorimetri ponsel dengan sel warna referensi di dalam citra menurunkan ketergantungan pada pencahayaan dan model ponsel. — [MDPI Sensors 25(15):4693](https://www.mdpi.com/1424-8220/25/15/4693)

### Inferences
- Pemicu "EC > 1.5 × median 1 jam" punya dasar sebagai proxy lonjakan sulfat atau zat terlarut. Namun ia tidak membedakan logam dari garam lain, dan saat hujan EC bisa turun karena pengenceran walaupun beban logam naik (Brasil: EC menangkap perubahan saat badai). Perlu dicatat di asumsi.
- Pemicu pH < 6.0 dan "indeks oranye" saling melengkapi. Air asam yang jernih (Fe larut) tertangkap oleh pH, sedangkan air netral yang oranye (Fe sudah mengendap) tertangkap kamera. Logika ini sejalan dengan WVU Extension.
- Indeks oranye kamera perlu panel referensi warna atau white balance di bidang pandang, sesuai praktik kolorimetri ponsel. Indeks ini juga harus diberi label sebagai heuristik, karena belum ada validasi literatur untuk deteksi Fe(OH)3 di outlet.

### Gaps
- Tidak ditemukan studi peer-reviewed yang memakai kamera RGB lapangan atau UAV untuk mengkuantifikasi oker di saluran tambang batubara. Belum dicari: "UAV RGB acid mine drainage mapping" dan penginderaan jauh oksihidroksida besi.
- Tidak ada data korelasi EC–Fe/Mn khusus AAT batubara Indonesia.

## 3. Komposisi khas AAT batubara Indonesia (Kalimantan, Sumatra)

### Takeaway
Rentangnya lebar. Inlet AAT bisa pH ~3 dengan Mn 14–21 mg/L. Fe kadang rendah (~2 mg/L) dan kadang tinggi (sampai 76 mg/L). Sulfat 23–551 mg/L di Kaltim. TSS inlet ratusan sampai ribuan mg/L, sedangkan outlet KPL yang terkelola bisa pH ~7, Fe <0.04 dan Mn ~0.006 mg/L. Baku mutu yang umum dipakai: pH 6–9, Fe 7 mg/L, Mn 4 mg/L, TSS 200–400 mg/L (bergantung aturan).

### Cited Findings
- KPL 39 PT Indominco Mandiri (Kaltim), inlet: pH 3, Fe 2.12 mg/L, Mn 13.95 mg/L (di atas batas 4 mg/L). Dosis CaO di jar test 0.46 g/L. Perlakuan P3 (kapur + Pistia stratiotes) menaikkan pH 138.67% dan menurunkan Mn 99.15% dalam 28–30 hari. — [Naufal & Asrifah 2026, KURVATEK 11(1):101–110 (PDF, akses 403; angka dari cuplikan pencarian dan ResearchGate)](https://journal.itny.ac.id/index.php/krvtk/article/download/6439/2266/18634); [ResearchGate](https://www.researchgate.net/scientific-contributions/Rifki-Naufal-2349553639)
- Survei perusahaan batubara di Kaltim: pH air limbah 4.2–10, Fe sampai 76 mg/L (lokasi E-2), Mn memenuhi baku mutu, sulfat 23–551 mg/L. — [Neliti, Penaatan perusahaan tambang batubara di Kalimantan](https://media.neliti.com/media/publications/374521-none-50c967d7.pdf)
- Studi netralisasi aktif/pasif: pH awal 3.31, Mn awal 21.4 mg/L. — [ResearchGate](https://www.researchgate.net/publication/385733864_Netralisasi_Air_Asam_Tambang_Menggunakan_Pengolahan_Aktif_dan_Pasif)
- Kolam bekas tambang PT Berau Coal: pH 5.5, TSS 260 mg/L, Fe 4.7 mg/L, Mn 0.2 mg/L. Sungai Lati pH 3.6–3.75. — [ResearchGate](https://www.researchgate.net/publication/273916826_PENCEMARAN_AIR_DAN_TANAH_DI_KAWASAN_PERTAMBANGAN_BATUBARA_DI_PT_BERAU_COAL_KALIMANTAN_TIMUR)
- PT Antang Gunung Meratus (Kalsel), outlet KPL induk Juli 2022: pH 6.9–7.5, Fe <0.04 mg/L, Mn 0.006, Cd <0.004 mg/L. TSS WWTP tertinggi 4,788 mg/L (Juli 2022), rata-rata TSS inlet 1,131 ppm. — [Azhari et al. 2023, JASMET 4(2):86–93](https://ejurnal.itats.ac.id/jasmet/article/view/4834)
- KPL AL-14 PT Bukit Asam (Sumsel): inlet pH 5.20, TSS 218 mg/L, Fe 0.58 mg/L, Mn 0.41 mg/L. Debit 0.387 m³/s. — [Supriyanto et al. 2025](https://blantika.publikasiku.id/index.php/bl/article/download/471/617)
- Baku mutu yang dikutip Supriyanto et al. (merujuk Permen LH No. 5/2022): pH 6–9, TSS 200 mg/L, Fe 7.0 mg/L, Mn 4.0 mg/L. Perda Kaltim No. 2/2011: pH 6–9, Fe 7, Mn 4, TSS 300 mg/L. Sebagian survei memakai TSS 400 mg/L. — [Supriyanto et al. 2025](https://blantika.publikasiku.id/index.php/bl/article/download/471/617); [ringkasan pencarian, sumber Neliti/UMI](https://jurnal.fti.umi.ac.id/public/journals/15/articles/1464/6756fa013511f.pdf)

### Inferences
- Contoh air RIVER-GUARD (pH 3, Mn ~14 mg/L, Fe 7.39 mg/L) berada di dalam rentang yang dilaporkan untuk Kalimantan.
- AAT Indonesia sering bertipe Mn tinggi dengan Fe rendah. Kasus ini tepat masuk kondisi "Fe < 4× Mn" (bagian 1), sehingga ko-presipitasi Mn bersama Fe tidak bisa diandalkan dan pH tinggi memang diperlukan.

### Gaps
- Data sulfat Kalimantan Selatan dan Sumatra hampir tidak ditemukan. Sulfat di Indonesia hanya bersumber dari satu survei Kaltim.
- Batas TSS (200, 300 atau 400 mg/L) bergantung regulasi yang berlaku. Teks Permen LH 5/2022 belum diverifikasi langsung.

## 4. Korelasi kekeruhan–TSS di air tambang: R² khas dan kebutuhan kalibrasi lokal

### Takeaway
Tidak ada faktor konversi NTU ke TSS yang universal. Panduan resmi (Alberta) meminta minimal 20 pasang sampel dengan R² ≥0.85, sehingga syarat RIVER-GUARD "≥20 pasang sampel" sesuai praktik. Deviasi 27.3% pada uji tanpa kalibrasi masuk akal. Data gabungan lintas lokasi tambang bisa menghasilkan R² hanya 0.03.

### Cited Findings
- Panduan Alberta: hubungan TSS–kekeruhan unik untuk tiap instrumen dan lokasi. Kalibrasi meter 3 titik (0, 40, 400 NTU). Ideal 5 titik di bawah 15 NTU dan ≥5 titik lagi di bawah 500 NTU, total ≥20 sampel, untuk regresi linear dengan R² ≥0.85. — [Alberta, Conversion of NTU into TSS](https://www.alberta.ca/system/files/custom_downloaded_images/tr-conversion-of-nephelometric-turbidity-units.pdf)
- Alaska DGGS (tambang placer): data gabungan hulu dan hilir tambang memberi r² = 0.031. Setelah dipisah per lokasi, r² = 0.837. Sebanyak 13 dari 18 persamaan per lokasi melewati ambang yang dapat diterima. — [Alaska DGGS PDF 86-84](https://dggs.alaska.gov/webpubs/dggs/pdf/text/pdf1986_084.pdf)
- Thermo Fisher: setiap aliran sampel punya sifat hamburan cahaya sendiri. Contoh korelasi TSS = 0.7914·NTU dengan R² = 0.8157. Kalibrasi dari banyak sampel menangkap variasi harian dan musiman. — [Thermo Fisher app note](https://documents.thermofisher.com/TFS-Assets/LPD/Product-Information/Measuring-Suspended-Solids-Water-Wastewater-AN-SSONLINE-EN.pdf)
- Persamaan TSS = aT + b hanya valid untuk jenis partikel, distribusi ukuran, warna dan instrumen saat kalibrasi dibuat. Pembuangan air tambang disebut sebagai salah satu kasus penggunaannya. — [Atlas of Engineering](https://atlasofengineering.com/environmental-engineering/turbidity/)
- Kekeruhan dan TSS juga dipakai sebagai proxy transport logam di sungai, dengan hubungan terpisah untuk tiap lokasi. — [ResearchGate](https://www.researchgate.net/publication/297909369_Using_total_suspended_solids_TSS_and_turbidity_as_proxies_for_evaluation_of_metal_transport_in_river_water)
- PT Antang Gunung Meratus mengukur TSS dan pH dengan spektrofotometer DR 900 dan debit dengan flowmeter. Ini contoh pengukuran TSS secara optik di lokasi tambang Indonesia. — [Azhari et al. 2023](https://ejurnal.itats.ac.id/jasmet/article/view/4834)

### Inferences
- Flok Fe(OH)3 yang oranye menghamburkan cahaya berbeda dari lempung, sehingga kurva NTU–TSS kemungkinan perlu dipisah untuk kondisi air oranye dan air keruh tanah. Ini perlu konfirmasi lapangan.

### Gaps
- Tidak ditemukan nilai R² NTU–TSS dari KPL tambang batubara Indonesia.

## 5. Praktik jar test kapur di tambang batubara Indonesia, konsumsi kapur, dan biaya pengapuran berlebih

### Takeaway
Jar test dengan regresi dosis–pH adalah praktik baku di Indonesia. Dosis CaO yang dilaporkan sekitar 0.1–0.85 g/L. Angka Rp381.6 juta/bulan dari Supriyanto et al. (2025) memang ada, tetapi itu **total biaya kapur aktual per bulan**. **Pemborosan (selisih) akibat pengapuran berlebih adalah Rp156.96 juta/bulan.** Jika RIVER-GUARD menyebut Rp381.6 juta sebagai biaya over-liming, rumusannya perlu dikoreksi.

### Cited Findings
- Supriyanto, Husni & Nursani (Desember 2025), Blantika: Multidisciplinary Journal 3(12), KPL AL-14 (Taman), Tambang Air Laya PT Bukit Asam. Jar test 0–0.5 g/L, diaduk 60 rpm selama 5 menit, 28 April–30 Juni 2025. Regresi pH = 11.831·x + 5.6738 (R² = 0.9805). Dosis untuk pH 7/8/9/10 adalah 0.1121/0.1966/0.2812/0.3657 g/L. — [Blantika 3(12)](https://blantika.publikasiku.id/index.php/bl/article/download/471/617)
- Perhitungan di makalah yang sama:
  - Kebutuhan ideal: debit 0.387 m³/s × 0.1121 g/L = 156 kg/jam ≈ 5 karung (30 kg) per hari. Teks makalah mencampur satuan per jam dan per hari, perlu dicermati.
  - Pemakaian aktual rata-rata: 265 kg/jam, setara 10 karung (17 Mei–15 Juni 2025), dengan harian 120–1,050 kg/jam.
  - Biaya pada harga Rp2,000/kg: ideal Rp224.64 juta/bulan, aktual Rp381.6 juta/bulan, **selisih Rp156.96 juta/bulan**.
  - Abstrak menulis "pembengkakan biaya hingga Rp381.600.000/bulan", rumusan yang ambigu.
  - Faktor penyebab utama: curah hujan dan run off. Rekomendasi penulis: sistem monitoring otomatis dan blending system.
  
  — [Blantika 3(12)](https://blantika.publikasiku.id/index.php/bl/article/download/471/617)
- IUP Banko Barat, KPL BB 07 (PT Bukit Asam): dosis lab 0.2343–0.8468 g/L, setara 662–2,393 karung 25 kg. — [JIPL UIN Jakarta 2025](https://journal.uinjkt.ac.id/index.php/jipl/article/view/42497)
- KPL AL 03 Tambang Air Laya (Blantika 3(10), 2025): perkiraan skala lab 10,200 kg/hari × Rp5,000, hingga Rp842.4 juta/bulan. Kapur menaikkan pH, tawas menurunkan TSS. — [Blantika 3(10)](https://blantika.publikasiku.id/index.php/bl/article/download/425/592)
- KPL 01 AL Cik Ayib: 180 kg/hari, pH 5.5 naik ke 6.69–8.21, biaya Rp8.865 juta/bulan. Studi regresi lain di lokasi yang sama: Rp2.808 juta/hari saat normal dan Rp46.8 juta/hari saat hujan. — [Bajang JCI](https://bajangjournal.com/index.php/JCI/article/view/9527); [STIE Prabumulih](https://jurnal.stieprabumulih.ac.id/index.php/stie/article/view/103)
- KPL Pit 1 Timur Banko Barat: dosis aktual 875 kg/hari hanya mencapai pH rata-rata 4.31, di bawah baku mutu. — [Humantech 2022](https://journal.ikopin.ac.id/index.php/humantech/article/view/1181)
- PT Indominco (KURVATEK 2026): 0.46 g CaO per liter AAT dengan pH 3. — [Naufal & Asrifah 2026](https://journal.itny.ac.id/index.php/krvtk/article/download/6439/2266/18634)
- PT Antang Gunung Meratus: WWTP memakai koagulasi-flokulasi dengan polyamine 3.5 ppm dan polyacrylamide 0.5 ppm (jar test 500 mL). Biaya pengelolaan air tambang Juli 2022 Rp840,854,400 (bahan kimia Rp329.73 juta, PAC Rp28.05 juta, BBM dan sewa amphibious excavator Rp483.07 juta). — [Azhari et al. 2023](https://ejurnal.itats.ac.id/jasmet/article/view/4834)

### Inferences
- Rentang dosis RIVER-GUARD (~0.12 dan ~0.53 g/L untuk dua air yang sama-sama pH 3) masuk akal. Literatur Indonesia memuat 0.11–0.85 g/L. Perbedaan dosis pada pH yang sama dijelaskan oleh keasaman mineral (Fe, Al, Mn terlarut), yang tidak terbaca dari pH saja. Temuan ini mendukung jar test per batch.
- Cek internal: 620 kg untuk 2,000 m³ setara 0.31 g/L. Angka ini di antara 0.12 dan 0.53 g/L, jadi perlu dipastikan air contoh mana yang dipakai. Pada 0.53 g/L, 2,000 m³ butuh ~1,060 kg, dan pada 0.12 g/L ~240 kg.
- Data harian Supriyanto (120–1,050 kg/jam dengan debit hampir tetap) adalah argumen terkuat dari sumber Indonesia untuk dosis berbasis jar test otomatis atau sensor, alih-alih takaran karung manual.

### Gaps
- Harga CaO bervariasi antarsumber (Rp750, Rp2,000 dan Rp5,000 per kg), jadi angka biaya tidak bisa dipindahkan antarsitus.
- Tidak ada data biaya netralisasi balik (pH 10.5 ke 8.5) atau penanganan lumpur Mn di sumber Indonesia.

## 6. Verifikasi sumber yang dikutip RIVER-GUARD

### Takeaway
Kelima sumber ada. Dua klaim perlu koreksi rumusan: angka biaya Supriyanto, dan atribusi "hujan lebat, debit ×6" pada Azhari. Dua sumber kurang relevan untuk klaim kimia AAT: Magdalena 2024 (koagulan di sump pit) dan Sairuddin 2026 (bauksit, bukan batubara).

### Cited Findings
- **Azhari et al. 2023: ADA, sesuai sebagian.** Azhari, P.S., Rande, S.A., Adnyano, A.A.I.A., "Study of TSS Reduction in Coal Mine Water Management in Block III of PT Antang Gunung Meratus", JASMET 4(2):86–93, DOI 10.31284/j.jasmet.2023.v4i2.4834.
  - Tabel 2 (outlet KPL induk, Juli 2022): TSS 1,067 mg/L tercatat tiga hari berturut-turut (20–22 Juli) dengan debit 3.0, 1.2 dan 0.8 m³/s, padahal hari biasa 0.3–0.5 m³/s dengan TSS 6–93 mg/L.
  - Debit 3.0 m³/s = 6× dari 0.5 m³/s (atau 7.5× dari median ~0.4). Klaim "debit ×6, TSS 1,067 mg/L" cocok dengan tabel.
  - Teks yang terbaca tidak secara eksplisit menyebut hujan lebat sebagai penyebab. Data curah hujan hanya tercantum sebagai data sekunder. Atribusi "hujan lebat" adalah inferensi yang wajar, tetapi sebaiknya ditulis "saat lonjakan debit".
  - Nilai 1,067 yang identik selama tiga hari dengan debit berbeda janggal; kemungkinan satu hasil lab dipakai untuk tiga hari.
  
  — [Article page](https://ejurnal.itats.ac.id/jasmet/article/view/4834); [PDF](https://ejurnal.itats.ac.id/jasmet/article/download/4834/3512)
- **Magdalena et al. 2024: ADA, relevansi terbatas.** Magdalena, H., Sitepu, A.A., Winarno, A., "Studi Penurunan Konsentrasi Air Limbah Penambangan Batubara pada Sump Pit A2 di PT Indomining, Sanga-Sanga, Kutai Kartanegara", Jurnal Chemurgy 8(1):17–26, Juni 2024. Topiknya jar test koagulan (Al2(SO4)3, FeCl3, PAC) untuk Fe dan Mn, bukan netralisasi kapur. Cocok untuk mengutip praktik jar test, tidak untuk dosis kapur atau pH Mn. Angka detail tidak sempat diekstrak. — [PDF](https://e-journals.unmul.ac.id/index.php/TK/article/download/10675/pdf)
- **Naufal & Asrifah 2026: ADA, sesuai.** "Pengolahan Air Asam Tambang: Efektivitas Pengolahan Aktif-Pasif Kapur dan Wetland terhadap Parameter pH dan Mangan Air Asam Tambang", KURVATEK 11(1):101–110, April 2026. Lokasi KPL 39 PT Indominco Mandiri. pH 3, Mn 13.95 mg/L, CaO 0.46 g/L, Pistia stratiotes. PDF menolak akses otomatis (403), jadi angka berasal dari cuplikan pencarian dan ResearchGate. — [PDF](https://journal.itny.ac.id/index.php/krvtk/article/download/6439/2266/18634)
- **Maulida & Purwanti 2023: ADA, sesuai.** Maulida, S.A., Purwanti, I.F., "Kajian Pengolahan Air Asam Tambang Industri Pertambangan Batu Bara dengan Constructed Wetland", Jurnal Teknik ITS 12(1):D46–D51, DOI 10.12962/j23373539.v12i1.111230. Isinya kajian desain: 0.84 m³/s, wetland 8.04 ha, eceng gondok HSSF, 322,160 tanaman. Studi ini kajian literatur dan desain, bukan data lapangan. — [Article](https://ejurnal.its.ac.id/index.php/teknik/article/view/111230)
- **Sairuddin et al. 2026: ADA, beda komoditas.** Sairuddin, R.M., Rachmanto, T.A., Maulana, A.D., "Analisis Efektivitas Settling Pond dalam Menurunkan Mutu Air Limbah Tambang Bijih Bauksit", Jati Emas 10(2), terbit 18 Maret 2026. Studi ini tentang bauksit, bukan AAT batubara, jadi hanya layak untuk klaim waktu tinggal atau pengendapan TSS. Angka detail belum diekstrak. — [Article](https://pdis-jatim.or.id/index.php/jatiemas/article/view/509)
- **Supriyanto et al. 2025: ADA, rumusan perlu koreksi.** Lihat bagian 5. Rp381.6 juta/bulan adalah biaya aktual, sedangkan kelebihannya Rp156.96 juta/bulan. — [Blantika 3(12)](https://blantika.publikasiku.id/index.php/bl/article/download/471/617)

### Inferences
- Bila proposal menulis "biaya over-liming Rp381,6 juta/bulan", ganti menjadi "biaya kapur aktual Rp381,6 juta/bulan, Rp157 juta/bulan di atas kebutuhan ideal hasil jar test (Supriyanto et al., 2025)".

### Gaps
- Data mentah Magdalena 2024 dan Sairuddin 2026 belum diekstrak.
- PDF KURVATEK tidak dapat diunduh otomatis, sehingga hasil P1–P3 dan pH akhir belum dicek langsung.
