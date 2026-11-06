import pytest

from riverguard_sim.interlock import AmbangL1, FailSafeL0, InterlockL1
from riverguard_sim.kimia import kurva_titrasi
from riverguard_sim.sensor import sensor_default
from riverguard_sim.spektral import ptco_dari_kanal
from riverguard_sim.simulator import Konfigurasi, jalankan
from riverguard_sim.skenario import S11, SKENARIO

NORMAL = {"ph": 7.5, "suhu_c": 28, "turbiditas_ntu": 20, "warna_ptco": 80}


def test_l1_butuh_konfirmasi_lalu_alih():
    l1 = InterlockL1()
    assert l1.proses(0, {**NORMAL, "ph": 2}) == (None, None)
    assert l1.proses(2.9, {**NORMAL, "ph": 2}) == (None, None)
    keputusan, alasan = l1.proses(3.0, {**NORMAL, "ph": 2})
    assert keputusan == "alih" and "pH" in alasan


def test_l1_lonjakan_singkat_tidak_memicu():
    l1 = InterlockL1()
    l1.proses(0, {**NORMAL, "ph": 2})
    l1.proses(1, NORMAL)            # pulih sebelum konfirmasi
    assert l1.proses(3.5, {**NORMAL, "ph": 2}) == (None, None)


def test_l1_kembali_lepas_setelah_tahan():
    l1 = InterlockL1(AmbangL1(tahan_s=60))
    for t in range(0, 10):
        l1.proses(t, {**NORMAL, "warna_ptco": 350})
    assert l1.keputusan == "alih"
    assert l1.proses(10, NORMAL) == (None, None)
    assert l1.proses(69, NORMAL) == (None, None)
    assert l1.proses(70, NORMAL)[0] == "lepas"


def test_l0_tanpa_denyut_aktif_dan_putus_aktif():
    l0 = FailSafeL0(3)
    assert l0.aktif(0)
    l0.denyut(10)
    assert not l0.aktif(12.9) and l0.aktif(13.1)
    l0.denyut(13.2)
    l0.terhubung = False
    assert l0.aktif(13.3)


def _kendali_sensor_l1(seed=0):
    sensor, l1 = sensor_default(seed), InterlockL1()
    def kendali(sim):
        tu = sim.kebenaran()["titik_ukur"]
        n = {"ph": sensor["ph"].baca(tu["ph"], sim.cfg.dt), "suhu_c": tu["suhu"],
             "turbiditas_ntu": tu["turbiditas_ntu"], "warna_ptco": ptco_dari_kanal(sensor["warna"].baca(tu["zat_warna"]))}
        keputusan, _ = l1.proses(sim.t, n)
        if keputusan:
            sim.perintah_gerbang(keputusan)
    return kendali


@pytest.mark.parametrize("sk", ["s1", "s2"])
def test_offline_l1_menahan_lonjakan(sk):
    # Gerbang mulai "lepas"; sensor pH t90 = 15 s + L1: L = L_min, jadi tidak ada air asam yang lolos
    sim = jalankan(Konfigurasi(), SKENARIO[sk], 1200, _kendali_sensor_l1())
    assert sim.total["sungai_tidak_memenuhi_m3"] == 0 and sim.tangki_m3 > 0


@pytest.mark.parametrize("fouling, lolos", [(2.0, False), (10.0, True)])
def test_offline_l1_fouling(fouling, lolos):
    # S10. Untuk lonjakan besar (7,5 -> 2), ambang 6,3 terlewati jauh sebelum t90, jadi fouling 2x masih tertahan;
    # baru fouling berat yang membuat deteksi + aktuasi melebihi waktu tempuh titik ukur -> gerbang.
    sensor_f = sensor_default(0)
    sensor_f["ph"].faktor_fouling = fouling
    l1 = InterlockL1()
    def kendali(sim):
        tu = sim.kebenaran()["titik_ukur"]
        keputusan, _ = l1.proses(sim.t, {"ph": sensor_f["ph"].baca(tu["ph"], sim.cfg.dt)})
        if keputusan:
            sim.perintah_gerbang(keputusan)
    sim = jalankan(Konfigurasi(), SKENARIO["s1"], 1200, kendali)
    assert (sim.total["sungai_tidak_memenuhi_m3"] > 0) == lolos


def test_s11_c_ditahan_ab_dilepas_dan_a_penyangga_kuat():
    hasil = {}
    for lok in S11:
        sim = jalankan(Konfigurasi(gerbang_awal="alih"), SKENARIO[lok], 200, _kendali_sensor_l1())
        hasil[lok] = sim.target
    assert hasil == {"s11-a": 0.0, "s11-b": 0.0, "s11-c": 1.0}
    ph_setelah_1mM = {lok: dict(map(tuple, kurva_titrasi(air)))[1.0] for lok, (_, air) in S11.items()}
    assert ph_setelah_1mM["s11-a"] > 6.5 and ph_setelah_1mM["s11-b"] < 3.5
