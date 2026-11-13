"""pH dari kesetimbangan muatan untuk air asam tambang (AAT) batubara yang dinetralkan kapur (proposal §4.7).

Air dinyatakan sebagai `Air`: `kuat` = kation kuat − anion kuat (mol/L ekuivalen), termasuk Ca²⁺, Fe²⁺, Fe³⁺, Mn²⁺,
dan SO₄²⁻ (H₂SO₄ dihitung terdisosiasi penuh, −2 per mol; protonasi HSO₄⁻ dikoreksi di kesetimbangan muatan dengan
pKa 1,99). `penyangga` = {nama: konsentrasi total mol/L} asam lemah. Semua besaran kekal saat dicampur (linear terhadap
volume), sedangkan pH tidak; karena itu pH selalu dihitung ulang dari komposisi.

Ion yang dicatat eksplisit (`sulfat`, `kalsium`, `fe2`, `fe3`, `mn2`) hanya dipakai untuk konduktivitas dan reaksi;
sisa `kuat` di luar ion itu dianggap Na⁺ (positif) atau Cl⁻ (negatif). `garam` = pasangan Na⁺Cl⁻ "penonton" (mol/L),
sehingga Na⁺ = garam + maks(sisa, 0) dan Cl⁻ = garam + maks(−sisa, 0).

Reaksi (`oksidasi`): Fe²⁺ → Fe³⁺ dengan laju Stumm & Lee [T15] + suku pH rendah PHREEQC Ex. 9 [T16]; Fe³⁺ di atas
pH 3,5 mengendap sebagai Fe(OH)₃ dan melepas 3 H⁺ [T17]; Mn²⁺ tersisih mengikuti Balintova 2011 [T17].

Asumsi: 25 °C, larutan encer (aktivitas = konsentrasi), tanpa pertukaran CO₂ dengan udara, tanpa pengendapan gipsum
(CaSO₄) dan Fe(OH)₂ (ASUMSI). Fe(OH)₃ dan endapan Mn hanya mengendap, tidak larut kembali bila pH turun (kurva [T17]
adalah kurva pengendapan titrasi, bukan kesetimbangan pelarutan; ASUMSI).

TSS dibawa dalam dua kelas (`tss_kasar_mg_l`, `tss_halus_mg_l`) ditambah massa Fe(OH)₃ partikulat.

Uji regresi [T2] Tabel 1 (`test_kurva_kapur_lapangan_t2`): AAT pH 3,0 dengan Mn²⁺ 13,95 mg/L ([T2] Tabel 2), Fe²⁺
300 mg/L, sulfat 10 mM + 5,37 mM (FeSO₄), karbonat 1 mM (ASUMSI, disetel pembangun). Setelah CaO 0,30 g/L (= 0,396 g/L
Ca(OH)₂) dan aerasi 30 menit model memberi pH 6,30 (lapangan 6,32). Dengan Fe terukur SP-39 (2,12 mg/L) model memberi
pH ≈ 11,9: air lapangan membawa ±10 meq/L keasaman laten yang tidak tercatat di Tabel 2. Titik antara kurva [T2]
(0,10–0,25 g/L: pH 3,35–5,01) tidak direproduksi; model berada di plato kinetik oksidasi Fe²⁺ pH ≈ 6,0–6,2.
"""
import csv
import math
from dataclasses import dataclass, field, fields, replace
from pathlib import Path

KW = 1e-14
# pKa pada 25 °C (nilai buku teks; mis. CRC Handbook of Chemistry and Physics)
PKA = {
    "fosfat": (2.15, 7.20, 12.35),
    "karbonat": (6.35, 10.33),
    "asetat": (4.76,),
    "format": (3.75,),   # asam format (HCOOH); dipakai sebagai penyangga uji di luar data latih ML dosis
    "sulfat": (1.99,),   # HSO₄⁻ ⇌ H⁺ + SO₄²⁻
}
M_FE_OH3 = 106.87    # g/mol
M_CA_OH2 = 74.09     # g/mol
K_NTU = 1.5          # mg/L TSS per NTU (ASUMSI)
K1 = 1.5e13 / 60     # L² mol⁻² atm⁻¹ s⁻¹ pada 20,5 °C [T15]; dipakai pada 25 °C (ASUMSI)
K0 = 2.91e-9         # s⁻¹, suku tak bergantung pH [T16] (semi-terverifikasi)
PH_FE_OH3 = 3.5      # Fe(OH)₃ mulai mengendap [T17]


@dataclass(frozen=True)
class Air:
    kuat: float = 0.0
    penyangga: dict = field(default_factory=dict)
    garam: float = 0.0   # mol/L, lihat docstring modul
    sulfat: float = 0.0  # mol/L total (SO₄²⁻ + HSO₄⁻)
    kalsium: float = 0.0
    fe2: float = 0.0     # mol/L terlarut
    fe3: float = 0.0
    mn2: float = 0.0
    fe_oh3: float = 0.0  # mol/L partikulat
    mn_endap: float = 0.0  # mol/L Mn partikulat; agar penyisihan Mn setimbang terhadap Mn total, tidak berlipat
    tss_kasar_mg_l: float = 0.0
    tss_halus_mg_l: float = 0.0

    @property
    def tss_mg_l(self) -> float:
        return self.tss_kasar_mg_l + self.tss_halus_mg_l + self.fe_oh3 * M_FE_OH3 * 1000

    @property
    def turbiditas_ntu(self) -> float:
        return self.tss_mg_l / K_NTU


def _muatan_ion(air: Air) -> float:
    """Muatan ion yang dicatat eksplisit (mol/L ekuivalen) di dalam `kuat`."""
    return 2 * (air.kalsium + air.fe2 + air.mn2 - air.sulfat) + 3 * air.fe3


def _ion_kuat(air: Air) -> tuple[float, float]:
    """(Na⁺, Cl⁻) mol/L."""
    sisa = air.kuat - _muatan_ion(air)
    return air.garam + max(sisa, 0.0), air.garam + max(-sisa, 0.0)


def _dari_ion(na: float, cl: float, muatan_ion: float) -> dict:
    return {"kuat": na - cl + muatan_ion, "garam": min(na, cl)}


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


def _selisih(ph, kuat, penyangga, sulfat=0.0):
    """Anion − kation pada pH tertentu; nol pada pH kesetimbangan, naik monoton terhadap pH."""
    h = 10 ** -ph
    anion = KW / h + sum(c * _muatan_rata2(h, PKA[n]) for n, c in penyangga.items())
    anion += sulfat * (_muatan_rata2(h, PKA["sulfat"]) - 1)   # `kuat` sudah menghitung −2 per SO₄; koreksi HSO₄⁻
    return anion - h - kuat


def ph(air: Air) -> float:
    lo, hi = -1.0, 15.0
    for _ in range(60):  # bisection; presisi < 1e-15 unit pH
        mid = (lo + hi) / 2
        if _selisih(mid, air.kuat, air.penyangga, air.sulfat) > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def kuat_untuk_ph(target_ph: float, penyangga: dict, sulfat: float = 0.0) -> float:
    """Nilai `kuat` yang membuat air dengan penyangga (dan sulfat) ini ber-pH target (bentuk tertutup)."""
    return _selisih(target_ph, 0.0, penyangga, sulfat)


def air_dengan_ph(target_ph: float, penyangga: dict | None = None, **lain) -> Air:
    penyangga = dict(penyangga or {})
    return Air(kuat_untuk_ph(target_ph, penyangga, lain.get("sulfat", 0.0)), penyangga, **lain)


def campur(bagian: list[tuple[float, Air]]) -> Air:
    """Campur beberapa air (volume, Air) secara sempurna; semua besaran bercampur linear terhadap volume."""
    v = sum(vol for vol, _ in bagian)
    assert v > 0, "volume campuran nol"

    def rata(f):
        return sum(vol * f(a) for vol, a in bagian) / v
    na, cl = rata(lambda a: _ion_kuat(a)[0]), rata(lambda a: _ion_kuat(a)[1])
    names = {n for _, a in bagian for n in a.penyangga}
    peny = {n: rata(lambda a: a.penyangga.get(n, 0.0)) for n in names}
    lain = {f.name: rata(lambda a: getattr(a, f.name)) for f in fields(Air) if f.name not in ("kuat", "penyangga", "garam")}
    return Air(penyangga=peny, **lain, **_dari_ion(na, cl, rata(_muatan_ion)))


def tambah_kuat(air: Air, mol_per_l: float) -> Air:
    """Tambah basa kuat NaOH (+) atau asam kuat HCl (−), mol/L terhadap volume air; perubahan volume diabaikan."""
    na, cl = _ion_kuat(air)
    return replace(air, **_dari_ion(na + max(mol_per_l, 0.0), cl + max(-mol_per_l, 0.0), _muatan_ion(air)))


def tambah_kapur(air: Air, g_per_l: float) -> Air:
    """Tambah kapur padam Ca(OH)₂ (g/L, larut sempurna; ASUMSI): +2 ekuivalen basa kuat dan +1 Ca²⁺ per mol [T7]."""
    mol = g_per_l / M_CA_OH2
    return replace(air, kuat=air.kuat + 2 * mol, kalsium=air.kalsium + mol)


def tambah_asam(air: Air, mol_h2so4_per_l: float) -> Air:
    """Tambah H₂SO₄ (mol/L): −2 ekuivalen dan +1 SO₄ per mol."""
    return replace(air, kuat=air.kuat - 2 * mol_h2so4_per_l, sulfat=air.sulfat + mol_h2so4_per_l)


with open(Path(__file__).parent / "data" / "T17_Fig1_Mn_vs_pH.csv") as _f:
    _MN = [(float(r["ph"]), float(r["fraksi_mn_tersisih"])) for r in csv.DictReader(x for x in _f if not x.startswith("#"))]


def fraksi_mn(p: float) -> float:
    """Fraksi Mn total yang tersisih pada pH p, interpolasi linear titik Balintova 2011 [T17]; 0 di bawah titik pertama."""
    if p <= _MN[0][0]:
        return 0.0
    for (x0, y0), (x1, y1) in zip(_MN, _MN[1:]):
        if p <= x1:
            return y0 + (y1 - y0) * (p - x0) / (x1 - x0)
    return _MN[-1][1]


def _setimbang_fe3(air: Air) -> Air:
    """Fe³⁺ + 3H₂O → Fe(OH)₃ + 3H⁺ di ambang pH 3,5 [T17]: endapkan secukupnya agar pH tidak turun di bawah 3,5;
    di atas ambang seluruh Fe³⁺ mengendap. Tanpa pelarutan kembali (ASUMSI, lihat docstring modul)."""
    kuat_35 = kuat_untuk_ph(PH_FE_OH3, air.penyangga, air.sulfat)
    x = min(air.fe3, max(0.0, (air.kuat - kuat_35) / 3))
    if x == 0:
        return air
    return replace(air, fe3=air.fe3 - x, fe_oh3=air.fe_oh3 + x, kuat=air.kuat - 3 * x)


def _setimbang_mn(air: Air) -> Air:
    """Mn terendap = maks(yang sudah terendap, fraksi_mn(pH)·Mn total), jadi hanya mengendap dan idempoten; penyisihan Mn²⁺ melepas 2 H⁺ per mol (Mn(OH)₂/MnO₂), sehingga pH
    dicari bersama secara bisection (fungsi pH(p) − p turun monoton)."""
    total = air.mn2 + air.mn_endap
    if total == 0:
        return air

    def dengan(p):
        e = max(air.mn_endap, fraksi_mn(p) * total)
        return replace(air, mn2=total - e, mn_endap=e, kuat=air.kuat - 2 * (e - air.mn_endap))

    lo, hi = -1.0, 15.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if ph(dengan(mid)) > mid:
            lo = mid
        else:
            hi = mid
    return dengan((lo + hi) / 2)


def oksidasi(air: Air, dt_s: float, p_o2: float = 0.21) -> Air:
    """Aerasi selama dt_s detik: −d[Fe²⁺]/dt = (K0 + K1·[OH⁻]²·pO₂)·[Fe²⁺] [T15][T16], lalu Fe³⁺ → Fe(OH)₃ dan
    penyisihan Mn. Fe²⁺ → Fe³⁺ menambah `kuat` +1 per mol (O₂ + 4H⁺ + 4e⁻ → 2H₂O), hidrolisis −3: neto 2 H⁺ per Fe.
    Langkah ≤ 60 s dan dibelah dua bila pH berubah > 0,1 per langkah, karena laju bergantung kuat pada pH."""
    air = _setimbang_fe3(air)
    t, h = 0.0, 60.0
    while air.fe2 > 0 and t < dt_s:
        h = min(h, dt_s - t)
        p0 = ph(air)
        d = -air.fe2 * math.expm1(-(K0 + K1 * (KW / 10 ** -p0) ** 2 * p_o2) * h)
        baru = _setimbang_fe3(replace(air, fe2=air.fe2 - d, fe3=air.fe3 + d, kuat=air.kuat + d))
        if abs(ph(baru) - p0) > 0.1 and h > 1e-12:
            h /= 2
            continue
        air, t, h = baru, t + h, min(2 * h, 60.0)
    return _setimbang_mn(air)


# Konduktivitas molar batas Λ⁰ (S cm²/mol, 25 °C) per spesies, dari aqion "Table of Diffusion Coefficients"
# (https://www.aqion.de/site/diffusion-coefficients; nilai dari phreeqc.dat dan CRC Handbook, Vanýsek 1992); lihat data/SUMBER.md.
# Penyangga: urutan sama dengan _fraksi (H_nA netral = 0).
LAMBDA = {"H": 349.6, "OH": 197.9, "Na": 50.0, "Cl": 76.2}
# Ion divalen: λ° per ekuivalen (S cm² eq⁻¹, CRC); Λ⁰ molar = 2·λ°
LAMBDA.update({"Ca": 59.5, "SO4": 80.0, "Fe2": 54.0, "Mn2": 53.5})
LAMBDA_PENYANGGA = {
    "fosfat": (0.0, 31.8, 103.6, 206.8),    # H3PO4, H2PO4⁻, HPO4²⁻, PO4³⁻
    "karbonat": (0.0, 44.3, 143.5),         # H2CO3*, HCO3⁻, CO3²⁻
    "asetat": (0.0, 40.9),                  # CH3COOH, CH3COO⁻
    "format": (0.0, 54.6),                  # HCOOH, HCOO⁻ (aqion, nilai dari CRC Vanýsek)
}


def konduktivitas_us_cm(air: Air) -> float:
    """κ = Σ Λ⁰_i · c_i (hukum Kohlrausch, pengenceran tak hingga) dalam µS/cm pada 25 °C.
    ASUMSI: tanpa koreksi kekuatan ion (melebih-lebihkan κ pada larutan pekat, mis. > ±10 mmol/L); sisa `kuat` di luar
    ion eksplisit = Na⁺/Cl⁻; HSO₄⁻ dan Fe³⁺ terlarut diabaikan (tidak ada Λ⁰ di tabel); partikulat tidak menghantar."""
    h = 10 ** -ph(air)
    na, cl = _ion_kuat(air)
    s = LAMBDA["H"] * h + LAMBDA["OH"] * KW / h + LAMBDA["Na"] * na + LAMBDA["Cl"] * cl
    s += 2 * (LAMBDA["Ca"] * air.kalsium + LAMBDA["Fe2"] * air.fe2 + LAMBDA["Mn2"] * air.mn2)
    s += 2 * LAMBDA["SO4"] * air.sulfat * _fraksi(h, PKA["sulfat"])[1]
    for n, c in air.penyangga.items():
        s += c * sum(lam * f for lam, f in zip(LAMBDA_PENYANGGA[n], _fraksi(h, PKA[n])))
    return s * 1000   # (mol/L)(S cm²/mol) = 1e-3 S/cm = 1000 µS/cm


def kurva_titrasi(air: Air, maks_mmol_l=5.0, langkah=0.25):
    """Jar-test virtual: pH setelah ditambah asam kuat 0..maks mmol/L. Sementara tanpa galat sampel (minggu 4)."""
    n = round(maks_mmol_l / langkah)
    return [[round(i * langkah, 3), round(ph(tambah_kuat(air, -i * langkah * 1e-3)), 3)] for i in range(n + 1)]
