import math

import pytest

from riverguard_sim.spektral import (EPSILON, PANJANG_GELOMBANG, SensorSpektral, absorbansi, ptco_acuan,
                                     ptco_dari_kanal, transmitansi_kanal)
from riverguard_sim.skenario import AIR_NORMAL, S11


def test_puncak_data_sesuai_sumber():
    # puncak ε dari Ahmed (2022): MB 662,6 nm, MO 461,5 nm, RB5 599,5 nm; grid 5 nm -> dalam ±5 nm
    puncak = {n: PANJANG_GELOMBANG[max(range(len(e)), key=e.__getitem__)] for n, e in EPSILON.items()}
    assert abs(puncak["MB"] - 662.6) <= 5 and abs(puncak["MO"] - 461.5) <= 5 and abs(puncak["RB5"] - 599.5) <= 5


def test_beer_lambert_linear_dan_aditif():
    a1 = absorbansi({"MB": 5})
    a2 = absorbansi({"MB": 10})
    a3 = absorbansi({"MB": 5, "MO": 5})
    am = absorbansi({"MO": 5})
    assert all(x2 == pytest.approx(2 * x1) for x1, x2 in zip(a1, a2))
    assert all(x3 == pytest.approx(x1 + xm) for x1, x3, xm in zip(a1, a3, am))


def test_kanal_menangkap_corak():
    biru = transmitansi_kanal(absorbansi({"MB": 10}))     # MB menyerap merah -> F8 paling gelap
    jingga = transmitansi_kanal(absorbansi({"MO": 20}))   # MO menyerap biru -> F2/F3 paling gelap
    assert min(biru, key=biru.get) in ("F7", "F8")
    assert min(jingga, key=jingga.get) in ("F2", "F3")
    assert transmitansi_kanal(absorbansi({}))["F5"] == pytest.approx(1.0)


def test_sensor_derau_kecil():
    s = SensorSpektral(derau_sd=0.002, seed=1)
    r = s.baca({"RB5": 10})
    ref = transmitansi_kanal(absorbansi({"RB5": 10}))
    assert all(abs(r[k] - ref[k]) < 0.01 for k in ref)


@pytest.mark.parametrize("zw", [{"MO": 1.0}, {"MB": 2.0}, {"RB5": 4.0}, {"RB5": 4.0, "MB": 1.0}])
def test_galat_estimasi_ptco_sensor_terukur(zw):
    acuan = ptco_acuan(zw)
    est = ptco_dari_kanal(transmitansi_kanal(absorbansi(zw)))
    galat = (est - acuan) / acuan
    print(zw, round(acuan), round(est), f"{galat:+.1%}")
    assert abs(galat) < 0.5   # batas longgar: tujuan uji ini mencatat galat, bukan menjamin akurasi


def test_skala_skenario():
    assert 60 < ptco_acuan(AIR_NORMAL.zat_warna) < 100      # air normal ≈ 70 Pt-Co (< 160 ambang L1)
    assert ptco_acuan(S11["s11-c"][1].zat_warna) > 200       # S11-C di atas baku mutu
    assert ptco_acuan(S11["s11-b"][1].zat_warna) < 10
