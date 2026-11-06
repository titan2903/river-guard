import pytest

from riverguard_sim.interlock import InterlockL1
from riverguard_sim.sensor import sensor_default
from riverguard_sim.simulator import Konfigurasi, jalankan
from riverguard_sim.skenario import LAMA, LAMA_S7, MULAI, SKENARIO
from riverguard_sim.spektral import ptco_dari_kanal


def kendali_l1(seed=0, fouling=1.0):
    s, l1 = sensor_default(seed), InterlockL1()
    s["ph"].faktor_fouling = fouling
    def k(sim):
        tu = sim.kebenaran()["titik_ukur"]
        n = {"ph": s["ph"].baca(tu["ph"], sim.cfg.dt), "suhu_c": tu["suhu"], "turbiditas_ntu": tu["turbiditas_ntu"],
             "warna_ptco": ptco_dari_kanal(s["warna"].baca(tu["zat_warna"]))}
        keputusan, _ = l1.proses(sim.t, n)
        if keputusan:
            sim.perintah_gerbang(keputusan)
    return k


def test_s1_siklus_penuh_tangki_diolah_lalu_dilepas():
    cfg = Konfigurasi(olah_otomatis=True, seed=1)
    sim = jalankan(cfg, SKENARIO["s1"], 3 * 3600, kendali_l1())
    t = sim.total
    assert t["sungai_tidak_memenuhi_m3"] == 0
    assert t["batch_selesai"] == 1 and t["salah_lepas_m3"] == 0
    assert t["dilepas_setelah_olah_m3"] == pytest.approx(t["tangki_m3"], rel=1e-6)
    assert sim.fase == "menampung" and sim.tangki_m3 == 0
    assert t["basa_mol"] > 0 and t["pac_al_g"] > 0


def test_s11_c_dikembalikan_ke_ipal():
    cfg = Konfigurasi(olah_otomatis=True, seed=1, gerbang_awal="alih")
    # air C terus-menerus: tangki hanya diolah bila aliran kembali normal -> pakai sumber C selama 10 menit
    from riverguard_sim.skenario import AIR_NORMAL, S11
    c = S11["s11-c"][1]
    sim = jalankan(cfg, lambda t: c if t < 600 else AIR_NORMAL, 6 * 3600, kendali_l1())
    t = sim.total
    assert t["batch_selesai"] == 1 and t["kembali_ipal_m3"] > 0 and t["dilepas_setelah_olah_m3"] == 0


def test_s7_tangki_penuh_alarm_dan_luapan_tercatat():
    cfg = Konfigurasi(olah_otomatis=True, seed=1)
    sim = jalankan(cfg, SKENARIO["s7"], MULAI + LAMA_S7 + 600, kendali_l1())
    t = sim.total
    assert t["alarm_tangki"] >= 1
    assert t["luapan_m3"] == pytest.approx(1200 / 86400 * LAMA_S7 - 150, rel=0.05)
    assert t["sungai_tidak_memenuhi_m3"] == pytest.approx(t["luapan_m3"], rel=0.02)   # luapan = air asam ke sungai


def test_batch_dibatalkan_bila_air_masuk_saat_diolah():
    cfg = Konfigurasi(olah_otomatis=True, seed=1)
    dua = lambda t: SKENARIO["s1"](t) if t < 3000 else SKENARIO["s1"](t - 2400)   # lonjakan kedua di tengah olah
    sim = jalankan(cfg, dua, 4 * 3600, kendali_l1())
    assert sim.total["batch_batal"] >= 1
