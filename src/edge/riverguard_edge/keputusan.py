"""Keputusan lapis L2 (proposal §4.4–4.6). Satu implementasi untuk node live (node_l2) dan evaluasi offline
(evaluasi_l2), agar yang dievaluasi sama dengan yang berjalan saat demo.

- "alih" bila ada masalah: sensor pH macet/drift (bacaan tidak dapat dipercaya), anomali multivariat, kamera melihat
  air oranye (Fe(OH)₃ "yellow boy", indeks oranye > ORANYE_AMBANG; juga pemicu logam (c) §5.3), atau warna air tidak
  wajar menurut kamera. Kamera menilai isi KP4; saat gerbang tertutup itu air yang sedang ditahan, jadi masalah kamera
  tidak memperpanjang "alih" (kalau ikut, gerbang tak pernah dibuka lagi), tetapi tetap jadi pemicu logam di node_l2.
- "lepas" bila tidak ada masalah selama TAHAN_S (waktu telemetri), sama dengan L1.
- Fouling = alarm perawatan, tidak mengalihkan.
"""
# = riverguard_sim.verifikasi.ORANYE_AMBANG (diuji di tests/test_keputusan.py): persentil 99 oranye_indeks 153 citra latih
# tanpa Fe(OH)₃, dataset seed 1 (cv.json oranye_ambang, Task 9)
_ORANYE_CADANGAN = 0.188
try:
    from riverguard_sim.verifikasi import ORANYE_AMBANG
except ImportError:       # container edge hanya membawa riverguard_edge (Dockerfile)
    ORANYE_AMBANG = _ORANYE_CADANGAN

TAHAN_S = 60.0


def oranye(kamera: dict | None) -> bool:
    return bool(kamera) and kamera["oranye_indeks"] > ORANYE_AMBANG


def masalah(sensor_ph: set, anomali: bool, skor: float, ambang: float, kamera: dict | None = None,
            gerbang_tutup: bool = False) -> list[str]:
    out = []
    kamera = None if gerbang_tutup else kamera
    if "macet" in sensor_ph:
        out.append("sensor pH macet")
    if "drift" in sensor_ph:
        out.append("drift sensor pH")
    if anomali:
        out.append(f"anomali multivariat (skor {skor:.3f} < {ambang:.3f})")
    if oranye(kamera):
        out.append(f"kamera_oranye (indeks {kamera['oranye_indeks']:.2f} > {ORANYE_AMBANG:.2f})")
    if kamera and kamera["warna_tidak_wajar"]:
        out.append("warna air tidak wajar (kamera)")
    return out


class KeputusanL2:
    def __init__(self, tahan_s=TAHAN_S):
        self.tahan_s, self.keputusan, self.alasan, self.normal_sejak = tahan_s, None, "", None

    def proses(self, ts: float, daftar_masalah: list[str]) -> bool:
        """Perbarui keputusan; True bila keputusan berubah."""
        lama = self.keputusan
        if daftar_masalah:
            self.normal_sejak = None
            self.keputusan, self.alasan = "alih", "; ".join(daftar_masalah)
        else:
            self.normal_sejak = ts if self.normal_sejak is None else self.normal_sejak
            if self.keputusan != "lepas" and ts - self.normal_sejak >= self.tahan_s:
                self.keputusan, self.alasan = "lepas", f"L2 normal ≥ {self.tahan_s:.0f} s"
        return self.keputusan != lama
