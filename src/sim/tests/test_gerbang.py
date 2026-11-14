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


def test_jeda_cpu_simulator_menggeser_denyut_l0():
    from riverguard_sim.interlock import FailSafeL0
    from riverguard_sim.sim_mqtt import geser_denyut
    l0 = FailSafeL0(3.0)
    geser_denyut(l0, 5.0)
    assert l0.terakhir is None                               # belum pernah ada denyut: tetap L0
    l0.denyut(100.0)
    geser_denyut(l0, 5.0)                                    # olah_batch menahan loop 5 s
    assert not l0.aktif(107.9) and l0.aktif(108.1)


def test_oranye_kamera_l2_kedaluwarsa_diabaikan():
    from riverguard_sim.sim_mqtt import KAMERA_KEDALUWARSA_S
    L = Lokasi("uji", "normal", Konfigurasi(gerbang_awal="alih"), 3.0)
    now = time.time()
    assert L.oranye(now) == 0.0                                  # belum ada l2/status
    L.kamera = (0.32, now)
    assert L.oranye(now + 1) == 0.32
    assert L.oranye(now + KAMERA_KEDALUWARSA_S + 0.1) == 0.0      # sama dengan aturan node_l2


def test_ganti_skenario_membuang_bacaan_kamera():
    L = Lokasi("uji", "normal", Konfigurasi(), 3.0)
    L.kamera = (0.9, time.time())                            # oranye dari skenario sebelumnya
    L.ganti_skenario("s5")
    assert L.oranye(time.time()) == 0.0


def test_kamera_di_luar_rentang_tidak_jadi_pemicu():
    """Ronde 4: l2/status.kamera.di_luar_rentang (muka air > rentang latih kamera) -> oranye tidak dipakai pemicu logam."""
    from riverguard_sim.sim_mqtt import baca_l2
    L = Lokasi("uji", "normal", Konfigurasi(gerbang_awal="alih"), 3.0)
    baca_l2(L, {"kamera": {"oranye_indeks": 0.45, "di_luar_rentang": True}})
    assert L.oranye(time.time()) == 0.0
    baca_l2(L, {"kamera": {"oranye_indeks": 0.45, "di_luar_rentang": False}})
    assert L.oranye(time.time()) == 0.45
    baca_l2(L, {"kamera": {"oranye_indeks": 0.30}})                 # pesan lama tanpa penanda: tetap dipakai
    assert L.oranye(time.time()) == 0.30
