"""ML usulan dosis netralisasi (proposal §4.5 "mempersingkat jar-test"; RQ2 §6.2 baris Dosing), diekspor ke ONNX.

    python -m riverguard_edge.dosis_ml          # latih, ekspor model/dosis_*.onnx, evaluasi -> tabel Markdown

Target = dosis basa (mmol/L) agar batch mencapai pH 7,5, dihitung dari kimia simulator (kesetimbangan muatan).
Fitur yang dapat diukur online:
- "sensor"  : pH dan konduktivitas batch.
- "parsial" : sensor + pH sub-sampel setelah 3 langkah titrasi (0,5; 1,0; 1,5 mmol/L NaOH), dengan galat sampel dan
              derau pH yang sama dengan jar-test (dosing.py). Tiga langkah ini menggantikan titrasi penuh.
Model: regresi linear (baseline "feedforward konduktivitas") dan Gradient Boosting (ML).

Batch = air asam dengan penyangga acak (ASUMSI, bukan data pabrik). Latih: fosfat 0–30, asetat 0–10, karbonat
0,5–4 mmol/L, pH 2–5. Uji "dalam rentang" = rentang yang sama (seed lain); uji "di luar rentang" = fosfat 30–60,
asetat 10–20 mmol/L; uji "penyangga jenis lain" = asam format 5–30 mmol/L + karbonat, jenis yang tidak ada di
data latih (§4.7: komposisi kimia yang tidak dipakai saat merancang pengendali). Ringkasan = median (IQR), §6.2.
"""
import json
import random
import statistics as st

import numpy as np

from . import offline  # noqa: F401  (memasang path src/sim)
from .anomali import MODEL, sesi_onnx
from riverguard_sim.dosing import DERAU_PH, ambil_sampel, jartest_umpan_balik, pid  # noqa: E402
from riverguard_sim.kimia import air_dengan_ph, konduktivitas_us_cm, kuat_untuk_ph, ph, tambah_kuat  # noqa: E402
from riverguard_sim.skenario import AIR_S1, AIR_S2  # noqa: E402

TARGET = 7.5
PARSIAL = (0.5, 1.0, 1.5)    # mmol/L NaOH pada sub-sampel
RENTANG = {"latih": {"fosfat": (0, 0.030), "asetat": (0, 0.010)},
           "luar": {"fosfat": (0.030, 0.060), "asetat": (0.010, 0.020)},
           "format": {"format": (0.005, 0.030)}}
LABEL = {"latih": "dalam rentang latih", "luar": "di luar rentang latih (konsentrasi)",
         "format": "penyangga jenis lain (format)"}


def batch_acak(rng, rentang="latih"):
    peny = {n: rng.uniform(*r) for n, r in RENTANG[rentang].items()} | {"karbonat": rng.uniform(0.0005, 0.004)}
    return air_dengan_ph(rng.uniform(2, 5), peny, garam=rng.uniform(0.005, 0.02))


def dosis_benar(air):
    return (kuat_untuk_ph(TARGET, air.penyangga) - air.kuat) * 1e3


def fitur(air, rng, galat_sampel=0.05, parsial=True):
    x = [ph(air) + rng.gauss(0, DERAU_PH), konduktivitas_us_cm(air) * (1 + rng.gauss(0, 0.01))]
    if parsial:
        s = ambil_sampel(air, galat_sampel, rng)
        x += [ph(tambah_kuat(s, d * 1e-3)) + rng.gauss(0, DERAU_PH) for d in PARSIAL]
    return x


def _data(n, rentang, seed, parsial):
    rng = random.Random(seed)
    airs = [batch_acak(rng, rentang) for _ in range(n)]
    return airs, np.asarray([fitur(a, rng, parsial=parsial) for a in airs], np.float32), np.asarray([dosis_benar(a) for a in airs])


def latih(n=3000):
    from skl2onnx import to_onnx
    from sklearn.ensemble import GradientBoostingRegressor
    from sklearn.linear_model import LinearRegression
    model = {}
    for nama, parsial, est in (("linear_sensor", False, LinearRegression()), ("gbr_sensor", False, None),
                               ("gbr_parsial", True, None)):
        _, x, y = _data(n, "latih", 1, parsial)
        m = est or GradientBoostingRegressor(n_estimators=300, max_depth=3, learning_rate=0.05, random_state=0)
        m.fit(x, y)
        onx = to_onnx(m, x[:1], target_opset={"": 17, "ai.onnx.ml": 3})
        (MODEL / f"dosis_{nama}.onnx").write_bytes(onx.SerializeToString())
        model[nama] = (m, parsial)
    return model


class Usulan:
    """Inferensi ONNX Runtime untuk satu model dosis."""

    def __init__(self, nama):
        self.sesi = sesi_onnx(MODEL / f"dosis_{nama}.onnx")
        self.masuk = self.sesi.get_inputs()[0].name

    def __call__(self, x):
        return float(self.sesi.run(None, {self.masuk: np.asarray([x], np.float32)})[0].ravel()[0])


def _iqr(xs, d=1):
    q = st.quantiles(xs, n=4) if len(xs) > 1 else [xs[0]] * 3
    return f"{q[1]:.{d}f} ({q[0]:.{d}f}–{q[2]:.{d}f})"


def _ringkas(hs):
    return {"tercapai": f"{sum(h.tercapai for h in hs)}/{len(hs)}",
            "menit": _iqr([h.waktu_s / 60 for h in hs]),
            "kimia_mmol_l": _iqr([h.basa_mmol_l + h.asam_mmol_l for h in hs]),
            "ph_maks": _iqr([h.ph_maks for h in hs], 2),
            "langkah_titrasi_median": round(st.median(h.langkah_titrasi for h in hs))}


def evaluasi(n_dosis=400, n_tangki=30):
    usul = {n: Usulan(n) for n in ("linear_sensor", "gbr_sensor", "gbr_parsial")}
    out = {"galat_dosis": {}, "tangki": {}}
    for i, rentang in enumerate(RENTANG):
        for nama, u in usul.items():
            airs, x, y = _data(n_dosis, rentang, 777 + i, nama.endswith("parsial"))
            p = np.asarray([u(xi) for xi in x])
            ape = np.abs(p - y) / np.maximum(y, 1e-6)
            out["galat_dosis"][(rentang, nama)] = {"mape_%": round(float(np.median(ape) * 100), 1),
                                                   "p90_ape_%": round(float(np.percentile(ape, 90) * 100), 1)}
    kasus = {"S1 (asam kuat)": [AIR_S1] * 20, "S2 (asam lemah ber-penyangga)": [AIR_S2] * 20}
    for i, rentang in enumerate(RENTANG):
        rng = random.Random(900 + i)
        kasus[f"batch acak, {LABEL[rentang]}"] = [batch_acak(rng, rentang) for _ in range(n_tangki)]
    for nama_kasus, airs in kasus.items():
        rng = random.Random(5)
        metode = {
            "jar-test penuh + umpan balik": lambda a, s: jartest_umpan_balik(a, seed=s),
            "PID": lambda a, s: pid(a, seed=s),
            "FF linear (pH, konduktivitas) + PID":
                lambda a, s, rng=rng: pid(a, seed=s, dosis_awal=usul["linear_sensor"](fitur(a, rng, parsial=False))),
            "FF ML sensor + PID (ML-only)":
                lambda a, s, rng=rng: pid(a, seed=s, dosis_awal=usul["gbr_sensor"](fitur(a, rng, parsial=False))),
            "FF ML + titrasi parsial 3 langkah + umpan balik": lambda a, s, rng=rng: _parsial(a, s, usul["gbr_parsial"], rng),
        }
        out["tangki"][nama_kasus] = {m: _ringkas([f(a, s) for s, a in enumerate(airs)]) for m, f in metode.items()}
    return out


def _parsial(a, s, u, rng):
    h = jartest_umpan_balik(a, seed=s, dosis_awal=u(fitur(a, rng, parsial=True)), nama="ML + parsial")
    h.langkah_titrasi += len(PARSIAL)
    return h


def markdown(hasil):
    nama = {"linear_sensor": "linear (pH, konduktivitas)", "gbr_sensor": "GBR (pH, konduktivitas)",
            "gbr_parsial": "GBR (pH, konduktivitas, 3 titik titrasi)"}
    s = ["| Model | Uji | Galat dosis relatif median | p90 |", "| :-- | :-- | --: | --: |"]
    for (r, n), v in hasil["galat_dosis"].items():
        s.append(f"| {nama[n]} | {LABEL[r]} | {v['mape_%']}% | {v['p90_ape_%']}% |")
    s += ["", "| Kasus | Metode | Tercapai | Waktu (menit) | Bahan kimia (mmol/L) | pH maks | Langkah titrasi |",
          "| :-- | :-- | --: | --: | --: | --: | --: |"]
    for k, ms in hasil["tangki"].items():
        for m, v in ms.items():
            s.append(f"| {k} | {m} | {v['tercapai']} | {v['menit']} | {v['kimia_mmol_l']} | {v['ph_maks']} | {v['langkah_titrasi_median']} |")
    return "\n".join(s)


if __name__ == "__main__":
    latih()
    h = evaluasi()
    print("Median (IQR); langkah titrasi = median\n")
    print(markdown(h))
    (MODEL / "dosis_hasil.json").write_text(json.dumps({"galat_dosis": {f"{r}/{n}": v for (r, n), v in h["galat_dosis"].items()},
                                                        "tangki": h["tangki"]}, indent=1, ensure_ascii=False))
