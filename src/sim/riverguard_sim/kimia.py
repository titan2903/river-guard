"""pH dari kesetimbangan muatan: asam/basa kuat + asam lemah penyangga (proposal §4.7).

Air dinyatakan sebagai `Air`: `kuat` = kation kuat − anion kuat (mol/L ekuivalen; mis. Na⁺ − Cl⁻),
`penyangga` = {nama: konsentrasi total mol/L}. Keduanya kekal saat dicampur (linear terhadap volume),
sedangkan pH tidak; karena itu pH selalu dihitung ulang dari komposisi.

Asumsi: 25 °C, larutan encer (aktivitas = konsentrasi), tanpa pertukaran CO₂ dengan udara.
"""
from dataclasses import dataclass, field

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


def air_dengan_ph(target_ph: float, penyangga: dict | None = None, suhu: float = 28.0) -> Air:
    penyangga = dict(penyangga or {})
    return Air(kuat_untuk_ph(target_ph, penyangga), penyangga, suhu)


def campur(bagian: list[tuple[float, Air]]) -> Air:
    """Campur beberapa air (volume, Air) secara sempurna."""
    v = sum(vol for vol, _ in bagian)
    assert v > 0, "volume campuran nol"
    kuat = sum(vol * a.kuat for vol, a in bagian) / v
    names = {n for _, a in bagian for n in a.penyangga}
    peny = {n: sum(vol * a.penyangga.get(n, 0.0) for vol, a in bagian) / v for n in names}
    suhu = sum(vol * a.suhu for vol, a in bagian) / v
    return Air(kuat, peny, suhu)


def tambah_kuat(air: Air, mol_per_l: float) -> Air:
    """Tambah basa kuat (+) atau asam kuat (−), mol/L terhadap volume air; perubahan volume diabaikan."""
    return Air(air.kuat + mol_per_l, air.penyangga, air.suhu)
