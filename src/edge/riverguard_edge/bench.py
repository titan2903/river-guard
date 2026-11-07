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
from .cv import ROI, analisis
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


def main(n=5000, n_citra=500):
    rng = random.Random(0)
    det, anom = DeteksiSensor(), Anomali()
    lat = []
    for i in range(n):
        nilai = {"ph": 7.5 + rng.gauss(0, 0.02), "konduktivitas_us_cm": 1440 + rng.gauss(0, 5), "turbiditas_ntu": 20 + rng.gauss(0, 0.5),
                 "suhu_c": 28 + rng.gauss(0, 0.1), "debit_m3_hari": 1200 + rng.gauss(0, 12),
                 "spektral": {f"F{k}": 0.97 + rng.gauss(0, 0.002) for k in range(1, 9)}}
        t0 = time.perf_counter()
        det.proses(i * 1.25, nilai["ph"], nilai["konduktivitas_us_cm"])
        anom.proses(nilai)
        lat.append((time.perf_counter() - t0) * 1e3)
    model_cv = json.loads((MODEL / "cv.json").read_text())
    img = np.full((240, 320, 3), 150, np.uint8)
    y0, y1, x0, x1 = int(ROI[0] * 240), int(ROI[1] * 240), int(ROI[2] * 320), int(ROI[3] * 320)
    img[y0:y1, x0:x1] = (150, 160, 90)
    for _ in range(40):
        cv2.circle(img, (rng.randrange(x0, x1), rng.randrange(y0, y1)), 4, (245, 245, 245), -1)
    png = cv2.imencode(".png", img)[1].tobytes()
    lat_c = []
    for _ in range(n_citra):
        t0 = time.perf_counter()
        analisis(cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR), model_cv)   # termasuk dekode PNG
        lat_c.append((time.perf_counter() - t0) * 1e3)
    cpu, mem = _cgroup()
    p = lambda xs, q: round(float(np.percentile(xs, q)), 2)
    print(json.dumps({"batas_cpu": cpu, "batas_memori": mem, "n_cpu_terlihat": os.cpu_count(),
                      "telemetri_ms_p50_p95": [p(lat, 50), p(lat, 95)], "citra_ms_p50_p95": [p(lat_c, 50), p(lat_c, 95)],
                      "memori_puncak_mib": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}))


if __name__ == "__main__":
    main()
