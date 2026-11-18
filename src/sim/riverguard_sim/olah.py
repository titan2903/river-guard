"""Satu siklus olah batch di kolam penaatan KP4 (spek pivot §5.3, §5.8) + verifikasi.

Tanpa pemicu logam (ph/konduktivitas/kamera): kapur ke pH 8,5 → jar-test flokulan → endap 2 jam → verifikasi.
Dengan pemicu logam (risiko Mn): kapur ke pH 10,5 (target konservatif: pH 10,5 "kadang" perlu untuk Mn lengkap menurut literatur yang dikutip [T17]; ASUMSI pilihan operasi) → jar-test flokulan → endap 2 jam →
lumpur terendap dipisahkan (endapkan_batch membuang lumpur; endapan Mn larut kembali pada pH 8,5 [T29], jadi dekantasi
wajib sebelum asam) → asam H₂SO₄ umpan balik ke pH 8,5 → verifikasi dengan lab Fe/Mn (verifikasi.py mewajibkan Fe/Mn bila ada pemicu).
Bila keputusan akhir "kembali", seluruh siklus diulang sekali pada isi tangki; gagal lagi → "kembali" (ke KP1).

Jar-test flokulan menambah syarat Fe dan Mn total ≤ 0,85 × BM bila ada pemicu atau Fe(OH)₃ di tangki; bejana jar 0,1 m
(ASUMSI, beaker 1 L). Efek flokulan di model biner (dosis > 0 sama efeknya; ASUMSI pengendapan.py), jadi dosis
terpilih 0 atau 1 mg/L; bila Fe/Mn tak bisa diturunkan flokulan (mis. Mn terlarut pada pH 8,5 tanpa tahap logam),
tak ada dosis yang memenuhi dan dipakai dosis uji tertinggi 4 mg/L. Penyisihan Mn satu arah (kimia.py): pada tahap asam sebagian Mn²⁺ sisa mengendap lagi menurut
fraksi [T17] terhadap Mn total yang tersisa; diterima sebagai perilaku model.
Netralisasi memakai jar-test + umpan balik atau baseline PID (dosing.py). Pemicu: argumen `pemicu` eksplisit menang;
bila None, dihitung dari batch masuk (pH, κ / κ AIR_NORMAL).
"""
import random
from dataclasses import dataclass
from functools import partial

from .dosing import ambil_sampel, jartest_umpan_balik, pid
from .kimia import Air, konduktivitas_us_cm, oksidasi, ph
from .pengendapan import endapkan_batch
from .skenario import AIR_NORMAL, M_FE, M_MN
from .verifikasi import MENAHAN, KriteriaLepas, LabVirtual, baku_mutu, pemicu_logam, verifikasi

FLOKULAN_UJI = [0, 1, 2, 4]    # mg/L polimer (ASUMSI; [T1] memakai 3,5 + 0,5 ppm)
T_JAR_S = 30 * 60              # s, endap jar-test flokulan (ASUMSI; ditinjau di Task 7)
KEDALAMAN_JAR_M = 0.1          # ASUMSI, beaker 1 L
PH_LOGAM = 10.5                # ASUMSI pilihan operasi (konservatif); [T17] mengutip pH 10,5 "kadang" perlu untuk Mn lengkap
T_ENDAP_S = 2 * 3600.0         # ASUMSI


@dataclass
class HasilOlah:
    metode: str
    ph_target: float           # target tahap kapur: 8,5 (tanpa pemicu) atau 10,5 (dua tahap)
    kapur_g_l: float           # total seluruh tahap dan ulangan; g/L = kg/m³
    asam_mmol_l: float
    flokulan_mg_l: float
    lumpur_kg_m3: float
    tahap: list[str]
    t_netralisasi_s: float
    t_endap_s: float
    t_lab_s: float             # jeda lab yang menahan batch, seluruh siklus (tanpa uji tindak lanjut lab_tanpa_tahan)
    verifikasi: dict           # verifikasi siklus terakhir
    fe_mg_l: float             # total (terlarut + partikulat), nilai benar air akhir
    mn_mg_l: float
    tss_mg_l: float
    air_akhir: Air | None = None   # isi tangki setelah olah (untuk simulator dan pH akhir)

    @property
    def t_siklus_s(self):
        return self.t_netralisasi_s + self.t_endap_s + self.t_lab_s


def nilai_benar(air: Air) -> dict:
    return {"ph": ph(air), "tss": air.tss_mg_l, "fe": (air.fe2 + air.fe3 + air.fe_oh3) * M_FE * 1000,
            "mn": (air.mn2 + air.mn_endap) * M_MN * 1000}


def pemicu_batch(air: Air, kr: KriteriaLepas) -> set[str]:
    # shortcut: indeks oranye kamera tidak tersedia dari komposisi batch (0); siklus KP4 simulator memberi pemicu online (kamera dari l2/status)
    return pemicu_logam(ph(air), konduktivitas_us_cm(air) / konduktivitas_us_cm(AIR_NORMAL), 0.0, 0.0, kr)


def jartest_flokulan(air: Air, kelas: str, rng, logam: bool, galat_sampel: float = 0.05) -> float:
    """Dosis terendah yang membuat TSS (dan Fe, Mn total bila `logam`) ≤ 0,85 × BM setelah endap 30 menit; bila tak
    ada, dosis uji tertinggi."""
    sampel = ambil_sampel(air, galat_sampel, rng)
    bm = baku_mutu(kelas)
    syarat = ("tss", "fe", "mn") if logam else ("tss",)

    def lolos(d):
        nilai = nilai_benar(endapkan_batch(sampel, T_JAR_S, KEDALAMAN_JAR_M, flokulan_mg_l=d)[0])
        return all(nilai[n] <= 0.85 * bm[n] for n in syarat)
    return next((d for d in FLOKULAN_UJI if lolos(d)), FLOKULAN_UJI[-1])


def olah_batch(air: Air, kelas: str, metode="jartest", pemicu: set[str] | None = None, seed=None,
               kr: KriteriaLepas = KriteriaLepas(), galat_sampel=0.05) -> HasilOlah:
    """galat_sampel: galat relatif sub-sampel jar-test kapur dan flokulan (ASUMSI)."""
    rng = random.Random(seed)
    lab = LabVirtual(seed=rng.randrange(1 << 30))
    pemicu = pemicu_batch(air, kr) if pemicu is None else set(pemicu)
    dua_tahap = bool(pemicu & MENAHAN)
    ph1 = PH_LOGAM if dua_tahap else 8.5
    netral = partial(jartest_umpan_balik, galat_sampel=galat_sampel) if metode == "jartest" else pid
    tot = {"kapur": 0.0, "asam": 0.0, "flok": 0.0, "lumpur": 0.0, "t_net": 0.0, "t_endap": 0.0, "t_lab": 0.0}
    tahap = []

    def netralkan(a, target):
        d = netral(a, target, seed=rng.randrange(1 << 30))
        tot["kapur"] += d.kapur_g_l
        tot["asam"] += d.asam_mmol_l
        tot["t_net"] += d.waktu_s
        return d.air

    for _ in range(2):
        air = netralkan(air, ph1)
        tahap.append(f"kapur_{ph1:g}")
        flok = jartest_flokulan(air, kelas, rng, bool(pemicu) or air.fe_oh3 > 0, galat_sampel)   # wajib Fe/Mn (ruling ronde 1)
        # oksidasi 2 jam lalu endap 2 jam dianggap berurutan di jendela endap yang sama; efek praktis nol pada pH ≥ 8,5
        air, lumpur = endapkan_batch(oksidasi(air, T_ENDAP_S), T_ENDAP_S, flokulan_mg_l=flok)
        tot["flok"] += flok
        tot["lumpur"] += lumpur
        tot["t_endap"] += T_ENDAP_S
        tahap.append("endap")
        if dua_tahap:
            air = netralkan(air, 8.5)
            tahap.append("asam_8.5")
        benar = nilai_benar(air)
        # shortcut: TSS sensor = perkiraan dari turbiditas, galat relatif 15% (ASUMSI, belum ada korelasi TSS–NTU)
        sensor = {"ph": benar["ph"] + rng.gauss(0, 0.05), "tss": benar["tss"] * (1 + rng.gauss(0, 0.15))}
        v = verifikasi(sensor, benar, kelas, lab, kr, pemicu)
        tahap.append("verifikasi")
        if v["uji_lab"] and not v["lab_tanpa_tahan"]:
            tot["t_lab"] += v["uji_lab"]["jeda_s"]
        if v["keputusan_akhir"] != "kembali":
            break
    return HasilOlah(metode, ph1, tot["kapur"], tot["asam"], tot["flok"], tot["lumpur"], tahap, tot["t_net"],
                     tot["t_endap"], tot["t_lab"], v, benar["fe"], benar["mn"], benar["tss"], air)
