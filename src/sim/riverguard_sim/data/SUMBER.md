# Sumber data simulator

| File | Isi | Sumber | Catatan lisensi |
| :-- | :-- | :-- | :-- |
| `epsilon_zat_warna.csv` | ε(λ) MB, MO (air), RB5 (air + metanol), 380–780 nm, bin 5 nm | Ahmed, T. (2022) [R22], `assets/abscoeff.rda` commit 5ea2dc4e, codeberg.org/solarchemist.se/2022-08-06-spectrochemical-properties-dyes | Repo tanpa file LICENSE; situs menyatakan teks/gambar CC BY-SA 4.0, data tidak disebut eksplisit. Atribusi wajib dicantumkan |
| `cie1931_2deg.csv` | Fungsi pencocokan warna CIE 1931 2° x̄ȳz̄, 380–780 nm, grid 5 nm (dipotong dari data 1 nm) | CVRL, UCL: http://www.cvrl.org/database/data/cmfs/ciexyz31_1.csv (diunduh 7 Nov 2026) | Lisensi tidak dinyatakan di file; sitasi CIE 1931 / CVRL |
| (di `kimia.py`) | Konduktivitas molar batas Λ⁰ ion pada 25 °C: H⁺, OH⁻, Na⁺, Cl⁻, H₂PO₄⁻, HPO₄²⁻, PO₄³⁻, HCO₃⁻, CO₃²⁻, asetat, format | aqion, "Table of Diffusion Coefficients", https://www.aqion.de/site/diffusion-coefficients (diakses 7 Nov 2026); nilai dari database PhreeqC `phreeqc.dat` dan Vanýsek, CRC Handbook of Chemistry and Physics 1992/93, hlm. 5-111–5-113 | Sitasi sumber asli (PhreeqC / CRC) |
| `R5_Fig1{a,b,c,d}_PACl_dose_finalpH{6,7,8,10}.csv` | Turbiditas sisa dan potensial zeta vs dosis PACl | Wei dkk. (2015) [R5] Fig. 1, didigitasi dari koordinat vektor PDF (dosis ±2%, turbiditas ±0,1 NTU) | Titik data hasil digitasi; sitasi R5 |
| `R4_Fig4_alkalinity_pH_vs_dose.csv` | Penurunan alkalinitas dan pH vs dosis Al | Seneda dkk. (2021) [R4] Fig. 4, dibaca dari gambar (±0,5 mg CaCO₃/L; ±0,03 pH) | Artikel CC-BY; sitasi R4 |

Kanal AS7341 (pusat dan FWHM) ditulis langsung di `spektral.py` dari datasheet DS000504 v3-00, Figure 7 [R21].

Data R4/R5 berasal dari air minum sintetis (kaolin), **bukan limbah tekstil**.
