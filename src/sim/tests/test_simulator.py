import pytest

from riverguard_sim.kimia import ph
from riverguard_sim.sensor import SensorOrde1
from riverguard_sim.simulator import Konfigurasi, Simulator, jalankan
from riverguard_sim.skenario import AIR_S1, AIR_S2, LAMA, MULAI, SKENARIO

CFG = Konfigurasi()


def test_ph_awal_s1_s2_sama():
    assert abs(ph(AIR_S1) - 2.0) < 1e-6 and abs(ph(AIR_S2) - 2.0) < 1e-6


def test_tanpa_kendali_seluruh_lonjakan_lolos_ke_sungai():
    sim = jalankan(CFG, SKENARIO["s1"], durasi_s=MULAI + LAMA + 200)
    assert sim.total["sungai_tidak_memenuhi_m3"] == pytest.approx(CFG.q * LAMA, rel=0.01)


def test_gerbang_alih_sejak_awal_tidak_ada_yang_lolos():
    cfg = Konfigurasi(gerbang_awal="alih")
    sim = jalankan(cfg, SKENARIO["s1"], durasi_s=MULAI + LAMA + 200)
    assert sim.total["sungai_tidak_memenuhi_m3"] == 0
    assert sim.tangki_m3 == pytest.approx(CFG.q * sim.t, rel=0.01)


def test_waktu_tempuh_plug_flow():
    # air asam masuk di t = MULAI, tiba di titik ukur setelah x_sensor / v
    sim = Simulator(CFG, SKENARIO["s1"])
    while sim.kebenaran()["titik_ukur"]["ph"] > 3:
        sim.langkah()
    assert sim.t == pytest.approx(MULAI + CFG.x_sensor / CFG.v, abs=CFG.dt)


def test_volume_lolos_bila_gerbang_diperintah_tepat_saat_tiba_di_gerbang():
    # perintah tepat saat air asam tiba di gerbang -> yang lolos ~ volume selama setengah waktu aktuasi
    tiba = MULAI + CFG.L / CFG.v
    def kendali(sim):
        if sim.t >= tiba:
            sim.perintah_gerbang("alih")
    sim = jalankan(CFG, SKENARIO["s1"], MULAI + LAMA + 200, kendali)
    assert sim.total["sungai_tidak_memenuhi_m3"] == pytest.approx(CFG.q * CFG.t_aktuasi / 2, rel=0.15)


def test_tangki_penuh_meluap():
    cfg = Konfigurasi(gerbang_awal="alih", kapasitas_tangki_m3=1.0)
    sim = jalankan(cfg, SKENARIO["normal"], 600)
    assert sim.tangki_m3 == pytest.approx(1.0) and sim.total["luapan_m3"] > 0


def test_sensor_t90():
    s = SensorOrde1(t90=15)
    s.baca(0.0, 1.0)
    t, y = 0.0, 0.0
    while y < 0.9:
        y = s.baca(1.0, 0.25)
        t += 0.25
    assert t == pytest.approx(15, abs=0.25)


def test_sensor_macet_membeku():
    s = SensorOrde1(t90=0)
    s.baca(7.0, 1)
    s.macet = True
    assert s.baca(2.0, 1) == 7.0
