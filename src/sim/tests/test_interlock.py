import pytest

from riverguard_sim.interlock import AmbangL1, FailSafeL0, InterlockL1, ambang_l1
from riverguard_sim.kimia import ph
from riverguard_sim.sensor import sensor_default
from riverguard_sim.skenario import MULAI, SKENARIO

NORMAL = {"ph": 7.5, "turbiditas_ntu": 40}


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
        l1.proses(t, {**NORMAL, "turbiditas_ntu": 700})
    assert l1.keputusan == "alih"
    assert l1.proses(10, NORMAL) == (None, None)
    assert l1.proses(69, NORMAL) == (None, None)
    assert l1.proses(70, NORMAL)[0] == "lepas"


def test_l1_turbiditas_227():
    assert AmbangL1().turbiditas_maks == 227.0 and ambang_l1("penambangan").turbiditas_maks == 227.0
    assert ambang_l1("pengolahan").turbiditas_maks == 113.0      # 0,85 × 200 / 1,5
    l1 = InterlockL1()
    assert l1.pelanggaran({**NORMAL, "turbiditas_ntu": 226}) == []
    assert "turbiditas" in l1.pelanggaran({**NORMAL, "turbiditas_ntu": 228})[0]
    assert l1.pelanggaran({**NORMAL, "lain": 900}) == []          # hanya pH dan turbiditas yang diperiksa


def test_l0_tanpa_denyut_aktif_dan_putus_aktif():
    l0 = FailSafeL0(3)
    assert l0.aktif(0)
    l0.denyut(10)
    assert not l0.aktif(12.9) and l0.aktif(13.1)
    l0.denyut(13.2)
    l0.terhubung = False
    assert l0.aktif(13.3)


def _kendali_sensor_l1(sk, durasi_s=300, dt=1.0, seed=0):
    """Loop L1 offline minimal: sumber skenario -> sensor_default -> InterlockL1. Waktu "alih" pertama atau None.
    shortcut: tanpa hidraulika/gerbang simulator; Task 6 menyatukannya kembali dengan simulator.jalankan."""
    sensor, l1, air_lalu, p = sensor_default(seed), InterlockL1(), None, None
    for i in range(int(durasi_s / dt)):
        t = i * dt
        air = SKENARIO[sk](t)
        if air is not air_lalu:     # pH dihitung ulang hanya saat objek Air sumber berganti
            air_lalu, p = air, ph(air)
        n = {"ph": sensor["ph"].baca(p, dt), "turbiditas_ntu": sensor["turbiditas"].baca(air.turbiditas_ntu, dt)}
        if l1.proses(t, n)[0] == "alih":
            return t
    return None


@pytest.mark.parametrize("sk", ["s1", "s3"])   # s1: pH 2,57 [T3]; s3: TSS 1.067 mg/L ≈ 711 NTU [T1]
def test_offline_l1_menahan_lonjakan(sk):
    t = _kendali_sensor_l1(sk)
    assert t is not None and MULAI < t <= MULAI + 36   # alih sebelum air mencapai gerbang (waktu tempuh 36 s)


def test_offline_l1_normal_tidak_alih():
    assert _kendali_sensor_l1("normal") is None
    assert _kendali_sensor_l1("s2") is None      # S2: pH 6,5 dan TSS 112 di dalam ambang L1; Mn hanya lewat lab
