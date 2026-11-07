from riverguard_sim.dataset_citra import INTENSITAS, RONA, buat
from riverguard_sim.tampilan import delta_e, lab, srgb


def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def test_warna_tampak_mengikuti_corak():
    assert srgb({}) == "#ffffff"
    r, g, b = _rgb(srgb({"MO": 2}))    # metil jingga: menyerap biru -> kuning
    assert r > b
    r, g, b = _rgb(srgb({"MB": 2}))    # metilen biru: menyerap merah -> biru/sian
    assert b > r


def test_lab_delta_e():
    assert all(abs(x - y) < 0.1 for x, y in zip(lab("#ff0000"), (53.24, 80.09, 67.20)))   # nilai rujukan CIELAB sRGB
    assert delta_e("#ffffff") < 0.05                                                     # sisa pembulatan matriks
    assert delta_e("#433743") > delta_e(srgb({"MO": 1.8}))   # air gelap keabuan tetap "berwarna"


def test_uji_di_luar_rentang_latih():
    d = buat(200, seed=3)
    latih = [s for s in d if s["split"] == "latih"]
    uji = [s for s in d if s["split"] == "uji"]
    assert len(uji) == 50 and len({s["id"] for s in d}) == 200
    lo, hi = INTENSITAS[0]
    assert all(lo <= s["intensitas"] <= hi for s in latih)
    assert all(not (lo < s["intensitas"] < hi) for s in uji)
    lo, hi = RONA[0]
    assert all(not (lo < s["rona"] < hi) for s in uji)
    assert buat(20, seed=3) == buat(20, seed=3)   # dapat diulang
