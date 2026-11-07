import random

from riverguard_edge.drift import DeteksiSensor


def jalan(n, ph, ec, d=None, dt=1.25, seed=0):
    """ph(t), ec(t) -> himpunan status yang pernah aktif."""
    rng, d, pernah = random.Random(seed), d or DeteksiSensor(), set()
    for i in range(n):
        t = i * dt
        pernah |= d.proses(t, ph(t) + rng.gauss(0, 0.02), ec(t) + rng.gauss(0, 5))
    return pernah, d


def test_sehat_tanpa_alarm():
    assert jalan(8000, lambda t: 7.5, lambda t: 1400)[0] == set()


def test_macet():
    d = DeteksiSensor()
    pernah = set()
    for i in range(100):
        pernah |= d.proses(i * 1.25, 7.31, 1400.0)   # nilai beku persis
    assert "macet" in pernah


def test_drift_tanpa_perubahan_konduktivitas():
    pernah, _ = jalan(6000, lambda t: 7.5 - 0.5 * t / 3600, lambda t: 1400)
    assert "drift" in pernah


def test_ph_turun_dengan_konduktivitas_naik_bukan_drift():
    pernah, _ = jalan(6000, lambda t: 7.5 - 0.5 * t / 3600, lambda t: 1400 + 100 * t / 3600)
    assert "drift" not in pernah
