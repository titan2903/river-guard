"""Sumber air dari IPAL per skenario (proposal §6.1). Semua komposisi = ASUMSI, bukan data pabrik.
Zat warna (µmol/L) dipilih untuk mewakili corak berbeda [R22], bukan zat warna pabrik tertentu."""
from .kimia import air_dengan_ph

DASAR = {"karbonat": 0.002}  # alkalinitas karbonat 2 mmol/L (asumsi)
# COD/TSS air normal keluaran IPAL (asumsi, di bawah 0,8 × baku mutu kelas > 1.000 m³/hari: 92 dan 24 mg/L)
UMUM = dict(turbiditas_ntu=20, zat_warna={"MO": 0.8}, cod_mg_l=70, tss_mg_l=18)   # MO 0,8 µM ≈ 80 Pt-Co (kuning–jingga)
AIR_NORMAL = air_dengan_ph(7.5, DASAR, **UMUM)
MULAI, LAMA = 120.0, 600.0   # lonjakan mulai t = 120 s selama 10 menit (S1: "mis. pH 2, 10 menit")

# S1: lonjakan asam kuat ke pH 2
AIR_S1 = air_dengan_ph(2.0, DASAR, **UMUM, tampak="#c9b24a")
# S2: asam lemah ber-penyangga, pH awal sama (2): fosfat 50 mmol/L (asumsi) + asam kuat
AIR_S2 = air_dengan_ph(2.0, {**DASAR, "fosfat": 0.05}, **UMUM, tampak="#c9b24a")

# S11: tiga air pembanding (§6.1). Konsentrasi, turbiditas, dan warna = asumsi.
S11 = {
    "s11-a": ("Air ber-penyangga pH netral", air_dengan_ph(7.0, {"fosfat": 0.010}, turbiditas_ntu=2, zat_warna={"MO": 0.05}, cod_mg_l=5, tss_mg_l=2, tampak="#a9cfdc")),
    "s11-b": ("Air bersih", air_dengan_ph(7.0, {}, turbiditas_ntu=1, zat_warna={"MO": 0.05}, cod_mg_l=2, tss_mg_l=1, tampak="#b9dbe6")),
    "s11-c": ("Air pH mendekati netral + surfaktan + zat warna",
              air_dengan_ph(7.4, {"fosfat": 0.001}, turbiditas_ntu=45, zat_warna={"RB5": 9.0, "MB": 1.0}, cod_mg_l=180, tss_mg_l=40, tampak="#5b3a7a")),
}


def _lonjakan(air, lama=LAMA):
    return lambda t: air if MULAI <= t < MULAI + lama else AIR_NORMAL


# S7: kejadian lebih lama dari kapasitas tangki: asam kuat 4 jam pada 1.200 m³/hari = 200 m³ > 150 m³ (asumsi)
LAMA_S7 = 4 * 3600.0


SKENARIO = {
    "normal": lambda t: AIR_NORMAL,
    "s1": _lonjakan(AIR_S1),
    "s2": _lonjakan(AIR_S2),
    "s7": _lonjakan(AIR_S1, LAMA_S7),
    **{k: (lambda air: lambda t: air)(air) for k, (_, air) in S11.items()},
}
