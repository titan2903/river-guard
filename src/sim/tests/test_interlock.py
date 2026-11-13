import pytest

from riverguard_sim.interlock import AmbangL1, FailSafeL0, InterlockL1, ambang_l1
from riverguard_sim.simulator import Konfigurasi, jalankan, kendali_l1
from riverguard_sim.skenario import FAKTOR_DEBIT, LAMA, MULAI, SKENARIO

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


@pytest.mark.parametrize("sk", ["s1", "s3"])   # s1: pH 2,57 [T3]; s3: TSS 1.067 mg/L ≈ 711 NTU [T1], debit ×6
def test_offline_l1_menahan_lonjakan(sk):
    # gerbang mulai "lepas"; sensor + L1 menutup gerbang sebelum air mencapainya (waktu tempuh 36 s)
    sim = jalankan(Konfigurasi(), SKENARIO[sk], MULAI + 300, kendali_l1(), FAKTOR_DEBIT[sk])
    assert sim.total["lolos_m3"] == 0 and sim.kolam_m3 > 0


def test_offline_l1_normal_tidak_alih():
    assert jalankan(Konfigurasi(), SKENARIO["normal"], 600, kendali_l1()).total["kolam_m3"] == 0
    # S2: pH 6,5 dan TSS 112 di dalam ambang L1 -> lolos ke sungai; Mn 14 > 4 mg/L hanya terdeteksi lewat lab
    # (risiko yang dinyatakan, §8 proposal)
    s2 = jalankan(Konfigurasi(), SKENARIO["s2"], MULAI + LAMA + 100, kendali_l1()).total
    assert s2["kolam_m3"] == 0 and s2["lolos_m3"] == pytest.approx(Konfigurasi().q * LAMA, rel=0.01)


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_offline_l1_fouling(seed):
    # S10: fouling memperpanjang t90 sensor pH dan turbiditas. Lonjakan S1 jauh melewati ambang, jadi fouling 2× masih
    # tertahan; ×10 pun hampir tidak menembus L1 (lolos 0–0,005 m³, bergantung derau), baru ×20 membuat deteksi +
    # aktuasi jelas melebihi waktu tempuh titik ukur -> gerbang (lolos ±0,3 m³).
    def lolos(f):
        return jalankan(Konfigurasi(), SKENARIO["s1"], MULAI + 300, kendali_l1(seed, f)).total["lolos_m3"]
    assert lolos(2.0) == 0 and lolos(20.0) > 0.1
