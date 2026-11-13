from dataclasses import replace

import pytest

from riverguard_sim.kimia import Air
from riverguard_sim.pengendapan import endapkan, endapkan_batch, fraksi_tersisih

# [T8] Sairuddin dkk. 2026 Tabel 1, Settling Pond 1, tiap kompartemen: P 20 m × L 39 m (A = 780 m²), H 3 m,
# Q 4.882,06 m³/hari = 0,05650 m³/s -> A/Q = 13.804 s/m. (Tabel 1 juga memberi Vs 0,00007 m/s; tidak dipakai.)
# Inlet 1.200 mg/L [T8] Tabel 2, outlet 120 mg/L [T8] Tabel 3.
A_T8 = 20 * 39
Q_T8 = 4882.06 / 86400
# ASUMSI: 40 % TSS masuk adalah kelas halus. Uji [T8] lolos untuk 15–60 % halus, uji [T3] untuk 23–63 %.
F_HALUS = 0.4


def _air(tss_mg_l):
    return Air(tss_kasar_mg_l=(1 - F_HALUS) * tss_mg_l, tss_halus_mg_l=F_HALUS * tss_mg_l)


def test_fraksi_tersisih_hazen():
    assert fraksi_tersisih(1e-4, 100.0, 0.01) == pytest.approx(1 - 2.718281828 ** -1)
    assert fraksi_tersisih(1e-4, 0.0, 0.01) == 0.0


def test_seri_empat_kolam_t8():
    air = _air(1200.0)
    for _ in range(4):
        air, _ = endapkan(air, A_T8, Q_T8)
    assert 60 < air.tss_mg_l < 240          # [T8]: 120 mg/L, toleransi ×2


def test_satu_kolam_t3():
    # [T3] Maulida 2023 Tabel 2: 1.499 -> 499,67 mg/L (66,67 %); dimensi kolam tidak diberi -> pakai satu kompartemen [T8] (ASUMSI)
    keluar, _ = endapkan(_air(1499.0), A_T8, Q_T8)
    assert 1 - keluar.tss_mg_l / 1499.0 == pytest.approx(0.6667, abs=0.15)


def test_flokulan_menurunkan_halus():
    air = replace(_air(1000.0), fe_oh3=1e-4)
    tanpa, _ = endapkan(air, A_T8, Q_T8)
    dengan, _ = endapkan(air, A_T8, Q_T8, flokulan_mg_l=5.0)
    assert dengan.tss_halus_mg_l < tanpa.tss_halus_mg_l
    assert dengan.fe_oh3 < tanpa.fe_oh3
    assert dengan.tss_kasar_mg_l == tanpa.tss_kasar_mg_l


def test_batch_diam_sisihkan_semua_kasar_dalam_2_jam():
    keluar, _ = endapkan_batch(_air(1200.0), 7200.0)
    assert keluar.tss_kasar_mg_l == 0.0
    assert 0 < keluar.tss_halus_mg_l < 480.0


def test_lumpur_neraca_massa_termasuk_mn_dan_fe():
    air = replace(_air(1200.0), fe_oh3=2e-4, mn_endap=1e-4, mn2=5e-5)
    keluar, lumpur = endapkan(air, A_T8, Q_T8)
    mn_mg_l = (air.mn_endap - keluar.mn_endap) * 86.94 * 1000
    assert lumpur * 1000 == pytest.approx(air.tss_mg_l - keluar.tss_mg_l + mn_mg_l)
    assert 0 < keluar.mn_endap < air.mn_endap
    assert keluar.mn2 == air.mn2            # Mn terlarut tidak ikut mengendap
    assert min(keluar.tss_kasar_mg_l, keluar.tss_halus_mg_l, keluar.fe_oh3, keluar.mn_endap) >= 0


def test_batch_hidroksida_terflokulasi_mengendap():
    air = replace(_air(1200.0), fe_oh3=2e-4, mn_endap=1e-4)
    dengan, _ = endapkan_batch(air, 7200.0, flokulan_mg_l=1.0)
    tanpa, _ = endapkan_batch(air, 7200.0)
    for n in ("fe_oh3", "mn_endap"):
        assert getattr(dengan, n) <= 0.05 * getattr(air, n)
        assert getattr(tanpa, n) > 0.9 * getattr(air, n)
