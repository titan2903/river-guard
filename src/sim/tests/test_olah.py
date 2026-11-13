import pytest

from riverguard_sim.kimia import ph
from riverguard_sim.olah import olah_batch
from riverguard_sim.skenario import AIR_S1, AIR_S2

DUA_TAHAP = ["kapur_10", "endap", "asam_8.5", "verifikasi"]


# Menunggu keputusan controller (laporan Task 5): Mn²⁺ terlarut pada pH 10 = 2,6 mg/L (lolos), tetapi endapan Mn kelas
# halus (v_s 2e-5 m/s, pengendapan.py) hanya tersisih 7 % dalam 2 jam pada kedalaman 2 m -> Mn total 13,1 mg/L.
@pytest.mark.xfail(strict=True, reason="endapan Mn kelas halus nyaris tidak mengendap dalam 2 jam (Task 2)")
def test_s2_dua_tahap_mn_lolos():
    h = olah_batch(AIR_S2, "penambangan", seed=1)
    assert h.mn_mg_l < 4 and ph(h.air_akhir) <= 8.7
    assert h.tahap == DUA_TAHAP


def test_s2_alur_dua_tahap_ph_akhir():
    h = olah_batch(AIR_S2, "penambangan", seed=1)
    assert "konduktivitas" in h.verifikasi["pemicu_logam"]
    assert h.tahap[:4] == DUA_TAHAP and ph(h.air_akhir) <= 8.7 and h.asam_mmol_l > 0


def test_s1_tanpa_pemicu_tidak_mungkin():
    h = olah_batch(AIR_S1, "penambangan", seed=1)
    assert "ph" in h.verifikasi["pemicu_logam"] and h.tahap[:4] == DUA_TAHAP
    # pemicu eksplisit menang atas pemicu yang dihitung dari batch
    assert olah_batch(AIR_S1, "penambangan", pemicu=frozenset(), seed=1).tahap[:3] == ["kapur_8.5", "endap", "verifikasi"]


def test_lumpur_dalam_rentang_mend():
    h = olah_batch(AIR_S1, "penambangan", seed=1)
    assert 0.05 <= h.lumpur_kg_m3 <= 5
    assert 0.05 <= h.kapur_g_l <= 2.7    # g/L = kg/m³, rentang MEND [T14]
