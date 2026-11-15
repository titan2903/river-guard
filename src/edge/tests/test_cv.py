import json
import os
import random
import shutil
import subprocess

import cv2
import numpy as np
import pytest

from riverguard_edge import offline  # noqa: F401  (memasang path src/sim)
from riverguard_edge.bench import citra_sintetis
from riverguard_edge.cv import _root, analisis, fitur
from riverguard_edge.keputusan import ORANYE_AMBANG
from riverguard_sim import skenario
from riverguard_sim.dataset_citra import buat, sampel, tulis
from riverguard_sim.tampilan import M_FE

MODEL = json.loads((_root() / "src/edge/riverguard_edge/model/cv.json").read_text())
DATA = _root() / "data" / "citra"


def test_fitur_tahan_cahaya_sintetis():
    """Garis air dan warna air (setelah white balance panel putih) tidak bergantung pada intensitas/rona cahaya."""
    acuan = fitur(citra_sintetis(130))
    for cahaya in ((0.5, 0.5, 0.5), (0.8, 0.9, 1.0), (1.0, 0.9, 0.7)):
        x = fitur(citra_sintetis(130, cahaya=cahaya))
        assert abs(x["px"] - acuan["px"]) < 0.5 and np.linalg.norm(x["lab"] - acuan["lab"]) < 3
    assert abs(fitur(citra_sintetis(160))["px"] - acuan["px"] - 30) < 0.5
    assert fitur(citra_sintetis(130, keruh=0.9))["kontras"] < acuan["kontras"] - 0.3


def _air(a):
    return {"fe_mg_l": a.fe_oh3 * M_FE * 1000, "tss": a.tss_kasar_mg_l + a.tss_halus_mg_l}


@pytest.fixture(scope="module")
def render(tmp_path_factory):
    """Render kecil di tmp: pasangan mirip S4 / air normal (cahaya & pose sama, di luar rentang latih) + 40 citra uji
    bila data/citra lengkap belum dirender. Dilewati hanya bila npm atau Chrome tidak ada (render-citra.mjs memakai env
    CHROME, default google-chrome); render yang gagal = tes gagal."""
    if not shutil.which("npm") or not shutil.which(os.environ.get("CHROME", "google-chrome")):
        pytest.skip("renderer tidak tersedia: perlu npm dan Chrome (env CHROME atau google-chrome)")
    d = tmp_path_factory.mktemp("citra")
    pasangan = [sampel(i, "uji", random.Random(5), **_air(a)) | {"id": n}
                for i, (n, a) in enumerate((("s4", skenario.AIR_S4), ("normal", skenario.AIR_NORMAL)))]
    penuh = (DATA / "label.csv").exists() and len(list((DATA / "img").glob("uji-*.png"))) >= 100
    tulis(pasangan + ([] if penuh else buat(40, 7, porsi_uji=1.0)), d)
    r = subprocess.run(["npm", "run", "-s", "citra", "--", str(d)], cwd=_root() / "src" / "scene3d", capture_output=True, text=True)
    assert r.returncode == 0, f"render gagal:\n{r.stderr[-2000:]}"
    return d, (DATA if penuh else d)


def test_cv_muka_air_mae_kurang_dari_5cm(render):
    import csv
    _, data = render
    bs = [b for b in csv.DictReader(open(data / "label.csv")) if b["split"] == "uji"]
    galat = [abs(analisis(cv2.imread(str(data / "img" / f"{b['id']}.png")), MODEL)["muka_air_m"] - float(b["muka_air_m"]))
             for b in bs]
    assert len(galat) >= 40 and np.mean(galat) < 0.05


def test_oranye_s4_di_atas_ambang_normal_di_bawah(render):
    d, _ = render
    s4, normal = (analisis(cv2.imread(str(d / "img" / f"{n}.png")), MODEL)["oranye_indeks"] for n in ("s4", "normal"))
    assert s4 > ORANYE_AMBANG > normal
    assert abs(MODEL["oranye_ambang"] - ORANYE_AMBANG) < 5e-4     # verifikasi.ORANYE_AMBANG = hasil latih cv.json


def test_modul_runtime_dapat_diimpor_di_container():
    """Container edge hanya berisi /app/riverguard_edge (Dockerfile): impor tidak boleh bergantung pada struktur repo.
    Memakai image yang sudah di-build (docker compose build); dilewati bila Docker/image tidak ada."""
    if not shutil.which("docker") or subprocess.run(["docker", "image", "inspect", "edge-edge"], capture_output=True).returncode:
        pytest.skip("image edge-edge belum ada")
    r = subprocess.run(["docker", "run", "--rm", "--entrypoint", "python", "edge-edge", "-c",
                        "import riverguard_edge.node_l2, riverguard_edge.bench"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
