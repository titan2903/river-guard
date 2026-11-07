"""Keputusan lapis L2 (proposal §4.4–4.6). Satu implementasi untuk node live (node_l2) dan evaluasi offline
(evaluasi_l2), agar yang dievaluasi sama dengan yang berjalan saat demo.

- "alih" bila ada masalah: sensor pH macet/drift (bacaan tidak dapat dipercaya), anomali multivariat, atau busa
  terdeteksi kamera.
- "lepas" bila tidak ada masalah selama TAHAN_S (waktu telemetri), sama dengan L1.
- Fouling = alarm perawatan, tidak mengalihkan; indeks warna kamera (ΔE) = pembanding, bukan dasar keputusan (§4.6).
"""
TAHAN_S = 60.0


def masalah(sensor_ph: set, anomali: bool, skor: float, ambang: float, kamera: dict | None = None) -> list[str]:
    out = []
    if "macet" in sensor_ph:
        out.append("sensor pH macet")
    if "drift" in sensor_ph:
        out.append("drift sensor pH")
    if anomali:
        out.append(f"anomali multivariat (skor {skor:.3f} < {ambang:.3f})")
    if kamera and kamera["ada_busa"]:
        out.append(f"busa terdeteksi kamera ({kamera['busa']:.0%})")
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
