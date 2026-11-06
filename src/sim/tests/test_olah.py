from riverguard_sim.kimia import campur
from riverguard_sim.olah import olah_batch
from riverguard_sim.skenario import AIR_NORMAL, AIR_S1, AIR_S2, S11


def test_s1_tangki_dinetralkan_dan_lepas():
    tangki = campur([(8.0, AIR_S1), (2.0, AIR_NORMAL)])
    h = olah_batch(tangki, 1200, seed=1)
    assert h.dosis_al_mg_l is not None and h.verifikasi["keputusan"] == "lepas"


def test_s2_butuh_basa_jauh_lebih_banyak_dari_s1():
    s1 = olah_batch(AIR_S1, 1200, seed=1)
    s2 = olah_batch(AIR_S2, 1200, seed=1)
    assert s2.basa_mmol_l > 3 * s1.basa_mmol_l   # penyangga fosfat 50 mmol/L
    assert s2.fase_s["netralisasi"] > 0 and s2.t_siklus_s >= s2.fase_s["netralisasi"] + 1520


def test_s11_c_tetap_gagal_karena_warna_dan_cod_terlarut():
    # koagulasi tidak cukup untuk zat warna/COD terlarut (§4.5) -> kembali ke IPAL
    h = olah_batch(S11["s11-c"][1], 1200, seed=1)
    assert h.verifikasi["keputusan"] == "tolak"
    assert h.verifikasi["kelas_sensor"]["cod_mg_l"] in ("abu", "gagal")   # sensor ±10%; bila abu, lab menolak
    assert h.air_akhir.cod_mg_l > 115
