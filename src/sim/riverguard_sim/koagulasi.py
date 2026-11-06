"""Model koagulasi semi-empiris PAC (proposal §4.5, §4.7). Parameter dari data jar-test terbit:

- Turbiditas sisa vs dosis PAC pada pH akhir tetap 6, 7, 8, 10: Wei dkk. (2015) [R5] Fig. 1(a–d), didigitasi
  (data/R5_Fig1*.csv). PACl basisitas OH/Al 1,35; dosis mg/L Al; aduk cepat G 245 s⁻¹ 3 menit, lambat G 15 s⁻¹
  10 menit, endap 10 menit. Air = kaolin 100 mg/L di air keran (68 NTU), BUKAN limbah tekstil.
- Konsumsi alkalinitas vs dosis: Seneda dkk. (2021) [R4] Fig. 4A, PAC-BB (basisitas r = 1,3, paling dekat
  dengan R5), dibaca dari gambar ±0,5 mg CaCO₃/L (data/R4_Fig4_alkalinity_pH_vs_dose.csv).

Model: fraksi turbiditas tersisa f(dosis, pH) = turbiditas sisa / 68 NTU, diinterpolasi linear terhadap log dosis
dan terhadap pH di antara kurva; di luar 6–10 memakai kurva terdekat. Restabilisasi pada dosis berlebih ikut
terbawa dari data. ASUMSI tambahan (tanpa data; dianalisis sensitivitasnya):
- f tidak bergantung pada turbiditas awal dan jenis partikel (data hanya kaolin 68 NTU);
- waktu endap tetap 10 menit seperti di sumber;
- TSS tersisih dengan fraksi yang sama dengan turbiditas;
- zat warna terlarut hanya tersisih sebagian: fraksi tersisih = P_ZAT_WARNA × efisiensi turbiditas;
- COD: hanya fraksi partikulat F_COD_PARTIKULAT yang tersisih bersama turbiditas.
"""
import csv
import math
from dataclasses import replace
from pathlib import Path

from .kimia import Air, ph, tambah_kuat

_D = Path(__file__).parent / "data"
TURBIDITAS_AWAL_R5 = 68.0
MASSA_AL = 26.98
P_ZAT_WARNA = 0.3          # ASUMSI
F_COD_PARTIKULAT = 0.4     # ASUMSI


def _baca(nama, kolom_x, kolom_y):
    rows = list(csv.DictReader(r for r in open(_D / nama) if not r.startswith("#")))
    return sorted((float(r[kolom_x]), float(r[kolom_y])) for r in rows if r[kolom_y])


_KURVA = {p: _baca(f"R5_Fig1{h}_PACl_dose_finalpH{p}.csv", "dose_Al_mgL", "residual_turbidity_NTU")
          for h, p in (("a", 6), ("b", 7), ("c", 8), ("d", 10))}
_ALK = _baca("R4_Fig4_alkalinity_pH_vs_dose.csv", "dose_Al_mgL", "dAlk_PACBB")


def _interp(pts, x, logx=False):
    tr = (lambda v: math.log(v + 0.1)) if logx else (lambda v: v)
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (tr(x) - tr(x0)) / (tr(x1) - tr(x0)) * (y1 - y0)
    return pts[-1][1]


def fraksi_turbiditas(dosis_al_mg_l: float, ph_akhir: float) -> float:
    ps = sorted(_KURVA)
    p = min(max(ph_akhir, ps[0]), ps[-1])
    for p0, p1 in zip(ps, ps[1:]):
        if p <= p1:
            f0 = _interp(_KURVA[p0], dosis_al_mg_l, logx=True)
            f1 = _interp(_KURVA[p1], dosis_al_mg_l, logx=True)
            return min(1.0, (f0 + (p - p0) / (p1 - p0) * (f1 - f0)) / TURBIDITAS_AWAL_R5)
    raise AssertionError


def asam_dari_pac(dosis_al_mg_l: float) -> float:
    """Asam kuat ekuivalen (mol/L) dari hidrolisis PAC, dari penurunan alkalinitas terukur [R4]."""
    if dosis_al_mg_l <= 6:
        d_alk = _interp(_ALK, dosis_al_mg_l)
    else:  # shortcut: di atas 6 mg Al/L (batas data) diekstrapolasi linear dari kemiringan 5–6 mg/L
        d_alk = _ALK[-1][1] + (dosis_al_mg_l - 6) * (_ALK[-1][1] - _ALK[-2][1])
    return -d_alk / 50.0 / 1000.0   # mg CaCO₃/L -> meq/L -> mol/L (d_alk negatif)


def koagulasi(air: Air, dosis_al_mg_l: float) -> Air:
    """Tambah PAC, aduk, endap 10 menit (model). pH akhir dihitung dari kimia, lalu dipakai untuk f."""
    sesudah = tambah_kuat(air, -asam_dari_pac(dosis_al_mg_l))
    f = fraksi_turbiditas(dosis_al_mg_l, ph(sesudah))
    efisiensi = 1 - f
    return replace(
        sesudah,
        turbiditas_ntu=air.turbiditas_ntu * f,
        tss_mg_l=air.tss_mg_l * f,
        zat_warna={n: c * (1 - P_ZAT_WARNA * efisiensi) for n, c in air.zat_warna.items()},
        cod_mg_l=air.cod_mg_l * (1 - F_COD_PARTIKULAT * efisiensi),
    )
