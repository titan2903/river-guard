"""Kolam pengendap air tambang (spesifikasi §5.5), pengganti `koagulasi.py`.

Tiap kompartemen = kolam ideal Hazen dengan aliran campur: fraksi tersisih per kelas = 1 − exp(−v_s·A/Q).
Kolam diam (batch): fraksi = min(1, v_s·t/kedalaman). Prosedur Stokes mengikuti Permen LHK 5/2022 [T9].

Kelas partikel: `kasar` (`tss_kasar_mg_l`), `halus` (`tss_halus_mg_l`), dan `hidroksida` (Fe(OH)₃ `fe_oh3` dan
endapan Mn `mn_endap`). Mn²⁺/Fe²⁺/Fe³⁺ terlarut tidak ikut mengendap.

ASUMSI:
- v_s dari hukum Stokes, d = 20 µm (kasar) dan 5 µm (halus), ρp 2,65 g/cm³, 25 °C (nilai rencana; Stokes murni dengan
  µ 0,89 mPa·s memberi 4,0e-4 dan 2,5e-5 m/s, jadi V_S ±20 % konservatif);
- flokulan (berapa pun dosisnya > 0) mengalikan v_s kelas halus dengan `faktor_flokulan`; [T4] hanya memberi Fe
  tersisih, bukan v_s;
- hidroksida: v_s sama dengan halus tanpa flokulan, 3,0e-4 m/s dengan flokulan > 0 (flok hidroksida, bukan partikel
  5 µm; setara ≥ 95 % tersisih dalam 2 jam pada kedalaman 2 m). Arah konsisten [T4]: jar-test koagulan menyisihkan Fe
  2,877 → < 0,003 mg/L;
- endapan Mn dihitung sebagai MnO₂ (86,94 g/mol) untuk massa lumpur;
- pembagian TSS masuk ke kasar/halus ditentukan pemanggil.

Pembanding lapangan (tests/test_pengendapan.py): [T8] 1.200 → 120 mg/L melalui 4 kompartemen; [T3] 66,67 % satu kolam.
"""
import math
from dataclasses import replace

from .kimia import Air

V_S = {"kasar": 3.3e-4, "halus": 2.0e-5, "hidroksida": 2.0e-5}   # m/s tanpa flokulan (ASUMSI, lihat docstring)
V_HIDROKSIDA_FLOK = 3.0e-4                   # m/s dengan flokulan > 0 (ASUMSI)
FAKTOR_FLOKULAN = 4.0                        # ASUMSI
M_MNO2 = 86.94                               # g/mol


def fraksi_tersisih(v_s: float, luas_m2: float, q_m3_s: float) -> float:
    assert q_m3_s > 0 and luas_m2 >= 0 and v_s >= 0
    return -math.expm1(-v_s * luas_m2 / q_m3_s)


def _v_halus(flokulan_mg_l: float, faktor_flokulan: float) -> float:
    return V_S["halus"] * (faktor_flokulan if flokulan_mg_l > 0 else 1.0)


def _v_hidroksida(flokulan_mg_l: float) -> float:
    return V_HIDROKSIDA_FLOK if flokulan_mg_l > 0 else V_S["hidroksida"]


def _sisihkan(air: Air, f_kasar: float, f_halus: float, f_hidroksida: float) -> tuple[Air, float]:
    """Sisihkan fraksi per kelas; kembalikan (air keluar, lumpur kg/m³)."""
    keluar = replace(
        air,
        tss_kasar_mg_l=air.tss_kasar_mg_l * (1 - f_kasar),
        tss_halus_mg_l=air.tss_halus_mg_l * (1 - f_halus),
        fe_oh3=air.fe_oh3 * (1 - f_hidroksida),
        mn_endap=air.mn_endap * (1 - f_hidroksida),
    )
    mg_l = (air.tss_mg_l - keluar.tss_mg_l) + (air.mn_endap - keluar.mn_endap) * M_MNO2 * 1000
    return keluar, mg_l / 1000   # mg/L = g/m³


def endapkan(air: Air, luas_m2: float, q_m3_s: float, flokulan_mg_l: float = 0.0,
             faktor_flokulan: float = FAKTOR_FLOKULAN) -> tuple[Air, float]:
    """Satu kompartemen alir-kontinu luas A (m²), debit Q (m³/s). Lumpur kg/m³ air yang lewat."""
    return _sisihkan(air, fraksi_tersisih(V_S["kasar"], luas_m2, q_m3_s),
                     fraksi_tersisih(_v_halus(flokulan_mg_l, faktor_flokulan), luas_m2, q_m3_s),
                     fraksi_tersisih(_v_hidroksida(flokulan_mg_l), luas_m2, q_m3_s))


def endapkan_batch(air: Air, t_s: float, kedalaman_m: float = 2.0, flokulan_mg_l: float = 0.0) -> tuple[Air, float]:
    """Kolam diam selama t_s detik; partikel yang jatuh sejauh kedalaman tersisih penuh."""
    assert t_s >= 0 and kedalaman_m > 0

    def f(v):
        return min(1.0, v * t_s / kedalaman_m)
    return _sisihkan(air, f(V_S["kasar"]), f(_v_halus(flokulan_mg_l, FAKTOR_FLOKULAN)), f(_v_hidroksida(flokulan_mg_l)))
