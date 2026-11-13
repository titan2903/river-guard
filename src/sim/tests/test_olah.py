from riverguard_sim.kimia import ph
from riverguard_sim.olah import olah_batch
from riverguard_sim.skenario import AIR_S1, AIR_S2
from riverguard_sim.verifikasi import KriteriaLepas

DUA_TAHAP = ["kapur_10.5", "endap", "asam_8.5", "verifikasi"]


def test_s2_dua_tahap_mn_lolos():
    h = olah_batch(AIR_S2, "penambangan", seed=1)
    assert h.mn_mg_l < 4 and ph(h.air_akhir) <= 8.7
    assert h.tahap == DUA_TAHAP


def test_s2_alur_dua_tahap_ph_akhir():
    h = olah_batch(AIR_S2, "penambangan", seed=1)
    assert "konduktivitas" in h.verifikasi["pemicu_logam"]
    assert h.tahap[:4] == DUA_TAHAP and ph(h.air_akhir) <= 8.7 and h.asam_mmol_l > 0
    assert h.flokulan_mg_l < 4          # jar 0,1 m: dosis terendah yang memenuhi


def test_s1_tanpa_pemicu_tidak_mungkin():
    h = olah_batch(AIR_S1, "penambangan", seed=1)
    assert "ph" in h.verifikasi["pemicu_logam"] and h.tahap[:4] == DUA_TAHAP
    # pemicu eksplisit menang atas pemicu yang dihitung dari batch
    assert olah_batch(AIR_S1, "penambangan", pemicu=frozenset(), seed=1).tahap[:3] == ["kapur_8.5", "endap", "verifikasi"]


def test_lumpur_dalam_rentang_mend():
    h = olah_batch(AIR_S1, "penambangan", seed=1)
    assert 0.05 <= h.lumpur_kg_m3 <= 5
    assert 0.05 <= h.kapur_g_l <= 2.7    # g/L = kg/m³, rentang MEND [T14]
    assert h.verifikasi["keputusan_akhir"] == "lepas"


def test_t_siklus_memuat_jeda_lab_kedua_siklus():
    h = olah_batch(AIR_S2, "penambangan", seed=1, kr=KriteriaLepas(margin_lab=0.001))   # lab dipaksa gagal
    assert h.tahap == DUA_TAHAP * 2 and h.verifikasi["keputusan_akhir"] == "kembali"
    assert h.t_lab_s >= 2 * 2 * 3600 and h.t_lab_s > h.verifikasi["uji_lab"]["jeda_s"]   # jeda lab Fe/Mn 2–4 jam
    assert h.t_siklus_s == h.t_netralisasi_s + h.t_endap_s + h.t_lab_s
    harian = olah_batch(AIR_S2, "penambangan", pemicu={"harian"}, seed=1)                # lab tindak lanjut saja
    assert harian.verifikasi["lab_tanpa_tahan"] and harian.t_lab_s == 0
