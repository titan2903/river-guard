import numpy as np

from riverguard_edge.cv import ROI, fitur, prf


def citra(air_bgr, busa_frac, cahaya=1.0, rona=(1.0, 1.0, 1.0)):
    """Dinding abu-abu + air berwarna di ROI; busa = kolom putih menutupi busa_frac ROI."""
    h, w = 240, 320
    img = np.full((h, w, 3), 150.0)
    y0, y1, x0, x1 = int(ROI[0] * h), int(ROI[1] * h), int(ROI[2] * w), int(ROI[3] * w)
    img[y0:y1, x0:x1] = air_bgr
    img[y0:y1, x0:x0 + round(busa_frac * (x1 - x0))] = 245
    return np.clip(img * cahaya * np.array(rona), 0, 255).astype(np.uint8)


def test_busa_dan_warna_tahan_cahaya():
    for cahaya, rona in ((1.0, (1, 1, 1)), (0.5, (1, 1, 1)), (1.0, (0.8, 0.9, 1.0))):   # gelap, rona hangat (BGR)
        fb, _ = fitur(citra((140, 140, 140), 0.3, cahaya, rona), 0.49)
        assert abs(fb - 0.3) < 0.02
        _, bening = fitur(citra((140, 140, 140), 0, cahaya, rona), 0.49)
        _, biru = fitur(citra((160, 90, 30), 0, cahaya, rona), 0.49)
        assert np.linalg.norm(biru - bening) > 20 > np.linalg.norm(bening - fitur(citra((140, 140, 140), 0), 0.49)[1])


def test_prf():
    r = prf([1, 1, 0, 0], [1, 0, 1, 0])
    assert r["presisi"] == 0.5 and r["recall"] == 0.5 and r["f1"] == 0.5
