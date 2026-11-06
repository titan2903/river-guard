"""Warna spektral (proposal §4.7–4.8): absorbansi campuran zat warna (Beer–Lambert) dan sensor spektral
8 kanal virtual.

- ε(λ) dari Ahmed (2022) [R22], lihat data/epsilon_zat_warna.csv (grid 380–780 nm, 5 nm).
- Kanal F1–F8 dari datasheet AS7341 DS000504 v3-00, Figure 7 (pusat dan FWHM tipikal) [R21].
  Bentuk respons kanal dimodelkan Gaussian: datasheet hanya memberi kurva respons sebagai gambar (Fig. 18–19),
  jadi bentuk ini ASUMSI. Sumber cahaya dianggap rata (equal-energy) di 380–780 nm: ASUMSI.
"""
import csv
import math
import random
from pathlib import Path

_DATA = Path(__file__).parent / "data" / "epsilon_zat_warna.csv"


def _muat():
    rows = [r for r in csv.reader(open(_DATA)) if r and not r[0].startswith("#")]
    head, body = rows[0], rows[1:]
    wl = [float(r[0]) for r in body]
    return wl, {name: [float(r[i]) for r in body] for i, name in enumerate(head) if i > 0}


PANJANG_GELOMBANG, EPSILON = _muat()

# AS7341 Figure 7: (nama, pusat nm, FWHM nm)
KANAL_AS7341 = [("F1", 415, 26), ("F2", 445, 30), ("F3", 480, 36), ("F4", 515, 39),
                ("F5", 555, 39), ("F6", 590, 40), ("F7", 630, 50), ("F8", 680, 52)]


def absorbansi(zat_warna_umol_l: dict, panjang_jalur_cm=1.0) -> list[float]:
    """A(λ) = Σ ε_i(λ) · c_i · l (Beer–Lambert, aditif). c dalam µmol/L."""
    a = [0.0] * len(PANJANG_GELOMBANG)
    for nama, c in zat_warna_umol_l.items():
        eps = EPSILON[nama]
        for j in range(len(a)):
            a[j] += eps[j] * c * 1e-6 * panjang_jalur_cm
    return a


def _bobot(pusat, fwhm):
    sd = fwhm / (2 * math.sqrt(2 * math.log(2)))
    return [math.exp(-0.5 * ((w - pusat) / sd) ** 2) for w in PANJANG_GELOMBANG]


_BOBOT = [(n, _bobot(p, f)) for n, p, f in KANAL_AS7341]


def transmitansi_kanal(a: list[float]) -> dict:
    """Transmitansi efektif tiap kanal = Σ T(λ)·S(λ) / Σ S(λ)."""
    t = [10 ** -x for x in a]
    return {n: sum(ti * wi for ti, wi in zip(t, w)) / sum(w) for n, w in _BOBOT}


# --- Pt-Co (acuan) --------------------------------------------------------------------------------------------
# SNI 6989.80:2011: warna secara spektrofotometri pada 450–465 nm, kurva kalibrasi linear terhadap standar Pt-Co.
# APHA 2120 (1992) [R20] tidak memberi rute spektrofotometri ke Pt-Co. Di sini acuan = A(455 nm, 1 cm) / A_PER_PTCO.
# A_PER_PTCO = ASUMSI: dari kepekaan Hach Method 8025 "16 units Pt-Co per 0,010 Abs" (455 nm) dengan anggapan sel
# 2,54 cm; panjang sel tersebut belum terverifikasi dari dokumen Hach. Perlu diganti dengan A455 terukur dari
# standar Pt-Co 500 di laboratorium. Nilai ini menentukan skala absolut Pt-Co terhadap baku mutu 200 Pt-Co.
LAMBDA_PTCO = 455.0
A_PER_PTCO = 0.010 / 16 / 2.54   # absorbansi per cm per unit Pt-Co


def _interp(xs, ys, x):
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            f = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + f * (ys[i + 1] - ys[i])
    raise ValueError(x)


def ptco_acuan(zat_warna_umol_l: dict) -> float:
    """Pt-Co 'laboratorium' dari spektrum lengkap pada 455 nm (single wavelength, SNI 6989.80)."""
    return _interp(PANJANG_GELOMBANG, absorbansi(zat_warna_umol_l), LAMBDA_PTCO) / A_PER_PTCO


def ptco_dari_kanal(t_kanal: dict, panjang_jalur_cm=1.0) -> float:
    """Estimasi sensor: A pada 455 nm diinterpolasi linear antara kanal F2 (445 nm) dan F3 (480 nm).
    Galat terhadap ptco_acuan berasal dari lebar pita kanal (FWHM 30–36 nm) dan bentuk spektrum zat warna."""
    a2, a3 = -math.log10(t_kanal["F2"]), -math.log10(t_kanal["F3"])
    a455 = a2 + (LAMBDA_PTCO - 445) / (480 - 445) * (a3 - a2)
    return max(0.0, a455 / panjang_jalur_cm / A_PER_PTCO)


class SensorSpektral:
    """Sensor spektral virtual: transmitansi per kanal + derau + drift (relatif terhadap blanko air)."""

    def __init__(self, panjang_jalur_cm=1.0, derau_sd=0.002, drift_per_jam=0.0, seed=None):
        self.l, self.derau, self.drift_per_jam = panjang_jalur_cm, derau_sd, drift_per_jam
        self._drift = 0.0
        self._rng = random.Random(seed)

    def baca(self, zat_warna_umol_l: dict, dt: float = 0.0) -> dict:
        self._drift += self.drift_per_jam * dt / 3600
        t = transmitansi_kanal(absorbansi(zat_warna_umol_l, self.l))
        return {n: min(1.0, max(1e-4, v + self._drift + self._rng.gauss(0, self.derau))) for n, v in t.items()}
