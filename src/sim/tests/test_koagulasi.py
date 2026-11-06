import pytest

from riverguard_sim.kimia import air_dengan_ph, ph
from riverguard_sim.koagulasi import asam_dari_pac, fraksi_turbiditas, koagulasi


def test_titik_data_r5_terbaca_ulang():
    assert fraksi_turbiditas(2.15, 7.0) == pytest.approx(0.26 / 68)   # R5 Fig 1b
    assert fraksi_turbiditas(0.262, 8.0) == pytest.approx(18.8 / 68)  # R5 Fig 1c


def test_optimum_dan_restabilisasi_ph7():
    f = {d: fraksi_turbiditas(d, 7.0) for d in (0.25, 2.15, 13.5)}
    assert f[2.15] < f[0.25] and f[2.15] < f[13.5]   # optimum ~2 mg Al/L, restabilisasi pada dosis tinggi [R5]


def test_ph6_lebih_buruk_dari_ph7_pada_dosis_rendah():
    assert fraksi_turbiditas(0.8, 6.0) > fraksi_turbiditas(0.8, 7.0)


def test_pac_menurunkan_ph_sesuai_alkalinitas_r4():
    assert asam_dari_pac(6.0) == pytest.approx(12.3 / 50 / 1000)
    air = air_dengan_ph(7.5, {"karbonat": 0.002}, turbiditas_ntu=40, tss_mg_l=40, cod_mg_l=150, zat_warna={"RB5": 9})
    hasil = koagulasi(air, 2.0)
    assert ph(hasil) < 7.5
    assert hasil.turbiditas_ntu < 0.1 * air.turbiditas_ntu
    assert 0.6 < hasil.cod_mg_l / air.cod_mg_l < 1.0          # hanya fraksi partikulat (asumsi)
    assert 0.7 <= hasil.zat_warna["RB5"] / 9 < 1.0           # zat warna terlarut sebagian (asumsi)
