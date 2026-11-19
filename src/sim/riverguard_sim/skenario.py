"""Sumber air tambang batubara per skenario (spesifikasi pivot §5.6). Fungsi skenario: t (s) -> `Air` di sumber.

Angka lapangan: [T1] Azhari 2023 (outlet pH 6,9–7,5, TSS 6–93; TSS 1.067 mg/L saat debit naik ±6×), [T2] Naufal 2026
SP-39 (pH 3; TSS 112; Fe 2,12; Mn 13,95 mg/L), [T3] Maulida 2023 SP-34 (pH 2,57; TSS 520; Fe 32,61; Mn 18,22 mg/L),
[T17] Balintova 2011 (Fe(OH)₃ "yellow boy" di atas pH 3,5), [T20] Opitz 2020 (Fe partikulat vs kekeruhan).
Selain itu ASUMSI: komposisi ion (sulfat, Ca²⁺, karbonat), pembagian TSS kasar/halus, dan konduktivitas air normal.
"""
import math
import random
from dataclasses import replace
from functools import lru_cache

from .kimia import LAMBDA, M_FE_OH3, _ion_kuat, air_dengan_ph, konduktivitas_us_cm

M_FE, M_MN = 55.845, 54.938           # g/mol
DASAR = {"karbonat": 0.002}           # alkalinitas karbonat 2 mmol/L (ASUMSI)
F_HALUS = 0.4                         # fraksi halus TSS air kejadian (ASUMSI, sama dengan tests/test_pengendapan.py)
# ASUMSI: sulfat air normal 1,5 mM (bukan 5 mM rencana): Kohlrausch tanpa koreksi kekuatan ion memberi CaSO₄ 5 mM saja
# ±1.400 µS/cm, jadi κ 800 µS/cm (spek §5.6) hanya tercapai dengan sulfat lebih rendah; sisa κ disetel dengan `garam`.
SULFAT_NORMAL = 0.0015
MULAI, LAMA = 120.0, 600.0            # kejadian mulai t = 120 s selama 10 menit
LAMA_S7 = 4 * 3600.0                  # S7: AAT + hujan 4 jam (melampaui kapasitas KP4)
DEBIT_HUJAN = 6.0                     # [T1]: debit outlet naik dari 0,3–0,5 ke 3,0 m³/s pada hari TSS 1.067 (±6×)


def _mg(mg_l, m):
    return mg_l / m / 1000            # mg/L -> mol/L


def _tss(total, f_halus=F_HALUS):
    return {"tss_kasar_mg_l": (1 - f_halus) * total, "tss_halus_mg_l": f_halus * total}


def _seimbang(p, penyangga, ion, **lain):
    """Air ber-pH p dengan `ion` ("sulfat" atau "kalsium", mol/L) disetel agar muatan seimbang tanpa Na⁺/Cl⁻ sisa
    (air_dengan_ph sendiri menyeimbangkan dengan Na⁺/Cl⁻ implisit). Sisa muatan linear terhadap konsentrasi ion."""
    def sisa(x):
        na, cl = _ion_kuat(air_dengan_ph(p, penyangga, **{**lain, ion: x}))
        return na - cl
    s0 = sisa(0.0)
    x = s0 / (s0 - sisa(1.0))
    assert x >= 0, f"{ion} negatif: komposisi tidak bisa diseimbangkan"
    return air_dengan_ph(p, penyangga, **{**lain, ion: x})


def _normal(p=7.2, tss=60.0, kappa=800.0, fe_oh3_mg_l=0.5):
    """Air keluaran KP3 (§5.6): Fe 0,5 mg/L hampir seluruhnya Fe(OH)₃ partikulat, Mn²⁺ 0,3 mg/L, TSS kasar:halus = 2:1
    (40 + 20 mg/L), Ca²⁺ penyeimbang sulfat (ASUMSI), lalu NaCl penonton sampai κ = kappa µS/cm (ASUMSI)."""
    a = _seimbang(p, DASAR, "kalsium", sulfat=SULFAT_NORMAL, fe_oh3=_mg(fe_oh3_mg_l, M_FE), mn2=_mg(0.3, M_MN),
                  **_tss(tss, 1 / 3))
    garam = (kappa - konduktivitas_us_cm(a)) / ((LAMBDA["Na"] + LAMBDA["Cl"]) * 1000)
    assert garam >= 0, "κ target di bawah κ ion tanpa garam"
    return replace(a, garam=garam)


def _aat(p, fe_mg_l, mn_mg_l, tss):
    """Air asam tambang: H₂SO₄ + FeSO₄ + MnSO₄ (sulfat penyeimbang muatan; ASUMSI), Fe sebagai Fe²⁺ terlarut."""
    return _seimbang(p, DASAR, "sulfat", fe2=_mg(fe_mg_l, M_FE), mn2=_mg(mn_mg_l, M_MN), **_tss(tss))


AIR_NORMAL = _normal()
AIR_S1 = _aat(2.57, 32.61, 18.22, 520)          # [T3] SP-34
# S2: AAT separuh ternetralkan kapur. pH 6,5 (ASUMSI, ruling 13 Nov: di dalam L1 6,3–8,7); Fe, Mn, TSS [T2] SP-39;
# sulfat 10 mM (ASUMSI, sama dengan AAT uji tests/test_kimia.py) diimbangi Ca²⁺ dari kapur.
AIR_S2 = _seimbang(6.5, DASAR, "kalsium", sulfat=0.01, fe2=_mg(2.12, M_FE), mn2=_mg(13.95, M_MN), **_tss(112))
AIR_S3 = replace(AIR_NORMAL, **_tss(1067))     # [T1]; ditambah ±1 mg/L Fe(OH)₃ air normal
# S4 "yellow boy" [T17]: pH 7, turbiditas 80 NTU = TSS 120 mg/L (K_NTU 1,5) termasuk Fe(OH)₃. Fe partikulat dari
# regresi [T20] c = 0,092·Turb + 0,031 = 7,39 mg/L (di atas baku mutu Fe 7); sisa TSS sedimen biasa.
FE_S4 = 0.092 * 80 + 0.031
AIR_S4 = _normal(7.0, 120 - _mg(FE_S4, M_FE) * M_FE_OH3 * 1000, fe_oh3_mg_l=FE_S4)

# S11: empat air jar-test kapur (§5.6), RQ2 dosis.
S11 = {
    # [T2] SP-39 dengan keasaman laten disetel (Fe²⁺ 300 mg/L, sulfat 10 mM + FeSO₄, karbonat 1 mM; ASUMSI): komposisi
    # yang mereproduksi kurva CaO lapangan [T2] Tabel 1 (tests/test_kimia.py::test_kurva_kapur_lapangan_t2).
    "s11-a": ("AAT keasaman laten disetel (kurva [T2])", air_dengan_ph(3.0, {"karbonat": 1e-3}, sulfat=0.01 + _mg(300, M_FE), fe2=_mg(300, M_FE),
                                         mn2=_mg(13.95, M_MN), **_tss(112))),
    "s11-b": ("Air larian TSS tinggi pH 6,8", replace(_normal(6.8), **_tss(1067))),        # [T1]; pH 6,8 ASUMSI
    "s11-c": ("AAT Mn tinggi", _aat(3.0, 2.12, 13.95, 112)),                                # [T2] SP-39 terukur
    # = AIR_S4: endapan besi koloid pH 7, Fe partikulat 7,39 mg/L dari kekeruhan 80 NTU [T20]
    "s11-d": ("Air netral berendapan besi (yellow boy)", AIR_S4),
}
# Keterangan per bejana untuk demo (jartest/hasil.catatan): apa yang ditunjukkan kurva, bukan data tambahan.
CATATAN_S11 = {
    "s11-a": "pH 3, keasaman laten tinggi: butuh kapur paling banyak (±0,53 g/L ke pH 8,5).",
    "s11-b": "Kapur TIDAK diperlukan: pH 6,8 sudah di baku mutu; kurva naik tajam karena air tanpa penyangga. "
             "Masalahnya TSS 1.067 mg/L -> diatasi jar-test flokulan + endap.",
    "s11-c": "pH 3 sama dengan A, tetapi kapur jauh lebih sedikit (±0,12 g/L): pH awal tidak menentukan dosis.",
    "s11-d": "Lolos sensor (pH 7, 80 NTU di bawah ambang L1) tetapi Fe 7,39 > 7 mg/L: kapur tidak diperlukan; "
             "hanya kamera (indeks oranye) atau lab Fe yang menangkap.",
}


def _lonjakan(air, lama=LAMA):
    return lambda t: air if MULAI <= t < MULAI + lama else AIR_NORMAL


def _debit(faktor, lama=LAMA):
    return lambda t: faktor if MULAI <= t < MULAI + lama else 1.0


def normal_bervariasi(seed: int, langkah_s=60.0):
    """Air normal dengan variasi alami lambat (ASUMSI, berpusat pada rentang outlet [T1]): pH 7,2 ± 0,3; TSS 50 ± 40
    (10–90 mg/L); κ 800 ± 15 %. Tiap besaran = rerata tiga sinusoid berperiode 1–8 jam dengan fase acak per seed;
    nilai tetap selama `langkah_s` (objek Air sama -> bisa di-cache). Dipakai untuk melatih deteksi anomali dan
    mengukur alarm salah (S9)."""
    rng = random.Random(seed)
    komp = {k: [(rng.uniform(3600, 8 * 3600), rng.uniform(0, 2 * math.pi)) for _ in range(3)] for k in ("ph", "tss", "kappa")}

    def g(k, t):   # -1..1
        return sum(math.sin(2 * math.pi * t / p + f) for p, f in komp[k]) / 3

    @lru_cache(maxsize=4)
    def air(i):
        t = i * langkah_s
        return _normal(7.2 + 0.3 * g("ph", t), 50 + 40 * g("tss", t), 800 * (1 + 0.15 * g("kappa", t)))
    return lambda t: air(int(t // langkah_s))


SKENARIO = {
    "normal": lambda t: AIR_NORMAL,
    "s1": _lonjakan(AIR_S1),
    "s2": _lonjakan(AIR_S2),
    "s3": _lonjakan(AIR_S3),
    "s4": _lonjakan(AIR_S4),
    "s7": _lonjakan(AIR_S1, LAMA_S7),
    **{k: (lambda air: lambda t: air)(air) for k, (_, air) in S11.items()},
}
# Pengali Konfigurasi.debit_m3_hari per skenario (§5.6); 1 di luar kejadian hujan.
FAKTOR_DEBIT = {k: _debit(1.0) for k in SKENARIO} | {"s3": _debit(DEBIT_HUJAN), "s7": _debit(DEBIT_HUJAN, LAMA_S7)}

# Skenario demo live (sim_mqtt --kontrol + node_mqtt): sumber air dari SKENARIO + gangguan pada node virtual.
# Kunci gangguan = nama sensor di sensor_default (atribut SensorOrde1 yang diubah sejak t_gangguan, s simulasi);
# putus_s = node diam N detik jam dinding (S8). rekam = (kecepatan, durasi rekam s jam dinding, selang s) untuk
# scripts/rekam-demo.py. Nilai gangguan tetap dari versi lama (§5.6 "tetap"). Narasi: src/scene3d/src/skenario.js.
# S11 bukan entri DEMO: tiga lokasi sendiri (sim_mqtt --skenario s11, rekam-demo "s11").
DEMO = {
    "normal": {"air": "normal"},
    "s1": {"air": "s1", "rekam": (60, 480, 1.5)},   # siklus batch penuh sampai lepas (±6,7 jam simulasi)
    "s2": {"air": "s2", "rekam": (60, 480, 1.5)},
    "s3": {"air": "s3", "rekam": (30, 360, 1.5)},   # > TAHAN_KAMERA_S 300 s jam dinding (edge keputusan.py)
    "s4": {"air": "s4", "rekam": (30, 360, 1.5)},
    "s5": {"air": "normal", "ph": {"drift_per_jam": 1.0}, "rekam": (60, 60, 0.5)},
    "s5b": {"air": "normal", "ph": {"drift_per_jam": -0.5}},
    "s6": {"air": "s1", "turbiditas": {"faktor_fouling": 10.0}, "rekam": (30, 40, 0.5)},
    "s7": {"air": "s7", "rekam": (60, 780, 2.0)},   # luapan KP4 + tahan kamera 300 s jam dinding setelah kejadian; 780 s agar
    # awal fase lepas ikut terekam (pelepasan dibatasi q_lepas_m3_jam ±208 m³/jam sejak 18 Nov 2026)
    "s8": {"air": "normal", "putus_s": 20.0, "t_gangguan": 180.0, "rekam": (20, 45, 0.5)},
}
