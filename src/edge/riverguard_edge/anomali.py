"""Deteksi anomali multivariat L2 (proposal §4.6): Isolation Forest pada fitur telemetri, diekspor ke ONNX.

Fitur: pH, konduktivitas, turbiditas, suhu, debit, absorbansi kanal spektral A_Fk = −log10(T_Fk) (k = 1..8).
Absorbansi kanal dipakai (bukan Pt-Co) agar warna yang tidak wajar tetapi di bawah ambang Pt-Co (mis. biru, S3)
tetap tampak sebagai anomali.

    python -m riverguard_edge.anomali     # latih + ekspor model/anomali.onnx + model/anomali.json (ambang)

Data latih/validasi = air normal bervariasi (riverguard_sim.skenario.normal_bervariasi, ASUMSI) lewat sensor virtual.
Seed: latih 1000–1009, validasi 2000–2004 (24 jam), uji (S9, evaluasi_l2) 0–19. Ambang ditetapkan dari validasi
sebelum pengujian: skor minimum validasi − 0,01 (nol alarm pada validasi), dengan konfirmasi KONFIRMASI pesan berturut-turut.
"""
import json
import math
from pathlib import Path

import numpy as np

MODEL = Path(__file__).parent / "model"
KANAL = [f"F{i}" for i in range(1, 9)]
NAMA_FITUR = ["ph", "konduktivitas_us_cm", "turbiditas_ntu", "suhu_c", "debit_m3_hari"] + [f"A_{k}" for k in KANAL]
KONFIRMASI = 8      # pesan (8 × 1,25 s = 10 s)


def fitur(nilai: dict) -> list[float]:
    sp = nilai["spektral"]
    return [float(nilai[k]) for k in NAMA_FITUR[:5]] + [-math.log10(max(1e-4, sp[k])) for k in KANAL]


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


def _data(seeds, jam=24, setiap=8):
    from .offline import telemetri
    from riverguard_sim.skenario import normal_bervariasi
    return np.asarray([fitur(n) for s in seeds for _, n, _ in telemetri(normal_bervariasi(s), jam * 3600, s, setiap=setiap)],
                      dtype=np.float32)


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
