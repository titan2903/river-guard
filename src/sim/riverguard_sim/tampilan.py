"""Warna tampak air (sRGB) dari spektrum absorbansi zat warna, untuk render scene 3D (proposal §4.6, §4.9).

T(λ) = 10^-A(λ) (spektral.absorbansi) -> XYZ dengan fungsi pencocokan CIE 1931 2° (data/cie1931_2deg.csv, CVRL)
-> sRGB (IEC 61966-2-1). Asumsi:
- Sumber cahaya equal-energy, sama dengan spektral.py; putih (T = 1) dipetakan ke putih sRGB dengan penskalaan XYZ
  ke titik putih D65 (bukan adaptasi kromatik Bradford).
- JALUR_TAMPAK_CM: kedalaman air yang "dilihat" kamera. Warna tampak sangat bergantung pada nilai ini.
Ini warna untuk TAMPILAN/citra latih CV, bukan nilai ukur; keputusan warna tetap dari sensor spektral (§4.8).
"""
import csv
import math
from functools import lru_cache
from pathlib import Path

from .spektral import PANJANG_GELOMBANG, absorbansi

JALUR_TAMPAK_CM = 10.0   # ASUMSI: kedalaman efektif air di saluran yang terlihat kamera
# shortcut: air di atas dasar beton = warna transmisi × albedo dasar 0,6 (ASUMSI, ruang linear), tanpa model
# pantulan-hamburan (turbiditas tidak memengaruhi tampilan); ganti bila CV butuh realisme lebih.
ALBEDO_DASAR = 0.6

_rows = [r for r in csv.reader(open(Path(__file__).parent / "data" / "cie1931_2deg.csv")) if r and not r[0].startswith("#")][1:]
_CMF = {float(r[0]): tuple(map(float, r[1:])) for r in _rows}
assert all(w in _CMF for w in PANJANG_GELOMBANG), "grid CIE harus sama dengan grid ε zat warna"

_M = ((3.2406, -1.5372, -0.4986), (-0.9689, 1.8758, 0.0415), (0.0557, -0.2040, 1.0570))   # XYZ(D65) -> sRGB linear
_M_INV = ((0.4124, 0.3576, 0.1805), (0.2126, 0.7152, 0.0722), (0.0193, 0.1192, 0.9505))   # sRGB linear -> XYZ
_D65 = (0.95047, 1.0, 1.08883)


def _xyz(t):
    return [sum(ti * _CMF[w][k] for ti, w in zip(t, PANJANG_GELOMBANG)) for k in range(3)]


_PUTIH = _xyz([1.0] * len(PANJANG_GELOMBANG))


def _gamma(c):
    c = min(1.0, max(0.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def srgb(zat_warna_umol_l: dict, jalur_cm=JALUR_TAMPAK_CM, albedo=1.0) -> str:
    """Warna tampak (hex sRGB) air dengan campuran zat warna (µmol/L) setebal jalur_cm, di atas dasar ber-albedo."""
    return _srgb(tuple(sorted(zat_warna_umol_l.items())), jalur_cm, albedo)


@lru_cache(maxsize=4096)
def _srgb(zat, jalur_cm, albedo):
    t = [10 ** -a for a in absorbansi(dict(zat), jalur_cm)]
    xyz = [albedo * v / p * d for v, p, d in zip(_xyz(t), _PUTIH, _D65)]
    rgb = [_gamma(sum(m * v for m, v in zip(baris, xyz))) for baris in _M]
    return "#" + "".join(f"{round(c * 255):02x}" for c in rgb)


def lab(hex_srgb: str) -> tuple[float, float, float]:
    """CIELAB (D65) dari warna sRGB hex."""
    lin = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in (int(hex_srgb[i:i + 2], 16) / 255 for i in (1, 3, 5))]
    xyz = [sum(m * v for m, v in zip(baris, lin)) / d for baris, d in zip(_M_INV, _D65)]
    f = [t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29 for t in xyz]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def delta_e(hex_srgb: str) -> float:
    """ΔE*ab (CIE76) terhadap air bening (putih): 'indeks warna' acuan modul CV (§4.6). Berlaku untuk corak apa pun dan
    ikut menghitung penggelapan (campuran zat warna bisa gelap keabuan dengan kroma rendah), berbeda dari Pt-Co [R20]."""
    l, a, b = lab(hex_srgb)
    return math.sqrt((100 - l) ** 2 + a * a + b * b)
