"""Sensor virtual (proposal §4.8): respons orde-1, derau, drift, fouling, nilai macet."""
import math
import random

from .spektral import SensorSpektral


class SensorOrde1:
    """t90 = waktu mencapai 90% perubahan tangga (s). fouling memperpanjang t90 (faktor ≥ 1)."""

    def __init__(self, t90=0.0, derau_sd=0.0, drift_per_jam=0.0, faktor_fouling=1.0, seed=None):
        self.t90, self.derau_sd, self.drift_per_jam = t90, derau_sd, drift_per_jam
        self.faktor_fouling = faktor_fouling
        self.macet = False
        self._rng = random.Random(seed)
        self._y = None      # keadaan elemen sensor (tanpa derau)
        self._drift = 0.0
        self._terakhir = None

    def baca(self, nilai_benar: float, dt: float) -> float:
        if self.macet and self._terakhir is not None:
            return self._terakhir
        t90 = self.t90 * self.faktor_fouling
        if self._y is None or t90 <= 0:
            self._y = nilai_benar
        else:
            tau = t90 / math.log(10)  # orde-1: t90 = τ·ln 10
            self._y += (nilai_benar - self._y) * (1 - math.exp(-dt / tau))
        self._drift += self.drift_per_jam * dt / 3600
        self._terakhir = self._y + self._drift + self._rng.gauss(0, self.derau_sd)
        return self._terakhir


def sensor_default(seed=None):
    """Nilai contoh (asumsi): pH t90 = 15 s seperti contoh §4.2; derau kecil."""
    return {
        "ph": SensorOrde1(t90=15, derau_sd=0.02, seed=seed),
        "suhu": SensorOrde1(t90=10, derau_sd=0.1, seed=None if seed is None else seed + 1),
        "debit": SensorOrde1(t90=0, derau_sd=12, seed=None if seed is None else seed + 2),  # m³/hari (±1% dari 1.200)
        "turbiditas": SensorOrde1(t90=5, derau_sd=0.5, seed=None if seed is None else seed + 3),
        "warna": SensorSpektral(seed=None if seed is None else seed + 4),
        "cod": SensorCOD(seed=None if seed is None else seed + 5),
        # konduktivitas (EC25, µS/cm): t90 dan derau = ASUMSI
        "konduktivitas": SensorOrde1(t90=10, derau_sd=5, seed=None if seed is None else seed + 6),
    }


class SensorCOD:
    """Sensor COD online virtual (proposal §4.7–4.8). Akurasi minimum sensor COD SPARING ±10% [R19];
    di sini diperlakukan sebagai ±2σ (asumsi). Bias warna (asumsi, mg/L per Pt-Co) mewakili gangguan zat warna
    pada sensor optik. kalibrasi() meniru kalibrasi internal berkala terhadap hasil laboratorium."""

    def __init__(self, galat_relatif_sd=0.05, bias_per_ptco=0.02, seed=None):
        self.galat, self.bias_per_ptco = galat_relatif_sd, bias_per_ptco
        self.koreksi = 0.0
        self._rng = random.Random(seed)

    def _mentah(self, cod_benar, warna_ptco):
        return cod_benar * (1 + self._rng.gauss(0, self.galat)) + self.bias_per_ptco * warna_ptco

    def baca(self, cod_benar: float, warna_ptco: float) -> float:
        return self._mentah(cod_benar, warna_ptco) - self.koreksi

    def kalibrasi(self, nilai_lab: float, bacaan_sensor: float):
        """Koreksi offset dari satu pasangan lab–sensor pada sampel yang sama. Hanya menghapus bias pada
        kondisi warna saat kalibrasi; bila warna berubah, bias berubah lagi (keterbatasan nyata sensor optik)."""
        self.koreksi += bacaan_sensor - nilai_lab
