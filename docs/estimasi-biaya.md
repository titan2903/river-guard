# Estimasi Biaya dan Risiko Sanksi RIVER-GUARD (lampiran Bab 10 proposal)

Dokumen ini memuat sumber setiap angka di Bab 10 "Model Bisnis dan Jasa". Semua harga adalah **harga listing yang tampil pada 11 November 2026** di marketplace atau situs vendor. Harga ini bukan penawaran resmi, berubah setiap hari, dan kecuali disebut lain belum termasuk PPN, ongkos kirim, instalasi, dan pekerjaan sipil. Halaman Tokopedia ("TP-find") adalah halaman hasil pencarian `https://www.tokopedia.com/find/<kata-kunci>`; isinya bisa berbeda saat dibuka ulang.

Purwarupa RIVER-GUARD sepenuhnya virtual (§5 proposal: tanpa perangkat keras dan bahan kimia; biaya Rp420.000 untuk VPS dan langganan LLM). Estimasi ini untuk **pemasangan hipotetis** di satu IPAL tekstil berdebit 1.200 m³/hari dengan tangki karantina untuk satu kejadian 30 menit (±25 m³, §4.3).

## 1. Estimasi CAPEX perangkat (satu titik buang)

| No | Komponen | Pilihan yang dihitung | Rentang harga listing | Sumber |
| :-- | :-- | :-- | --: | :-- |
| 1 | Tangki karantina 25–30 m³ | FRP panel 25 m³ s.d. tangki PE 30 m³ | Rp85.000.000 – Rp148.000.000 | [Cipta Produk Fibertech, FRP 25.000 L](https://www.tokopedia.com/ciptaprodukfiber/tangki-panel-water-tank-frp-25000-liter); [Penguin TB 3000, 30.000 L](https://www.tokopedia.com/lucyandri-ss/tangki-air-penguin-tb-3000-industrial-toren-tandon-free-ongkos-kirim-hitam-9bd62) |
| 2 | Sensor pH kelas industri | Probe pH-1110A s.d. SUPMEA 5013A | Rp1.750.000 – Rp5.796.000 | TP-find `sensor-ph-industri` |
| 3 | Konduktivitas | Transmitter EC LD178EE (RS485, 4–20 mA) | Rp2.995.520 | TP-find `sensor-konduktivitas-industri` |
| 4 | Turbiditas *online* | Sensor RS485 industri (2 listing) | Rp22.064.600 – Rp26.071.540 | TP-find `turbidity-sensor-rs485` |
| 5 | Suhu | Transmitter PT100 4–20 mA | Rp650.000 – Rp750.000 | TP-find `pt100-transmitter-4-20ma` |
| 6 | COD *online* | Sensor UV254 RS485 (3 listing) | Rp60.127.200 – Rp105.088.060 | TP-find `sensor-cod-uv254` |
| 7 | Sensor warna spektral | Modul AS7341 (kelas hobi; rumah sensor tahan air belum termasuk) | Rp559.500 – Rp599.900 | TP-find `as7341` |
| 8 | Debit | Flowmeter elektromagnetik DN100 | Rp12.400.000 – Rp27.316.000 | [Unbrand Shop DN100 PTFE](https://www.tokopedia.com/unbrandshop/electromagnetic-flowmeter-flow-meter-dn100-dn-100-ptfe); TP-find `electromagnetic-flowmeter` |
| 9 | Jar test | Jar tester 6 spindle (Maskot SP 6 s.d. Velp JLT6). Ini alat manual sebagai pendekatan; jar-test otomatis belum ada sebagai produk jadi | Rp18.800.000 – Rp41.000.000 | [Maskot SP 6](https://www.tokopedia.com/quick-laboratory/flokulator-jar-test-6-spindle-digital-flocculator-sp-6); [Velp JLT6](https://www.digital-akurasi.com/products/jar-test-flocculator-jlt6) |
| 10 | Pompa dosing NaOH, H₂SO₄, PAC | 3 × Etatron Multiflow MA (pricelist sebelum diskon) | Rp15.000.000 | [Etatron, Indotrading](https://heframasastaindonesia.web.indotrading.com/product/dosing-pump-etatron-multiflow-ma-metering-chemical-pump-p1627493.aspx) |
| 11 | Komputer edge | Mini PC industri i3 s.d. Raspberry Pi 5 8 GB | Rp4.210.319 – Rp5.760.900 | TP-find `industrial-mini-pc`; [toko-it.com, termasuk pajak](https://toko-it.com/produk/raspberry-pi-5-8gb-ram-made-in-uk-mini-pc-raspi-5/) |
| 12 | Kamera | ESP32-CAM OV2640 | Rp130.400 – Rp156.250 | [Digiware](https://digiwarestore.com/en/development-board/esp32-cam-dev-board-wifi-bluetooth-camera-module-ov2640-with-24ghz-antenna-432356.html); TP-find `esp32-cam-ov2640` |
| | **Subtotal komponen berharga rupiah** | | **±Rp224 juta – Rp379 juta** | Penjumlahan baris 1–12 |
| 13 | Gerbang 3-arah DN100 | Katup bola elektrik 3-arah *flanged* ATO-EBV-100B: US$1.412,39 + US$712,39 = **US$2.124,78**. Alternatif untuk saluran terbuka: pintu air (*penstock*) dengan aktuator listrik, harga sampel US$300 di luar ongkos kirim | Tidak dikonversi ke rupiah | [ATO 4" electric ball valve](https://www.ato.com/4-inch-electric-ball-valve); [AUKOMA penstock](https://aukomaactuator.en.made-in-china.com/product/JwqaHQhTuVfA/China-Automatic-Electric-Actuator-Drive-Sluice-Gate-Penstock-Valve.html) |

Ukuran DN100 dipilih karena debit 1.200 m³/hari (50 m³/jam) di pipa DN100 memberi kecepatan ±1,8 m/s, sedangkan di DN50 sekitar 7 m/s. Katup DN50 berharga Rp2,58 juta (TP-find `motorized-ball-valve-3-way`) tidak cukup untuk debit ini. Harga rupiah untuk katup 3-arah DN100–DN150 atau pintu air tidak ditemukan.

**Belum termasuk:** pekerjaan sipil dan perpipaan, pompa pengosongan tangki, panel listrik dan PLC/relay, rumah sensor dan sistem pembersih, instalasi, rekayasa, suku cadang, PPN, dan ongkos kirim. Bagian terbesar dari subtotal adalah tangki (38–39%) serta sensor COD dan turbiditas *online* (±35% pada batas atas).

**Tangki lebih besar.** Untuk cara kerja "tahan setiap batch sampai hasil lab 3 jam" (±150 m³ pada 1.200 m³/hari, §4.3), harga tangki ±150 m³ tidak ditemukan. Listing tangki panel FRP 100 m³ berkisar Rp100 juta – Rp392 juta (TP-find `tangki-panel-100-m3`), terlalu lebar untuk dipakai.

**Kemungkinan penghematan (belum diverifikasi):** pabrik berdebit ≥ 1.000 m³/hari sudah wajib memasang SPARING dengan sensor pH, COD, TSS, dan debit [R1]. Apakah sensor itu dapat dipakai bersama oleh gerbang RIVER-GUARD bergantung pada letaknya (sensor harus berada sejauh L_min sebelum gerbang, §4.2) dan pada ketentuan SPARING, dan belum diperiksa.

## 1b. Estimasi CAPEX dengan perangkat merek industri (satu titik buang)

Tabel 1 memakai komponen marketplace. Sebagian di antaranya kelas hobi, misalnya AS7341 dan ESP32-CAM. Tabel ini menghitung ulang dengan perangkat merek industri yang lazim dipakai di IPAL: Endress+Hauser, WTW (Xylem), Grundfos, Siemens, Phipps & Bird, dan Axis/Hikvision.

Semua harga adalah **harga listing distributor di AS atau Eropa yang tampil pada 11 November 2026**, kecuali kamera Hikvision (toko resmi di Tokopedia). Harga belum termasuk bea masuk, PPN, ongkos kirim internasional, dan instalasi. Harga distributor Indonesia untuk perangkat ini tidak ditemukan.

Kurs yang dipakai adalah nilai tengah kurs transaksi BI per 11 November 2026: USD 1 = Rp18.059,00 dan EUR 1 = Rp20.300,13 ([Bank Indonesia, kurs transaksi BI](https://www.bi.go.id/id/statistik/informasi-kurs/transaksi-bi/default.aspx); jual/beli USD 18.149,29/17.968,71 dan EUR 20.403,43/20.196,83).

Hach tidak lagi menampilkan harga di hach.com ("Contact Us"), jadi tidak ada produk Hach di tabel ini.

| No | Komponen | Produk (kode) | Harga listing | Rupiah | Sumber |
| :-- | :-- | :-- | --: | --: | :-- |
| 1 | Tangki karantina 25–30 m³ | Sama dengan tabel 1 (tangki FRP/PE sudah kelas industri) | — | Rp85.000.000 – Rp148.000.000 | Tabel 1 baris 1 |
| 2 | pH + suhu | E+H Memosens CPS11E (dari konfigurasi dasar s.d. CPS11E-AA7FAA6). Sensor suhu NTC sudah terpasang di dalam sensor pH. Varian CPS91E (dari USD 734,17) dibuat untuk media kotor/berserat | USD 685,09 – 971,01 | Rp12.372.040 – Rp17.535.470 | [Instrumart CPS11E](https://www.instrumart.com/products/49364/eh-memosens-cps11e-orbisint-ph-sensor); [Instrumart CPS91E](https://www.instrumart.com/products/140845/eh-memosens-cps91e-digital-ph-sensor) |
| 3 | Konduktivitas | E+H Indumax CLS50D, induktif (konfigurasi dasar s.d. CLS50D-AA1C11) | USD 1.888,87 – 2.037,18 | Rp34.111.103 – Rp36.789.434 | [Instrumart CLS50D](https://www.instrumart.com/products/47594/eh-indumax-cls50d-conductivity-sensor) |
| 4 | Turbiditas *online* | E+H Turbimax CUS51D (konfigurasi dasar s.d. CUS51D-AAD1B3IB dengan pembersih udara; kompresor tidak termasuk) | USD 4.957,85 – 7.459,79 | Rp89.533.813 – Rp134.716.348 | [Instrumart CUS51D](https://www.instrumart.com/products/47605/eh-turbimax-cus51d-turbidity-sensor) |
| 5 | Transmitter 4 kanal untuk baris 2–4 | E+H Liquiline CM444 (konfigurasi dasar s.d. CM444-CAM2DA1FG61BAAAA) | USD 3.991,32 – 6.011,48 | Rp72.079.248 – Rp108.561.317 | [Instrumart CM444](https://www.instrumart.com/products/45997/eh-liquiline-cm444-transmitter) |
| 6 | Dudukan celup, 3 buah | E+H Flexdip CYA112 (konfigurasi dasar s.d. CYA112-AA11D1ABIAKA), USD 211,02 – 427,51 per buah | USD 633,06 – 1.282,53 | Rp11.432.431 – Rp23.161.209 | [Instrumart CYA112](https://www.instrumart.com/products/47649/eh-flexdip-cya112-immersion-assembly) |
| 7 | COD + TSS + warna | WTW CarboVis 705 IQ TS Co, SKU 481065: spektrometer UV-Vis yang melaporkan COD 0–800 mg/L, TSS, dan warna Pt-Co pada 445/455/465 nm. Probe ini menggantikan sensor UV254 dan AS7341 di tabel 1. Kabel dan terminal IQ SensorNet dijual terpisah | EUR 24.975,00 | Rp506.995.747 | [Interautomatika](https://www.interautomatika.eu/en/carbovis-705-iq-ts-co-digital-optical-color-sensor-5mm.html); harga sama di [Shoptransmitter](https://shoptransmitter.com/wtw-carbovis-705-iq-ts-co-digital-optical-color-sensor-5mm/) |
| 8 | Debit | E+H Proline Promag W 400 DN100 (unit stok 5W4C1H-AAELNA0DHA1KGA s.d. unit stok DN100 termahal) | USD 6.351,50 – 7.995,51 | Rp114.701.738 – Rp144.390.915 | [Instrumart Promag W 400](https://www.instrumart.com/products/45578/eh-proline-promag-w-400-electromagnetic-flow-meter) |
| 9 | Biaya tambahan E+H | E+H menagih surcharge 8,4% sejak 22 Agustus 2025 sebagai baris tagihan terpisah. Dihitung atas baris 2–6 dan 8 | 8,4% | Rp28.075.351 – Rp39.072.994 | Keterangan di halaman Instrumart di atas |
| 10 | Jar test | Phipps & Bird PB-900, 6 dayung (7790-900 dengan gelas 1 L s.d. 7790-910 dengan B-KER² 2 L), model 120 V. Alat ini manual, sama seperti di tabel 1 | USD 4.400 – 4.600 | Rp79.459.600 – Rp83.071.400 | [Thermal Scientific](https://www.thermalscientific.com/phipps-7790-900/) |
| 11 | Pompa dosing NaOH, H₂SO₄, PAC | 3 × Grundfos DDA 7.5-16 (kode 97722365; 7,5 L/jam; varian AS 115 V/60 Hz), USD 2.980 per buah | USD 8.940 | Rp161.447.460 | [ShopPumps](https://www.shoppumps.com/Grundfos-DDA-7-5-16-AR-PVC-E-C-F-31U7U7BG-Pump-p/97722365.htm) |
| 12 | PLC (interlock L1 dan fail-safe L0) | Siemens S7-1200 CPU 1214C DC/DC/DC 6ES7214-1AG40-0XB0. Harga untuk CPU saja; modul I/O dan panel belum termasuk | EUR 524,60 (belum PPN Jerman) | Rp10.649.448 | [Automation24](https://www.automation24.com/siemens-cpu-1214c-6es7214-1ag40-0xb0) |
| 13 | Komputer edge (L2) | Siemens SIMATIC IPC127E 6AG4021-0AB11-0BA0 (Atom E3940, 4 GB, 64 GB SSD) | USD 2.395,01 | Rp43.251.486 | [Electro-Matic](https://shop.electro-matic.com/6ag40210ab110ba0) |
| 14 | Kamera busa | Hikvision DS-2CD2T47G2-L (toko resmi, Rp2.629.000) s.d. Axis P1475-LE 03181-001 (USD 749) | — | Rp2.629.000 – Rp13.526.191 | [Hikvision Official Store](https://www.tokopedia.com/hikvisionid/ipcamera-hikvision-ds-2cd2t47g2-l-colorvu-4mp-bullet-warm-led); [Affinitech](https://www.affinitechstore.com/axis-communications-p1465-le-outdoor-bullet-network-camera-02339-001/) |
| | **Subtotal baris 1–14** | | | **±Rp1,25 miliar – Rp1,47 miliar** | Penjumlahan |
| 15 | Gerbang 3-arah DN100 | Tidak ada harga terbit untuk katup 3-arah atau aktuator pintu air kelas air limbah dari merek industri (AUMA, Rotork, Bray: harus minta penawaran). Satu-satunya harga yang terverifikasi adalah katup globe Belimo G7100+2*AFX24-MFT-X1 (4", 3-arah, pegas balik), USD 3.672,45. Katup ini untuk HVAC dengan trim perunggu, jadi kemungkinan tidak cocok untuk air limbah berpadatan | Tidak dimasukkan ke subtotal | (USD 3.672,45 ≈ Rp66,3 juta, hanya acuan) | [Blackhawk Supply](https://blackhawksupply.com/products/belimo-g7100-2-afx24-mft-x1-globe-valve-4-3-way-190-cv-w-spg-rtn-24v-mft) |

**Perbandingan dengan tabel 1.** Subtotal perangkat merek industri (±Rp1,25–1,47 miliar) sekitar 3,9–5,6 kali subtotal tabel 1 (±Rp224–379 juta). Komponen termahal adalah probe CarboVis (34–41% dari subtotal), disusul pompa dosing Grundfos (±11–13%) dan flowmeter (±9–10%).

Subtotal ini lebih besar dari contoh denda satu pelanggaran di §3.1 (Rp603 juta), tetapi masih di bawah batas denda per pelanggaran (Rp3 miliar). Tanpa data frekuensi gangguan IPAL, masa balik modal tetap tidak dapat dihitung.

**Catatan pemilihan:**
- Probe CarboVis juga mengukur TSS. Sensor turbiditas (baris 4) tetap dihitung karena interlock L1 memakai batas turbiditas dalam NTU (§4.4 proposal).
- Kalau sensor pH, COD, TSS, dan debit SPARING yang sudah ada dapat dipakai bersama (lihat "Kemungkinan penghematan" di bagian 1), baris 2, 7 (sebagian), dan 8 bisa berkurang. Hal ini belum diperiksa.

**Belum termasuk (tambahan dari daftar di bagian 1):**
- Terminal/controller WTW IQ SensorNet dan kabel SACIQ untuk baris 7 (harga tidak ditemukan).
- Modul I/O PLC, panel, dan catu daya.
- Kompresor untuk pembersih udara.
- Bea masuk, PPN, ongkos kirim internasional, dan dukungan teknis dari distributor lokal.

Beberapa alat (baris 10 dan 11) adalah varian 120 V/115 V untuk pasar AS. Di Indonesia perlu varian 230 V/50 Hz, yang harganya bisa berbeda.

## 2. Biaya operasional per kejadian (contoh)

| Butir | Dasar | Harga listing | Biaya per batch 25 m³ |
| :-- | :-- | :-- | --: |
| Penetral, S1 (asam kuat pH 2) | 11,8 mmol/L bahan kimia (hasil simulator, jar-test penuh), dianggap seluruhnya NaOH: 0,47 kg/m³ → 11,8 kg | NaOH *flake* Rp410.000 – Rp696.000 per 25 kg (TP-find `caustic-soda-flake-25-kg`) | ±Rp194.000 – Rp329.000 |
| Penetral, S2 (asam lemah ber-penyangga) | 73,3 mmol/L → 2,93 kg/m³ → 73,3 kg | sama | ±Rp1,20 juta – Rp2,04 juta |
| Uji COD lab (batch zona abu-abu) | 1 sampel | Rp37.000 ([Labkesmas Palembang](https://labkesmas-palembang.go.id/tarif_layanan), tarif PNBP) – Rp120.000 ([BTAM Cipta Karya PUPR](https://btamciptakarya.pu.go.id/daftarlayanan/3)) | Rp37.000 – Rp120.000 |

Biaya PAC tidak dihitung, karena dosis di simulator dinyatakan dalam mg Al/L sedangkan kadar Al produk PAC yang dijual tidak tercantum di listing (harga PAC Rp15.000 – Rp18.000/kg). Biaya listrik, tenaga operator, dan pengelolaan lumpur juga belum dihitung.

## 3. Risiko sanksi yang dicegah

### 3.1 Sanksi administratif

- **Jenis:** teguran tertulis, paksaan pemerintah, denda administratif, pembekuan, dan pencabutan Perizinan Berusaha (UU 32/2009 Pasal 82C, disisipkan UU 6/2023 [R25]; Permen LH/BPLH 6/2026 Pasal 38 [R27]).
- **Pelanggaran baku mutu air limbah tidak didahului teguran.** Paksaan pemerintah dikenakan **bersamaan** dengan denda administratif untuk perbuatan yang melampaui Baku Mutu Air Limbah (Permen LH/BPLH 6/2026 Pasal 43 huruf c [R27]; PP 22/2021 Pasal 514 ayat (3) [R26]).
- **Paksaan pemerintah dapat berupa** penghentian sementara kegiatan produksi, penutupan saluran pembuangan air limbah, atau penghentian sementara sebagian atau seluruh usaha (Permen LH/BPLH 6/2026 Pasal 40 ayat (3) [R27]; UU 32/2009 Pasal 80 [R24]).
- **Pembekuan izin** bila paksaan pemerintah tidak dilaksanakan atau denda tidak dilunasi (Permen LH/BPLH 6/2026 Pasal 56 [R27]).
- **Batas denda:** paling banyak Rp3.000.000.000 per pelanggaran (Permen LH/BPLH 6/2026 Pasal 44 ayat (2) [R27]; PP 22/2021 Pasal 517 ayat (3) [R26]).

**Rumus denda** (Permen LH/BPLH 6/2026 Lampiran VII [R27], diperiksa langsung pada PDF resmi):
- Parameter kualitas: DA = UBP × TD × W, dengan UBP (kg) = (konsentrasi aktual − baku mutu, mg/L) / 1000 × debit (m³/hari). Tarif TD antara lain COD Rp50.000/kg dan TSS Rp20.000/kg.
- Parameter khusus (warna, pH, suhu, coliform): DA = TD × debit × W. Tarif warna bertingkat: Rp12.500/m³ (> 200–600 Pt-Co), Rp25.000/m³ (> 600–1.000), Rp37.500/m³ (> 1.000–1.400), dan Rp50.000/m³ (> 1.400); pH Rp10.000/m³ untuk pH 5–5,99, naik sampai Rp40.000/m³ untuk pH < 3.
- W = lama pelanggaran dalam hari bila dari data pemantauan terus-menerus (SPARING), atau 30 hari bila dari swapantau atau contoh uji pejabat pengawas.
- Rumus dan tarif yang sama ditetapkan di PP 36/2024 Pasal 9 dan Lampiran XII.A.1 (tarif PNBP KLHK) [R35]. Keduanya sudah diperiksa langsung pada PDF resmi pada 12 November 2026.

**Contoh perhitungan (hipotetis, bukan kasus nyata):** IPAL 1.200 m³/hari, baku mutu COD 115 mg/L. Hasil uji pengawas menunjukkan COD 200 mg/L dan warna 400 Pt-Co (W = 30 hari).

| Parameter | Perhitungan | Denda |
| :-- | :-- | --: |
| COD | (200 − 115) / 1000 × 1.200 = 102 kg/hari × Rp50.000 × 30 | Rp153.000.000 |
| Warna | Rp12.500 × 1.200 m³/hari × 30 | Rp450.000.000 |
| **Total** | | **Rp603.000.000** |

Contoh ini memakai tingkat tarif warna terendah. Pada 800 Pt-Co, tarifnya Rp25.000/m³ dan denda warna menjadi Rp900.000.000. Denda ini dikenakan bersama paksaan pemerintah. Biaya akibat penghentian produksi tidak dihitung karena bergantung pada pabrik.

### 3.2 Pidana dan perdata

- **Pidana:** UU 32/2009 Pasal 100 ayat (1) [R24], sebagaimana disesuaikan oleh UU 1/2026 [R28]: pelanggar baku mutu air limbah dipidana penjara paling lama 3 tahun dan/atau denda paling banyak kategori III (Rp50.000.000 menurut UU 1/2023 Pasal 79 [R29]). Menurut ayat (2) UU 32/2009, pidana ini hanya dapat dikenakan bila sanksi administratif tidak dipatuhi atau pelanggaran dilakukan lebih dari satu kali. Ketentuan denda untuk korporasi diatur tersendiri di KUHP; besarannya perlu dikonfirmasi ahli hukum.
- **Gugatan perdata (kasus nyata, sumber berita):**
  - PT Kamarga Kurnia Textile Industry, Cimahi (DAS Citarum): dihukum PN Bale Bandung membayar ganti rugi materiil Rp4,25 miliar dari gugatan KLHK Rp18,2 miliar [R30].
  - PT Soedali Sejahtera, Pasuruan: dihukum PN Surabaya (10 September 2024) membayar ganti rugi Rp48.030.291.929 atas pencemaran 2015–2019, setelah sanksi administratif DLH tidak dijalankan sepenuhnya; perusahaan menyatakan banding [R31].
- **Data agregat:** KLH menangani 924 kasus dengan sanksi administratif dan 47 kasus pidana pada November 2024 – September 2025, dengan denda dikenakan Rp155,859 miliar [R32]. Angka ini lintas sektor, bukan khusus tekstil.

## 4. Sumber regulasi dan berita

Daftar lengkap ada di Daftar Rujukan proposal, nomor [R24]–[R38]. Halaman Tokopedia hanya dapat dibaca dengan unduhan langsung (bukan semua alat peramban), jadi peninjau mungkin tidak dapat membuka ulang hasil pencarian yang sama.

**Tidak terverifikasi (tidak dipakai dalam angka di atas):** harga daftar sensor Hach (hach.com kini "Contact Us"; angka distributor seperti SC4500, 3798-S sc, Solitax, dan pHD sc hanya terlihat di cuplikan mesin pencari); harga s::can spectro::lyser, E+H Viomax CAS51D, Hach UVAS plus sc, dan analyzer warna khusus (Kemtrak, SIGRIST, BOQU); harga Siemens MAG 5100 W, ProMinent gamma/X, Belimo F6100HD, Allen-Bradley Micro820, dan Advantech UNO yang hanya terlihat di cuplikan pencarian; harga distributor Indonesia untuk perangkat di bagian 1b; tarif uji SUCOFINDO; harga beton bertulang per m³ (HSPK); tangki ±150 m³; harga rupiah katup 3-arah DN100–DN150; biaya pemasangan SPARING (hanya klaim vendor "mulai Rp100 juta"); besaran denda administratif yang pernah dijatuhkan kepada pabrik tekstil tertentu.
