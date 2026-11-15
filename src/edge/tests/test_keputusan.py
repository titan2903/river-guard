from riverguard_edge import offline  # noqa: F401  (memasang path src/sim sebelum keputusan diimpor)
from riverguard_edge import keputusan
from riverguard_edge.keputusan import ORANYE_AMBANG, KeputusanL2, masalah


def kamera(oranye=0.0, warna=False):
    return {"kekeruhan_indeks": 0.1, "oranye_indeks": oranye, "muka_air_m": 1.0, "warna_tidak_wajar": warna, "umur_s": 1.0}


def test_alih_lalu_lepas_setelah_tahan():
    k = KeputusanL2(tahan_s=60)
    assert not k.proses(0, []) and k.keputusan is None
    assert k.proses(1, masalah({"macet"}, False, 0.0, -0.1)) and k.keputusan == "alih" and "macet" in k.alasan
    assert not k.proses(30, []) and k.keputusan == "alih"        # belum 60 s normal
    assert k.proses(91, []) and k.keputusan == "lepas"


def test_fouling_tidak_mengalihkan():
    assert masalah({"fouling"}, False, 0.0, -0.1, kamera()) == []
    assert masalah(set(), True, -0.2, -0.1)[0].startswith("anomali")


def test_keputusan_oranye_alih():
    assert masalah(set(), False, 0.0, -0.1, kamera(ORANYE_AMBANG - 0.05)) == []
    m = masalah(set(), False, 0.0, -0.1, kamera(ORANYE_AMBANG + 0.05))
    assert m and m[0].startswith("kamera_oranye")
    k = KeputusanL2()
    assert k.proses(0, m) and k.keputusan == "alih"
    assert masalah(set(), False, 0.0, -0.1, kamera(warna=True))     # warna tidak wajar juga mengalihkan


def test_ambang_cadangan_sama_dengan_simulator():
    """Container edge tidak membawa riverguard_sim: nilai cadangan harus ikut verifikasi.ORANYE_AMBANG."""
    from riverguard_sim.verifikasi import ORANYE_AMBANG as acuan
    assert keputusan._ORANYE_CADANGAN == acuan


def test_kamera_tidak_memperpanjang_alih_saat_gerbang_tutup():
    """Gerbang tertutup: kamera menilai isi KP4 (air yang ditahan), jadi tidak menahan gerbang lagi (review scene I-3)."""
    for kam in (kamera(ORANYE_AMBANG + 0.2), kamera(warna=True)):
        assert masalah(set(), False, 0.0, -0.1, kam, gerbang_tutup=True) == []
        assert masalah(set(), False, 0.0, -0.1, kam, gerbang_tutup=False)
    assert masalah({"macet"}, False, 0.0, -0.1, kamera(ORANYE_AMBANG + 0.2), gerbang_tutup=True) == ["sensor pH macet"]


def test_alih_karena_kamera_ditahan_minimal_tahan_kamera_s():
    """Ronde 2: alih karena kamera ditahan ≥ TAHAN_KAMERA_S jam dinding (kamera tidak melihat air masuk saat tutup)."""
    from riverguard_edge.keputusan import TAHAN_KAMERA_S
    k = KeputusanL2(tahan_s=60)
    m = masalah(set(), False, 0.0, -0.1, kamera(ORANYE_AMBANG + 0.1))
    assert k.proses(0, m, jam=1000.0) and k.keputusan == "alih"
    assert not k.proses(1, [], jam=1001.0)                         # gerbang tertutup: kamera tidak lagi bermasalah
    assert not k.proses(200, [], jam=1000.0 + TAHAN_KAMERA_S - 1) and k.keputusan == "alih"   # 60 s lewat, tahan kamera belum
    assert k.proses(201, [], jam=1000.0 + TAHAN_KAMERA_S) and k.keputusan == "lepas"
    k = KeputusanL2(tahan_s=60)                                    # masalah lain: tetap 60 s
    assert k.proses(0, masalah({"macet"}, False, 0.0, -0.1), jam=1000.0)
    assert not k.proses(1, [], jam=1001.0)
    assert k.proses(61, [], jam=1061.0) and k.keputusan == "lepas"


def test_muka_kamera_maks_sama_dengan_rentang_latih():
    """Ronde 4: batas atas rentang latih kamera = dataset_citra.MUKA_AIR_M[1] (cadangan untuk container edge)."""
    from riverguard_sim.dataset_citra import MUKA_AIR_M
    assert keputusan._MUKA_KAMERA_MAKS_CADANGAN == keputusan.MUKA_KAMERA_MAKS_M == MUKA_AIR_M[1]
