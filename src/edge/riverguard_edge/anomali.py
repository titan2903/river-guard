"""Deteksi anomali multivariat L2 (proposal §4.6): Isolation Forest pada fitur telemetri, diekspor ke ONNX.

Fitur: pH, konduktivitas, turbiditas, debit, muka air KP4 (telemetri/1). Konduktivitas membuat air asam tambang
yang lolos ambang pH L1 (S2: pH 6,5 dengan sulfat dan Mn tinggi) tetap tampak sebagai anomali.

    python -m riverguard_edge.anomali     # latih + ekspor model/anomali.onnx + model/anomali.json (ambang)

Data latih/validasi = air normal bervariasi (riverguard_sim.skenario.normal_bervariasi, ASUMSI) lewat simulator dan
sensor virtual, dengan jadwal gerbang acak (`_gerbang`): debit 0 (gerbang tertutup) dan muka air KP4 0,8–2,47 m
(muka dasar + isi) adalah keadaan operasi normal, bukan anomali kualitas air.
Seed: latih 1000–1009, validasi 2000–2004 (24 jam), uji (S9, evaluasi_l2) 0–19. Ambang ditetapkan dari validasi
sebelum pengujian: skor minimum validasi − 0,01 (nol alarm pada validasi), dengan konfirmasi KONFIRMASI pesan berturut-turut.
"""
import json
import random
from bisect import bisect
from pathlib import Path

import numpy as np

MODEL = Path(__file__).parent / "model"
NAMA_FITUR = ["ph", "konduktivitas_us_cm", "turbiditas_ntu", "debit_m3_hari", "muka_air_m"]
KONFIRMASI = 8      # pesan (8 × 1,25 s = 10 s)


def fitur(nilai: dict) -> list[float]:
    return [float(nilai[k]) for k in NAMA_FITUR]


def sesi_onnx(path):
    """Sesi ONNX Runtime untuk edge: CPU, satu utas (latensi stabil), tanpa telemetri ORT ke luar."""
    import onnxruntime as ort
    ort.disable_telemetry_events()
    o = ort.SessionOptions()
    o.intra_op_num_threads = o.inter_op_num_threads = 1
    return ort.InferenceSession(str(path), o, providers=["CPUExecutionProvider"])


class Anomali:
    """Inferensi ONNX Runtime + konfirmasi berturut-turut."""

    def __init__(self, dir_model=MODEL):
        self.sesi = sesi_onnx(Path(dir_model) / "anomali.onnx")
        self.ambang = json.loads((Path(dir_model) / "anomali.json").read_text())["ambang"]
        self.masuk = self.sesi.get_inputs()[0].name
        self.berturut = 0

    def skor_batch(self, x) -> np.ndarray:
        return self.sesi.run(["scores"], {self.masuk: np.asarray(x, dtype=np.float32)})[0].ravel()

    def skor(self, nilai: dict) -> float:
        return float(self.skor_batch([fitur(nilai)])[0])

    def konfirmasi(self, skor: float) -> bool:
        """Anomali aktif bila skor < ambang pada KONFIRMASI pesan berturut-turut."""
        self.berturut = self.berturut + 1 if skor < self.ambang else 0
        return self.berturut >= KONFIRMASI

    def proses(self, nilai: dict) -> tuple[bool, float]:
        s = self.skor(nilai)
        return self.konfirmasi(s), s


def _gerbang(seed, jam=24):
    """Jadwal gerbang acak (ASUMSI): berganti lepas/alih tiap 0,5–3 jam. Di live gerbang tertutup saat mulai (fail-safe
    L0) dan setelah kejadian; tanpa ini debit 0 dan KP4 yang terisi akan dianggap anomali dan L2 menahan "alih"
    terus (KP4 hanya dikosongkan setelah gerbang "lepas")."""
    rng = random.Random(seed)
    ganti, t, buka = [], 0.0, rng.random() < 0.5
    while t < jam * 3600:
        t += rng.uniform(1800, 3 * 3600)
        ganti.append(t)
    return lambda t: "lepas" if (bisect(ganti, t) % 2 == 0) == buka else "alih"


def _data(seeds, jam=24, setiap=8):
    from .offline import telemetri
    from riverguard_sim.skenario import normal_bervariasi
    return np.asarray([fitur(n) for s in seeds for _, n, _ in telemetri(normal_bervariasi(s), jam * 3600, s, setiap=setiap,
                                                                         gerbang=_gerbang(s, jam))], dtype=np.float32)


def latih():
    from skl2onnx import to_onnx
    from sklearn.ensemble import IsolationForest
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    x = _data(range(1000, 1010))
    model = make_pipeline(StandardScaler(), IsolationForest(n_estimators=100, random_state=0)).fit(x)
    MODEL.mkdir(exist_ok=True)
    onx = to_onnx(model, x[:1], target_opset={"": 17, "ai.onnx.ml": 3}, options={IsolationForest: {"score_samples": False}})
    (MODEL / "anomali.onnx").write_bytes(onx.SerializeToString())
    xv = _data(range(2000, 2005), setiap=1)
    sesi = sesi_onnx(MODEL / "anomali.onnx")
    sv = sesi.run(["scores"], {sesi.get_inputs()[0].name: xv})[0].ravel()
    assert np.allclose(sv[:200], model.decision_function(xv[:200]), atol=1e-4), "ONNX != sklearn"
    meta = {"ambang": float(sv.min() - 0.01), "fitur": NAMA_FITUR, "konfirmasi": KONFIRMASI,
            "n_latih": len(x), "n_validasi": len(sv), "skor_validasi_min": float(sv.min()),
            "skor_validasi_p1": float(np.percentile(sv, 1))}
    (MODEL / "anomali.json").write_text(json.dumps(meta, indent=1))
    return meta


if __name__ == "__main__":
    print(latih())
