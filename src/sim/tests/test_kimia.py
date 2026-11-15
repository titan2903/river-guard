from dataclasses import replace

import pytest

from riverguard_sim.kimia import (Air, air_dengan_ph, campur, fraksi_mn, konduktivitas_us_cm, oksidasi, ph,
                                  tambah_asam, tambah_kapur, tambah_kuat)

A7 = replace(air_dengan_ph(7.0, {"karbonat": 0.002}), fe2=1e-4)
A3 = replace(air_dengan_ph(3.0), fe2=1e-4)
# AAT uji [T2]: pH 3; Mn 13,95 mg/L ([T2] Tabel 2); Fe²⁺ 300 mg/L, sulfat 10 mM + FeSO₄, karbonat 1 mM disetel pembangun
# (ASUMSI; Fe terukur SP-39 2,12 mg/L memberi pH ≈ 11,9 karena keasaman laten air lapangan tidak ada di Tabel 2).
# air_dengan_ph menyeimbangkan muatan dengan ±17 mM Na⁺ implisit (sisa `kuat`): memengaruhi EC, bukan pH.
FE_T2 = 300e-3 / 55.845
AAT_T2 = air_dengan_ph(3.0, {"karbonat": 1e-3}, sulfat=0.01 + FE_T2, fe2=FE_T2, mn2=13.95e-3 / 54.938)


def test_air_murni_netral():
    assert abs(ph(Air()) - 7.0) < 1e-6


def test_asam_kuat_1mM():
    assert abs(ph(Air(kuat=-1e-3)) - 3.0) < 0.01


def test_air_dengan_ph_bolak_balik():
    for target in (2.0, 4.5, 7.0, 9.3, 12.0):
        a = air_dengan_ph(target, {"fosfat": 0.01, "karbonat": 0.002})
        assert abs(ph(a) - target) < 1e-6


def test_penyangga_fosfat_henderson_hasselbalch():
    # pH = pKa2 bila HPO4²⁻ = H2PO4⁻; tambah 1 mM asam ke 10 mM fosfat pH 7,0 -> 6,80 (HH)
    a = air_dengan_ph(7.0, {"fosfat": 0.01})
    assert abs(ph(tambah_kuat(a, -1e-3)) - 6.80) < 0.01


def test_campur_air_dan_asam_kuat_tidak_linear_pada_ph():
    asam = Air(kuat=-1e-2)          # pH 2
    netral = Air()
    c = campur([(1, asam), (9, netral)])
    assert abs(ph(c) - 3.0) < 0.01  # pengenceran 10x -> pH 3, bukan rata-rata (2+7*9)/10


def test_konduktivitas_ion():
    assert abs(konduktivitas_us_cm(Air()) - 0.055) < 0.005               # air murni 25 °C
    assert abs(konduktivitas_us_cm(Air(garam=1e-3)) - 126.2) < 0.5      # NaCl 1 mM: Λ⁰ Na⁺ + Cl⁻
    asam = Air(kuat=-1e-3)
    netral = tambah_kuat(asam, 1e-3)                                      # HCl + NaOH -> NaCl, pH 7
    assert abs(ph(netral) - 7.0) < 1e-6 and abs(netral.garam - 1e-3) < 1e-12
    assert konduktivitas_us_cm(asam) > 3 * konduktivitas_us_cm(netral)   # H⁺ jauh lebih konduktif dari Na⁺
    c = campur([(1, asam), (1, Air(kuat=1e-3))])                          # asam + basa bercampur -> garam
    assert abs(c.kuat) < 1e-15 and abs(c.garam - 5e-4) < 1e-12


def test_kapur_menaikkan_ph():
    a = tambah_asam(Air(), 0.005)
    assert ph(a) < 2.5
    assert ph(tambah_kapur(a, 0.74)) > 9      # 10 mmol/L Ca(OH)2 = 20 meq > 10 meq asam


def test_oksidasi_fe_cepat_di_ph_7_lambat_di_ph_3():
    # k1 Stumm & Lee [T15] pada pH 7, pO2 0,21: t½ ≈ 22 menit, jadi 1 jam menyisakan < 50 %
    assert oksidasi(A7, 3600).fe2 < 0.5e-4 and oksidasi(A3, 3600).fe2 > 0.99e-4


def test_hidrolisis_fe_menurunkan_ph():
    b = oksidasi(A7, 3600)
    assert ph(b) < ph(A7) and b.fe_oh3 > 0.5e-4 and b.fe3 == 0


def test_mn_kurva_t17():
    # Fig. 1 [T17] (NaOH tanpa oksidan): sebagian kecil Mn tersisih di bawah pH 8,2; lengkap pada pH 10,5 (kutipan sekunder)
    assert fraksi_mn(8.2) == pytest.approx(0.159, abs=0.01)
    assert fraksi_mn(7.0) == pytest.approx(0.122, abs=0.01)
    assert fraksi_mn(3.0) == 0 and fraksi_mn(10.5) == 1
    assert all(fraksi_mn(a) <= fraksi_mn(a + 0.1) for a in [x / 10 for x in range(30, 110)])


def test_mn_tersisih_setimbang_tidak_berlipat():
    a = replace(air_dengan_ph(9.5, {"karbonat": 0.01}), mn2=1e-4)
    b = oksidasi(a, 60)
    assert 0 < b.mn2 < 1e-4 and b.mn2 + b.mn_endap == pytest.approx(1e-4)
    assert oksidasi(b, 60).mn2 == pytest.approx(b.mn2, rel=1e-3)   # setimbang terhadap Mn total, bukan per panggilan
    # pH 7 tanpa penyangga: sebagian kecil tersisih (Fig. 1 [T17]: 12,2 %), kurang karena H⁺ yang dilepas menurunkan pH
    c = oksidasi(replace(air_dengan_ph(7.0), mn2=1e-4), 600)
    assert 0 < c.mn_endap < 0.122e-4 and ph(c) < 7.0


def test_kurva_kapur_lapangan_t2():   # [T2] Tabel 1: pH 3 -> 6,32 pada CaO 0,30 g/L (CaO 56,08 -> Ca(OH)2 ekuivalen ×1,32)
    aat = AAT_T2
    assert abs(ph(aat) - 3.0) < 0.01
    assert abs(ph(oksidasi(tambah_kapur(aat, 0.30 * 1.32), 1800)) - 6.32) < 0.5


def test_konduktivitas_naik_dengan_sulfat():
    assert konduktivitas_us_cm(tambah_asam(Air(), 0.01)) > konduktivitas_us_cm(Air()) + 500


def test_tss_dan_turbiditas_dari_kelas_dan_fe_oh3():
    a = Air(tss_kasar_mg_l=40, tss_halus_mg_l=20, fe_oh3=1e-4)
    assert a.tss_mg_l == pytest.approx(60 + 10.687)
    assert a.turbiditas_ntu == pytest.approx(a.tss_mg_l / 1.5)


def test_campur_linear_besaran_baru():
    c = campur([(1, Air(sulfat=0.01, mn2=2e-4, tss_kasar_mg_l=100)), (3, Air())])
    assert (c.sulfat, c.mn2, c.tss_kasar_mg_l) == pytest.approx((0.0025, 5e-5, 25))


def test_endapan_mn_dan_fe_tidak_larut_kembali():
    a = oksidasi(replace(air_dengan_ph(10.0, {"karbonat": 0.01}), mn2=1e-4, fe3=1e-4), 60)
    assert a.mn_endap > 0.5e-4 and a.fe_oh3 == pytest.approx(1e-4)
    b = oksidasi(tambah_asam(a, 0.02), 60)              # pH turun jauh di bawah 7 (dan di bawah 3,5)
    assert ph(b) < 3.5
    assert b.mn_endap == a.mn_endap and b.fe_oh3 == a.fe_oh3


def test_konduktivitas_kapur_sulfat_netral():
    a = tambah_kapur(tambah_asam(Air(), 0.005), 0.005 * 74.09)   # CaSO₄ 5 mM terlarut, pH netral
    assert abs(ph(a) - 7.0) < 0.1
    assert konduktivitas_us_cm(a) == pytest.approx(2 * (59.5 + 80.0) * 5, rel=0.01)   # 1395 µS/cm dari Ca²⁺ + SO₄²⁻
