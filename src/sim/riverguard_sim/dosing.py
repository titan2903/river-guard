"""Netralisasi di tangki karantina: jar-test + feedforward + umpan balik vs baseline PID (proposal §4.5, RQ2).

Model tangki (ASUMSI, semua dapat disetel):
- pompa basa (NaOH) dan asam (H₂SO₄ encer) dengan laju maksimum R_MAKS mmol/L per menit terhadap volume tangki;
- pencampuran + respons sensor pH di tangki = orde-1 dengan τ = TAU_S (pH terukur tertinggal dari pH tangki);
- derau sensor pH tangki DERAU_PH.
Jar-test: sub-sampel tangki berbeda dari isi tangki (galat pengambilan sampel / pencampuran tidak sempurna),
dititrasi bertahap dengan derau pH, lalu dosis untuk pH target diinterpolasi dari kurva titrasi sampel.
"""
import math
import random
from dataclasses import dataclass, field, replace

from .kimia import Air, ph, tambah_kuat

DT = 10.0          # s, langkah kendali
R_MAKS = 2.0       # mmol/L per menit (ASUMSI)
TAU_S = 120.0      # s, pencampuran + sensor (ASUMSI)
DERAU_PH = 0.03
TOLERANSI = 0.2    # |pH − target| untuk dianggap tercapai
BATAS_WAKTU = 4 * 3600.0


@dataclass
class HasilDosing:
    metode: str
    ph_akhir: float
    waktu_s: float
    basa_mmol_l: float
    asam_mmol_l: float
    ph_min: float
    ph_maks: float
    tercapai: bool
    jejak: list = field(default_factory=list)   # (t, pH tangki, pH terukur)
    air: Air = None
    langkah_titrasi: int = 0                      # jumlah penambahan titran pada sub-sampel (jar-test)


class Tangki:
    def __init__(self, air: Air, seed=None):
        self.air, self.t = air, 0.0
        self.rng = random.Random(seed)
        self.terukur = ph(air)
        self.basa = self.asam = 0.0
        self.ph_min = self.ph_maks = self.terukur
        self.jejak = []

    def langkah(self, u_mmol_per_menit: float):
        """u > 0 basa, u < 0 asam; dibatasi R_MAKS."""
        u = max(-R_MAKS, min(R_MAKS, u_mmol_per_menit))
        d = u * DT / 60.0
        if d > 0:
            self.basa += d
        else:
            self.asam -= d
        self.air = tambah_kuat(self.air, d * 1e-3)
        self.t += DT
        p = ph(self.air)
        self.terukur += (p - self.terukur) * (1 - math.exp(-DT / TAU_S))
        self.ph_min, self.ph_maks = min(self.ph_min, p), max(self.ph_maks, p)
        self.jejak.append((self.t, round(p, 3), round(self.terukur, 3)))

    def baca(self):
        return self.terukur + self.rng.gauss(0, DERAU_PH)

    def hasil(self, metode, target):
        p = ph(self.air)
        return HasilDosing(metode, p, self.t, self.basa, self.asam, self.ph_min, self.ph_maks,
                           abs(p - target) <= TOLERANSI, self.jejak, self.air)


def ambil_sampel(air: Air, galat_sd: float, rng) -> Air:
    """Sub-sampel dengan satu galat konsentrasi relatif untuk seluruh zat (ASUMSI: mewakili galat volume sampel,
    pengenceran, dan pencampuran tangki yang tidak sempurna). pH sampel ≈ pH tangki, tetapi dosis hasil titrasi
    ikut menyimpang sebesar galat tersebut."""
    g = 1 + rng.gauss(0, galat_sd)
    return replace(air, kuat=air.kuat * g, garam=air.garam * g, penyangga={n: c * g for n, c in air.penyangga.items()})


def titrasi(sampel: Air, target: float, rng, langkah_mmol=0.25, maks_mmol=150.0):
    """Titrasi sampel bertahap ke arah target; kembalikan dosis (mmol/L, + basa / − asam) hasil interpolasi."""
    arah = 1 if ph(sampel) < target else -1
    d0, p0 = 0.0, ph(sampel) + rng.gauss(0, DERAU_PH)
    d = 0.0
    while abs(d) < maks_mmol:
        d += arah * langkah_mmol
        p = ph(tambah_kuat(sampel, d * 1e-3)) + rng.gauss(0, DERAU_PH)
        if (p - target) * arah >= 0:
            return d0 + (target - p0) / (p - p0) * (d - d0) if p != p0 else d
        d0, p0 = d, p
    return d


def beri_dosis(tk: Tangki, dosis_mmol_l: float):
    """Berikan dosis (mmol/L; + basa / − asam) secepat laju pompa maksimum mengizinkan."""
    sisa = dosis_mmol_l
    while abs(sisa) > 1e-9 and tk.t < BATAS_WAKTU:
        u = math.copysign(min(R_MAKS, abs(sisa) * 60 / DT), sisa)
        tk.langkah(u)
        sisa -= u * DT / 60


def _langkah(dosis, langkah_mmol=0.25):
    return math.ceil(abs(dosis) / langkah_mmol)


def jartest_umpan_balik(air: Air, target=7.5, galat_sampel=0.05, seed=None, maks_koreksi=6,
                       porsi_ff=0.9, dosis_awal=None, nama="jar-test + umpan balik") -> HasilDosing:
    """dosis_awal = None: dosis feedforward dari titrasi penuh sub-sampel. Bila diberikan (mis. usulan ML),
    titrasi awal dilewati; umpan balik tetap memakai titrasi ulang sub-sampel tangki."""
    rng = random.Random(seed)
    tk = Tangki(air, seed=rng.randrange(1 << 30))
    if dosis_awal is None:
        dosis = titrasi(ambil_sampel(air, galat_sampel, rng), target, rng)
        n_titrasi = _langkah(dosis)
    else:
        dosis, n_titrasi = dosis_awal, 0
    # 1. feedforward: dosis jar-test penuh dengan laju maksimum
    beri_dosis(tk, dosis * porsi_ff)   # sisanya didekati umpan balik (menghindari overshoot pada kurva curam)
    # 2. umpan balik: aduk-tunggu-ukur; bila belum dalam toleransi, titrasi ulang sub-sampel tangki (dengan galat
    #    sampel yang sama) dan berikan 90% dosis koreksinya
    for _ in range(maks_koreksi):
        for _ in range(int(4 * TAU_S / DT)):     # tunggu ±4τ agar pembacaan stabil
            tk.langkah(0)
        e = target - tk.baca()
        if abs(e) <= TOLERANSI / 2:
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
    """Default disetel dengan grid search pada air S1 (kp 0,05–2; ki 0–0,003): waktu tercapai tercepat.
    Pada S1 tidak ada kombinasi yang menjaga pH tangki ≤ 9 selama transien (kurva titrasi curam + jeda τ)."""
    kp: float = 0.25     # mmol/L/menit per unit pH
    ki: float = 0.0      # per detik
    kd: float = 0.0


def pid(air: Air, target=7.5, gain: GainPID = GainPID(), seed=None, stabil_s=600.0, dosis_awal=0.0) -> HasilDosing:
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
