"""Latensi L2 per pesan (proposal §4.6, §6.2 baris Edge): jalur kode yang sama dengan node_l2, masukan sintetis.

    python -m riverguard_edge.bench          # di laptop, atau di container terbatas (lihat docker-compose.yml)

Telemetri sintetis berderau (biaya komputasi tidak bergantung pada nilainya) dan citra 320×240 sintetis.
Melaporkan p50/p95 (ms), batas CPU/RAM cgroup bila ada, dan memori puncak proses.
"""
import json
import os
import random
import resource
import time

import cv2
import numpy as np

from .anomali import MODEL, Anomali
from .cv import analisis
from .drift import DeteksiSensor


def _cgroup():
    try:
        q, p = open("/sys/fs/cgroup/cpu.max").read().split()
        cpu = "tanpa batas" if q == "max" else f"{int(q) / int(p):g} CPU"
    except OSError:
        cpu = "?"
    try:
        m = open("/sys/fs/cgroup/memory.max").read().strip()
        mem = "tanpa batas" if m == "max" else f"{int(m) / 2**20:.0f} MiB"
    except OSError:
        mem = "?"
    return cpu, mem


def citra_sintetis(garis=130, air=(40, 110, 60), cahaya=(1.0, 1.0, 1.0), keruh=0.5):
    """Citra 320×240 mirip render kamera S: air berwarna (BGR) + rambu duga putih (tutup gelap, garis skala hitam tiap
    6 px) dari baris 45 sampai garis air; di bawahnya rambu terlihat samar (opasitas `keruh`)."""
    img = np.empty((240, 320, 3))
    img[:] = air
    img[5:45, 158:166] = 50
    img[45:200, 152:168] = 240
    img[45:200:6, 152:160] = 20
    img[45:200, 162:168][np.arange(155) % 30 < 10] = (40, 40, 170)
    img[int(garis):200, 152:168] = keruh * np.array(air) + (1 - keruh) * img[int(garis):200, 152:168]
    return np.clip(img * cahaya, 0, 255).astype(np.uint8)


def main(n=5000, n_citra=500):
    rng = random.Random(0)
    det, anom = DeteksiSensor(), Anomali()
    lat = []
    for i in range(n):
        nilai = {"ph": 7.2 + rng.gauss(0, 0.02), "konduktivitas_us_cm": 800 + rng.gauss(0, 5), "turbiditas_ntu": 40 + rng.gauss(0, 0.5),
                 "debit_m3_hari": 5000 + rng.gauss(0, 12), "muka_air_m": 0.5 + rng.gauss(0, 0.005)}
        t0 = time.perf_counter()
        det.proses(i * 1.25, nilai["ph"], nilai["konduktivitas_us_cm"])
        anom.proses(nilai)
        lat.append((time.perf_counter() - t0) * 1e3)
    model_cv = json.loads((MODEL / "cv.json").read_text())
    png = cv2.imencode(".png", citra_sintetis())[1].tobytes()
    lat_c = []
    for _ in range(n_citra):
        t0 = time.perf_counter()
        analisis(cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR), model_cv)   # termasuk dekode PNG
        lat_c.append((time.perf_counter() - t0) * 1e3)
    cpu, mem = _cgroup()
    def p(xs, q):
        return round(float(np.percentile(xs, q)), 2)
    print(json.dumps({"batas_cpu": cpu, "batas_memori": mem, "n_cpu_terlihat": os.cpu_count(),
                      "telemetri_ms_p50_p95": [p(lat, 50), p(lat, 95)], "citra_ms_p50_p95": [p(lat_c, 50), p(lat_c, 95)],
                      "memori_puncak_mib": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}))


if __name__ == "__main__":
    main()
