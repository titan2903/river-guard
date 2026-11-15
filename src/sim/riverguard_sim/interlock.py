"""Lapis proteksi L0 dan L1 (proposal §4.4). Logika murni tanpa MQTT agar bisa diuji dan dipakai offline."""
from dataclasses import dataclass

from .kimia import K_NTU
from .verifikasi import KriteriaLepas, baku_mutu


@dataclass
class AmbangL1:
    ph_min: float = 6.3          # margin 0,3 dari baku mutu 6–9 (asumsi desain §4.4)
    ph_maks: float = 8.7
    turbiditas_maks: float = 227.0  # NTU = 0,85 × TSS 400 / K_NTU 1,5 (penambangan; §5.7)
    konfirmasi_s: float = 3.0    # t_konfirmasi (contoh §4.2)
    tahan_s: float = 60.0        # normal terus-menerus sebelum kembali "lepas"; > waktu tempuh titik ukur -> gerbang (36 s)


def ambang_l1(kelas: str = "penambangan") -> AmbangL1:
    """Ambang turbiditas L1 = 0,85 × BM TSS / K_NTU: 227 NTU (penambangan) atau 113 NTU (pengolahan)."""
    return AmbangL1(turbiditas_maks=float(round(KriteriaLepas().k * baku_mutu(kelas)["tss"] / K_NTU)))


class InterlockL1:
    """Masukan: pembacaan sensor. Keluaran: "alih" / "lepas" / None (tidak berubah) + alasan."""

    def __init__(self, ambang: AmbangL1 = AmbangL1()):
        self.a = ambang
        self.keputusan = None
        self._langgar_sejak = self._normal_sejak = None

    def pelanggaran(self, n: dict) -> list[str]:
        a, out = self.a, []
        if not a.ph_min <= n["ph"] <= a.ph_maks:
            out.append(f"pH {n['ph']:.2f} di luar {a.ph_min}–{a.ph_maks}")
        if n.get("turbiditas_ntu", 0) > a.turbiditas_maks:
            out.append(f"turbiditas {n['turbiditas_ntu']:.0f} NTU > {a.turbiditas_maks:.0f}")
        return out

    def proses(self, t: float, nilai: dict):
        p = self.pelanggaran(nilai)
        if p:
            self._normal_sejak = None
            self._langgar_sejak = t if self._langgar_sejak is None else self._langgar_sejak
            if self.keputusan != "alih" and t - self._langgar_sejak >= self.a.konfirmasi_s:
                self.keputusan = "alih"
                return "alih", "; ".join(p)
        else:
            self._langgar_sejak = None
            self._normal_sejak = t if self._normal_sejak is None else self._normal_sejak
            if self.keputusan != "lepas" and t - self._normal_sejak >= self.a.tahan_s:
                self.keputusan = "lepas"
                return "lepas", f"semua parameter normal ≥ {self.a.tahan_s:.0f} s"
        return None, None


class FailSafeL0:
    """Gerbang dipaksa "alih" bila heartbeat (telemetri node) tidak datang > batas_s, atau gerbang putus dari broker.
    Selama aktif, perintah "lepas" ditolak. Waktu = jam dinding (sifat komunikasi, bukan proses kimia)."""

    def __init__(self, batas_s: float = 3.0):
        self.batas_s = batas_s
        self.terakhir = None
        self.terhubung = True

    def denyut(self, now: float):
        self.terakhir = now

    def aktif(self, now: float) -> bool:
        return not self.terhubung or self.terakhir is None or now - self.terakhir > self.batas_s
