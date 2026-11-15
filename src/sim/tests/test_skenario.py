import pytest

from riverguard_sim.kimia import konduktivitas_us_cm, ph
from riverguard_sim.skenario import AIR_NORMAL, DEMO, FAKTOR_DEBIT, SKENARIO, normal_bervariasi
from riverguard_sim.tampilan import srgb

M_FE, M_MN = 55.845, 54.938


def fe_mg_l(a):
    return (a.fe2 + a.fe3 + a.fe_oh3) * M_FE * 1000


def mn_mg_l(a):
    return (a.mn2 + a.mn_endap) * M_MN * 1000


def test_s1_ph_dan_logam_dari_t3():          # [T3] SP-34: pH 2,57; TSS 520; Fe 32,61; Mn 18,22
    a = SKENARIO["s1"](200)
    assert ph(a) == pytest.approx(2.6, abs=0.2)
    assert fe_mg_l(a) == pytest.approx(32.6, rel=0.01) and mn_mg_l(a) == pytest.approx(18.2, rel=0.01)
    assert a.tss_mg_l == pytest.approx(520, rel=0.01)
    assert SKENARIO["s1"](0) is AIR_NORMAL


def test_s2_ph_lolos_mn_melanggar():         # pH 6,5 di dalam L1 6,3–8,7 (ruling 13 Nov); Mn [T2] > baku mutu 4
    a = SKENARIO["s2"](200)
    assert ph(a) == pytest.approx(6.5, abs=0.01) and 6.3 < ph(a) < 8.7
    assert mn_mg_l(a) > 4


def test_s3_tss_dan_debit():                 # [T1]: TSS outlet 1.067 mg/L saat debit naik ×6
    assert SKENARIO["s3"](200).tss_mg_l == pytest.approx(1067, rel=0.05)
    assert FAKTOR_DEBIT["s3"](200) == 6.0 and FAKTOR_DEBIT["s3"](0) == 1.0
    assert FAKTOR_DEBIT["s7"](200) == 6.0 and FAKTOR_DEBIT["s1"](200) == 1.0
    assert set(FAKTOR_DEBIT) == set(SKENARIO)


def test_s4_oranye_tanpa_ph():
    a = SKENARIO["s4"](200)
    assert ph(a) == pytest.approx(7.0, abs=0.2) and a.fe_oh3 > 0
    assert a.turbiditas_ntu == pytest.approx(80, abs=10)


def test_warna_normal_vs_oranye():
    def r_min_b(hex_):
        return int(hex_[1:3], 16) - int(hex_[5:7], 16)
    assert r_min_b(srgb(SKENARIO["s4"](200))) > r_min_b(srgb(AIR_NORMAL))


def test_air_normal_demo_dan_variasi():
    assert ph(AIR_NORMAL) == pytest.approx(7.2, abs=1e-6)
    assert AIR_NORMAL.tss_mg_l == pytest.approx(61, abs=0.1)              # 40 + 20 + Fe(OH)₃ dari 0,5 mg Fe/L
    assert konduktivitas_us_cm(AIR_NORMAL) == pytest.approx(800, abs=1)
    assert set(DEMO) == {"normal", "s1", "s2", "s3", "s4", "s5", "s5b", "s6", "s7", "s8"}
    assert all(d["air"] in SKENARIO for d in DEMO.values())
    air = normal_bervariasi(1)
    contoh = [air(t) for t in range(0, 86400, 600)]
    assert all(6.9 <= ph(a) <= 7.5 and 10 <= a.tss_mg_l <= 91 for a in contoh)
    assert all(680 <= konduktivitas_us_cm(a) <= 920 for a in contoh)
