# Estimasi Biaya dan Risiko Sanksi RIVER-GUARD (lampiran Bab 10 proposal)

Dokumen ini memuat sumber setiap angka di Bab 10 "Model Bisnis dan Jasa". Semua harga adalah **harga listing yang tampil pada 11 November 2026** di marketplace atau situs vendor. Harga ini bukan penawaran resmi, berubah setiap hari, dan kecuali disebut lain belum termasuk PPN, ongkos kirim, instalasi, dan pekerjaan sipil. Halaman Tokopedia ("TP-find") adalah halaman hasil pencarian `https://www.tokopedia.com/find/<kata-kunci>`; isinya bisa berbeda saat dibuka ulang.

Purwarupa RIVER-GUARD sepenuhnya virtual (§5 proposal, biaya 0). Estimasi ini untuk **pemasangan hipotetis** di satu IPAL tekstil berdebit 1.200 m³/hari dengan tangki karantina untuk satu kejadian 30 menit (±25 m³, §4.3).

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
- Parameter khusus (warna, pH, suhu, coliform): DA = TD × debit × W. Tarif warna Rp12.500/m³ untuk 200–600 Pt-Co; pH Rp10.000/m³ untuk pH 5–5,99, naik sampai Rp40.000/m³ untuk pH < 3.
- W = lama pelanggaran dalam hari bila dari data pemantauan terus-menerus (SPARING), atau 30 hari bila dari swapantau atau contoh uji pejabat pengawas.

**Contoh perhitungan (hipotetis, bukan kasus nyata):** IPAL 1.200 m³/hari, baku mutu COD 115 mg/L. Hasil uji pengawas menunjukkan COD 200 mg/L dan warna 400 Pt-Co (W = 30 hari).

| Parameter | Perhitungan | Denda |
| :-- | :-- | --: |
| COD | (200 − 115) / 1000 × 1.200 = 102 kg/hari × Rp50.000 × 30 | Rp153.000.000 |
| Warna | Rp12.500 × 1.200 m³/hari × 30 | Rp450.000.000 |
| **Total** | | **Rp603.000.000** |

Denda ini dikenakan bersama paksaan pemerintah. Biaya akibat penghentian produksi tidak dihitung karena bergantung pada pabrik.

### 3.2 Pidana dan perdata

- **Pidana:** UU 32/2009 Pasal 100 ayat (1) [R24], sebagaimana disesuaikan oleh UU 1/2026 [R28]: pelanggar baku mutu air limbah dipidana penjara paling lama 3 tahun dan/atau denda paling banyak kategori III (Rp50.000.000 menurut UU 1/2023 Pasal 79 [R29]). Menurut ayat (2) UU 32/2009, pidana ini hanya dapat dikenakan bila sanksi administratif tidak dipatuhi atau pelanggaran dilakukan lebih dari satu kali. Ketentuan denda untuk korporasi diatur tersendiri di KUHP; besarannya perlu dikonfirmasi ahli hukum.
- **Gugatan perdata (kasus nyata, sumber berita):**
  - PT Kamarga Kurnia Textile Industry, Cimahi (DAS Citarum): dihukum PN Bale Bandung membayar ganti rugi materiil Rp4,25 miliar dari gugatan KLHK Rp18,2 miliar [R30].
  - PT Soedali Sejahtera, Pasuruan: dihukum PN Surabaya (10 September 2024) membayar ganti rugi Rp48.030.291.929 atas pencemaran 2015–2019, setelah sanksi administratif DLH tidak dijalankan sepenuhnya; perusahaan menyatakan banding [R31].
- **Data agregat:** KLH menangani 924 kasus dengan sanksi administratif dan 47 kasus pidana pada November 2024 – September 2025, dengan denda dikenakan Rp155,859 miliar [R32]. Angka ini lintas sektor, bukan khusus tekstil.

## 4. Sumber regulasi dan berita

Daftar lengkap ada di Daftar Rujukan proposal, nomor [R24]–[R34]. Halaman Tokopedia hanya dapat dibaca dengan unduhan langsung (bukan semua alat peramban), jadi peninjau mungkin tidak dapat membuka ulang hasil pencarian yang sama.

**Tidak terverifikasi (tidak dipakai dalam angka di atas):** harga daftar sensor Hach; tarif uji SUCOFINDO; harga beton bertulang per m³ (HSPK); tangki ±150 m³; harga rupiah katup 3-arah DN100–DN150; biaya pemasangan SPARING (hanya klaim vendor "mulai Rp100 juta"); besaran denda administratif yang pernah dijatuhkan kepada pabrik tekstil tertentu.
