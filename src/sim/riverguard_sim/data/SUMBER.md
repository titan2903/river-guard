# Sumber data simulator

| File | Isi | Sumber | Catatan lisensi |
| :-- | :-- | :-- | :-- |
| `cie1931_2deg.csv` | Fungsi pencocokan warna CIE 1931 2° x̄ȳz̄, 380–780 nm, grid 5 nm (dipotong dari data 1 nm) | CVRL, UCL: http://www.cvrl.org/database/data/cmfs/ciexyz31_1.csv (diunduh 7 Nov 2026) | Lisensi tidak dinyatakan di file; sitasi CIE 1931 / CVRL |
| (di `kimia.py`) | Konduktivitas molar batas Λ⁰ ion pada 25 °C: H⁺, OH⁻, Na⁺, Cl⁻, H₂PO₄⁻, HPO₄²⁻, PO₄³⁻, HCO₃⁻, CO₃²⁻, asetat, format | aqion, "Table of Diffusion Coefficients", https://www.aqion.de/site/diffusion-coefficients (diakses 7 Nov 2026); nilai dari database PhreeqC `phreeqc.dat` dan Vanýsek, CRC Handbook of Chemistry and Physics 1992/93, hlm. 5-111–5-113 | Sitasi sumber asli (PhreeqC / CRC) |
| `T17_Fig1_Mn_vs_pH.csv` | Fraksi Mn tersisih (0–1) vs pH, AMD Smolnik dititrasi NaOH | Balintova, M., Petrilakova, A. (2011) [T17], *Study of pH Influence on Selective Precipitation of Heavy Metals from Acid Mine Drainage*, Chem. Eng. Trans. (PRES'11), https://skoge.folk.ntnu.no/prost/proceedings/pres2011-and-icheap10/PRES11/217Balintova.pdf, Fig. 1 dan teks (lihat komentar di file) | Titik dari teks/gambar; sitasi T17 |
| (di `tests/test_pengendapan.py`) | Dimensi dan debit kompartemen Settling Pond 1 (P 20 m, L 39 m, H 3 m, Q 4.882,06 m³/hari), TSS inlet 1.200 dan outlet 120 mg/L | Sairuddin, R.M., Rachmanto, T.A., Maulana, A.D. (2026) [T8], *Analisis Efektivitas Settling Pond dalam Menurunkan Mutu Air Limbah Tambang Bijih Bauksit*, Jati Emas 10(2), https://pdis-jatim.or.id/index.php/jatiemas/article/download/509/303, Tabel 1–3 | Sitasi T8 |
| (di `pengendapan.py`) | Kecepatan endap V_S kasar 3,3e-4 m/s dan halus 2,0e-5 m/s; faktor flokulan 4 | **ASUMSI**: hukum Stokes (d 20 µm dan 5 µm, ρp 2,65 g/cm³, 25 °C) sesuai prosedur Permen LHK 5/2022 Lamp. I [T9]; faktor flokulan tanpa data ([T4] hanya memberi Fe tersisih) | — |

Air uji [T8] adalah air limbah tambang **bauksit**, bukan batubara; dipakai karena satu-satunya data lapangan dengan
dimensi kolam. Pembanding batubara [T3] (Maulida & Purwanti 2023, TSS 1.499 → 499,67 mg/L) tidak memberi dimensi kolam.
