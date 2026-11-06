"""Sumber air dari IPAL per skenario (proposal §6.1). Semua komposisi = ASUMSI, bukan data pabrik."""
from .kimia import air_dengan_ph

DASAR = {"karbonat": 0.002}  # alkalinitas karbonat 2 mmol/L (asumsi)
AIR_NORMAL = air_dengan_ph(7.5, DASAR)
MULAI, LAMA = 120.0, 600.0   # lonjakan mulai t = 120 s selama 10 menit (S1: "mis. pH 2, 10 menit")

# S1: lonjakan asam kuat ke pH 2
AIR_S1 = air_dengan_ph(2.0, DASAR)
# S2: asam lemah ber-penyangga, pH awal sama (2): fosfat 50 mmol/L (asumsi) + asam kuat
AIR_S2 = air_dengan_ph(2.0, {**DASAR, "fosfat": 0.05})


def _lonjakan(air):
    return lambda t: air if MULAI <= t < MULAI + LAMA else AIR_NORMAL


SKENARIO = {
    "normal": lambda t: AIR_NORMAL,
    "s1": _lonjakan(AIR_S1),
    "s2": _lonjakan(AIR_S2),
}
