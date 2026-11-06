"""Sensor virtual (proposal §4.8): respons orde-1, derau, drift, fouling, nilai macet."""
import math
import random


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
    }
