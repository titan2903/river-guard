"""Keputusan lapis L2 (proposal §4.4–4.6). Satu implementasi untuk node live (node_l2) dan evaluasi offline
(evaluasi_l2), agar yang dievaluasi sama dengan yang berjalan saat demo.

- "alih" bila ada masalah: sensor pH macet/drift (bacaan tidak dapat dipercaya), anomali multivariat, kamera melihat
  air oranye (Fe(OH)₃ "yellow boy", indeks oranye > ORANYE_AMBANG; juga pemicu logam (c) §5.3), atau warna air tidak
  wajar menurut kamera. Kamera menilai isi KP4; saat gerbang tertutup itu air yang sedang ditahan, jadi masalah kamera
  tidak memperpanjang "alih" (kalau ikut, gerbang tak pernah dibuka lagi), tetapi tetap jadi pemicu logam di node_l2.
- "lepas" bila tidak ada masalah selama TAHAN_S (waktu telemetri), sama dengan L1; alih karena kamera paling sedikit
  TAHAN_KAMERA_S jam dinding.
- Fouling = alarm perawatan, tidak mengalihkan.
"""
# = riverguard_sim.verifikasi.ORANYE_AMBANG (diuji di tests/test_keputusan.py): persentil 99 oranye_indeks 153 citra latih
# tanpa Fe(OH)₃, dataset seed 1 (cv.json oranye_ambang, Task 9)
_ORANYE_CADANGAN = 0.188
try:
    from riverguard_sim.verifikasi import ORANYE_AMBANG
except ImportError:       # container edge hanya membawa riverguard_edge (Dockerfile)
    ORANYE_AMBANG = _ORANYE_CADANGAN

# Batas atas muka air rentang latih kamera = riverguard_sim.dataset_citra.MUKA_AIR_M[1] (ASUMSI dataset citra). Di atasnya
# rambu duga hampir terendam dan kamera tidak andal (batasan I-4): kamera tidak ikut keputusan dan pemicu logam.
_MUKA_KAMERA_MAKS_CADANGAN = 2.0
try:
    from riverguard_sim.dataset_citra import MUKA_AIR_M
    MUKA_KAMERA_MAKS_M = MUKA_AIR_M[1]
except ImportError:
    MUKA_KAMERA_MAKS_M = _MUKA_KAMERA_MAKS_CADANGAN

TAHAN_S = 60.0
# ASUMSI: alih karena kamera ditahan ≥ 300 s jam dinding. Saat gerbang tertutup kamera hanya melihat air yang ditahan di
# KP4, bukan air yang masuk, jadi tidak dapat memastikan kejadian sudah lewat; tanpa tahan ini gerbang membuka-tutup
# selama kejadian S4.
TAHAN_KAMERA_S = 300.0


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
        self.kamera_sampai = -float("inf")   # jam dinding akhir tahan kamera

    def proses(self, ts: float, daftar_masalah: list[str], jam: float | None = None) -> bool:
        """Perbarui keputusan; True bila keputusan berubah. `jam` = jam dinding (node live) untuk TAHAN_KAMERA_S;
        tanpa jam (evaluasi offline, tanpa kamera) tahan kamera tidak berlaku."""
        lama = self.keputusan
        if daftar_masalah:
            self.normal_sejak = None
            self.keputusan, self.alasan = "alih", "; ".join(daftar_masalah)
            if jam is not None and any("kamera" in m for m in daftar_masalah):
                self.kamera_sampai = jam + TAHAN_KAMERA_S
        else:
            self.normal_sejak = ts if self.normal_sejak is None else self.normal_sejak
            ditahan_kamera = jam is not None and jam < self.kamera_sampai
            if self.keputusan != "lepas" and ts - self.normal_sejak >= self.tahan_s and not ditahan_kamera:
                self.keputusan, self.alasan = "lepas", f"L2 normal ≥ {self.tahan_s:.0f} s"
        return self.keputusan != lama
