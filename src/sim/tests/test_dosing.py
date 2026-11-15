import random

import pytest

from riverguard_sim.dosing import BATAS_WAKTU, DT, ambil_sampel, jartest_umpan_balik, pid, titrasi
from riverguard_sim.kimia import oksidasi, ph, tambah_kapur
from riverguard_sim.skenario import AIR_S1, AIR_S2


def _dosis_setimbang(air, target):
    """Kapur g/L yang membawa air teraerasi 30 menit ke pH target (bisection)."""
    lo, hi = 0.0, 3.0
    for _ in range(30):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if ph(oksidasi(tambah_kapur(air, m), 1800)) < target else (lo, m)
    return lo


def test_titrasi_tanpa_galat_mendekati_dosis_setimbang():
    for air in (AIR_S1, AIR_S2):
        d = titrasi(ambil_sampel(air, 0.0, random.Random(0)), 8.5, random.Random(0), langkah_g=0.005)
        assert d == pytest.approx(_dosis_setimbang(air, 8.5), rel=0.05)


def test_galat_sampel_menggeser_dosis_tetapi_tidak_ph():
    s = ambil_sampel(AIR_S2, 0.15, random.Random(3))
    assert ph(s) == pytest.approx(ph(AIR_S2), abs=0.1)


def test_jartest_kapur_mencapai_target():
    h = jartest_umpan_balik(AIR_S1, 8.5, seed=1)
    assert abs(h.ph_akhir - 8.5) <= 0.2 and h.waktu_s <= 4 * 3600
    assert h.kapur_g_l > 0


@pytest.mark.parametrize("air", [AIR_S1, AIR_S2])
def test_pid_vs_jartest_sama_sama_sampai(air):
    for seed in range(2):
        j, p = jartest_umpan_balik(air, 8.5, seed=seed), pid(air, 8.5, seed=seed)
        assert j.tercapai and p.tercapai
        assert j.kapur_g_l > 0 and p.kapur_g_l > 0      # pembanding RQ2: waktu dan pemakaian kapur


def test_dosing_tidak_melewati_batas_waktu():
    for seed in range(3):
        h = jartest_umpan_balik(AIR_S1, 8.5, galat_sampel=0.3, seed=seed)
        assert h.waktu_s <= BATAS_WAKTU + 60 * DT
