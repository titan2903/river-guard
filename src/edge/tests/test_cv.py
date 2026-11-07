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


def test_modul_runtime_dapat_diimpor_di_container():
    """Container edge hanya berisi /app/riverguard_edge (Dockerfile): impor tidak boleh bergantung pada struktur repo.
    Memakai image yang sudah di-build (docker compose build); dilewati bila Docker/image tidak ada."""
    import shutil
    import subprocess
    import pytest
    if not shutil.which("docker") or subprocess.run(["docker", "image", "inspect", "edge-edge"], capture_output=True).returncode:
        pytest.skip("image edge-edge belum ada")
    r = subprocess.run(["docker", "run", "--rm", "--entrypoint", "python", "edge-edge", "-c",
                        "import riverguard_edge.node_l2, riverguard_edge.bench"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
