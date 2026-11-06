"""Satu siklus olah batch di tangki karantina (proposal §4.5) + verifikasi (§4.4), mode offline.

Sementara (minggu 3): netralisasi dan pemilihan dosis memakai komposisi tangki apa adanya (jar-test ideal,
tanpa galat sampel–tangki dan tanpa umpan balik). Galat sampel, pengendali umpan balik, dan baseline PID = minggu 4.
"""
import random
from dataclasses import dataclass, field

from .kimia import Air, kuat_untuk_ph, ph, tambah_kuat
from .koagulasi import koagulasi
from .sensor import SensorCOD
from .spektral import SensorSpektral, ptco_acuan, ptco_dari_kanal
from .verifikasi import KriteriaLepas, LabVirtual, verifikasi

DOSIS_UJI = [0.25, 0.5, 0.8, 1.1, 1.35, 1.6, 2.15, 2.7, 4.0, 5.4]   # mg Al/L (rentang data R5)


@dataclass
class HasilOlah:
    ph_target: float
    basa_mmol_l: float
    dosis_al_mg_l: float | None
    air_akhir: Air
    sensor: dict
    verifikasi: dict
    catatan: list = field(default_factory=list)


def nilai_benar(air: Air) -> dict:
    return {"ph": ph(air), "suhu_c": air.suhu, "warna_ptco": ptco_acuan(air.zat_warna),
            "cod_mg_l": air.cod_mg_l, "tss_mg_l": air.tss_mg_l}


def olah_batch(air: Air, debit_m3_hari: float, ph_target=7.5, target_turbiditas=5.0, seed=None,
               kriteria: KriteriaLepas = KriteriaLepas(), lab: LabVirtual | None = None) -> HasilOlah:
    rng = random.Random(seed)
    lab = lab or LabVirtual(seed=seed)
    # 1. netralisasi ke pH target (basa + atau asam −); dosis dari titrasi ideal
    perlu = kuat_untuk_ph(ph_target, air.penyangga) - air.kuat
    netral = tambah_kuat(air, perlu)
    # 2. jar-test: dosis terendah yang memenuhi target turbiditas (IS 3025 Part 50 [R6]); pH ikut turun karena PAC
    dosis, hasil, catatan = None, netral, []
    for d in DOSIS_UJI:
        h = koagulasi(netral, d)
        if h.turbiditas_ntu <= target_turbiditas and 6.5 <= ph(h) <= 8.5:
            dosis, hasil = d, h
            break
    if dosis is None:
        catatan.append("tidak ada dosis uji yang memenuhi target turbiditas")
    # 3. sensor di tangki setelah endap (galat sesuai kelompok parameter §4.3)
    benar = nilai_benar(hasil)
    spek = SensorSpektral(seed=rng.randrange(1 << 30)).baca(hasil.zat_warna)
    cod = SensorCOD(seed=rng.randrange(1 << 30))
    sensor = {
        "ph": benar["ph"] + rng.gauss(0, 0.05),
        "suhu_c": benar["suhu_c"] + rng.gauss(0, 0.2),
        "warna_ptco": ptco_dari_kanal(spek),
        "cod_mg_l": cod.baca(benar["cod_mg_l"], benar["warna_ptco"]),
        # shortcut: TSS = perkiraan dari turbiditas, galat relatif 15% (ASUMSI, belum ada korelasi TSS–NTU terkalibrasi)
        "tss_mg_l": benar["tss_mg_l"] * (1 + rng.gauss(0, 0.15)),
    }
    v = verifikasi(sensor, benar, debit_m3_hari, lab, kriteria)
    return HasilOlah(ph_target, perlu * 1e3, dosis, hasil, sensor, v, catatan)
