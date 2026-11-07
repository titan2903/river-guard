from riverguard_edge.keputusan import KeputusanL2, masalah


def test_alih_lalu_lepas_setelah_tahan():
    k = KeputusanL2(tahan_s=60)
    assert not k.proses(0, []) and k.keputusan is None
    assert k.proses(1, masalah({"macet"}, False, 0.0, -0.1)) and k.keputusan == "alih" and "macet" in k.alasan
    assert not k.proses(30, []) and k.keputusan == "alih"        # belum 60 s normal
    assert k.proses(91, []) and k.keputusan == "lepas"


def test_fouling_dan_warna_kamera_tidak_mengalihkan():
    assert masalah({"fouling"}, False, 0.0, -0.1, {"ada_busa": False, "busa": 0.0, "warna_tidak_wajar": True}) == []
    assert masalah(set(), True, -0.2, -0.1)[0].startswith("anomali")
