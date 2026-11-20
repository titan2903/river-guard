# Estimasi Biaya dan Risiko Sanksi RIVER-GUARD (lampiran Bab 10 proposal)

Dokumen ini memuat sumber setiap angka di Bab 10 "Model Bisnis dan Jasa". Semua harga adalah **harga listing yang tampil saat halaman dibuka pada 13 November 2026**. Harga ini bukan penawaran resmi, berubah setiap hari, dan kecuali disebut lain belum termasuk PPN, ongkos kirim, bea masuk, instalasi, dan pekerjaan sipil. Angka hanya ditulis bila halaman sumbernya benar-benar dibuka; bila tidak, sel harga berisi **"Hubungi kami"** (halaman vendor memang tidak menampilkan harga) atau **"belum diverifikasi"** (harga tidak ditemukan atau hanya terlihat di cuplikan mesin pencari). Halaman Tokopedia ("TP-find") adalah halaman hasil pencarian `https://www.tokopedia.com/find/<kata-kunci>`; tautan produk yang dikutip berasal dari halaman itu dan isinya bisa berbeda saat dibuka ulang.

Purwarupa RIVER-GUARD sepenuhnya virtual (tanpa perangkat keras dan bahan kimia; lihat bagian 5). Estimasi ini untuk **pemasangan hipotetis** di satu titik penaatan tambang batubara: outlet kolam pengendap dengan debit normal 5.000 m³/hari (±0,06 m³/s; hujan deras sampai ×6, ±0,35 m³/s), kolam penaatan KP4 2.000 m³, dan gerbang di outlet (§4.1 proposal). Kepmen ESDM 1827 K/30/MEM/2018 Lampiran V huruf g mewajibkan outlet kolam pengendap memiliki alat penghenti aliran dan pengukur debit; Kepmen LH 113/2003 Pasal 8 ayat (2) menempatkan titik penaatan di outlet kolam pengendap.

**Kurs.** Situs Bank Indonesia (kurs transaksi BI) tidak dapat diakses pada 13 November 2026 (koneksi habis waktu). Kurs yang dipakai adalah kurs tengah ExchangeRate-API (pembaruan 13 November 2026 00:02 UTC): **USD 1 = Rp18.250,53**. Ini bukan kurs resmi BI (ASUMSI: selisih terhadap kurs BI kecil dibanding rentang harga).

## 1. Estimasi CAPEX opsi A: perangkat marketplace (satu titik penaatan)

Sebagian besar perangkat adalah produk tanpa merek atau merek Tiongkok yang dijual di Tokopedia. Kesesuaiannya untuk air tambang (padatan tinggi, pH rendah, panas, hujan) belum diuji. Ukuran pintu dan kapasitas pompa tidak tertulis lengkap di listing; kecocokan dengan debit rancangan adalah ASUMSI.

| No | Komponen | Pilihan yang dihitung | Harga listing | Sumber harga |
| :-- | :-- | :-- | --: | :-- |
| 1 | pH (sensor + transmitter) | ROC pH-5520 (judul listing: transmitter 4–20 mA + relay, sensor industri, kabel 5 m) s.d. paket sensor + transmitter RS485 Modbus untuk air limbah | Rp4.550.000 – Rp7.122.900 | [abadijayapompa](https://www.tokopedia.com/abadijayapompa/roc-ph-controller-monitor-transmitter-ph-5520-dengan-output-4-20-ma-dan-relay-kontrol-pompa-alarm-sensor-industri-3-4-inch-kabel-5-meter-1731261400847189557); [gugumfar](https://www.tokopedia.com/gugumfar/industrial-voltage-output-4-20ma-rs485-modbus-rtu-lab-water-ph-sensor-and-transmitter-for-waste-water-1732797251057124666) (TP-find `sensor-ph-industri`, `ph-transmitter-rs485`) |
| 1b | *Opsional:* elektroda pH kedua (pembanding drift) | Probe pH-1110A | Rp1.750.000 – Rp2.300.000 (tidak masuk subtotal) | [lab-oke-x-lab-store](https://www.tokopedia.com/lab-oke-x-lab-store/sensor-ph-industri-ph-1110a-probe-electrode-untuk-ph-meter-roc-create-1729839577544492941); [pumptech-1](https://www.tokopedia.com/pumptech-1/ph-1110a-ph-electrode-probe-elektroda-sensor-ph-industri-untuk-ph-meter-universal-roc-createc-1732934185367734145) |
| 2 | Turbiditas *online* (→ TSS) | Sensor RS485 "Industrial Online TSS for River Monitoring" s.d. DTS-600. Rentang ukur sampai ±4.000 NTU belum diperiksa per listing | Rp22.064.600 – Rp26.071.540 | [gugumfar](https://www.tokopedia.com/gugumfar/digital-turbidity-sensor-rs485-industrial-online-tss-for-river-monitoring-1732797752140727610); [suinami DTS-600](https://www.tokopedia.com/suinami/dts-600-turbidity-transducer-turbidity-electrode-rs485-modbus-4-20ma-0-5v-turbidity-sensor-probe-turbidity-sensor-water-sensor-1733208433117202256) |
| 3 | Konduktivitas | Transmitter EC LD178EE (RS485, 4–20 mA) s.d. sensor konduktivitas RS485 | Rp3.256.000 – Rp5.525.000 | [iamgenius](https://www.tokopedia.com/iamgenius/elektroda-konduktivitas-analog-listrik-industri-output-rs485-4-20ma-sensor-konduktivitas-air-ec-1737952504719901803); [destianykids](https://www.tokopedia.com/destianykids/original-output-rs485-konduktivitas-analog-listrik-industri-sensor-1733938278109054420) |
| 4 | Debit: flowmeter ultrasonik saluran terbuka | SHM Ultrasonic Open Channel s.d. flowmeter ultrasonik untuk weir/Parshall | Rp9.500.000 – Rp12.000.000 | [distributorflow](https://www.tokopedia.com/distributorflow/flow-meter-shm-ultrasonic-open-channel); [alishtech](https://www.tokopedia.com/alishtech/open-channel-ultrasonic-flow-meter-river-irrigation-v-notch-flowmeter) |
| 5 | Debit: Parshall flume | Tidak ada listing rupiah yang masuk akal (satu listing "Parshall Flume" Rp18.000 jelas bukan harga flume lapangan). Alternatif: flume dicor di tempat (pekerjaan sipil) | belum diverifikasi | TP-find `parshall-flume` |
| 6 | Muka air KP4 | Sensor level ultrasonik 0–5 m, 4–20 mA/RS485 | Rp2.254.000 – Rp3.800.000 | [uvw WINtek](https://www.tokopedia.com/uvw/wintek-ultrasonic-liquid-level-sensor-0-5-meter-output-4-20ma-atau-rs485-water-level-transmitter-diesel-fuel-level-transmitter-0-5-mtr-4-20ma-b8cfb); [barangtehnik](https://www.tokopedia.com/barangtehnik/ultrasonic-water-level-sensor-ip68-waterproof-4-20ma-rs485-4-20-ma-5-meter-45d5c) |
| 7 | Kamera (indeks oranye) | Kamera IP luar ruang 4 MP: BARDI PoE IP67 s.d. Ezviz C8c | Rp1.047.000 – Rp1.098.900 | [bardijakarta](https://www.tokopedia.com/bardijakarta/bardi-smart-ip-camera-outdoor-static-poe-ip67-waterproof-4mp-2k-kamera-cctv-dengan-night-vision-led-resolusi-4mp-untuk-keamanan-rumah-1731176183981377283); [ezviz-indonesia](https://www.tokopedia.com/ezviz-indonesia/ezviz-c8c-1440p-4mp-smart-home-outdoor-cctv-wifi-ip-camera-auto-tracking-1736240384388138383-1736240302464402831) (TP-find `ip-camera-outdoor-4mp`) |
| 8 | Gerbang: daun pintu sorong baja | Pintu air irigasi buatan bengkel lokal (plat 8/10 mm, "manual/otomatik") s.d. pintu air besi irigasi. Ukuran tidak tertulis; kecocokan untuk ±0,35 m³/s adalah ASUMSI | Rp10.000.000 – Rp17.000.000 | [arsyaindo](https://www.tokopedia.com/arsyaindo/pintu-air-irigasi-manual-otomatik); [karyabesijaya](https://www.tokopedia.com/karyabesijaya/pintu-air-besi-buat-irigasi) |
| 9 | Gerbang: aktuator listrik | Aktuator multi-turn untuk gate valve s.d. kepala aktuator DZW. Kecocokan dengan stang pintu sorong adalah ASUMSI | Rp12.720.100 – Rp20.634.100 | [tanid-1](https://www.tokopedia.com/tanid-1/multi-turn-electric-actuator-for-gate-valve-max-allowable-starting-times-20-h-duty-cycle-s2-15min-sae-14-2-sae-14-6-sae-16-2-1732788469263206357); [tanid-1 DZW](https://www.tokopedia.com/tanid-1/dzw10z20z30valve-electric-device-multi-turn-gate-valve-globe-valve-ball-valve-butterfly-valve-actuator-electric-head-1732788418150959061) (TP-find `electric-actuator-multi-turn`) |
| 10 | Pompa resirkulasi KP4 → KP1 | Tsurumi KTZ 4" 7,5 kW (pompa celup air kotor). Kapasitas pada head rancangan belum diperiksa; ASUMSI cukup untuk mengosongkan KP4 2.000 m³ dalam satu shift | Rp52.700.000 – Rp61.749.000 | [proffesor KTZ 4.75](https://www.tokopedia.com/proffesor/pompa-celup-tsurumi-air-kotor-4-inch-ktz-4-75-submersible-pump); [smpumpstore KTZ 47.5](https://www.tokopedia.com/smpumpstore/tsurumi-pompa-celup-drainage-air-kotor-air-bersih-4-inch-7-5-kw-10-hp-ktz-47-5-berskie-1736347320575034676) |
| 11 | Unit kapur: tangki slurry kapur | Tangki kimia PE 5.000 L (Lucky LC 500 s.d. Penguin TB 500). Silo kapur curah tidak dihitung (ASUMSI: kapur karungan) | Rp11.475.000 – Rp14.680.000 | [luckypolytank](https://www.tokopedia.com/luckypolytank/tangki-kimia-chemical-tank-lucky-5000-liter-lc-500-biru-4aa54); [markasbangunan](https://www.tokopedia.com/markasbangunan/penguin-tangki-toren-tandon-kimia-tb-500-5000-liter) |
| 12 | Unit kapur: pengaduk | Agitator 0,55–0,75 kW dengan inverter, dudukan tangki kimia | Rp9.500.000 – Rp10.500.000 | [berkahpompa](https://www.tokopedia.com/berkahpompa/agitator-mixer-0-55kw-0-75hp-3phase-380volt-with-inverter-dudukan-tangki-ibc-1731160295975389088); [sinar-muda-jakarta](https://www.tokopedia.com/sinar-muda-jakarta/agitator-mixer-1hp-0-75kw-3phase-380v-inverter-dudukan-tangki-ibc-1735117166570013790) |
| 13 | Unit kapur: pompa slurry | Pompa peristaltik/*hose pump* kelas industri tidak ditemukan (yang ada hanya pompa peristaltik 12 V kelas hobi) | belum diverifikasi | TP-find `pompa-peristaltik-industri`, `hose-pump-slurry` |
| 14 | Pompa dosing flokulan | Flugo CKS 5 L/jam s.d. Etatron Multiflow MA | Rp2.250.000 – Rp5.000.000 | [duta-perkasa](https://www.tokopedia.com/duta-perkasa/dosing-pump-flugo-cks-5-lph-10-bar-pompa-dosing-kimia); [heframid](https://www.tokopedia.com/heframid/dosing-pump-etatron-multiflow-ma-metering-chemical-pump-1731475234098939729) |
| 15 | PLC (interlock L1, fail-safe L0) | Outseal PLC Mega V.3 s.d. Haiwell AC10S0R. Hanya CPU | Rp800.000 – Rp1.878.504 | [tekno-kreasi-elektronik](https://www.tokopedia.com/tekno-kreasi-elektronik/outseal-plc-mega-v-3-input-8p8n); [electric88](https://www.tokopedia.com/electric88/ac10s0r-haiwell-plc-ac-series-10-i-o-murah-loh) |
| 16 | Komputer edge (L2) | Mini PC industri i3 4 GB s.d. Raspberry Pi 5 8 GB | Rp4.210.319 – Rp5.450.000 | [asiakomputer](https://www.tokopedia.com/asiakomputer/industrial-mini-pc-x86-intel-i3-ram-4gb-ssd-32gb-wifi-hdmi-vga-minipc-4-ssd32); [beetrona](https://www.tokopedia.com/beetrona/raspberry-pi-5-8gb-ram-mini-pc-1731646085052597712) |
| 17 | Modem 4G | Modem seluler industri PUSR (RS232/RS485, DIN rail) | Rp1.731.000 – Rp1.998.700 | [choaheyoofficial](https://www.tokopedia.com/choaheyoofficial/ready-pusr-rs232rs485-modem-seluler-industri-4g-frekuensi-global-lte-k); [daily-syf](https://www.tokopedia.com/daily-syf/modem-seluler-industri-pusr-din-rail-4g-lte-modem-mendukung-port-1732762205963322374) |
| 18 | Panel luar ruang | Box panel SUS304 50×40×20 cm s.d. *double door* 50×40×25 cm | Rp2.640.400 – Rp4.320.000 | [electricperdana](https://www.tokopedia.com/electricperdana/fort-panel-box-stainless-steel-outdoor-fsb0504020-ip55-500x400x200-1-2-mm-bagus-berkualitas-original-untuk-outdoor-1734355591249889129); [panelstainless](https://www.tokopedia.com/panelstainless/box-panel-stainless-outdoor-double-door-500x400x250mm-sus-304-1-2mm-gt) |
| 19 | Data logger/transmitter SPARING | Tidak ada listing. Apakah komputer edge (baris 16) boleh merangkap logger SPARING menurut Kepmen 3441/2025 (interval 2 menit, kirim per jam, Open API/Modbus) belum diperiksa | belum diverifikasi | — |
| | **Subtotal baris 1–18 yang berharga** | | **±Rp150,7 juta – Rp198,8 juta** | Penjumlahan (tanpa 1b, 5, 13, 19) |
| 20 | Instalasi, kabel, panel listrik, catu daya | **ASUMSI 20 % dari subtotal** (tidak ada sumber) | ±Rp30,1 juta – Rp39,8 juta | ASUMSI |
| | **Total opsi A** | | **±Rp180,8 juta – Rp238,6 juta** | |

**Belum termasuk:** Parshall flume (baris 5), pompa slurry kapur (13), logger SPARING (19), pekerjaan sipil (dudukan gerbang, saluran flume, rumah pompa, KP4 itu sendiri), rumah sensor dan pembersih, modul I/O PLC, PPN, dan ongkos kirim ke lokasi tambang. Bagian terbesar dari subtotal adalah pompa resirkulasi (±31–35 %) dan sensor turbiditas (±13–15 %).

## 1b. Estimasi CAPEX opsi B: perangkat merek industri (satu titik penaatan)

Tabel ini memakai perangkat merek yang lazim di instalasi air: Endress+Hauser (E+H), Hach, Grundfos, Siemens, Rotork, Tsurumi, Teltonika, dan Hikvision. Harga E+H, flume, Grundfos, dan Siemens IPC adalah **harga listing distributor di AS** (dolar AS, belum bea masuk, PPN, dan ongkos kirim internasional). Untuk E+H dipakai harga "Starting at" (konfigurasi dasar) atau harga unit stok yang tertulis; opsi lain menaikkan harga. Harga lain berasal dari reseller di Tokopedia; keaslian dan garansi produknya belum diperiksa.

| No | Komponen | Produk (kode) | Harga listing | Rupiah | Sumber harga |
| :-- | :-- | :-- | --: | --: | :-- |
| 1 | pH | E+H Memosens CPS91E (untuk media kotor/berpadatan) | mulai USD 734,17 | Rp13.398.992 | [Instrumart CPS91E](https://www.instrumart.com/products/140845/eh-memosens-cps91e-digital-ph-sensor) |
| 1b | *Opsional:* elektroda pH kedua | CPS91E kedua (+ surcharge 8,4 %) | mulai USD 734,17 | Rp14.524.507 (tidak masuk subtotal) | idem |
| 2 | Turbiditas (→ TSS) | E+H Turbimax CUS51D-AAD1B3IB (rentang "process water, solids", pembersih udara, kabel 7 m; kompresor tidak termasuk) | USD 7.459,79 | Rp136.145.121 | [Instrumart CUS51D](https://www.instrumart.com/products/47605/eh-turbimax-cus51d-turbidity-sensor) |
| 3 | Konduktivitas | E+H Indumax CLS50D (induktif; konfigurasi dasar s.d. CLS50D-AA1C11) | USD 1.888,87 – 2.037,18 | Rp34.472.879 – Rp37.179.615 | [Instrumart CLS50D](https://www.instrumart.com/products/47594/eh-indumax-cls50d-conductivity-sensor) |
| 4 | Transmitter 4 kanal untuk baris 1–3 | E+H Liquiline CM444 | mulai USD 3.991,32 | Rp72.843.705 | [Instrumart CM444](https://www.instrumart.com/products/45997/eh-liquiline-cm444-transmitter) |
| 5 | Dudukan celup, 3 buah | E+H Flexdip CYA112 (konfigurasi dasar s.d. CYA112-AA11D1ABIAKA), USD 211,02 – 427,51 per buah | USD 633,06 – 1.282,53 | Rp11.553.681 – Rp23.406.852 | [Instrumart CYA112](https://www.instrumart.com/products/47649/eh-flexdip-cya112-immersion-assembly) |
| 6 | Debit: Parshall flume | Fiberglass 12-inch, rentang 53,97 – 7.240 gpm (±0,003 – 0,46 m³/s; mencakup 0,06 m³/s normal dan ±0,35 m³/s hujan ×6) | USD 5.605,00 | Rp102.294.221 | [ParshallFlumes.com 12"](https://parshallflumes.com/products/fiberglass-12-inch-parshall-flume) |
| 7 | Debit: sensor muka air di flume | E+H Micropilot FMR20B (radar 80 GHz, 4–20 mA HART); mulai USD 1.123,55 s.d. unit stok FMR20B-FABADTBNVCGXR0BQA. Perhitungan debit dari tinggi muka air di PLC/edge (ASUMSI) | USD 1.123,55 – 1.571,11 | Rp20.505.383 – Rp28.673.590 | [Instrumart FMR20B](https://www.instrumart.com/products/192698/eh-micropilot-fmr20b-radar-level-sensor) |
| 8 | Muka air KP4 | FMR20B kedua | USD 1.123,55 – 1.571,11 | Rp20.505.383 – Rp28.673.590 | idem |
| 9 | Biaya tambahan E+H | Surcharge 8,4 % sejak 22 Agustus 2025 (baris tagihan terpisah), atas baris 1–5, 7, 8 | 8,4 % | Rp25.991.712 – Rp28.587.003 | Keterangan di halaman Instrumart di atas |
| 10 | Kamera (indeks oranye) | Hikvision DS-2CD2T47G2-L ColorVu 4 MP (toko resmi) | — | Rp2.629.000 | [Hikvision Official Store](https://www.tokopedia.com/hikvisionid/ipcamera-hikvision-ds-2cd2t47g2-l-colorvu-4mp-bullet-warm-led) |
| 11 | Gerbang: penstock/pintu sorong bermotor merek industri | Daun pintu dan rangka dari fabrikator (mis. AWMA, Waterman, atau fabrikator lokal) | **Hubungi kami / belum diverifikasi** | — | Tidak ada halaman harga yang dibuka |
| 12 | Gerbang: aktuator | Rotork BFQZ multi-turn s.d. Rotork IQ95 (listing reseller; ukuran aktuator yang dibutuhkan belum dihitung) | — | Rp28.222.500 – Rp50.844.000 | [tanid-1 BFQZ](https://www.tokopedia.com/tanid-1/rotork-integrated-electric-actuator-bfqz-multi-turn-electric-actuator-1732788520645527509); [tanid-1 IQ95](https://www.tokopedia.com/tanid-1/rotork-multi-turn-electric-actuator-iq95-bus-control-valve-electric-device-1732788520614397909) |
| 13 | Pompa resirkulasi KP4 → KP1 | Tsurumi KTZ 4" 7,5 kW (sama dengan opsi A; Tsurumi sudah merek industri) | — | Rp52.700.000 – Rp61.749.000 | Tabel 1 baris 10 |
| 14 | Unit kapur | Paket *skid* slurry kapur (silo + pengaduk + pompa) dari vendor: **Hubungi kami / belum diverifikasi**. Dihitung tangki slurry kapur + pengaduk seperti opsi A; pompa slurry belum diverifikasi | — | Rp20.975.000 – Rp25.180.000 | Tabel 1 baris 11–12 |
| 15 | Pompa dosing flokulan | Grundfos DDA 7.5-16 (kode 97722365; varian AS 115 V/60 Hz) | USD 2.980,00 | Rp54.386.579 | [ShopPumps](https://www.shoppumps.com/Grundfos-DDA-7-5-16-AR-PVC-E-C-F-31U7U7BG-Pump-p/97722365.htm) |
| 16 | PLC (L0/L1) | Siemens S7-1200 CPU 1214C DC/DC/DC 6ES7214-1AG40-0XB0 (CPU saja; listing reseller) | — | Rp6.590.000 – Rp10.895.500 | [panelplcinverter](https://www.tokopedia.com/panelplcinverter/plc-siemens-s7-1200-6es7214-1ag40-0xb0-dc-dc-dc-6es7-214-1ag40-cpu1214); [glodoke-1](https://www.tokopedia.com/glodoke-1/6es7214-1ag40-0xb0-siemens-s7-1200-cpu-1214c-dc-dc-dc-plc) |
| 17 | Komputer edge (L2) | Siemens SIMATIC IPC127E 6AG4021-0AB11-0BA0 (Atom E3940, 4 GB, SSD 64 GB; tertulis stok habis) | USD 2.395,01 | Rp43.710.202 | [Electro-Matic](https://shop.electro-matic.com/6ag40210ab110ba0) |
| 18 | Modem 4G | Teltonika RUT241 | — | Rp4.570.000 – Rp4.809.630 | [multipro-id](https://www.tokopedia.com/multipro-id/teltonika-rut241-4g-lte-modem-router-wifi); [citraweb](https://www.tokopedia.com/citraweb/teltonika-rut241-industrial-4g-lte-esim-wi-fi-router-1732123098479101765) |
| 19 | Panel luar ruang | Sama dengan opsi A (SUS304) | — | Rp2.640.400 – Rp4.320.000 | Tabel 1 baris 18 |
| 20 | Data logger/transmitter SPARING | Logger bersertifikat dari penyedia SPARING | **belum diverifikasi** | — | — |
| | **Subtotal baris yang berharga** | | | **±Rp654,1 juta – Rp729,7 juta** | Penjumlahan (tanpa 1b, 11, 20) |
| 21 | Instalasi, kabel, panel listrik, catu daya | **ASUMSI 20 % dari subtotal** | | ±Rp130,8 juta – Rp145,9 juta | ASUMSI |
| | **Total opsi B** | | | **±Rp785,0 juta – Rp875,7 juta** | |

**Alternatif Hach (tidak masuk subtotal).** Sensor turbiditas/TSS yang lembar datanya dirujuk proposal [T22] (Hach Solitax sc) tidak berharga terbit: halaman Hach untuk Solitax ts-line sc LXV423.99.10100 menulis **"Price: Contact Us"** ([hach.com](https://www.hach.com/p-solitax-ts-line-sc-turbidity-and-suspended-solids-sensor-with-wiper-stainless-steel/LXV423.99.10100)). Sensor pH diferensial Hach pHD sc DPD1P1 tercantum Rp39.500.000 di satu reseller ([mitratechnologi](https://www.tokopedia.com/mitratechnologi/hach-phd-sc-online-process-ph-sensor-general-purpose-ph-dpd1p1); TP-find `hach-phd-sc`). Sensor Hach memerlukan controller SC (mis. SC4500) yang harganya **belum diverifikasi**, jadi paket Hach tidak bisa dijumlahkan.

**Perbandingan.** Total opsi B (±Rp785,0–875,7 juta) sekitar 3,7–4,3 kali total opsi A (±Rp180,8–238,6 juta). Komponen termahal di opsi B adalah sensor turbiditas CUS51D (±19–21 % subtotal), flume FRP (±14–16 %), dan transmitter CM444 (±10–11 %). Kedua total belum memuat gerbang industri (opsi B), pompa slurry kapur, logger SPARING, dan pekerjaan sipil.

**Kemungkinan penghematan (belum diverifikasi).** Tambang batubara sudah wajib memasang SPARING untuk pH, TSS, dan debit di titik penaatan (P.93/2018 jo. P.80/2019; Permen LH 7/2025). Bila sensor SPARING dipasang di titik S sebelum gerbang, baris pH, turbiditas, dan debit di kedua opsi bisa dipakai bersama. Apakah ketentuan SPARING (Kepmen 3441/2025) mengizinkan sensor yang sama dipakai untuk kendali gerbang belum diperiksa.

## 2. Biaya operasional (OPEX)

### 2.1 Bahan kimia dan lumpur per batch KP4

Dasar perhitungan adalah hasil simulator untuk skenario S1 (air asam tambang, pH 2,57): kapur padam Ca(OH)₂ **±0,31 kg/m³** dan lumpur **±0,46 kg/m³** (fakta implementasi; dalam rentang literatur MEND). Kapur hanya dipakai saat batch **ditahan** di KP4; air normal lewat tanpa dosis. Volume batch 2.000 m³ (= volume kerja KP4, ASUMSI batch penuh). Dosis flokulan 2 mg/L (ASUMSI; titik tengah dosis jar-test 0, 1, 2, 4 mg/L).

| Butir | Per batch 2.000 m³ | Harga listing | Biaya per batch | Sumber harga |
| :-- | --: | :-- | --: | :-- |
| Kapur Ca(OH)₂ | 620 kg | Rp220.000 – Rp378.000 per 25 kg (Rp8.800 – Rp15.120/kg) | Rp5.456.000 – Rp9.374.400 | [anugrahchemicals](https://www.tokopedia.com/anugrahchemicals/kalsium-hidroksida-calsium-hydroxide-ca-oh-2-25-kg); [chemmart-id](https://www.tokopedia.com/chemmart-id/kapur-ca-oh-2-calcium-hydroxide-kalsium-hidroksida-25-kg-1737570796269503912) (TP-find `kalsium-hidroksida-25-kg`) |
| Flokulan anionik | 4 kg | Rp48.500 – Rp123.000/kg | Rp194.000 – Rp492.000 | [agapool](https://www.tokopedia.com/agapool/flocculant-anionic-polymer-9510-h-1-kg); [lestarianisa](https://www.tokopedia.com/lestarianisa/ready-flocculant-anionic-polymer-anionic-2922-kemasan-1-kg-1730819121338418459) |
| Verifikasi lab Fe + Mn (1 sampel) | 2 parameter | Fe Rp50.000, Mn Rp50.000 (tarif PNBP; paket limbah tertulis waktu analisa 10 hari kerja) | Rp100.000 | [Labkesmas Palembang](https://labkesmas-palembang.go.id/tarif_layanan) |
| Lumpur (berat kering) | 920 kg | biaya angkut/penimbunan **belum diverifikasi** | — | — |

Biaya kapur sebanding dengan volume yang ditahan: ±Rp2.700–4.700 per m³ (0,31 kg/m³ × Rp8.800–15.120/kg). Batch 2.000 m³ adalah batas atas (KP4 penuh); kejadian 30 menit pada debit 5.000 m³/hari hanya ±104 m³ (proposal §4.3), atau ±32 kg kapur, Rp0,28–0,49 juta. Harga kapur di atas adalah harga karungan eceran; harga curah per ton untuk tambang **belum diverifikasi** dan kemungkinan lebih rendah. Waktu analisa lab 10 hari kerja di tarif tersebut jauh lebih lama dari asumsi verifikasi lab di simulator; lab di lokasi tambang tidak dihitung.

### 2.2 Skenario per tahun

Jumlah kejadian gangguan (batch yang harus ditahan dan diolah) per tahun **tidak diketahui**; tidak ada data frekuensi untuk tambang tertentu. Karena itu biaya tahunan disajikan sebagai tiga skenario (ASUMSI: setiap kejadian = satu batch S1 2.000 m³).

| Kejadian/tahun | Kapur | Biaya kapur | Flokulan | Biaya flokulan | Lab Fe+Mn | Lumpur kering |
| --: | --: | --: | --: | --: | --: | --: |
| 1 | 0,62 t | Rp5,5 – 9,4 juta | 4 kg | Rp0,19 – 0,49 juta | Rp0,1 juta | 0,92 t |
| 4 | 2,48 t | Rp21,8 – 37,5 juta | 16 kg | Rp0,78 – 1,97 juta | Rp0,4 juta | 3,68 t |
| 12 | 7,44 t | Rp65,5 – 112,5 juta | 48 kg | Rp2,33 – 5,90 juta | Rp1,2 juta | 11,04 t |

### 2.3 Biaya tetap lain

| Butir | Keterangan | Biaya |
| :-- | :-- | :-- |
| Kalibrasi sensor | Larutan buffer pH, standar formazin/StablCal untuk turbiditas, kalibrasi gravimetri TSS lokal (faktor k mg/L per NTU) | belum diverifikasi |
| Suku cadang | Elektroda pH (umur pakai), wiper turbiditas | belum diverifikasi; harga elektroda pengganti mengikuti baris 1 tabel 1/1b |
| Listrik | Pompa resirkulasi 7,5 kW, pengaduk, edge, PLC | belum dihitung (tarif listrik tambang dan jam operasi tidak diketahui) |
| Telekomunikasi | Paket data 4G untuk modem | belum diverifikasi |
| VPS dan LLM | Server dasbor/MQTT dan langganan LLM untuk asisten operator. Biaya yang benar-benar dibayar proyek ini lihat bagian 5; biaya bulanan pada pemasangan nyata belum dihitung | belum diverifikasi |

## 3. Risiko sanksi yang dicegah

### 3.1 Sanksi administratif

- **Dasar:** denda administratif dikenakan untuk perbuatan yang melebihi baku mutu air limbah (PP 22/2021 Pasal 514 ayat (1) huruf c).
- **Tanpa teguran lebih dulu:** paksaan pemerintah dikenakan **bersamaan** dengan denda administratif untuk pelanggaran yang melampaui baku mutu air limbah (Permen LH/BPLH 6/2026 Pasal 43 huruf c).
- **Batas denda:** paling banyak Rp3.000.000.000 per pelanggaran (Permen LH/BPLH 6/2026 Pasal 44 ayat (2); PP 36/2024 Pasal 9 ayat (8)).
- **Rumus** (Permen LH/BPLH 6/2026 Lampiran VII, berlaku 15 Juni 2026; rumus yang sama di PP 36/2024 Pasal 9):
  - Parameter kualitas: **DA = UBP × TD × W**, dengan UBP (kg) = (konsentrasi aktual − baku mutu, mg/L) / 1000 × debit (m³/hari).
  - **W** = lama pelanggaran dalam hari bila diperoleh dari data pemantauan terus-menerus (SPARING), atau **30 hari** bila diperoleh dari laporan swapantau atau contoh uji Pejabat Pengawas.
  - Tarif TD (PP 36/2024 Lampiran XII.A; Permen 6/2026 Lampiran VII): **TSS Rp20.000/kg; Fe Rp350.000/kg; Mn Rp350.000/kg**.
  - pH: DA = TD × debit × W, dengan TD Rp10.000/m³ (pH 5–5,99) sampai Rp40.000/m³ (pH < 3); Rp10.000–40.000/m³ untuk pH di atas 9.
- **Fe dan Mn bukan parameter SPARING** batubara (SPARING hanya pH, TSS, debit). Pelanggaran Fe/Mn diketahui dari swapantau atau uji pengawas, sehingga **W = 30 hari**.

Baku mutu yang dipakai: Kepmen LH 113/2003 (pH 6–9, TSS 400 mg/L untuk penambangan, Fe 7 mg/L, Mn 4 mg/L).

**Contoh perhitungan (ilustrasi hipotetis, bukan kasus nyata):** titik penaatan 5.000 m³/hari.

| Kasus | Perhitungan | Denda |
| :-- | :-- | --: |
| Fe 10 mg/L dari swapantau (W = 30) | (10 − 7) / 1000 × 5.000 = 15 kg/hari; 15 × Rp350.000 × 30 | **Rp157.500.000** |
| Mn 14 mg/L dari swapantau (W = 30; Mn skenario S2) | (14 − 4) / 1000 × 5.000 = 50 kg/hari; 50 × Rp350.000 × 30 | Rp525.000.000 |
| TSS 600 mg/L, 1 hari data SPARING (W = 1) | (600 − 400) / 1000 × 5.000 = 1.000 kg; 1.000 × Rp20.000 × 1 | Rp20.000.000 per hari |
| pH 4,5, 1 hari data SPARING (W = 1) | Rp20.000/m³ × 5.000 m³ × 1 | Rp100.000.000 per hari |

Denda dikenakan bersama paksaan pemerintah (misalnya penghentian sementara kegiatan atau penutupan saluran pembuangan). Kerugian produksi akibat penghentian tidak dihitung karena bergantung pada tambang.

**Perbandingan dengan CAPEX.** Satu temuan Fe seperti contoh pertama (Rp157,5 juta) hampir setara dengan batas bawah total opsi A (±Rp181 juta); satu temuan Mn (Rp525 juta) melebihi total opsi A tetapi di bawah total opsi B (±Rp785–876 juta). Semua angka masih di bawah batas Rp3 miliar per pelanggaran. Tanpa data frekuensi pelanggaran dan tanpa harga komponen yang belum diverifikasi, masa balik modal **tidak dapat dihitung**.

### 3.2 Pidana

Sanksi pidana UU 32/2009 Pasal 100 (lintas sektor) dibahas di proposal; ketentuannya tidak diperiksa ulang dalam pembaruan ini. Data denda yang pernah dijatuhkan khusus kepada tambang batubara tidak dicari.

## 4. Skala pasar

Data Kementerian ESDM per November 2025 (dikutip IMA dari Bloomberg Technoz) mencatat **854 IUP operasi produksi batubara dan 59 PKP2B**, atau sekitar **913 izin batubara tahap produksi**. Sumber yang sama mencatat 25 IUPK, tetapi angka itu gabungan mineral dan batubara sehingga tidak dihitung. Jumlah izin bukan jumlah tambang aktif: per Maret 2026 baru **580 RKAB batubara** yang disetujui (APBI-ICMA), jadi 580 dipakai sebagai perkiraan bawah jumlah perusahaan yang menambang. Seluruhnya wajib SPARING untuk pH, TSS, dan debit di titik penaatan. Produksi batubara 2025 adalah 790 juta ton (Siaran Pers ESDM 002.Pers/04/SJI/2026, 9 Januari 2026). Angka izin ini kutipan media dari data ESDM, bukan dokumen MODI.

Jumlah kolam pengendap atau titik penaatan per tambang **belum diverifikasi**. Contoh yang ditemukan hanya dari materi tidak resmi (misalnya "26 titik outlet" di satu tambang besar dan "18 unit *active settling pond*" di tambang besar lain). Karena itu jumlah titik pasang total tidak dihitung.

## 5. Anggaran purwarupa

Purwarupa ini tidak membeli perangkat keras maupun bahan kimia. Biaya yang benar-benar dikeluarkan proyek: **Rp420.000**, terdiri dari VPS Rp95.000 dan langganan LLM Rp325.000. Seluruh angka CAPEX dan OPEX di atas adalah estimasi untuk pemasangan hipotetis, bukan pengeluaran proyek.

## 6. Daftar yang belum diverifikasi

Harga Parshall flume dalam rupiah; pompa slurry kapur kelas industri; paket *skid* kapur; penstock/pintu sorong bermotor dari fabrikator industri; logger SPARING dan biaya pemasangan SPARING; Hach Solitax sc ("Contact Us") dan controller Hach SC; harga Hach pHD sc dari distributor resmi; harga kapur curah per ton; biaya pengelolaan lumpur; bahan kalibrasi; paket data 4G; tarif listrik; biaya VPS/LLM bulanan pada pemasangan nyata; kurs resmi BI 13 November 2026 (situs tidak dapat diakses); kapasitas pompa Tsurumi KTZ pada head rancangan; ukuran pintu dan aktuator yang sesuai dengan debit hujan; jumlah titik penaatan per tambang.

## 7. Sumber

Diakses 13 November 2026.

**Harga**
- Tokopedia, halaman pencarian `https://www.tokopedia.com/find/<kata-kunci>` dengan kata kunci: `sensor-ph-industri`, `ph-transmitter-rs485`, `turbidity-sensor-rs485`, `sensor-konduktivitas-industri`, `ultrasonic-open-channel-flow-meter`, `parshall-flume`, `ultrasonic-level-sensor-4-20ma`, `ip-camera-outdoor-4mp`, `pintu-air-irigasi`, `electric-actuator-multi-turn`, `pompa-celup-tsurumi-4-inch`, `tangki-kimia-5000-liter`, `agitator-mixer-tangki`, `pompa-peristaltik-industri`, `hose-pump-slurry`, `pompa-dosing-kimia`, `dosing-pump-etatron`, `plc-outseal`, `plc-haiwell`, `industrial-mini-pc`, `raspberry-pi-5-8gb`, `modem-4g-industri`, `panel-box-outdoor-stainless`, `hikvision-ds-2cd2t47g2-l`, `6es7214-1ag40-0xb0`, `teltonika-rut241`, `hach-phd-sc`, `kalsium-hidroksida-25-kg`, `polymer-anionic-flocculant`, `sluice-gate-actuator`. Tautan produk ada di tabel.
- Instrumart: [CPS91E](https://www.instrumart.com/products/140845/eh-memosens-cps91e-digital-ph-sensor), [CUS51D](https://www.instrumart.com/products/47605/eh-turbimax-cus51d-turbidity-sensor), [CLS50D](https://www.instrumart.com/products/47594/eh-indumax-cls50d-conductivity-sensor), [CM444](https://www.instrumart.com/products/45997/eh-liquiline-cm444-transmitter), [CYA112](https://www.instrumart.com/products/47649/eh-flexdip-cya112-immersion-assembly), [FMR20B](https://www.instrumart.com/products/192698/eh-micropilot-fmr20b-radar-level-sensor).
- ParshallFlumes.com: [Fiberglass 12-inch Parshall Flume](https://parshallflumes.com/products/fiberglass-12-inch-parshall-flume).
- ShopPumps: [Grundfos DDA 7.5-16, 97722365](https://www.shoppumps.com/Grundfos-DDA-7-5-16-AR-PVC-E-C-F-31U7U7BG-Pump-p/97722365.htm).
- Electro-Matic: [Siemens SIMATIC IPC127E 6AG4021-0AB11-0BA0](https://shop.electro-matic.com/6ag40210ab110ba0).
- Hach: [Solitax ts-line sc LXV423.99.10100](https://www.hach.com/p-solitax-ts-line-sc-turbidity-and-suspended-solids-sensor-with-wiper-stainless-steel/LXV423.99.10100) ("Price: Contact Us").
- Labkesmas Palembang: [tarif layanan](https://labkesmas-palembang.go.id/tarif_layanan).
- Kurs: [ExchangeRate-API, open.er-api.com/v6/latest/USD](https://open.er-api.com/v6/latest/USD) (pembaruan 13 November 2026 00:02 UTC). [Kurs transaksi BI](https://www.bi.go.id/id/statistik/informasi-kurs/transaksi-bi/default.aspx) tidak dapat diakses.

**Regulasi dan pasar**
- Kepmen LH No. 113 Tahun 2003, Baku Mutu Air Limbah Pertambangan Batu Bara: salinan non-resmi http://komara.weebly.com/uploads/6/5/3/7/6537907/f_kepmen_lh_113_2003_baku_mutu_air_limbah_pertambangan_batu_bara.pdf ; metadata https://jdih.bandung.go.id/home/produk-hukum/peraturan-perundang-undangan-pusat/14376
- Kepmen ESDM No. 1827 K/30/MEM/2018 (Lampiran II, Lampiran V huruf g): https://jdih.esdm.go.id/dokumen/view?id=1805
- Permen LHK P.93/2018 (SPARING): https://peraturan.go.id/files/bn1236-2018.pdf ; P.80/2019: https://peraturan.bpk.go.id/Download/156879/Permen%20LHK%20Nomor%20%2080%20Tahun%202019.pdf
- Permen LH/BPLH No. 7 Tahun 2025 (PROPER; SPARING batubara pH, TSS, debit): https://jdih.kemenlh.go.id/admin/storage/dokumen_hukum/68d3f69e60868.pdf
- Kepmen LH/BPLH No. 3441 Tahun 2025 (standar SPARING): salinan resmi di `docs/references/` (belum ditemukan di jdih.kemenlh.go.id)
- PP No. 22 Tahun 2021 (Pasal 514): https://peraturan.bpk.go.id/Download/354244/Salinan%20PP%20Nomor%2022%20Tahun%202021.pdf
- PP No. 36 Tahun 2024 (Pasal 9; Lampiran XII.A): https://sipnbp.phl.kehutanan.go.id/v2/peraturan/PP_Nomor_36_Tahun_2024.pdf
- Permen LH/BPLH No. 6 Tahun 2026 (Pasal 43, 44, 46; Lampiran VII): https://peraturan.bpk.go.id/Download/415069/permenklhbph-no-6-tahun-2026.pdf
- Kementerian ESDM, Siaran Pers No. 002.Pers/04/SJI/2026 (produksi 2025): https://www.esdm.go.id/id/media-center/arsip-berita/capaian-positif-tahun-2025-negara-hadir-penuhi-kebutuhan-energi-masyarakat
- Indonesian Mining Association, "ESDM: IUP Mineral dan Batu Bara Capai 4.252 per November 2025" (5 Desember 2025): https://ima-api.org/esdm-iup-mineral-dan-batu-bara-capai-4-252-per-november-2025/
- APBI-ICMA, "Relaksasi berakhir 31 Maret, ESDM restui 580 RKAB batu bara" (Maret 2026, berita): https://apbi-icma.org/media-article/relaksasi-berakhir-31-maret-esdm-restui-580-rkab-batu-bara
