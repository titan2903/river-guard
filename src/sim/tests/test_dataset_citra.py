import csv
import json
import random

from riverguard_sim.dataset_citra import GESER_M, INTENSITAS, MUKA_AIR_M, RONA, buat, sampel, tulis
from riverguard_sim.kimia import M_FE_OH3, Air
from riverguard_sim.tampilan import M_FE, srgb


def _di(x, rentang):
    a, b = rentang
    return a <= x <= b


def _dalam(x, rentang):   # batas bersama (dibulatkan 3 desimal) boleh muncul di kedua split
    a, b = rentang
    return a < x < b


def test_label_di_luar_rentang_latih():
    """Set uji memakai cahaya dan geser kamera di LUAR rentang latih; label TSS/Fe/muka air di rentangnya."""
    d = buat(400, 1)
    lat, uji = [s for s in d if s["split"] == "latih"], [s for s in d if s["split"] == "uji"]
    assert len(uji) == 100 and len(lat) == 300
    for s in lat:
        assert _di(s["intensitas"], INTENSITAS[0]) and _di(s["rona"], RONA[0]) and _di(s["geser_m"], GESER_M[0])
    for s in uji:
        assert not (_dalam(s["intensitas"], INTENSITAS[0]) or _dalam(s["rona"], RONA[0]) or _dalam(s["geser_m"], GESER_M[0]))
    for s in d:
        assert _di(s["muka_air_m"], MUKA_AIR_M) and _di(s["fe_oh3_mg_l"], (0, 20))
        sedimen = s["tss_mg_l"] - s["fe_oh3_mg_l"] / M_FE * M_FE_OH3
        assert 9.9 <= sedimen <= 2000.1
    tanpa_fe = sum(s["fe_oh3_mg_l"] == 0 for s in d) / len(d)
    assert 0.4 < tanpa_fe < 0.6


def test_warna_dari_tampilan_dan_label_csv(tmp_path):
    s = sampel(0, "latih", random.Random(0), fe_mg_l=10.0, tss=50.0)
    air = Air(tss_kasar_mg_l=50.0, fe_oh3=10.0 / M_FE / 1000)
    assert s["warna"] == srgb(air) and s["tss_mg_l"] == round(air.tss_mg_l, 1) and s["air_normal"] == 0
    tulis(buat(8, 3), tmp_path)
    baris = list(csv.DictReader(open(tmp_path / "label.csv")))
    assert len(baris) == 8 and list(baris[0]) == list(json.loads((tmp_path / "meta.json").read_text())["kolom"])
