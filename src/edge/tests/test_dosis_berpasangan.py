from types import SimpleNamespace as H

import numpy as np

from riverguard_edge.dosis_ml import ACUAN, _data, _kolom, berpasangan, latih


def test_berpasangan_tanda_selisih_dan_p():
    ref = [H(waktu_s=600.0 + i, kapur_g_l=0.1, tercapai=True) for i in range(12)]
    lambat = [H(waktu_s=h.waktu_s + 600 + 60 * i, kapur_g_l=0.1, tercapai=True) for i, h in enumerate(ref)]
    b = {r["besaran"]: r for r in berpasangan({"kasus": {ACUAN: ref, "lambat": lambat}})}
    assert b["waktu (menit)"]["selisih_median"] > 0 and b["waktu (menit)"]["p"] < 0.01
    assert b["waktu (menit)"]["metode_lebih_kecil"] == 0
    assert b["kapur (g/L)"]["p"] == 1.0       # selisih nol semua


def test_ml_lebih_baik_dari_linear_dalam_rentang():
    model = latih(n=200, ekspor=False)
    _, x, y = _data(100, "latih", seed=2)
    galat = {n: float(np.median(np.abs(m.predict(_kolom(x, n)) - y))) for n, m in model.items()}
    # terukur pada n latih 200: parsial ±0,29× linear, sensor ±0,64× linear (run penuh n=2000: 0,23× dan 0,65×)
    assert galat["gbr_parsial"] < 0.5 * galat["linear_sensor"]
    assert galat["gbr_sensor"] < 0.9 * galat["linear_sensor"]
