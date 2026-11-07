"""pH dari kesetimbangan muatan: asam/basa kuat + asam lemah penyangga (proposal §4.7).

Air dinyatakan sebagai `Air`: `kuat` = kation kuat − anion kuat (mol/L ekuivalen; mis. Na⁺ − Cl⁻),
`penyangga` = {nama: konsentrasi total mol/L}. Keduanya kekal saat dicampur (linear terhadap volume),
sedangkan pH tidak; karena itu pH selalu dihitung ulang dari komposisi.

`garam` = pasangan ion kuat "penonton" (mol/L NaCl-ekuivalen), sehingga kation kuat (Na⁺) = garam + maks(kuat, 0)
dan anion kuat (Cl⁻) = garam + maks(−kuat, 0). Garam yang terbentuk saat asam dinetralkan basa (atau saat air asam
dan basa bercampur) tercatat di sini; pH tidak terpengaruh, konduktivitas ya.

Asumsi: 25 °C, larutan encer (aktivitas = konsentrasi), tanpa pertukaran CO₂ dengan udara.

Turbiditas, COD, TSS, dan konsentrasi zat warna (µmol/L) dibawa sebagai besaran kekal yang bercampur linear
(pengenceran). Warna Pt-Co dihitung dari spektrum zat warna (spektral.py); warna tampilan scene 3D juga (tampilan.py).
`busa` = tutupan busa permukaan 0–1 (representasi untuk kamera virtual; bercampur linear, ASUMSI).
"""
from dataclasses import dataclass, field, replace

KW = 1e-14
# pKa pada 25 °C (nilai buku teks; mis. CRC Handbook of Chemistry and Physics)
PKA = {
    "fosfat": (2.15, 7.20, 12.35),
    "karbonat": (6.35, 10.33),
    "asetat": (4.76,),
    "format": (3.75,),   # asam format (HCOOH); dipakai sebagai penyangga uji di luar data latih ML dosis
}


@dataclass(frozen=True)
class Air:
    kuat: float = 0.0
    penyangga: dict = field(default_factory=dict)
    suhu: float = 28.0  # °C; hanya dibawa (pH dihitung pada 25 °C)
    turbiditas_ntu: float = 0.0
    zat_warna: dict = field(default_factory=dict)   # µmol/L, kunci = nama di data/epsilon_zat_warna.csv
    cod_mg_l: float = 0.0
    tss_mg_l: float = 0.0
    garam: float = 0.0   # mol/L, lihat docstring modul
    busa: float = 0.0


def _ion_kuat(air: Air) -> tuple[float, float]:
    """(Na⁺, Cl⁻) mol/L."""
    return air.garam + max(air.kuat, 0.0), air.garam + max(-air.kuat, 0.0)


def _dari_ion(na: float, cl: float) -> dict:
    return {"kuat": na - cl, "garam": min(na, cl)}


def _fraksi(h, pkas):
    """Fraksi spesies H_nA, H_(n-1)A⁻, ..., A^n⁻ asam poliprotik pada [H⁺] = h."""
    terms = [1.0]
    for p in pkas:
        terms.append(terms[-1] * 10 ** -p / h)
    total = sum(terms)
    return [t / total for t in terms]


def _muatan_rata2(h, pkas):
    """Muatan negatif rata-rata per molekul asam poliprotik pada [H⁺] = h."""
    return sum(i * f for i, f in enumerate(_fraksi(h, pkas)))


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


def campur(bagian: list[tuple[float, Air]]) -> Air:
    """Campur beberapa air (volume, Air) secara sempurna."""
    v = sum(vol for vol, _ in bagian)
    assert v > 0, "volume campuran nol"
    na, cl = (sum(vol * _ion_kuat(a)[i] for vol, a in bagian) / v for i in (0, 1))
    names = {n for _, a in bagian for n in a.penyangga}
    peny = {n: sum(vol * a.penyangga.get(n, 0.0) for vol, a in bagian) / v for n in names}
    rata = lambda f: sum(vol * getattr(a, f) for vol, a in bagian) / v
    dyes = {n for _, a in bagian for n in a.zat_warna}
    zw = {n: sum(vol * a.zat_warna.get(n, 0.0) for vol, a in bagian) / v for n in dyes}
    return Air(penyangga=peny, suhu=rata("suhu"), turbiditas_ntu=rata("turbiditas_ntu"), zat_warna=zw,
               cod_mg_l=rata("cod_mg_l"), tss_mg_l=rata("tss_mg_l"), busa=rata("busa"), **_dari_ion(na, cl))


def tambah_kuat(air: Air, mol_per_l: float) -> Air:
    """Tambah basa kuat NaOH (+) atau asam kuat HCl (−), mol/L terhadap volume air; perubahan volume diabaikan."""
    na, cl = _ion_kuat(air)
    return replace(air, **_dari_ion(na + max(mol_per_l, 0.0), cl + max(-mol_per_l, 0.0)))


# Konduktivitas molar batas Λ⁰ (S cm²/mol, 25 °C) per spesies, dari aqion "Table of Diffusion Coefficients"
# (https://www.aqion.de/site/diffusion-coefficients; nilai dari phreeqc.dat dan CRC Handbook, Vanýsek 1992); lihat data/SUMBER.md.
# Penyangga: urutan sama dengan _fraksi (H_nA netral = 0).
LAMBDA = {"H": 349.6, "OH": 197.9, "Na": 50.0, "Cl": 76.2}
LAMBDA_PENYANGGA = {
    "fosfat": (0.0, 31.8, 103.6, 206.8),    # H3PO4, H2PO4⁻, HPO4²⁻, PO4³⁻
    "karbonat": (0.0, 44.3, 143.5),         # H2CO3*, HCO3⁻, CO3²⁻
    "asetat": (0.0, 40.9),                  # CH3COOH, CH3COO⁻
    "format": (0.0, 54.6),                  # HCOOH, HCOO⁻ (aqion, nilai dari CRC Vanýsek)
}


def konduktivitas_us_cm(air: Air) -> float:
    """κ = Σ Λ⁰_i · c_i (hukum Kohlrausch, pengenceran tak hingga) dalam µS/cm pada 25 °C.
    ASUMSI: tanpa koreksi kekuatan ion (melebih-lebihkan κ pada larutan pekat, mis. > ±10 mmol/L); kation kuat = Na⁺,
    anion kuat = Cl⁻; Al dari PAC dianggap mengendap; zat warna (µmol/L) diabaikan."""
    h = 10 ** -ph(air)
    na, cl = _ion_kuat(air)
    s = LAMBDA["H"] * h + LAMBDA["OH"] * KW / h + LAMBDA["Na"] * na + LAMBDA["Cl"] * cl
    for n, c in air.penyangga.items():
        s += c * sum(l * f for l, f in zip(LAMBDA_PENYANGGA[n], _fraksi(h, PKA[n])))
    return s * 1000   # (mol/L)(S cm²/mol) = 1e-3 S/cm = 1000 µS/cm


def kurva_titrasi(air: Air, maks_mmol_l=5.0, langkah=0.25):
    """Jar-test virtual: pH setelah ditambah asam kuat 0..maks mmol/L. Sementara tanpa galat sampel (minggu 4)."""
    n = round(maks_mmol_l / langkah)
    return [[round(i * langkah, 3), round(ph(tambah_kuat(air, -i * langkah * 1e-3)), 3)] for i in range(n + 1)]
