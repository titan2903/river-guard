"""Modul CV L2: tutupan busa dan indeks warna dari citra kamera titik ukur S (proposal §4.6, metrik CV §6.2).

Metode klasik (tanpa jaringan saraf):
1. White balance gray-world: tiap kanal dibagi rata-ratanya (dinding saluran netral mendominasi citra), lalu diskala
   ke rata-rata 0,5. Ini membuat fitur tidak bergantung pada intensitas dan rona cahaya.
2. ROI tetap di bagian bawah citra (air terdekat dari kamera), dipilih dari KANDIDAT_ROI dengan set latih saja.
   Piksel busa = min(R, G, B) > t_busa (putih dan terang). Sisanya = air; rata-ratanya diubah ke CIELAB.
3. Indeks warna kamera = ΔE*ab antara air dan acuan air bening (rata-rata citra latih tanpa zat warna).
4. Kalibrasi linear pada set latih: fraksi piksel busa -> tutupan busa, ΔE kamera -> ΔE model (label).

    python -m riverguard_edge.cv --data ../../data/citra       # latih + evaluasi, simpan model/cv.json
    python -m riverguard_edge.cv --seeds 20                     # §6.2: 20 dataset (seed 0–19), median (IQR); ±25 menit
    python -m riverguard_edge.cv --deret                        # alarm salah kamera: 1 hari air normal, 1 citra/menit

Hanya berlaku untuk citra render (src/scene3d); pemetaan ke kamera nyata belum tervalidasi (domain gap, §6.2).
"""
import argparse
import csv
import json
import shutil
import statistics as st
import subprocess
import time
from pathlib import Path

import cv2
import numpy as np

ROI = (0.70, 0.98, 0.36, 0.50)      # (y0, y1, x0, x1) fraksi citra; default bila model lama tidak menyimpan ROI
# Kandidat ROI di bagian bawah citra (air terdekat). Pilihan akhir = galat tutupan busa terkecil pada set LATIH.
KANDIDAT_ROI = [(y0, 0.98, x0, x0 + w) for y0 in (0.60, 0.70, 0.80) for x0 in (0.30, 0.36, 0.42) for w in (0.08, 0.14)]
T_BUSA = np.round(np.arange(0.40, 0.70, 0.01), 2)


def _root():
    """Root repo; hanya untuk evaluasi (di container edge, cv.py tidak berada di dalam repo)."""
    return Path(__file__).resolve().parents[3]


def _normal(img_bgr):
    f = img_bgr.astype(np.float32) / 255
    return f / np.maximum(f.reshape(-1, 3).mean(0), 1e-3) * 0.5


def _piksel(f, roi):
    h, w = f.shape[:2]
    y0, y1, x0, x1 = roi
    return f[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3)


def _fitur_piksel(px, t_busa):
    busa = px.min(1) > t_busa
    air = px[~busa] if (~busa).sum() >= 20 else px   # hampir seluruh ROI busa: pakai semua piksel
    lab = cv2.cvtColor(np.clip(air.mean(0), 0, 1).reshape(1, 1, 3).astype(np.float32), cv2.COLOR_BGR2Lab)[0, 0]
    return float(busa.mean()), lab


def fitur(img_bgr: np.ndarray, t_busa: float, roi=ROI) -> tuple[float, np.ndarray]:
    """(fraksi piksel busa di ROI, CIELAB rata-rata air non-busa)."""
    return _fitur_piksel(_piksel(_normal(img_bgr), roi), t_busa)


def analisis(img_bgr: np.ndarray, m: dict) -> dict:
    fb, lab = fitur(img_bgr, m["t_busa"], m.get("roi", ROI))
    busa = float(np.clip(m["busa"][0] * fb + m["busa"][1], 0, 1))
    de = max(0.0, m["delta_e"][0] * float(np.linalg.norm(lab - m["lab_bening"])) + m["delta_e"][1])
    return {"busa": busa, "delta_e": de, "ada_busa": busa > m["busa_ambang"], "warna_tidak_wajar": de > m["delta_e_ambang"]}


def latih(img: list, busa: np.ndarray, delta_e: np.ndarray, meta: dict) -> dict:
    """ROI dan t_busa dipilih dari grid (galat tutupan terkecil setelah kalibrasi linear); lalu acuan air bening dan
    kalibrasi ΔE. Hanya memakai citra latih."""
    norm = [_normal(i) for i in img]

    def galat(px, t):
        fb = np.array([float((p.min(1) > t).mean()) for p in px])
        a, b = np.polyfit(fb, busa, 1)
        return np.abs(a * fb + b - busa).mean(), (a, b)

    terbaik = None
    for roi in KANDIDAT_ROI:
        px = [_piksel(f, roi) for f in norm]
        for t in T_BUSA:
            g, ab = galat(px, t)
            if terbaik is None or g < terbaik[0]:
                terbaik = (g, roi, float(t), ab, px)
    _, roi, t, ab, px = terbaik
    labs = np.array([_fitur_piksel(p, t)[1] for p in px])
    bening = delta_e < 1.0
    assert bening.sum() >= 5, "set latih butuh citra air tanpa zat warna untuk acuan"
    ref = labs[bening].mean(0)
    de = np.linalg.norm(labs - ref, axis=1)
    return {"roi": [float(v) for v in roi], "t_busa": t, "busa": [float(v) for v in ab], "lab_bening": [float(v) for v in ref],
            "delta_e": [float(v) for v in np.polyfit(de, delta_e, 1)],
            "delta_e_ambang": meta["delta_e_ambang"], "busa_ambang": meta["busa_ambang"]}


def prf(pred, benar) -> dict:
    pred, benar = np.asarray(pred, bool), np.asarray(benar, bool)
    tp, fp, fn = (pred & benar).sum(), (pred & ~benar).sum(), (~pred & benar).sum()
    p = tp / (tp + fp) if tp + fp else float("nan")
    r = tp / (tp + fn) if tp + fn else float("nan")
    return {"presisi": p, "recall": r, "f1": 2 * p * r / (p + r) if p + r else float("nan")}


def _muat(data: Path):
    baris = list(csv.DictReader(open(data / "label.csv")))
    img = {b["id"]: cv2.imread(str(data / "img" / f"{b['id']}.png")) for b in baris}
    assert all(v is not None for v in img.values()), "citra hilang: jalankan npm run citra di src/scene3d"
    return baris, img


def evaluasi(data: Path, keluar: Path) -> dict:
    baris, img = _muat(data)
    meta = json.loads((data / "meta.json").read_text())
    lat = [b for b in baris if b["split"] == "latih"]
    m = latih([img[b["id"]] for b in lat], np.array([float(b["busa"]) for b in lat]),
              np.array([float(b["delta_e"]) for b in lat]), meta)
    keluar.parent.mkdir(parents=True, exist_ok=True)
    keluar.write_text(json.dumps(m, indent=1))
    hasil = {}
    for split in ("latih", "uji"):
        bs = [b for b in baris if b["split"] == split]
        out, dur = [], []
        for b in bs:
            t0 = time.perf_counter_ns()
            out.append(analisis(img[b["id"]], m))
            dur.append((time.perf_counter_ns() - t0) / 1e6)
        hasil[split] = {
            "n": len(bs),
            "busa_mae": float(np.mean([abs(o["busa"] - float(b["busa"])) for o, b in zip(out, bs)])),
            "busa": prf([o["ada_busa"] for o in out], [b["ada_busa"] == "1" for b in bs]),
            "delta_e_mae": float(np.mean([abs(o["delta_e"] - float(b["delta_e"])) for o, b in zip(out, bs)])),
            "warna": prf([o["warna_tidak_wajar"] for o in out], [b["warna_tidak_wajar"] == "1" for b in bs]),
            # pembanding: ambang tetap L1 160 Pt-Co pada Pt-Co acuan (sensor ideal tanpa galat)
            "warna_L1_ptco": prf([float(b["ptco_acuan"]) > 160 for b in bs], [b["warna_tidak_wajar"] == "1" for b in bs]),
            "latensi_ms_p50_p95": [float(np.percentile(dur, 50)), float(np.percentile(dur, 95))],
        }
    return hasil


def _render(folder: Path):
    """Render citra sampel.json di folder lewat scene 3D (Chrome headless, src/scene3d/scripts/render-citra.mjs)."""
    subprocess.run(["npm", "run", "-s", "citra", "--", str(folder)], cwd=_root() / "src" / "scene3d", check=True,
                   stdout=subprocess.DEVNULL)


def _iqr(xs, d=2):
    q = st.quantiles(xs, n=4)
    return f"{q[1]:.{d}f} ({q[0]:.{d}f}–{q[2]:.{d}f})"


def evaluasi_seeds(n=20, n_citra=400):
    """§6.2: n dataset independen (seed 0..n-1), masing-masing dilatih + diuji; ringkasan median (IQR) set uji."""
    from . import offline  # noqa: F401  (memasang path src/sim)
    from riverguard_sim.dataset_citra import buat, tulis
    kerja = _root() / "data" / "citra-seeds"
    hs = []
    for seed in range(n):
        d = kerja / str(seed)
        tulis(buat(n_citra, seed), d)
        _render(d)
        hs.append(evaluasi(d, d / "cv.json")["uji"])
        shutil.rmtree(d / "img")          # citra dibangkitkan ulang dari seed bila perlu
    ambil = lambda f: [f(h) for h in hs]
    ringkas = {
        "n_seed": n, "n_uji_per_seed": hs[0]["n"],
        "busa_mae": _iqr(ambil(lambda h: h["busa_mae"]), 3), "busa_f1": _iqr(ambil(lambda h: h["busa"]["f1"])),
        "busa_presisi": _iqr(ambil(lambda h: h["busa"]["presisi"])), "busa_recall": _iqr(ambil(lambda h: h["busa"]["recall"])),
        "delta_e_mae": _iqr(ambil(lambda h: h["delta_e_mae"]), 1), "warna_f1": _iqr(ambil(lambda h: h["warna"]["f1"])),
        "l1_ptco_f1": _iqr(ambil(lambda h: h["warna_L1_ptco"]["f1"])),
    }
    (kerja / "ringkasan.json").write_text(json.dumps(ringkas, indent=1, ensure_ascii=False))
    return ringkas


def evaluasi_deret(model: Path, seed=1, hari=1.0, selang_s=60.0):
    """Alarm salah kamera (§6.2 'false alarm/hari'): deret citra air normal tanpa busa, cahaya mengikuti siklus harian."""
    from . import offline  # noqa: F401
    from riverguard_sim.dataset_citra import deret, tulis
    d = _root() / "data" / "citra-deret"
    tulis(deret(seed, hari, selang_s), d)
    _render(d)
    baris, img = _muat(d)
    m = json.loads(model.read_text())
    out = [analisis(img[b["id"]], m) for b in baris]
    acara = lambda k: sum(1 for i, o in enumerate(out) if o[k] and (i == 0 or not out[i - 1][k]))   # citra berturut = 1
    return {"hari": hari, "selang_s": selang_s, "n_citra": len(out),
            "citra_busa_salah": sum(o["ada_busa"] for o in out), "acara_busa_salah_per_hari": acara("ada_busa") / hari,
            "citra_warna_salah": sum(o["warna_tidak_wajar"] for o in out),
            "busa_maks": round(max(o["busa"] for o in out), 3), "delta_e_maks": round(max(o["delta_e"] for o in out), 1)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=Path("../../data/citra"))
    ap.add_argument("--model", type=Path, default=Path(__file__).parent / "model" / "cv.json")
    ap.add_argument("--seeds", type=int, default=0, help="evaluasi n dataset independen (median, IQR)")
    ap.add_argument("--deret", action="store_true", help="alarm salah kamera pada deret 1 hari air normal")
    a = ap.parse_args()
    if a.seeds:
        print(json.dumps(evaluasi_seeds(a.seeds), indent=1, ensure_ascii=False))
    elif a.deret:
        print(json.dumps(evaluasi_deret(a.model), indent=1, ensure_ascii=False))
    else:
        h = evaluasi(a.data, a.model)
        f = lambda d: f"P {d['presisi']:.2f} R {d['recall']:.2f} F1 {d['f1']:.2f}"
        print(f"model -> {a.model}: {json.loads(a.model.read_text())}")
        for s, r in h.items():
            print(f"{s} (n={r['n']}): busa MAE {r['busa_mae']:.3f}, deteksi busa {f(r['busa'])} | ΔE MAE {r['delta_e_mae']:.1f}, "
                  f"warna tidak wajar {f(r['warna'])} | L1 160 Pt-Co {f(r['warna_L1_ptco'])} | latensi p50/p95 "
                  f"{r['latensi_ms_p50_p95'][0]:.2f}/{r['latensi_ms_p50_p95'][1]:.2f} ms")
