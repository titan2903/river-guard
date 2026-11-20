# Riset Produk Pembanding RIVER-GUARD

Disusun 20 Nov 2026 dari penelusuran web (halaman vendor, studi kasus, dan makalah). Klaim vendor dicatat sebagai klaim vendor, bukan fakta yang sudah diverifikasi. Harga hampir tidak ada yang dipublikasikan, jadi perbandingan biaya tidak bisa dibuat dari data publik.

## Ringkasan

Setiap komponen RIVER-GUARD sudah tersedia sebagai produk komersial yang terpisah:
- alat pantau wajib (SPARING),
- penutup katup otomatis berbasis turbiditas,
- dosing kapur berbasis pH,
- penentu dosis koagulan otomatis,
- analyzer Fe/Mn daring,
- sistem kendali proses berbasis ML.

Dari penelusuran ini, tidak ditemukan produk yang menggabungkan semuanya di titik penaatan tambang batubara dalam satu siklus **tahan → olah → verifikasi (termasuk Fe/Mn) → lepas atau kembalikan**. Keunikan RIVER-GUARD ada pada integrasi dan aturan keputusannya, bukan pada sensor atau alat barunya. Klaim ini sejalan dengan proposal §9.4. Karena basis data paten belum dicari, "tidak ditemukan" belum berarti "tidak ada".

## Peta produk yang sudah ada

| Kategori | Contoh produk | Yang dikerjakan | Yang tidak dikerjakan (dibanding RIVER-GUARD) |
| :-- | :-- | :-- | :-- |
| SPARING (wajib di Indonesia) | tekMIRA ESDM (RTU pH/TSS/debit, tenaga surya, 17 unit termasuk 4 di PT Bukit Asam); Nasuha Global Kreasi (klaim >140 klien); Mertani; Envilife; sparing.co.id (logger 2 menit, simpan offline 2 tahun) | Memantau pH, TSS, dan debit, lalu mengirim data ke KLHK | Tidak menahan air, tidak mengolah, tidak membaca Fe/Mn. Pelanggaran baru tercatat setelah air keluar |
| Penutup otomatis di titik buang | EnviroHub + Senteos (Atlantic Pumps, kuari Cemex, Inggris); Campbell Scientific; Flowlink (Kanada); AWE turbidity controller (Inggris); Shanghai ChiMay | Sensor (umumnya turbiditas, sebagian pH) memicu penutupan katup. Ada batas lunak sebelum batas keras | Hanya menutup. Tidak ada pengolahan per batch, verifikasi baku mutu sebelum lepas, pemicu logam, maupun kamera |
| Dosing kapur pH | Pinnacle Hire LDU-50 (50 L/s, Australia); Reynolds Bauhm (±0,2 pH, Inggris); AWE; Unique Dosing dan Verito (India); rancangan kapur slurry + pengendali Hach SC200 di OSMRE AMDTreat | Umpan balik pH ke pompa kapur yang berjalan terus | Dosis mengikuti pH, bukan keasaman laten. Air ber-pH sama tetapi butuh kapur berbeda (S11) tidak dibedakan. Tidak terhubung ke keputusan lepas |
| Penentu dosis otomatis ("jar-test cepat") | Chemtrac LCA5, Pi LabSense (*streaming current*, ±5 menit); Chemtrac HydroACT (daring); RoboJar (analisis floc, ≤30 menit) | Menentukan dosis koagulan dari muatan atau floc | Ditujukan untuk koagulan di PDAM/IPAL, bukan titrasi kapur untuk air asam tambang |
| Analyzer Fe/Mn daring | Hach EZ1025sc / EZ2725sc (Mn total 0,02–25 mg/L), EZ1024sc (Fe); ChemScan mini Mn; ECD CA6; SERES Topaz | Mengukur Fe/Mn secara kolorimetri berkala | Butuh reagen dan perawatan, harga tidak dipublikasikan, dan tidak ditemukan contoh pemakaian di air tambang. RIVER-GUARD memakai proksi murah + uji lab sebagai gantinya |
| Platform kendali proses | Hach Claros RTC (koagulasi berbasis ML, RTC-ST untuk TSS/pH) | Mengoptimalkan dosis dan mengelola instrumen di IPAL kota/industri | Tidak ditemukan versi untuk tambang. Tidak punya logika gerbang titik penaatan |
| Kamera + AI kualitas air | Cetaqua DeepFlow (bersama Veolia, deteksi warna/minyak); WRF RFP 5417 (2026, masih tahap riset); prototipe akademik (IWA 2024, SPIE 2023) | Mendeteksi perubahan warna atau turbiditas lewat kamera | Masih riset atau pilot di IPAL kota. Tidak ditemukan produk untuk air oranye tambang |

## Keunggulan dan keunikan RIVER-GUARD

Yang tercantum di sini hanya hal yang memang dibangun dan diuji di simulator. Angka diambil dari `docs/hasil-evaluasi.md`.

1. **Gerbang yang memverifikasi sebelum melepas, bukan hanya menutup.** EnviroHub/Flowlink hanya menutup katup. RIVER-GUARD menahan air di KP4, mengolahnya, memeriksanya terhadap baku mutu dengan faktor aman k, lalu melepas atau memompanya kembali ke KP1. Pelepasan juga dibatasi debitnya, sesuai larangan pelepasan dadakan.
2. **Pemicu logam sebagai pengganti analyzer Fe/Mn.** Kombinasi pH < 6,0, lonjakan konduktivitas, dan indeks oranye dari kamera menahan air sampai hasil lab Fe/Mn keluar. Analyzer daring seperti Hach EZ memang ada, tetapi butuh reagen dan harganya tidak dipublikasikan.
3. **Kamera untuk air oranye (Fe(OH)₃).** Tidak ditemukan produk komersial untuk kasus ini. Hasilnya: AUC 0,925 pada citra render, dan pada S4 kamera menutup gerbang padahal pH dan turbiditas lolos. Semua ini masih pada citra sintetis, bukan kamera lapangan.
4. **Jar-test titrasi kapur per batch.** Dosing kapur komersial mengikuti pH secara terus-menerus. RIVER-GUARD menghitung dosis dari kurva titrasi, sehingga keasaman laten ikut terhitung. Contohnya S11: dua air sama-sama pH 3, tetapi butuh ±0,53 vs ±0,12 g/L kapur.
5. **Proteksi berlapis dengan aturan jelas.** L0 (fail-safe, menutup bila node mati) dan L1 (ambang tetap) menjadi pengaman utama. L2 (Edge AI) hanya boleh menambah alasan untuk menutup.
6. **Melengkapi SPARING yang sudah wajib.** RIVER-GUARD bisa dipasang di titik yang sama dan berpotensi memakai sensor pH/TSS/debit SPARING bersama-sama. Kemungkinan ini belum diperiksa (proposal §10).

## Kelemahan dibanding produk yang sudah ada (perlu disampaikan jujur)

- **Belum ada perangkat atau data lapangan.** Kompetitor seperti tekMIRA (17 unit) dan EnviroHub (dipakai Cemex) sudah terpasang di lokasi nyata. RIVER-GUARD seluruhnya virtual.
- **Hasil keputusan belum sesuai target.** Lepas palsu masih 16,46 % pada k = 0,85, dan 4,96 % pada kebijakan lab yang paling ketat. Target nol belum tercapai.
- **Uji lab Fe/Mn memperlambat keputusan.** Analyzer daring memberi angka dalam hitungan menit. RIVER-GUARD harus menahan air sampai hasil lab keluar, sehingga kapasitas KP4 menjadi batasan.
- **Kamera dipengaruhi kondisi lapangan.** DeepFlow mencatat bahwa sebagian deteksi butuh pencahayaan buatan. Hal yang sama kemungkinan berlaku di kolam tambang (dugaan, belum diuji).
- **Produk generik bisa menyusul.** Campbell Scientific dan Hach sudah bisa menggerakkan katup dan mengatur dosis. Vendor besar cukup menambah logika per batch. Perlindungan utama RIVER-GUARD adalah pemahaman regulasi dan kimia air tambang batubara Indonesia, bukan perangkat kerasnya.

## Implikasi dan rekomendasi

- **Posisi pitch:** jangan sebut RIVER-GUARD "sensor baru" atau "sistem pertama". Sebut sebagai **"lapisan tindakan di atas SPARING"** yang menggabungkan penahanan, pengolahan, dan verifikasi per batch untuk Kepmen ESDM 1827.
- **Mitra yang paling masuk akal:** vendor SPARING lokal (tekMIRA, Nasuha, Mertani). Mereka sudah punya klien dan sensor di titik yang sama, dan RIVER-GUARD bisa menjadi modul tambahan.
- **Langkah validasi berikutnya:**
  1. uji kamera di kolam nyata,
  2. bandingkan biaya analyzer Mn daring (minta penawaran Hach/In-Situ) dengan proksi + lab,
  3. cari di basis data paten (Google Patents, PDKI) sebelum mengklaim kebaruan.
- **Sudah diterapkan (20 Nov 2026):**
  - Proposal §9.3: tabel "Produk komersial terdekat" [G19–G23].
  - Proposal §9.4: hasil penelusuran produk dan paten awal [G24–G27], ditambah butir keterbatasan.
  - Proposal §10.1: vendor SPARING sebagai calon mitra.
  - Google Slides: slide baru "B.3 Ide Inovasi: Pembanding Produk yang Ada".
  - Proposal §9.4 dan daftar pustaka: paten DJKI [G28]–[G32] dari dokumen PDKI (salinan di `docs/references/paten/`).
  - Google Slides: bullet paten DJKI di slide B.3 dan slide 19 "E. Referensi (lanjutan): Paten".
- **Paten (Google Patents, penelusuran awal):** hanya ditemukan paten yang mencakup sebagian, yaitu [US6932909B2](https://patents.google.com/patent/US6932909B2/en) (AAT kapur + kolam endap), [US8834725B2](https://patents.google.com/patent/US8834725B2/en) (kapur pH ≥ 10, Mn < 0,005 ppm), dan [CN215559231U](https://patents.google.com/patent/CN215559231U/en) (kendali dosis otomatis air tambang bawah tanah). Tidak ditemukan paten kamera untuk air oranye. PDKI belum dicari.
- **Paten (DJKI/PDKI, 20 Nov 2026):** dokumen PDKI juga hanya mencakup sebagian: pengatur aliran AAT di daerah reklamasi (Amman, IDS000006893, diberi), pengaduk kapur surya untuk settling pond (Jorong, S00202203994, publikasi permohonan), kendali dosis koagulan/flokulan (Kemira, P00202103907, publikasi permohonan), SPARING AIoT dengan validasi anomali sensor (Polines, IDS000013392, diberi), dan jar-test IoT untuk PDAM (PENS, IDS000011795, diberi). Gabungan gerbang titik penaatan, olah kapur per batch, dan pemicu uji lab Fe/Mn tidak ditemukan. Ini bukan penelusuran kebebasan paten.

## Sumber

SPARING dan vendor Indonesia:
- [tekMIRA, leaflet SPARING 2021](https://nas.tekmira.esdm.go.id/share.cgi/Leaflet%20Sparing%202021.pdf?ep=&fid=c8fe8e323fe74cc5928a2a3240bf4b30&open=normal&ssid=c8fe8e323fe74cc5928a2a3240bf4b30)
- [Nasuha Global](https://nasuhaglobal.com/sensor-ph-dan-fungsinya-dalam-alat-sparing-di-perusahaan-tambang-batubara/)
- [Mertani](https://www.mertani.co.id/brosur)
- [Envilife](https://envilife.co.id/pemasangan-sparing-air-limbah/)
- [sparing.co.id](https://sparing.co.id/)
- [Testindo](https://testindo.co.id/peran-sparing-dalam-pemantauan-air-limbah-industri/)

Penutup otomatis di titik buang:
- [Atlantic Pumps / EnviroHub–Senteos](https://atlanticpumps.co.uk/case-study/automated-dewatering-turbidity/)
- [Mining Technology (Campbell Scientific)](https://www.mining-technology.com/products/water-quality-monitoring/)
- [Flowlink](https://www.flowlink.ca/wastewater-monitoring-control)
- [AWE turbidity controller](https://www.awe-ltd.co.uk/products/turbidity/turbidity-controller.html)
- [Shanghai ChiMay](https://shchimay.com/en/environmental-monitoring-systems-for-mine-water-discharge/)
- [US Patent 9682876](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9682876)

Dosing kapur:
- [Pinnacle Hire LDU-50](https://www.pinnaclehire.com.au/product/automated-lime-dosing-unit-ldu-50/)
- [Reynolds Bauhm](https://reynoldsbauhm.co.uk/ph-mining)
- [AWE lime dosing](https://www.awe-ltd.co.uk/news-and-case-studies/the-watermark/2018/spring.html)
- [OSMRE AMDTreat (kapur slurry)](https://www.osmre.gov/sites/default/files/inline-files/premanufacturedHydratedLimeSlurry_amdtreatHelp_final508_0.pdf)
- [Unique Dosing](https://www.uniquedosing.com/lime-dosing-system.php)
- [Verito Engineering](https://www.veritoengineering.com/lime-dosing-system.php)

Penentu dosis otomatis:
- [Process Instruments LabSense](https://www.processinstruments.net/products/laboratory-charge-analyzer/)
- [Chemtrac/CEC](https://www.cec-online.com/product-categories/laboratory-charge-analyzers/)
- [RoboJar](https://www.robojars.com/)

Analyzer Mn daring:
- [Hach EZ Mn](https://my.hach.com/ez-series-analysers/ez-series-manganese-analysers/family?productCategoryId=59429629660)
- [ChemScan mini Mn](https://www.surechem.com.my/product-services/water/chemscan-mini-mn-manganese-analyzer)
- [ECD CA6](https://www.wetec.com.sg/our-products/water/product-listing/ecd-manganese-analyzer-model-ca6)
- [SERES/WJF](https://www.wjf.ca/online-manganese-analyzer/)

Platform kendali proses:
- [Hach Claros](https://www.hach.com/digital-solutions/claros)
- [Claros Process Management](https://uk.hach.com/digital-solutions/claros/solutions/process-management)

Kamera + AI:
- [Cetaqua DeepFlow](https://www.cetaqua.com/en/deepflow-monitors-water-quality-using-artificial-intelligence/)
- [WRF RFP 5417](https://portal.waterrf.org/core/media/media.nl?id=365738&c=9336228&h=cCxr5g0fgMTJUDdMOEXrnmb7aH-IpjJ_XeWHQ52sRsNxGB44&_xt=.pdf)
- [IWA WPT 2024](https://iwaponline.com/wpt/article/19/9/3778/104171/A-novel-camera-based-sensor-for-real-time)
- [SPIE 2023](https://ui.adsabs.harvard.edu/abs/2023SPIE12438E..0VP/abstract)
