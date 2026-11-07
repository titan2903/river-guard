"""Sumber air dari IPAL per skenario (proposal §6.1). Semua komposisi = ASUMSI, bukan data pabrik.
Zat warna (µmol/L) dipilih untuk mewakili corak berbeda [R22], bukan zat warna pabrik tertentu."""
from .kimia import air_dengan_ph

DASAR = {"karbonat": 0.002}  # alkalinitas karbonat 2 mmol/L (asumsi)
# COD/TSS air normal keluaran IPAL (asumsi, di bawah 0,8 × baku mutu kelas > 1.000 m³/hari: 92 dan 24 mg/L)
# garam 10 mmol/L NaCl-ekuivalen (ASUMSI, bukan data pabrik): elektrolit latar dari proses pewarnaan; κ air normal ±1,44 mS/cm (model)
UMUM = dict(turbiditas_ntu=20, zat_warna={"MO": 0.8}, cod_mg_l=70, tss_mg_l=18, garam=0.01)   # MO 0,8 µM ≈ 70 Pt-Co (kuning–jingga)
AIR_NORMAL = air_dengan_ph(7.5, DASAR, **UMUM)
MULAI, LAMA = 120.0, 600.0   # lonjakan mulai t = 120 s selama 10 menit (S1: "mis. pH 2, 10 menit")

# S1: lonjakan asam kuat ke pH 2
AIR_S1 = air_dengan_ph(2.0, DASAR, **UMUM)
# S2: asam lemah ber-penyangga, pH awal sama (2): fosfat 50 mmol/L (asumsi) + asam kuat
AIR_S2 = air_dengan_ph(2.0, {**DASAR, "fosfat": 0.05}, **UMUM)

# S11: tiga air pembanding (§6.1). Konsentrasi, turbiditas, dan warna = asumsi.
S11 = {
    "s11-a": ("Air ber-penyangga pH netral", air_dengan_ph(7.0, {"fosfat": 0.010}, turbiditas_ntu=2, zat_warna={"MO": 0.05}, cod_mg_l=5, tss_mg_l=2)),
    "s11-b": ("Air bersih", air_dengan_ph(7.0, {}, turbiditas_ntu=1, zat_warna={"MO": 0.05}, cod_mg_l=2, tss_mg_l=1)),
    "s11-c": ("Air pH mendekati netral + surfaktan + zat warna",
              air_dengan_ph(7.4, {"fosfat": 0.001}, turbiditas_ntu=45, zat_warna={"RB5": 9.0, "MB": 1.0}, cod_mg_l=180, tss_mg_l=40,
                            busa=0.6)),   # surfaktan -> busa (tutupan 0,6 = asumsi)
}


# S3: zat warna biru (metilen biru 2 µmol/L, asumsi) pada pH normal. Pt-Co tetap < 160 (±84) sehingga ambang L1
# tidak terlewati, padahal warnanya jelas berbeda (ΔE*ab ±44 terhadap air bening; air normal ±19).
AIR_S3 = air_dengan_ph(7.5, DASAR, **{**UMUM, "zat_warna": {"MO": 0.8, "MB": 2.0}})
# S4: busa deterjen (tutupan 0,5, asumsi); parameter lain sama dengan air normal. Busa bukan parameter baku mutu [R2].
AIR_S4 = air_dengan_ph(7.5, DASAR, **UMUM, busa=0.5)


def _lonjakan(air, lama=LAMA):
    return lambda t: air if MULAI <= t < MULAI + lama else AIR_NORMAL


# S7: kejadian lebih lama dari kapasitas tangki: asam kuat 4 jam pada 1.200 m³/hari = 200 m³ > 150 m³ (asumsi)
LAMA_S7 = 4 * 3600.0


def normal_bervariasi(seed: int, langkah_s=60.0):
    """Air normal dengan variasi alami lambat (ASUMSI, bukan data pabrik): pH 7,5 ± 0,3, garam ±15%,
    turbiditas 20 ± 6 NTU, MO 0,8 ± 0,2 µmol/L, suhu 28 ± 1,5 °C (harian). Tiap besaran = jumlah tiga sinusoid
    berperiode 1–8 jam dengan fase acak per seed; nilai tetap selama `langkah_s` (objek Air sama -> bisa di-cache).
    Dipakai untuk melatih deteksi anomali dan mengukur alarm salah (S9)."""
    import math
    import random
    from functools import lru_cache
    rng = random.Random(seed)
    komp = {k: [(rng.uniform(3600, 8 * 3600), rng.uniform(0, 2 * math.pi)) for _ in range(3)]
            for k in ("ph", "garam", "turb", "mo")}
    fase_suhu = rng.uniform(0, 2 * math.pi)

    def g(k, t):   # -1..1
        return sum(math.sin(2 * math.pi * t / p + f) for p, f in komp[k]) / 3

    @lru_cache(maxsize=4)
    def air(i):
        t = i * langkah_s
        return air_dengan_ph(7.5 + 0.3 * g("ph", t), DASAR, turbiditas_ntu=20 + 6 * g("turb", t),
                             zat_warna={"MO": 0.8 + 0.2 * g("mo", t)}, cod_mg_l=70, tss_mg_l=18,
                             garam=0.01 * (1 + 0.15 * g("garam", t)),
                             suhu=28 + 1.5 * math.sin(2 * math.pi * t / 86400 + fase_suhu))
    return lambda t: air(int(t // langkah_s))


# Skenario demo live (sim_mqtt --kontrol + node_mqtt): sumber air dari SKENARIO + gangguan pada node virtual.
# ph = atribut sensor pH yang diubah sejak t_gangguan (s simulasi); putus_s = node diam N detik jam dinding (S8).
# rekam = (kecepatan, durasi rekam s jam dinding, selang s) untuk scripts/rekam-demo.py (cadangan presentasi).
# Nilai gangguan = ASUMSI untuk demo (drift dan fouling dibuat cukup besar agar terlihat dalam beberapa menit).
# Narasi tiap skenario untuk penonton ada di src/scene3d/src/skenario.js (kunci sama).
DEMO = {
    "normal": {"air": "normal"},
    "s1": {"air": "s1", "rekam": (30, 80, 0.5)},
    "s2": {"air": "s2"},
    "s3": {"air": "s3", "rekam": (30, 60, 0.5)},
    "s4": {"air": "s4", "rekam": (30, 60, 0.5)},
    "s5": {"air": "normal", "ph": {"drift_per_jam": 1.0}, "rekam": (60, 60, 0.5)},
    "s5b": {"air": "s1", "ph": {"faktor_fouling": 10.0}},
    "s6": {"air": "normal", "ph": {"macet": True}, "t_gangguan": 180.0, "rekam": (30, 40, 0.5)},
    "s7": {"air": "s7", "rekam": (60, 270, 1.5)},   # ±4,5 jam simulasi agar luapan tangki terekam
    "s8": {"air": "normal", "putus_s": 20.0, "t_gangguan": 180.0, "rekam": (20, 45, 0.5)},
}


SKENARIO = {
    "normal": lambda t: AIR_NORMAL,
    "s1": _lonjakan(AIR_S1),
    "s2": _lonjakan(AIR_S2),
    "s3": _lonjakan(AIR_S3),
    "s4": _lonjakan(AIR_S4),
    "s7": _lonjakan(AIR_S1, LAMA_S7),
    **{k: (lambda air: lambda t: air)(air) for k, (_, air) in S11.items()},
}
