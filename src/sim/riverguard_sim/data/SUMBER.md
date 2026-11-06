# Sumber data simulator

| File | Isi | Sumber | Catatan lisensi |
| :-- | :-- | :-- | :-- |
| `epsilon_zat_warna.csv` | ε(λ) MB, MO (air), RB5 (air + metanol), 380–780 nm, bin 5 nm | Ahmed, T. (2022) [R22], `assets/abscoeff.rda` commit 5ea2dc4e, codeberg.org/solarchemist.se/2022-08-06-spectrochemical-properties-dyes | Repo tanpa file LICENSE; situs menyatakan teks/gambar CC BY-SA 4.0, data tidak disebut eksplisit. Atribusi wajib dicantumkan |
| `R5_Fig1{a,b,c,d}_PACl_dose_finalpH{6,7,8,10}.csv` | Turbiditas sisa dan potensial zeta vs dosis PACl | Wei dkk. (2015) [R5] Fig. 1, didigitasi dari koordinat vektor PDF (dosis ±2%, turbiditas ±0,1 NTU) | Titik data hasil digitasi; sitasi R5 |
| `R4_Fig4_alkalinity_pH_vs_dose.csv` | Penurunan alkalinitas dan pH vs dosis Al | Seneda dkk. (2021) [R4] Fig. 4, dibaca dari gambar (±0,5 mg CaCO₃/L; ±0,03 pH) | Artikel CC-BY; sitasi R4 |

Kanal AS7341 (pusat dan FWHM) ditulis langsung di `spektral.py` dari datasheet DS000504 v3-00, Figure 7 [R21].

Data R4/R5 berasal dari air minum sintetis (kaolin), **bukan limbah tekstil**.
