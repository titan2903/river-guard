from riverguard_edge.anomali import KONFIRMASI, Anomali
from riverguard_edge.offline import telemetri
from riverguard_sim.skenario import AIR_S1, normal_bervariasi


def test_anomali_s1_terdeteksi_normal_tidak():
    a = Anomali()
    normal = [a.proses(n)[0] for _, n, _ in telemetri(normal_bervariasi(42), 900, 42)]
    assert not any(normal)
    a = Anomali()
    s1 = [a.proses(n)[0] for _, n, _ in telemetri(lambda t: AIR_S1, 120, 42)]
    assert all(s1[KONFIRMASI + 10:])     # setelah respons sensor


def test_gerbang_tertutup_bukan_anomali():
    """Debit 0 dan KP4 terisi = keadaan operasi; bila dianggap anomali, L2 menahan "alih" terus."""
    a = Anomali()
    assert not any(a.proses(n)[0] for _, n, _ in telemetri(normal_bervariasi(42), 3600, 42, gerbang=lambda t: "alih"))
