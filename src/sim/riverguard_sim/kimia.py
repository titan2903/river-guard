"""pH dari kesetimbangan muatan: asam/basa kuat + asam lemah penyangga (proposal §4.7).

Air dinyatakan sebagai `Air`: `kuat` = kation kuat − anion kuat (mol/L ekuivalen; mis. Na⁺ − Cl⁻),
`penyangga` = {nama: konsentrasi total mol/L}. Keduanya kekal saat dicampur (linear terhadap volume),
sedangkan pH tidak; karena itu pH selalu dihitung ulang dari komposisi.

Asumsi: 25 °C, larutan encer (aktivitas = konsentrasi), tanpa pertukaran CO₂ dengan udara.

Turbiditas, COD, TSS, dan konsentrasi zat warna (µmol/L) dibawa sebagai besaran kekal yang bercampur linear
(pengenceran). Warna Pt-Co dihitung dari spektrum zat warna (spektral.py). `tampak` hanya warna tampilan scene 3D.
"""
from dataclasses import dataclass, field, replace

KW = 1e-14
# pKa pada 25 °C (nilai buku teks; mis. CRC Handbook of Chemistry and Physics)
PKA = {
    "fosfat": (2.15, 7.20, 12.35),
    "karbonat": (6.35, 10.33),
    "asetat": (4.76,),
}


@dataclass(frozen=True)
class Air:
    kuat: float = 0.0
    penyangga: dict = field(default_factory=dict)
    suhu: float = 28.0  # °C; hanya dibawa (pH dihitung pada 25 °C)
    turbiditas_ntu: float = 0.0
    zat_warna: dict = field(default_factory=dict)   # µmol/L, kunci = nama di data/epsilon_zat_warna.csv
    tampak: str = "#8f8a6a"
    cod_mg_l: float = 0.0
    tss_mg_l: float = 0.0


def _muatan_rata2(h, pkas):
    """Muatan negatif rata-rata per molekul asam poliprotik pada [H⁺] = h."""
    ka = [10 ** -p for p in pkas]
    terms = [1.0]  # H_nA, H_(n-1)A⁻, ...
    for k in ka:
        terms.append(terms[-1] * k / h)
    total = sum(terms)
    return sum(i * t for i, t in enumerate(terms)) / total


def _selisih(ph, kuat, penyangga):
    """Anion − kation pada pH tertentu; nol pada pH kesetimbangan, naik monoton terhadap pH."""
    h = 10 ** -ph
    anion = KW / h + sum(c * _muatan_rata2(h, PKA[n]) for n, c in penyangga.items())
    return anion - h - kuat


def ph(air: Air) -> float:
    lo, hi = -1.0, 15.0
    for _ in range(60):  # bisection; presisi < 1e-15 unit pH
        mid = (lo + hi) / 2
        if _selisih(mid, air.kuat, air.penyangga) > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def kuat_untuk_ph(target_ph: float, penyangga: dict) -> float:
    """Nilai `kuat` yang membuat air dengan penyangga ini ber-pH target (bentuk tertutup)."""
    return _selisih(target_ph, 0.0, penyangga)


def air_dengan_ph(target_ph: float, penyangga: dict | None = None, **lain) -> Air:
    penyangga = dict(penyangga or {})
    return Air(kuat_untuk_ph(target_ph, penyangga), penyangga, **lain)


def _rata_hex(bagian):
    v = sum(vol for vol, _ in bagian)
    rgb = [sum(vol * int(a.tampak[1 + 2 * i:3 + 2 * i], 16) for vol, a in bagian) / v for i in range(3)]
    return "#" + "".join(f"{round(x):02x}" for x in rgb)


def campur(bagian: list[tuple[float, Air]]) -> Air:
    """Campur beberapa air (volume, Air) secara sempurna."""
    v = sum(vol for vol, _ in bagian)
    assert v > 0, "volume campuran nol"
    kuat = sum(vol * a.kuat for vol, a in bagian) / v
    names = {n for _, a in bagian for n in a.penyangga}
    peny = {n: sum(vol * a.penyangga.get(n, 0.0) for vol, a in bagian) / v for n in names}
    rata = lambda f: sum(vol * getattr(a, f) for vol, a in bagian) / v
    dyes = {n for _, a in bagian for n in a.zat_warna}
    zw = {n: sum(vol * a.zat_warna.get(n, 0.0) for vol, a in bagian) / v for n in dyes}
    return Air(kuat, peny, rata("suhu"), rata("turbiditas_ntu"), zw, _rata_hex(bagian),
               rata("cod_mg_l"), rata("tss_mg_l"))


def tambah_kuat(air: Air, mol_per_l: float) -> Air:
    """Tambah basa kuat (+) atau asam kuat (−), mol/L terhadap volume air; perubahan volume diabaikan."""
    return replace(air, kuat=air.kuat + mol_per_l)


def kurva_titrasi(air: Air, maks_mmol_l=5.0, langkah=0.25):
    """Jar-test virtual: pH setelah ditambah asam kuat 0..maks mmol/L. Sementara tanpa galat sampel (minggu 4)."""
    n = round(maks_mmol_l / langkah)
    return [[round(i * langkah, 3), round(ph(tambah_kuat(air, -i * langkah * 1e-3)), 3)] for i in range(n + 1)]
