"""Warna tampak air (hex sRGB) untuk render scene 3D dan citra latih CV (spesifikasi pivot §5.11).

Campuran linear komponen sRGB (tanpa linearisasi gamma) tiga warna dasar, semuanya ASUMSI (dipilih untuk tampilan,
bukan diukur): air jernih kehijauan, coklat sedimen (bobot TSS/1.000 mg/L, jenuh pada 1.000), dan oranye Fe(OH)₃
"yellow boy" [T17] (bobot Fe partikulat/20 mg Fe/L, jenuh pada 20). Bila jumlah bobot > 1, air jernih hilang dan
coklat:oranye dinormalkan. Ini warna untuk TAMPILAN, bukan nilai ukur.
"""
from .kimia import Air

JERNIH, COKLAT, ORANYE = "#3a7d6e", "#8a6a3a", "#d9822b"   # ASUMSI
TSS_JENUH_MG_L, FE_JENUH_MG_L = 1000.0, 20.0                # ASUMSI
M_FE = 55.845


def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def srgb(air: Air) -> str:
    b = min(1.0, air.tss_mg_l / TSS_JENUH_MG_L)
    o = min(1.0, air.fe_oh3 * M_FE * 1000 / FE_JENUH_MG_L)
    w = (max(0.0, 1 - b - o), b, o)
    warna = [_rgb(h) for h in (JERNIH, COKLAT, ORANYE)]
    return "#" + "".join(f"{round(sum(wi * c[k] for wi, c in zip(w, warna)) / sum(w)):02x}" for k in range(3))
