"""Evaluasi offline deteksi kesehatan sensor pH (S5 drift, fouling, macet) vs baseline aturan (§6.2 baris Drift).

    python -m riverguard_edge.evaluasi_sensor            # 20 seed per skenario (§6.2)

Air di titik ukur diambil dari simulator (src/sim), dibaca sensor virtual pH + konduktivitas dengan langkah 1,25 s
(dt simulator), lewat offline.telemetri (sama dengan evaluasi_l2). Kesalahan sensor disuntikkan pada t_mulai. Semua hasil = kinerja DI BAWAH ASUMSI MODEL.
"""
import statistics as st
from functools import lru_cache

from .drift import DeteksiSensor
from .offline import DT, telemetri
from riverguard_sim.kimia import kuat_untuk_ph, tambah_kuat  # noqa: E402  (path disiapkan offline.py)
from riverguard_sim.skenario import AIR_NORMAL, SKENARIO  # noqa: E402

N = 20
T_MULAI = 1800.0   # kesalahan sensor / kejadian lambat mulai (s)


def _ramp(ph_akhir=5.5, lama=7200.0, langkah_s=60.0):
    """Kejadian NYATA lambat: asam kuat bertambah linear sampai pH ±ph_akhir dalam `lama` detik (kontrol drift; κ ikut
    naik). Air tetap selama `langkah_s` (objek sama -> simulator tidak menghitung ulang tiap langkah)."""
    dk = kuat_untuk_ph(ph_akhir, AIR_NORMAL.penyangga, AIR_NORMAL.sulfat) - AIR_NORMAL.kuat

    @lru_cache(maxsize=4)
    def air(i):
        return tambah_kuat(AIR_NORMAL, dk * min(1.0, max(0.0, (i * langkah_s - T_MULAI) / lama)))
    return lambda t: air(int(t // langkah_s))


# nama: (sumber air, durasi s, kesalahan sensor pH {atribut: nilai}, t mulai kesalahan, status yang BENAR)
SKEN = {
    "normal 6 jam": (SKENARIO["normal"], 6 * 3600, {}, None, None),
    "S1 lonjakan AAT (nyata)": (SKENARIO["s1"], 3600, {}, None, None),
    "S2 AAT pH 6,5 (nyata)": (SKENARIO["s2"], 3600, {}, None, None),
    "asam naik lambat 2 jam (nyata)": (_ramp(), 4 * 3600, {}, None, None),
    "S5b drift pH −0,5/jam": (SKENARIO["normal"], 4 * 3600, {"drift_per_jam": -0.5}, T_MULAI, "drift"),
    "drift pH −0,1/jam": (SKENARIO["normal"], 6 * 3600, {"drift_per_jam": -0.1}, T_MULAI, "drift"),
    # fouling sejak awal; respons diukur pada lonjakan asam S1 (t = 120 s)
    "fouling pH t90 × 5 + S1": (SKENARIO["s1"], 3600, {"faktor_fouling": 5.0}, 0.0, "fouling"),
    "pH macet": (SKENARIO["normal"], 2 * 3600, {"macet": True}, T_MULAI, "macet"),
}


def _baseline(prev, x, dt):
    """Baseline §4.6: rentang nilai (0–14) + laju perubahan (> 0,5 pH/s dianggap tidak fisik)."""
    return not (0 <= x <= 14) or (prev is not None and abs(x - prev) / dt > 0.5)


def jalankan(nama, seed, ganda=False):
    """-> (waktu deteksi s | None, status salah yang pernah aktif, waktu deteksi baseline s | None, t90 terukur)."""
    sumber, durasi, salah, t_salah, benar = SKEN[nama]
    d = DeteksiSensor()
    prev, deteksi, alarm_salah, base = None, None, set(), None
    for t, n, _ in telemetri(sumber, durasi, seed, gangguan={"ph": salah} if salah else None, t_gangguan=t_salah or 0.0,
                             ph_ganda=ganda):
        rusak = t_salah is not None and t >= t_salah
        x_ph = n["ph"]
        for f in d.proses(t, x_ph, n["konduktivitas_us_cm"], n.get("ph_b")):
            if f == benar and rusak:
                deteksi = t - t_salah if deteksi is None else deteksi
            else:
                alarm_salah.add(f)
        if base is None and rusak and _baseline(prev, x_ph, DT):
            base = t - t_salah
        prev = x_ph
    return deteksi, alarm_salah, base, d.t90_terakhir


def ringkas(nilai):
    v = [x for x in nilai if x is not None]
    if not v:
        return "-"
    q = st.quantiles(v, n=4) if len(v) > 1 else [v[0]] * 3
    return f"{q[1] / 60:.1f} ({q[0] / 60:.1f}–{q[2] / 60:.1f})"


if __name__ == "__main__":
    import sys
    ganda = "ganda" in sys.argv[1:]   # elektroda pH kedua
    print(f"{N} seed per skenario; waktu deteksi = menit sejak kesalahan mulai, median (IQR)\n")
    print("| Skenario | Status benar | Terdeteksi | Waktu deteksi L2 | Alarm salah L2 (run) | Baseline rentang+laju |")
    print("| :-- | :-- | --: | :-- | :-- | :-- |")
    for nama, (*_, benar) in SKEN.items():
        hs = [jalankan(nama, seed, ganda) for seed in range(N)]
        salah = sorted({f for h in hs for f in h[1]})
        n_salah = sum(1 for h in hs if h[1])
        print(f"| {nama} | {benar or 'sehat'} | {sum(h[0] is not None for h in hs) if benar else '-'}/{N} | "
              f"{ringkas([h[0] for h in hs]) if benar else '-'} | {n_salah}/{N} {', '.join(salah)} | "
              f"{sum(h[2] is not None for h in hs)}/{N} terdeteksi |")
