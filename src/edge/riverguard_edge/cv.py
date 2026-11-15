"""Modul CV L2: indeks kekeruhan, indeks oranye (Fe(OH)₃ "yellow boy") dan muka air dari citra kamera S yang membidik
rambu duga 0–2,5 m di KP4 (spesifikasi pivot §5.9; keluaran = l2/status.kamera §5.10 tanpa umur_s).

Metode klasik (tanpa jaringan saraf):
1. Rambu duga: kolom dengan tepi horizontal terbanyak (pola skala rambu; permukaan air halus). Pada pita kolom itu,
   profil baris "keputihan" = maks min(R, G, B); baris panel putih di atas air > 0,85 × persentil 95 profil (rambu terendam ≤ ±0,73). Baris
   terang pertama = tepi atas rambu (2,5 m), baris terang terakhir (subpiksel) = garis air.
2. White balance pakai panel putih rambu di atas air (white patch), bukan gray-world: air mengisi hampir seluruh
   bingkai, jadi gray-world menghapus warna air itu sendiri. Rona dan intensitas cahaya ikut hilang.
3. muka_air_m = regresi linear (set latih) dari jarak piksel tepi atas -> garis air.
4. kekeruhan_indeks = regresi linear dari rasio kontras r = |rambu terendam − air di sampingnya| / |panel putih −
   air|, ke 1 − e^(−TSS/150) (bobot keruh scene 3D, ASUMSI visual: 0 jernih, ±1 pada TSS ≥ 500 mg/L).
5. oranye_indeks: warna air (CIELAB, di bawah rambu, setelah white balance) dibandingkan dengan "lokus sedimen" =
   a*, b* yang diharapkan untuk air tanpa Fe(OH)₃ pada rasio kontras r yang sama (polinom derajat 3 dalam r, citra latih
   tanpa Fe). Sisa (Δa*, Δb*) diproyeksikan ke arah oranye (kroma sisa × cos(rona sisa − θ), regresi linear ke Fe(OH)₃/20
   mg Fe/L, bobot oranye tampilan.py). Tanpa lokus ini sedimen pekat (coklat, TSS > 600) dan oranye hampir searah di
   a*b* (beda ±6°), sehingga ambang persentil 99 citra tanpa Fe berada di atas air S4.
6. warna_tidak_wajar = ΔE air terhadap acuan air normal (rerata citra latih air_normal) > persentil 99 ΔE citra latih
   air_normal. ΔE = ΔE*ab dengan bobot lightness 1/2 (kL = 2, seperti CMC 2:1): kecerahan air relatif terhadap panel
   rambu masih bergantung pada elevasi matahari (bidang air mendatar, rambu tegak). Air lebih gelap dari citra latih
   tergelap (L* < `l_min`, mis. malam / matahari < ±20°) = warna tidak dinilai (False): rona air hampir hitam tidak
   terbaca.
ORANYE_AMBANG (riverguard_sim.verifikasi) = persentil 99 oranye_indeks citra latih tanpa Fe(OH)₃ (`oranye_ambang`).

Pengungkapan tuning: ambang rambu 0,85, LOKUS_DERAJAT = 3, BOBOT_LAB (kL = 2) dan penjaga gelap `l_min` dipilih setelah
melihat dataset seed 1, deret seed 1 dan pasangan render S4/normal. Seed 1 = SEED PENGEMBANGAN: angka seed 1 (termasuk
alarm salah) bias optimistis. Evaluasi akhir: `evaluasi_seeds` (seed 0–19, ringkasan juga tanpa seed 1) dan
`evaluasi_deret` seed 2.

    python -m riverguard_edge.cv --data ../../data/citra       # latih + evaluasi, simpan model/cv.json
    python -m riverguard_edge.cv --seeds 20                     # 20 dataset (seed 0–19), median (IQR)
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

ROI = (0.80, 0.97)       # baris air (fraksi tinggi citra) di bawah rambu duga: acuan warna air
LEBAR = 12               # setengah lebar pita pencarian rambu (piksel, citra 320×240)
SAMPING = (4, 20)        # kolom air di samping rambu (piksel dari tepi panel putih)
TERENDAM = (3, 21)       # baris rambu terendam yang dibaca kontrasnya (piksel di bawah garis air; ±0,3 m)
FE_SKALA = 20.0          # mg Fe/L -> indeks oranye 1 (= FE_JENUH_MG_L tampilan.py)
SEED_PENGEMBANGAN = 1    # dataset/deret yang dilihat saat memilih metode dan angka tuning
TSS_SKALA = 150.0        # mg/L, skala bobot keruh opasitas air scene 3D (Scene.jsx, ASUMSI visual)
BOBOT_LAB = np.array([0.5, 1.0, 1.0])   # ΔE dengan kL = 2 (lightness setengah bobot); ASUMSI, dituning pada seed 1
PUTIH_WB = 0.8           # target panel putih setelah white balance (ASUMSI; < 1 agar warna air tidak terpotong)
LOKUS_DERAJAT = 3        # dituning pada seed 1;       # polinom a*, b* air tanpa Fe terhadap rasio kontras (derajat 2: ambang naik, S4 lebih tipis)


def _root():
    """Root repo; hanya untuk evaluasi (di container edge, cv.py tidak berada di dalam repo)."""
    return Path(__file__).resolve().parents[3]


def _lab(bgr):
    return cv2.cvtColor(np.clip(np.asarray(bgr, np.float32), 0, 1).reshape(1, 1, 3), cv2.COLOR_BGR2Lab)[0, 0]


def fitur(img_bgr: np.ndarray) -> dict:
    """Fitur mentah: jarak piksel tepi atas rambu -> garis air, rasio kontras rambu terendam, CIELAB air (white balance)."""
    f = img_bgr.astype(np.float32) / 255
    h, w = f.shape[:2]
    s = np.convolve(np.abs(np.diff(f, axis=0)).sum((0, 2)), np.ones(5) / 5, "same")   # perataan 5 kolom (ASUMSI)
    xc = int(s.argmax())
    p0 = max(0, xc - LEBAR)
    pita = f[:, p0:xc + LEBAR]
    putih = pita.min(2)
    prof = putih.max(1)
    ambang = 0.85 * np.percentile(prof, 95)   # ASUMSI, dituning pada seed 1: rambu terendam di air paling jernih ±0,73
    terang = np.flatnonzero(prof > ambang)   # < 10 baris (±0,15 m rambu) = rambu tidak terlihat (ASUMSI)
    if len(terang) < 10 or terang[-1] + TERENDAM[1] >= h:
        raise ValueError("rambu duga tidak ditemukan")
    atas, bawah = int(terang[0]), int(terang[-1])
    garis = bawah + (prof[bawah] - ambang) / max(prof[bawah] - prof[bawah + 1], 1e-6)
    kol = np.flatnonzero(np.median(putih[atas:bawah + 1], 0) > ambang)
    if len(kol) == 0:
        raise ValueError("panel putih rambu duga tidak ditemukan")
    x0, x1 = p0 + int(kol[0]), p0 + int(kol[-1]) + 1
    panel = pita[atas:bawah + 1][putih[atas:bawah + 1] > ambang].mean(0)
    g = f / np.maximum(panel, 1e-3) * PUTIH_WB
    y0, y1 = int(garis) + TERENDAM[0], int(garis) + TERENDAM[1]
    sisi = np.r_[max(0, x0 - SAMPING[1]):max(0, x0 - SAMPING[0]), x1 + SAMPING[0]:min(w, x1 + SAMPING[1])]
    tepi = np.median(g[y0:y1, sisi].reshape(-1, 3), 0)
    terendam = np.median(g[y0:y1, x0:x1].reshape(-1, 3), 0)
    r = float(np.linalg.norm(terendam - tepi) / max(np.linalg.norm(PUTIH_WB - tepi), 1e-6))
    luar = np.r_[   # air jauh dari rambu: lewati 3 × LEBAR di kiri-kanan (bayangan/pantulan rambu; ASUMSI)
        0:max(0, x0 - 3 * LEBAR), min(w, x1 + 3 * LEBAR):w]
    air = np.median(g[int(ROI[0] * h):int(ROI[1] * h), luar].reshape(-1, 3), 0)
    return {"px": float(garis - atas), "kontras": r, "lab": _lab(air)}


def _de(lab, ref):
    return np.linalg.norm((np.asarray(lab) - ref) * BOBOT_LAB, axis=-1)


def _sisa(lab, kontras, lokus, rentang):
    """(Δa*, Δb*) warna air terhadap lokus sedimen (a*, b* air tanpa Fe(OH)₃ pada kontras yang sama). Kontras di-clip ke
    rentang latih: polinom derajat 3 di luar rentang (mis. air lebih jernih dari latih) bisa memicu oranye palsu."""
    k = np.clip(np.atleast_1d(kontras), *rentang)
    return np.asarray(lab)[..., 1:] - np.vander(k, LOKUS_DERAJAT + 1) @ np.asarray(lokus)


def analisis(img_bgr: np.ndarray, m: dict) -> dict:
    x = fitur(img_bgr)
    lab = x["lab"]
    oranye = float(_sisa(lab, x["kontras"], m["lokus_sedimen"], m["kontras_rentang"])[0] @ m["oranye"][:2] + m["oranye"][2])
    return {"kekeruhan_indeks": float(np.clip(m["kekeruhan"][0] * x["kontras"] + m["kekeruhan"][1], 0, 1)),
            "oranye_indeks": float(np.clip(oranye, 0, 1)),
            "muka_air_m": float(m["muka_air"][0] * x["px"] + m["muka_air"][1]),
            "warna_tidak_wajar": bool(lab[0] >= m["l_min"] and _de(lab, m["lab_normal"]) > m["delta_e_ambang"])}


def _target(b) -> dict:
    tss, fe = float(b["tss_mg_l"]), float(b["fe_oh3_mg_l"])
    return {"kekeruhan": 1 - np.exp(-tss / TSS_SKALA), "oranye": min(fe / FE_SKALA, 1.0), "muka_air": float(b["muka_air_m"])}


def latih(img: list, baris: list[dict]) -> dict:
    """Kalibrasi linear (kuadrat terkecil) pada citra LATIH saja; ambang = persentil 99 citra latih normal."""
    x = [fitur(i) for i in img]
    t = [_target(b) for b in baris]
    satu = np.ones(len(x))

    def fit(kol, k):
        return [float(v) for v in np.linalg.lstsq(np.c_[*kol, satu], [ti[k] for ti in t], rcond=None)[0]]
    lab = np.array([xi["lab"] for xi in x])
    kontras = np.array([xi["kontras"] for xi in x])
    normal = np.array([b["air_normal"] == "1" for b in baris])
    tanpa_fe = np.array([float(b["fe_oh3_mg_l"]) == 0 for b in baris])
    assert normal.sum() >= 5 and tanpa_fe.sum() >= 5, "set latih butuh citra air normal dan tanpa Fe(OH)₃"
    lokus = np.linalg.lstsq(np.vander(kontras[tanpa_fe], LOKUS_DERAJAT + 1), lab[tanpa_fe, 1:], rcond=None)[0]
    rentang = [float(kontras.min()), float(kontras.max())]
    sisa = _sisa(lab, kontras, lokus, rentang)
    m = {"muka_air": fit([[xi["px"] for xi in x]], "muka_air"), "kekeruhan": fit([kontras], "kekeruhan"),
         "lokus_sedimen": lokus.tolist(), "kontras_rentang": rentang, "oranye": fit([sisa[:, 0], sisa[:, 1]], "oranye")}
    ref = lab[normal].mean(0)
    oranye = np.clip(sisa @ m["oranye"][:2] + m["oranye"][2], 0, 1)
    return m | {"lab_normal": [float(v) for v in ref],
                "delta_e_ambang": float(np.percentile(_de(lab[normal], ref), 99)), "l_min": float(lab[:, 0].min()),
                "oranye_ambang": float(np.percentile(oranye[tanpa_fe], 99))}


def _muat(data: Path):
    baris = list(csv.DictReader(open(data / "label.csv")))
    img = {b["id"]: cv2.imread(str(data / "img" / f"{b['id']}.png")) for b in baris}
    assert all(v is not None for v in img.values()), "citra hilang: jalankan npm run citra di src/scene3d"
    return baris, img


def ringkas(out: list[dict], bs: list[dict], ambang: float, gelap: list[bool]) -> dict:
    """Metrik satu split: MAE muka air (m), MAE indeks vs target, AUC oranye (Fe(OH)₃ > 0 vs 0), deteksi pada ambang."""
    from sklearn.metrics import roc_auc_score
    t = [_target(b) for b in bs]
    fe = np.array([float(b["fe_oh3_mg_l"]) for b in bs])
    tss = np.array([float(b["tss_mg_l"]) for b in bs])
    o = np.array([d["oranye_indeks"] for d in out])
    normal = np.array([b["air_normal"] == "1" for b in bs])
    warna = np.array([d["warna_tidak_wajar"] for d in out])

    def rasio(x):
        return float(x.mean()) if len(x) else float("nan")
    return {
        "n": len(bs),
        "muka_air_mae_m": float(np.mean([abs(d["muka_air_m"] - ti["muka_air"]) for d, ti in zip(out, t)])),
        "kekeruhan_mae": float(np.mean([abs(d["kekeruhan_indeks"] - ti["kekeruhan"]) for d, ti in zip(out, t)])),
        "kekeruhan_spearman_tss": float(np.corrcoef(np.argsort(np.argsort([d["kekeruhan_indeks"] for d in out])),
                                                    np.argsort(np.argsort(tss)))[0, 1]),
        "oranye_mae": float(np.mean(np.abs(o - [ti["oranye"] for ti in t]))),
        "oranye_auc": float(roc_auc_score(fe > 0, o)) if 0 < (fe > 0).sum() < len(fe) else float("nan"),
        "oranye_deteksi_fe_ge_7": rasio(o[fe >= 7] > ambang),     # Fe ≥ baku mutu 7 mg/L
        "oranye_alarm_salah_fe_0": rasio(o[fe == 0] > ambang),
        "warna_alarm_salah_normal": rasio(warna[normal]), "warna_deteksi_tidak_normal": rasio(warna[~normal]),
        "warna_tidak_dinilai": rasio(np.array(gelap, bool)),   # L* air < l_min
    }


def evaluasi(data: Path, keluar: Path) -> dict:
    baris, img = _muat(data)
    lat = [b for b in baris if b["split"] == "latih"]
    m = latih([img[b["id"]] for b in lat], lat)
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
        gelap = [fitur(img[b["id"]])["lab"][0] < m["l_min"] for b in bs]
        hasil[split] = ringkas(out, bs, m["oranye_ambang"], gelap) | {
            "latensi_ms_p50_p95": [float(np.percentile(dur, 50)), float(np.percentile(dur, 95))]}
    return hasil


def _render(folder: Path):
    """Render citra sampel.json di folder lewat scene 3D (Chrome headless, src/scene3d/scripts/render-citra.mjs)."""
    subprocess.run(["npm", "run", "-s", "citra", "--", str(folder)], cwd=_root() / "src" / "scene3d", check=True,
                   stdout=subprocess.DEVNULL)


def _iqr(xs, d=2):
    q = st.quantiles(xs, n=4)
    return f"{q[1]:.{d}f} ({q[0]:.{d}f}–{q[2]:.{d}f})"


def evaluasi_seeds(n=20, n_citra=400):
    """n dataset independen (seed 0..n-1), masing-masing dilatih + diuji; ringkasan median (IQR) set uji. Juga
    `tanpa_seed_pengembangan`: ringkasan yang sama tanpa seed 1 (seed tempat metode dituning, lihat docstring modul)."""
    from . import offline  # noqa: F401  (memasang path src/sim)
    from riverguard_sim.dataset_citra import buat, tulis
    kerja = _root() / "data" / "citra-seeds"
    hs = []
    for seed in range(n):
        d = kerja / str(seed)
        tulis(buat(n_citra, seed), d)
        _render(d)
        hs.append(evaluasi(d, d / "cv.json")["uji"] | {"oranye_ambang": json.loads((d / "cv.json").read_text())["oranye_ambang"]})
        shutil.rmtree(d / "img")          # citra dibangkitkan ulang dari seed bila perlu
    kunci = ("muka_air_mae_m", "kekeruhan_mae", "kekeruhan_spearman_tss", "oranye_mae", "oranye_auc", "oranye_ambang",
             "oranye_deteksi_fe_ge_7", "oranye_alarm_salah_fe_0", "warna_alarm_salah_normal", "warna_deteksi_tidak_normal", "warna_tidak_dinilai")
    hasil = {"n_seed": n, "n_uji_per_seed": hs[0]["n"]} | {k: _iqr([h[k] for h in hs], 3) for k in kunci}
    lain = [h for i, h in enumerate(hs) if i != SEED_PENGEMBANGAN]
    if len(lain) >= 2:
        hasil["tanpa_seed_pengembangan"] = {k: _iqr([h[k] for h in lain], 3) for k in kunci}
    (kerja / "ringkasan.json").write_text(json.dumps(hasil, indent=1, ensure_ascii=False))
    return hasil


def evaluasi_deret(model: Path, seed=2, hari=1.0, selang_s=60.0):
    """Alarm salah kamera (false alarm/hari): deret citra air normal, cahaya mengikuti siklus harian. Default seed 2:
    deret seed 1 dipakai saat tuning (seed pengembangan)."""
    from . import offline  # noqa: F401
    from riverguard_sim.dataset_citra import deret, tulis
    d = _root() / "data" / "citra-deret"
    tulis(deret(seed, hari, selang_s), d)
    _render(d)
    baris, img = _muat(d)
    m = json.loads(model.read_text())
    out = [analisis(img[b["id"]], m) for b in baris]
    oranye = [o["oranye_indeks"] > m["oranye_ambang"] for o in out]
    warna = [o["warna_tidak_wajar"] for o in out]
    gelap = [fitur(img[b["id"]])["lab"][0] < m["l_min"] for b in baris]

    def acara(xs):   # citra berturut = 1 acara
        return sum(1 for i, x in enumerate(xs) if x and (i == 0 or not xs[i - 1]))
    return {"hari": hari, "selang_s": selang_s, "n_citra": len(out),
            "citra_oranye_salah": sum(oranye), "acara_oranye_salah_per_hari": acara(oranye) / hari,
            "citra_warna_salah": sum(warna), "acara_warna_salah_per_hari": acara(warna) / hari,
            "warna_tidak_dinilai": round(sum(gelap) / len(gelap), 3), "oranye_maks": round(max(o["oranye_indeks"] for o in out), 3),
            "muka_air_mae_m": round(float(np.mean([abs(o["muka_air_m"] - float(b["muka_air_m"])) for o, b in zip(out, baris)])), 4)}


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
        print(f"model -> {a.model}: {json.loads(a.model.read_text())}")
        print(json.dumps(h, indent=1, ensure_ascii=False))
