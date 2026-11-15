"""ML usulan dosis kapur Ca(OH)₂ untuk air asam tambang (AAT) di KP4 (spek pivot §5.8; RQ2), diekspor ke ONNX.

    python -m riverguard_edge.dosis_ml               # latih, ekspor model/dosis_*.onnx, evaluasi -> tabel Markdown
    python -m riverguard_edge.dosis_ml berpasangan   # uji Wilcoxon berpasangan vs jar-test (tanpa melatih ulang)

Target = dosis kapur (g/L; negatif = asam H₂SO₄, g/L ekuivalen kapur) yang membawa air **teraerasi** (30 menit,
`oksidasi(…, T_AERASI_JAR)`, sama dengan titik jar-test di dosing.py; ASUMSI §5.8) ke pH 8,5, dicari dengan bisection.
Fitur yang dapat diukur online:
- "sensor"  : pH, konduktivitas, turbiditas batch.
- "parsial" : sensor + pH sub-sampel teraerasi setelah 3 langkah kapur (0,1; 0,2; 0,3 g/L), dengan galat sampel dan
              derau pH yang sama dengan jar-test (dosing.py). Tiga titik ini menggantikan titrasi penuh.
Model: regresi linear (baseline "feedforward sensor") dan Gradient Boosting (ML).

Batch = AAT acak, sebaran sama dengan riverguard_sim.evaluasi.batch_acak (seragam, independen; ASUMSI, bukan data
tambang): latih = sulfat 1–30 mM, Fe 0–1 mM, Mn 0–0,5 mM, TSS 100–2.000 mg/L, pH 2,5–8,0, karbonat 2 mM. Uji "dalam
rentang" = rentang sama (seed lain); "di luar rentang" = sulfat 30–60 mM, Fe 1–2 mM (ASUMSI); "penyangga lain" =
alkalinitas bikarbonat 5–20 mM (ASUMSI), kapasitas penyangga yang tidak ada di data latih (§4.7). Ringkasan =
median (IQR), §6.2.
"""
import json
import random
import statistics as st
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np

from .anomali import MODEL, sesi_onnx

# shortcut: impor simulator lewat path repo seperti offline.py (tanpa paket terpasang); ganti dengan paket bila src/sim dipaketkan
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sim"))
from riverguard_sim.dosing import (BATAS_WAKTU, DERAU_PH, T_AERASI_JAR, ambil_sampel, dosis,  # noqa: E402
                                   jartest_umpan_balik, pid)
from riverguard_sim.kimia import PH_FE_OH3, konduktivitas_us_cm, oksidasi, ph  # noqa: E402
from riverguard_sim.skenario import AIR_S1, AIR_S2, DASAR, _seimbang, _tss  # noqa: E402

TARGET = 8.5
PARSIAL = (0.1, 0.2, 0.3)    # g/L Ca(OH)₂ pada sub-sampel
N_SENSOR = 3                 # kolom fitur sensor; sisanya titik parsial
GALAT_TURB = 0.05            # galat relatif turbidimeter (ASUMSI)
_LATIH = {"sulfat": (1e-3, 30e-3), "fe": (0, 1e-3), "karbonat": (DASAR["karbonat"],) * 2}
RENTANG = {"latih": _LATIH,
           "luar": _LATIH | {"sulfat": (30e-3, 60e-3), "fe": (1e-3, 2e-3)},
           "bikarbonat": _LATIH | {"karbonat": (5e-3, 20e-3)}}
LABEL = {"latih": "dalam rentang latih", "luar": "di luar rentang latih (sulfat, Fe)",
         "bikarbonat": "penyangga lain (bikarbonat 5–20 mM)"}


def batch_acak(rng, rentang="latih"):
    """Sama dengan riverguard_sim.evaluasi.batch_acak, dengan rentang sulfat, Fe, dan karbonat dari RENTANG.
    shortcut: salinan logika evaluasi.batch_acak (yang tidak menerima rentang); satukan bila evaluasi diberi parameter rentang."""
    r = RENTANG[rentang]
    p = rng.uniform(2.5, 8.0)
    sulfat, fe, mn, tss = rng.uniform(*r["sulfat"]), rng.uniform(*r["fe"]), rng.uniform(0, 5e-4), rng.uniform(100, 2000)
    f_oks = rng.random() if p >= PH_FE_OH3 else 0.0
    peny = {"karbonat": rng.uniform(*r["karbonat"])}
    lain = dict(fe2=fe * (1 - f_oks), fe_oh3=fe * f_oks, mn2=mn, **_tss(tss))
    try:
        return _seimbang(p, peny, "kalsium", sulfat=sulfat, **lain)
    except AssertionError:
        return _seimbang(p, peny, "sulfat", **lain)


def ph_teraerasi(air, g_per_l):
    return ph(oksidasi(dosis(air, g_per_l), T_AERASI_JAR))


def dosis_benar(air, lo=-0.5, hi=2.5):
    """Bisection 14 langkah (selang akhir < 2e-4 g/L); pH teraerasi naik terhadap dosis di sekitar pH 8,5."""
    for _ in range(14):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if ph_teraerasi(air, m) < TARGET else (lo, m)
    d = (lo + hi) / 2
    if not -0.499 < d < 2.499:
        raise ValueError(f"dosis di luar selang bisection [-0,5; 2,5] g/L: {d}")
    return d


def fitur(air, rng, galat_sampel=0.05, parsial=True):
    x = [ph(air) + rng.gauss(0, DERAU_PH), konduktivitas_us_cm(air) * (1 + rng.gauss(0, 0.01)),
         air.turbiditas_ntu * (1 + rng.gauss(0, GALAT_TURB))]
    if parsial:
        s = ambil_sampel(air, galat_sampel, rng)
        x += [ph_teraerasi(s, d) + rng.gauss(0, DERAU_PH) for d in PARSIAL]
    return x


def _kolom(x, nama):
    """Fitur untuk model `nama`: semua kolom untuk model parsial, N_SENSOR kolom pertama untuk model sensor."""
    x = np.asarray(x, np.float32)
    return x if nama.endswith("parsial") else x[..., :N_SENSOR]


def _jalan(tugas):
    f, kw = tugas
    return f(**kw)


def _peta(tugas, chunksize=1):
    """f(**kw) paralel per proses (forkserver, seperti riverguard_sim.evaluasi._peta)."""
    with ProcessPoolExecutor(mp_context=get_context("forkserver")) as ex:
        return list(ex.map(_jalan, tugas, chunksize=chunksize))


def _sampel(rentang, seed):
    rng = random.Random(seed)
    a = batch_acak(rng, rentang)
    return a, fitur(a, rng), dosis_benar(a)


def _data(n, rentang, seed):
    """(air, fitur lengkap, dosis benar) n batch; batch ke-i memakai seed seed·10⁶ + i (tak bergantung urutan proses)."""
    hs = _peta([(_sampel, dict(rentang=rentang, seed=seed * 10**6 + i)) for i in range(n)], chunksize=8)
    return [h[0] for h in hs], np.asarray([h[1] for h in hs], np.float32), np.asarray([h[2] for h in hs])


NAMA_MODEL = ("linear_sensor", "gbr_sensor", "gbr_parsial")


def latih(n=2000, ekspor=True):
    from sklearn.ensemble import GradientBoostingRegressor
    from sklearn.linear_model import LinearRegression
    _, x, y = _data(n, "latih", 1)
    model = {}
    for nama in NAMA_MODEL:
        m = LinearRegression() if nama.startswith("linear") else \
            GradientBoostingRegressor(n_estimators=300, max_depth=3, learning_rate=0.05, random_state=0)
        xm = _kolom(x, nama)
        m.fit(xm, y)
        if ekspor:
            from skl2onnx import to_onnx
            onx = to_onnx(m, xm[:1], target_opset={"": 17, "ai.onnx.ml": 3})
            (MODEL / f"dosis_{nama}.onnx").write_bytes(onx.SerializeToString())
        model[nama] = m
    return model


class Usulan:
    """Inferensi ONNX Runtime untuk satu model dosis."""

    def __init__(self, nama):
        self.nama = nama
        self.sesi = sesi_onnx(MODEL / f"dosis_{nama}.onnx")
        self.masuk = self.sesi.get_inputs()[0].name

    def __call__(self, x):
        return float(self.sesi.run(None, {self.masuk: _kolom([x], self.nama)})[0].ravel()[0])


def _iqr(xs, d=1):
    q = st.quantiles(xs, n=4) if len(xs) > 1 else [xs[0]] * 3
    return f"{q[1]:.{d}f} ({q[0]:.{d}f}–{q[2]:.{d}f})"


def _ringkas(hs):
    return {"tercapai": f"{sum(h.tercapai for h in hs)}/{len(hs)}",
            "menit": _iqr([h.waktu_s / 60 for h in hs]),
            "kapur_g_l": _iqr([h.kapur_g_l for h in hs], 3),
            "asam_mmol_l": _iqr([h.asam_mmol_l for h in hs], 2),
            "ph_maks": _iqr([h.ph_maks for h in hs], 2),
            "langkah_titrasi_median": round(st.median(h.langkah_titrasi for h in hs))}


LANTAI_REL = 0.01   # g/L; penyebut galat relatif agar dosis ≈ 0 (air hampir netral) tidak meledakkan persentase


def evaluasi(n_dosis=400, n_tangki=30):
    usul = {n: Usulan(n) for n in NAMA_MODEL}
    out = {"galat_dosis": {}, "tangki": {}}
    for i, rentang in enumerate(RENTANG):
        _, x, y = _data(n_dosis, rentang, 777 + i)
        for nama, u in usul.items():
            e = np.abs(np.asarray([u(xi) for xi in x]) - y)
            out["galat_dosis"][(rentang, nama)] = {"mae_g_l": round(float(np.median(e)), 4),
                                                   "p90_g_l": round(float(np.percentile(e, 90)), 4),
                                                   "rel_%": round(float(np.median(e / np.maximum(np.abs(y), LANTAI_REL)) * 100), 1)}
    out["tangki"] = {k: {m: _ringkas(hs) for m, hs in ms.items()} for k, ms in hasil_tangki(usul, n_tangki).items()}
    return out


ACUAN = "jar-test penuh + umpan balik"
M_PARSIAL = "FF ML + 3 titik kapur teraerasi + umpan balik"


def hasil_tangki(usul, n_tangki=30, n_tetap=20):
    """Hasil per batch {kasus: {metode: [HasilDosing]}}. Semua metode memakai batch, fitur, dan seed yang sama ->
    berpasangan. Jar-test penuh dan ML + parsial ditambah T_AERASI_JAR (satu seri titik teraerasi sebelum dosis
    feedforward, seperti riverguard_sim.evaluasi.dosing); titrasi ulang umpan balik tidak ditambahkan (ASUMSI)."""
    kasus = {"S1 AAT pH 2,57 (skenario.py)": [AIR_S1] * n_tetap, "S2 AAT separuh ternetral pH 6,5": [AIR_S2] * n_tetap}
    for i, rentang in enumerate(RENTANG):
        rng = random.Random(900 + i)
        kasus[f"batch acak, {LABEL[rentang]}"] = [batch_acak(rng, rentang) for _ in range(n_tangki)]
    tugas = []
    for k, airs in kasus.items():
        rng = random.Random(5)
        for s, a in enumerate(airs):
            x = fitur(a, rng)
            ff = {n: u(x) for n, u in usul.items()}
            tugas += [(k, ACUAN, jartest_umpan_balik, dict(air=a, seed=s, nama=ACUAN)),
                      (k, "PID", pid, dict(air=a, seed=s)),
                      (k, "FF linear (sensor) + PID", pid, dict(air=a, seed=s, dosis_awal=ff["linear_sensor"])),
                      (k, "FF ML sensor + PID (ML-only)", pid, dict(air=a, seed=s, dosis_awal=ff["gbr_sensor"])),
                      (k, M_PARSIAL, jartest_umpan_balik,
                       dict(air=a, seed=s, dosis_awal=ff["gbr_parsial"], nama=M_PARSIAL))]
    out = {}
    for (k, m, *_), h in zip(tugas, _peta([(f, kw) for *_, f, kw in tugas])):
        if m in (ACUAN, M_PARSIAL):
            h.waktu_s += T_AERASI_JAR
        if m == M_PARSIAL:
            h.langkah_titrasi += len(PARSIAL)
        out.setdefault(k, {}).setdefault(m, []).append(h)
    return out


def berpasangan(hasil):
    """Uji Wilcoxon signed-rank (dua sisi) per kasus: tiap metode vs jar-test penuh pada batch yang sama.
    Selisih = metode − jar-test (positif = metode lebih lama / lebih boros). Batch yang tidak tercapai ikut dengan
    waktu = batas waktu (konservatif terhadap metode yang gagal)."""
    from scipy.stats import wilcoxon
    besaran = (("waktu (menit)", lambda h: (h.waktu_s if h.tercapai else BATAS_WAKTU) / 60),
               ("kapur (g/L)", lambda h: h.kapur_g_l))
    baris = []
    for k, ms in hasil.items():
        ref = ms[ACUAN]
        for m, hs in ms.items():
            if m == ACUAN:
                continue
            for b, f in besaran:
                d = [f(h) - f(r) for h, r in zip(hs, ref)]
                p = wilcoxon(d).pvalue if any(abs(x) > 1e-9 for x in d) else 1.0
                baris.append({"kasus": k, "metode": m, "besaran": b, "n": len(d), "selisih_median": round(st.median(d), 3),
                              "metode_lebih_kecil": sum(x < 0 for x in d), "p": float(p)})
    return baris


def markdown_berpasangan(baris):
    s = ["| Kasus | Metode (vs jar-test penuh) | Besaran | n | Selisih median | Metode lebih kecil | p (Wilcoxon) |",
         "| :-- | :-- | :-- | --: | --: | --: | --: |"]
    for b in baris:
        p = "< 0,001" if b["p"] < 0.001 else f"{b['p']:.3f}".replace(".", ",")
        s.append(f"| {b['kasus']} | {b['metode']} | {b['besaran']} | {b['n']} | {b['selisih_median']} | {b['metode_lebih_kecil']}/{b['n']} | {p} |")
    return "\n".join(s)


def markdown(hasil):
    nama = {"linear_sensor": "linear (pH, κ, turbiditas)", "gbr_sensor": "GBR (pH, κ, turbiditas)",
            "gbr_parsial": "GBR (sensor + 3 titik kapur teraerasi)"}
    s = [f"| Model | Uji | Galat absolut median (g/L) | p90 (g/L) | Galat relatif median (penyebut ≥ {LANTAI_REL} g/L) |",
         "| :-- | :-- | --: | --: | --: |"]
    for (r, n), v in hasil["galat_dosis"].items():
        s.append(f"| {nama[n]} | {LABEL[r]} | {v['mae_g_l']} | {v['p90_g_l']} | {v['rel_%']}% |")
    s += ["", "| Kasus | Metode | Tercapai | Waktu (menit) | Kapur (g/L) | Asam (mmol/L) | pH maks | Langkah titrasi |",
          "| :-- | :-- | --: | --: | --: | --: | --: | --: |"]
    for k, ms in hasil["tangki"].items():
        for m, v in ms.items():
            s.append(f"| {k} | {m} | {v['tercapai']} | {v['menit']} | {v['kapur_g_l']} | {v['asam_mmol_l']} | {v['ph_maks']} | {v['langkah_titrasi_median']} |")
    return "\n".join(s)


if __name__ == "__main__":
    if sys.argv[1:] == ["berpasangan"]:      # tanpa melatih ulang: memakai model ONNX yang sudah diekspor
        b = berpasangan(hasil_tangki({n: Usulan(n) for n in NAMA_MODEL}))
        print(markdown_berpasangan(b))
        (MODEL / "dosis_berpasangan.json").write_text(json.dumps(b, indent=1, ensure_ascii=False))
        sys.exit()
    latih()
    h = evaluasi()
    print(f"Target pH {TARGET} (air teraerasi). Median (IQR); langkah titrasi = median\n")
    print(markdown(h))
    (MODEL / "dosis_hasil.json").write_text(json.dumps({"galat_dosis": {f"{r}/{n}": v for (r, n), v in h["galat_dosis"].items()},
                                                        "tangki": h["tangki"]}, indent=1, ensure_ascii=False))
