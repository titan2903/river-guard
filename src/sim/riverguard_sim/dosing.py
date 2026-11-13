"""Netralisasi kapur di tangki karantina KP4: jar-test + feedforward + umpan balik vs baseline PID (spek pivot §5.8, RQ2).

Model tangki (ASUMSI, semua dapat disetel):
- pompa kapur Ca(OH)₂ dan asam H₂SO₄ encer dengan laju maksimum R_MAKS g/L per menit ekuivalen kapur terhadap volume
  tangki. Dosis bertanda dalam g/L ekuivalen kapur: + kapur, − asam (1 mol H₂SO₄ menetralkan 1 mol Ca(OH)₂, jadi
  −g ↔ g/M_CA_OH2 mol H₂SO₄);
- oksidasi Fe²⁺ di tangki mengikuti kinetika `kimia.oksidasi` tiap langkah DT (keasaman laten hidrolisis muncul bertahap);
- pencampuran + respons sensor pH di tangki = orde-1 dengan τ = TAU_S (pH terukur tertinggal dari pH tangki);
- derau sensor pH tangki DERAU_PH.
Jar-test: sub-sampel tangki berbeda dari isi tangki (galat pengambilan sampel / pencampuran tidak sempurna), dititrasi
bertahap; tiap titik titrasi diaerasi 30 menit sampai kesetimbangan (Fe²⁺ teroksidasi penuh, ASUMSI §5.8) lalu dibaca
dengan derau pH. Setelah target terlewati, langkah dibelah N_HALUS kali lalu dosis diinterpolasi linear.
"""
import math
import random
from dataclasses import dataclass, field, fields, replace

from .kimia import M_CA_OH2, Air, fraksi_mn, oksidasi, ph, tambah_asam, tambah_kapur

DT = 10.0          # s, langkah kendali
R_MAKS = 0.15      # g/L per menit ekuivalen kapur (ASUMSI)
TAU_S = 120.0      # s, pencampuran + sensor (ASUMSI)
DERAU_PH = 0.03
TOLERANSI = 0.2    # |pH − target| untuk dianggap tercapai
BATAS_WAKTU = 4 * 3600.0
T_AERASI_JAR = 1800.0   # s, aerasi tiap titik titrasi (ASUMSI §5.8)
N_HALUS = 4             # pembelahan langkah titrasi dekat titik akhir (ASUMSI)
FE2_ABAIKAN = 1e-12     # mol/L; di bawah ini oksidasi Fe²⁺ tidak lagi menggeser pH (lewati `oksidasi`)


@dataclass
class HasilDosing:
    metode: str
    ph_akhir: float
    waktu_s: float
    kapur_g_l: float
    asam_mmol_l: float
    ph_min: float
    ph_maks: float
    tercapai: bool
    jejak: list = field(default_factory=list)   # (t, pH tangki, pH terukur)
    air: Air = None
    langkah_titrasi: int = 0                      # jumlah penambahan titran pada sub-sampel (jar-test)


def dosis(air: Air, g_per_l: float) -> Air:
    """Dosis bertanda g/L ekuivalen kapur: + Ca(OH)₂, − H₂SO₄."""
    return tambah_kapur(air, g_per_l) if g_per_l >= 0 else tambah_asam(air, -g_per_l / M_CA_OH2)


class Tangki:
    def __init__(self, air: Air, seed=None):
        self.air, self.t = air, 0.0
        self.rng = random.Random(seed)
        self.terukur = ph(air)
        self.kapur = self.asam = 0.0     # g/L, mmol/L
        self.ph_min = self.ph_maks = self.terukur
        self.jejak = []

    def langkah(self, u_g_per_menit: float):
        """u > 0 kapur, u < 0 asam (g/L/menit ekuivalen kapur); dibatasi R_MAKS."""
        u = max(-R_MAKS, min(R_MAKS, u_g_per_menit))
        d = u * DT / 60.0
        if d > 0:
            self.kapur += d
        else:
            self.asam -= d / M_CA_OH2 * 1000
        a = dosis(self.air, d)
        # lewati oksidasi bila tak ada yang bereaksi: Fe²⁺/Fe³⁺ habis dan Mn sudah setimbang pada pH ini (hasil sama)
        if a.fe2 > FE2_ABAIKAN or a.fe3 > 0 or fraksi_mn(ph(a)) * (a.mn2 + a.mn_endap) > a.mn_endap:
            a = oksidasi(a, DT)
        self.air = a
        self.t += DT
        p = ph(self.air)
        self.terukur += (p - self.terukur) * (1 - math.exp(-DT / TAU_S))
        self.ph_min, self.ph_maks = min(self.ph_min, p), max(self.ph_maks, p)
        self.jejak.append((self.t, round(p, 3), round(self.terukur, 3)))

    def baca(self):
        return self.terukur + self.rng.gauss(0, DERAU_PH)

    def hasil(self, metode, target):
        p = ph(self.air)
        return HasilDosing(metode, p, self.t, self.kapur, self.asam, self.ph_min, self.ph_maks,
                           abs(p - target) <= TOLERANSI, self.jejak, self.air)


def ambil_sampel(air: Air, galat_sd: float, rng) -> Air:
    """Sub-sampel dengan satu galat konsentrasi relatif untuk seluruh zat (ASUMSI: mewakili galat volume sampel,
    pengenceran, dan pencampuran tangki yang tidak sempurna). pH sampel ≈ pH tangki, tetapi dosis hasil titrasi
    ikut menyimpang sebesar galat tersebut."""
    g = 1 + rng.gauss(0, galat_sd)
    return replace(air, penyangga={n: c * g for n, c in air.penyangga.items()},
                   **{f.name: getattr(air, f.name) * g for f in fields(Air) if f.name != "penyangga"})


def titrasi(sampel: Air, target: float, rng, langkah_g=0.02, maks_g=3.0):
    """Titrasi sampel teraerasi bertahap ke arah target; kembalikan dosis (g/L, + kapur / − asam) hasil interpolasi.
    Tiap titik diaerasi T_AERASI_JAR setelah dosis diberikan, bukan sekali pada sampel mentah (pada pH rendah Fe²⁺
    praktis tidak teroksidasi, jadi keasaman laten baru terbaca setelah pH naik; tafsiran §5.8 dikonfirmasi controller)."""
    def baca(d):
        return ph(oksidasi(dosis(sampel, d), T_AERASI_JAR)) + rng.gauss(0, DERAU_PH)
    d0 = d = 0.0
    p0 = baca(0.0)
    arah = 1 if p0 < target else -1
    while abs(d) < maks_g:
        d += arah * langkah_g
        p = baca(d)
        if (p - target) * arah >= 0:
            for _ in range(N_HALUS):   # titrator otomatis: penambahan mengecil dekat titik akhir (kurva curam)
                m = (d0 + d) / 2
                pm = baca(m)
                if (pm - target) * arah >= 0:
                    d, p = m, pm
                else:
                    d0, p0 = m, pm
            return d0 + (target - p0) / (p - p0) * (d - d0) if p != p0 else d
        d0, p0 = d, p
    return d


def beri_dosis(tk: Tangki, dosis_g_l: float):
    """Berikan dosis (g/L; + kapur / − asam) secepat laju pompa maksimum mengizinkan."""
    sisa = dosis_g_l
    while abs(sisa) > 1e-9 and tk.t < BATAS_WAKTU:
        u = math.copysign(min(R_MAKS, abs(sisa) * 60 / DT), sisa)
        tk.langkah(u)
        sisa -= u * DT / 60


def _langkah(dosis_g, langkah_g=0.02):
    return math.ceil(abs(dosis_g) / langkah_g)


def jartest_umpan_balik(air: Air, target=8.5, galat_sampel=0.05, seed=None, maks_koreksi=6,
                       porsi_ff=0.9, dosis_awal=None, nama="jar-test + umpan balik") -> HasilDosing:
    """dosis_awal = None: dosis feedforward dari titrasi penuh sub-sampel. Bila diberikan (mis. usulan ML),
    titrasi awal dilewati; umpan balik tetap memakai titrasi ulang sub-sampel tangki."""
    rng = random.Random(seed)
    tk = Tangki(air, seed=rng.randrange(1 << 30))
    if dosis_awal is None:
        d = titrasi(ambil_sampel(air, galat_sampel, rng), target, rng)
        n_titrasi = _langkah(d)
    else:
        d, n_titrasi = dosis_awal, 0
    # 1. feedforward: dosis jar-test dengan laju maksimum
    beri_dosis(tk, d * porsi_ff)   # sisanya didekati umpan balik (menghindari overshoot pada kurva curam)
    # 2. umpan balik: aduk-tunggu-ukur; bila belum dalam toleransi, titrasi ulang sub-sampel tangki (dengan galat
    #    sampel yang sama) dan berikan 90% dosis koreksinya
    for _ in range(maks_koreksi):
        for _ in range(int(4 * TAU_S / DT)):     # tunggu ±4τ agar pembacaan stabil
            tk.langkah(0)
        if abs(target - tk.baca()) <= TOLERANSI / 2:
            break
        koreksi = titrasi(ambil_sampel(tk.air, galat_sampel, rng), target, rng)
        n_titrasi += _langkah(koreksi)
        beri_dosis(tk, 0.9 * koreksi)
    for _ in range(int(4 * TAU_S / DT)):
        tk.langkah(0)
    h = tk.hasil(nama, target)
    h.langkah_titrasi = n_titrasi
    return h


@dataclass
class GainPID:
    """Satuan g/L/menit kapur per unit pH. Disetel ulang untuk g/L dengan grid search pada air S1 ke pH 8,5
    (kp 0,002–0,05; ki 0–1e-5): kp 0,005 tercepat dengan overshoot terkecil (S1 pH maks 8,67, 1.570 s); kp 0,01
    hanya 20 s lebih cepat tetapi overshoot ke 9,5 dan perlu asam; ki > 0 selalu memperlambat."""
    kp: float = 0.005    # g/L/menit per unit pH
    ki: float = 0.0      # per detik
    kd: float = 0.0


def pid(air: Air, target=8.5, gain: GainPID = GainPID(), seed=None, stabil_s=600.0, dosis_awal=0.0) -> HasilDosing:
    """Baseline: PID pada pH terukur, tanpa informasi kapasitas penyangga. Berhenti bila |e| ≤ toleransi
    selama stabil_s, atau batas waktu. dosis_awal ≠ 0: feedforward 90% × dosis_awal (sama dengan jar-test; mis. dari regresi
    konduktivitas atau ML) diberikan dulu dengan laju maksimum, lalu PID mengoreksi."""
    tk = Tangki(air, seed=seed)
    beri_dosis(tk, dosis_awal * 0.9)
    integ, e_lalu, ok_sejak = 0.0, None, None
    while tk.t < BATAS_WAKTU:
        e = target - tk.baca()
        integ += e * DT
        der = 0.0 if e_lalu is None else (e - e_lalu) / DT
        e_lalu = e
        u = gain.kp * e + gain.ki * integ + gain.kd * der
        if abs(u) >= R_MAKS:          # anti-windup sederhana
            integ -= e * DT
        tk.langkah(u)
        if abs(target - ph(tk.air)) <= TOLERANSI:
            ok_sejak = tk.t if ok_sejak is None else ok_sejak
            if tk.t - ok_sejak >= stabil_s:
                break
        else:
            ok_sejak = None
    return tk.hasil("PID", target)
