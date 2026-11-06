"""Satu siklus olah batch di tangki karantina (proposal §4.5) + verifikasi (§4.4).

1. Netralisasi: jar-test titrasi sub-sampel + feedforward + umpan balik (dosing.py), atau baseline PID.
2. Jar-test PAC pada sub-sampel (galat sampel + derau turbidimeter): dosis terendah yang memenuhi target [R6].
3. Koagulasi di tangki dengan dosis tersebut; waktu aduk 20 s + 3 × 5 menit flokulasi [R4], endap 10 menit [R5].
4. Sensor tangki + verifikasi (lab virtual bila zona abu-abu).
"""
import random
from dataclasses import dataclass, field

from .dosing import ambil_sampel, jartest_umpan_balik, pid
from .kimia import Air, ph
from .koagulasi import koagulasi
from .sensor import SensorCOD
from .spektral import SensorSpektral, ptco_acuan, ptco_dari_kanal
from .verifikasi import KriteriaLepas, LabVirtual, verifikasi

DOSIS_UJI = [0.25, 0.5, 0.8, 1.1, 1.35, 1.6, 2.15, 2.7, 4.0, 5.4]   # mg Al/L (rentang data R5)
T_ADUK_S = 20 + 3 * 5 * 60     # [R4]: G 1000 s⁻¹ 20 s; flokulasi G 80/60/40 s⁻¹ masing-masing 5 menit
T_ENDAP_S = 10 * 60            # [R5]
DERAU_TURBIDITAS = 0.05        # relatif, turbidimeter jar-test (ASUMSI)


@dataclass
class HasilOlah:
    metode: str
    ph_target: float
    basa_mmol_l: float
    asam_mmol_l: float
    dosis_al_mg_l: float | None
    air_akhir: Air
    sensor: dict
    verifikasi: dict
    fase_s: dict                  # durasi tiap fase (detik simulasi)
    catatan: list = field(default_factory=list)

    @property
    def t_siklus_s(self):
        return sum(self.fase_s.values())


def nilai_benar(air: Air) -> dict:
    return {"ph": ph(air), "suhu_c": air.suhu, "warna_ptco": ptco_acuan(air.zat_warna),
            "cod_mg_l": air.cod_mg_l, "tss_mg_l": air.tss_mg_l}


def jartest_pac(air: Air, target_turbiditas: float, galat_sampel: float, rng) -> float | None:
    sampel = ambil_sampel(air, galat_sampel, rng)
    for d in DOSIS_UJI:
        h = koagulasi(sampel, d)
        if h.turbiditas_ntu * (1 + rng.gauss(0, DERAU_TURBIDITAS)) <= target_turbiditas and 6.5 <= ph(h) <= 8.5:
            return d
    return None


def olah_batch(air: Air, debit_m3_hari: float, ph_target=7.5, target_turbiditas=5.0, seed=None,
               metode="jartest", galat_sampel=0.05, kriteria: KriteriaLepas = KriteriaLepas(),
               lab: LabVirtual | None = None) -> HasilOlah:
    rng = random.Random(seed)
    lab = lab or LabVirtual(seed=rng.randrange(1 << 30))
    catatan = []
    if metode == "jartest":
        d = jartest_umpan_balik(air, ph_target, galat_sampel=galat_sampel, seed=rng.randrange(1 << 30))
    else:
        d = pid(air, ph_target, seed=rng.randrange(1 << 30))
    if not d.tercapai:
        catatan.append(f"pH target tidak tercapai dalam batas waktu (pH {d.ph_akhir:.2f})")
    dosis = jartest_pac(d.air, target_turbiditas, galat_sampel, rng)
    hasil = koagulasi(d.air, dosis) if dosis is not None else d.air
    if dosis is None:
        catatan.append("tidak ada dosis PAC uji yang memenuhi target turbiditas")
    benar = nilai_benar(hasil)
    spek = SensorSpektral(seed=rng.randrange(1 << 30)).baca(hasil.zat_warna)
    sensor = {
        "ph": benar["ph"] + rng.gauss(0, 0.05),
        "suhu_c": benar["suhu_c"] + rng.gauss(0, 0.2),
        "warna_ptco": ptco_dari_kanal(spek),
        "cod_mg_l": SensorCOD(seed=rng.randrange(1 << 30)).baca(benar["cod_mg_l"], benar["warna_ptco"]),
        # shortcut: TSS = perkiraan dari turbiditas, galat relatif 15% (ASUMSI, belum ada korelasi TSS–NTU terkalibrasi)
        "tss_mg_l": benar["tss_mg_l"] * (1 + rng.gauss(0, 0.15)),
    }
    v = verifikasi(sensor, benar, debit_m3_hari, lab, kriteria)
    fase = {"netralisasi": d.waktu_s, "koagulasi": T_ADUK_S if dosis else 0.0, "endap": T_ENDAP_S if dosis else 0.0,
            "verifikasi": v["jeda_s"]}
    return HasilOlah(d.metode, ph_target, d.basa_mmol_l, d.asam_mmol_l, dosis, hasil, sensor, v, fase, catatan)
