import pytest

from riverguard_sim.dosing import ambil_sampel, jartest_umpan_balik, pid, titrasi
from riverguard_sim.kimia import kuat_untuk_ph, ph, tambah_kuat
from riverguard_sim.skenario import AIR_S1, AIR_S2
import random


def test_titrasi_tanpa_galat_mendekati_dosis_teoretis():
    for air in (AIR_S1, AIR_S2):
        teori = (kuat_untuk_ph(7.5, air.penyangga) - air.kuat) * 1e3
        d = titrasi(ambil_sampel(air, 0.0, random.Random(0)), 7.5, random.Random(0), langkah_mmol=0.1)
        assert d == pytest.approx(teori, rel=0.05)


def test_galat_sampel_menggeser_dosis_tetapi_tidak_ph():
    rng = random.Random(3)
    s = ambil_sampel(AIR_S2, 0.15, rng)
    assert ph(s) == pytest.approx(ph(AIR_S2), abs=0.1)


@pytest.mark.parametrize("air", [AIR_S1, AIR_S2])
def test_kedua_metode_mencapai_target(air):
    for seed in range(5):
        assert jartest_umpan_balik(air, seed=seed).tercapai
        assert pid(air, seed=seed).tercapai


def test_s2_jartest_lebih_cepat_dari_pid_disetel_s1():
    j = jartest_umpan_balik(AIR_S2, seed=1)
    p = pid(AIR_S2, seed=1)
    assert j.waktu_s < 0.5 * p.waktu_s


def test_dosing_tidak_melewati_batas_waktu():
    from riverguard_sim.dosing import BATAS_WAKTU, DT
    for seed in range(5):
        h = jartest_umpan_balik(AIR_S1, galat_sampel=0.3, seed=seed)
        assert h.waktu_s <= BATAS_WAKTU + 60 * DT
