import time

from riverguard_sim.sim_mqtt import Lokasi
from riverguard_sim.simulator import Konfigurasi


def test_gabung_perintah_per_sumber():
    L = Lokasi("uji", "normal", Konfigurasi(gerbang_awal="alih"), 3.0)
    now = time.time()
    assert L.gabung(now) == (None, None)                    # belum ada perintah
    L.l0.denyut(now)
    L.permintaan = {"L1": "lepas", "L2": "alih"}
    assert L.gabung(now) == ("alih", "L2")                   # satu sumber minta alih -> alih
    L.permintaan = {"L1": "lepas", "L2": "lepas"}
    assert L.gabung(now) == ("lepas", "L1+L2")
    assert L.gabung(now + 10) == (None, None)                # heartbeat hilang (L0): lepas ditolak


def test_watchdog_edge():
    L = Lokasi("uji", "normal", Konfigurasi(), 3.0, watchdog_edge=True)
    now = time.time()
    L.l0.denyut(now)
    assert L.l0_aktif(now)                                   # edge belum pernah ada heartbeat
    L.l0_edge.denyut(now)
    assert not L.l0_aktif(now + 1) and L.l0_aktif(now + 5)


def test_ganti_skenario_jam_maju():
    L = Lokasi("uji", "normal", Konfigurasi(), 3.0, t0=1000.0)
    for _ in range(8):
        L.sim.langkah()
    L.permintaan = {"L1": "lepas"}
    L.ganti_skenario("s5")                                   # S5: air normal + gangguan sensor (node)
    assert L.t0 == 1010.0 and L.sim.t == 0 and L.skenario == "s5" and L.permintaan == {}


def test_ganti_skenario_membawa_faktor_debit():
    from riverguard_sim.skenario import MULAI
    L = Lokasi("uji", "normal", Konfigurasi(), 3.0)
    assert L.sim.faktor_debit(MULAI) == 1.0
    L.ganti_skenario("s3")                                   # S3: hujan deras, debit ×6 [T1]
    assert L.sim.faktor_debit(MULAI) == 6.0
