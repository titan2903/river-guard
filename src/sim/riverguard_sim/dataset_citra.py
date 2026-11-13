"""Daftar sampel citra latih/uji modul CV kamera S (spesifikasi pivot §5.9), dirender oleh src/scene3d.

    python -m riverguard_sim.dataset_citra --n 400 --keluar ../../data/citra
    cd ../scene3d && npm run citra -- ../../data/citra          # -> data/citra/img/<id>.png

Menulis sampel.json (masukan renderer), label.csv (nilai sebenarnya per citra; kolom dijelaskan di meta.json) dan
meta.json. Warna air dihitung dari `tampilan.srgb` sebuah `Air` yang dibangun dari label, bukan dipilih tangan. Set uji
memakai pencahayaan dan sudut kamera di LUAR rentang latih ("rentang parameter yang tidak digunakan saat pelatihan").
Semua rentang = ASUMSI.
"""
import argparse
import csv
import json
import math
import random
from pathlib import Path

from .kimia import Air
from .tampilan import M_FE, srgb

TSS_MG_L = (10.0, 2000.0)        # TSS sedimen, log-uniform (ASUMSI)
FE_MAKS_MG_L = 20.0              # Fe(OH)₃ partikulat mg Fe/L: 0 dengan peluang 0,5, selain itu uniform 0–20 (ASUMSI)
MUKA_AIR_M = (0.5, 2.0)          # tinggi air di rambu duga KP4 (ASUMSI)
TSS_NORMAL_MAKS = 100.0          # "air normal" = tanpa Fe(OH)₃ dan TSS ≤ 100 mg/L (normal_bervariasi: 10–90; ASUMSI)

# (latih, uji): uji = di luar rentang latih, di kedua sisi
INTENSITAS = ((0.7, 1.3), ((0.4, 0.7), (1.3, 1.6)))     # pengali cahaya
RONA = ((0.3, 0.7), ((0.0, 0.3), (0.7, 1.0)))           # 0 = hangat (#ffd2a0), 1 = dingin (#c8dcff)
GESER_M = ((0.0, 0.3), (0.3, 0.6))                      # geser titik bidik kamera (m), arah acak

KOLOM = {
    "id": "nama citra img/<id>.png", "split": "latih | uji | deret", "seed": "seed acak per sampel",
    "tss_mg_l": "TSS total mg/L (sedimen + massa Fe(OH)₃) = Air.tss_mg_l; dibaca renderer (opasitas air)",
    "fe_oh3_mg_l": "Fe(OH)₃ partikulat, mg Fe/L", "muka_air_m": "tinggi air KP4 di rambu duga (m); dibaca renderer",
    "air_normal": f"1 bila fe_oh3_mg_l = 0 dan tss_mg_l ≤ {TSS_NORMAL_MAKS:g}", "warna": "hex sRGB air (tampilan.srgb)",
    "intensitas": "pengali cahaya", "rona": "0 hangat .. 1 dingin", "matahari_deg": "elevasi matahari",
    "geser_m": "geser titik bidik kamera (m)", "geser_arah_deg": "arah geser",
}


def _dari(rng, rentang):
    a, b = rng.choice(rentang) if isinstance(rentang[0], tuple) else rentang
    return rng.uniform(a, b)


def _rona_hex(t):
    hangat, dingin = (0xff, 0xd2, 0xa0), (0xc8, 0xdc, 0xff)
    return "#" + "".join(f"{round(h + t * (d - h)):02x}" for h, d in zip(hangat, dingin))


def _air(tss_sedimen, fe_mg_l, muka, **lain) -> dict:
    air = Air(tss_kasar_mg_l=tss_sedimen, fe_oh3=fe_mg_l / M_FE / 1000)
    return {"tss_mg_l": round(air.tss_mg_l, 1), "fe_oh3_mg_l": round(fe_mg_l, 3), "muka_air_m": round(muka, 3),
            "air_normal": int(fe_mg_l == 0 and air.tss_mg_l <= TSS_NORMAL_MAKS), "warna": srgb(air), **lain}


def _cahaya(rng, k):
    rona = _dari(rng, RONA[k])
    return {"intensitas": round(_dari(rng, INTENSITAS[k]), 3), "rona": round(rona, 3), "cahaya": _rona_hex(rona),
            "matahari_deg": round(rng.uniform(25, 80), 1),     # elevasi matahari (ASUMSI; latih = uji, bukan sumbu di luar rentang)
            "geser_m": round(_dari(rng, GESER_M[k]), 3), "geser_arah_deg": round(rng.uniform(0, 360), 1)}


def sampel(i: int, split: str, rng: random.Random, fe_mg_l=None, tss=None) -> dict:
    """fe_mg_l / tss (TSS sedimen) memaksa nilai label; dipakai tes (sampel mirip S4 / air normal)."""
    k = 0 if split == "latih" else 1
    if tss is None:
        tss = math.exp(rng.uniform(*map(math.log, TSS_MG_L)))
    if fe_mg_l is None:
        fe_mg_l = 0.0 if rng.random() < 0.5 else rng.uniform(0, FE_MAKS_MG_L)
    muka = rng.uniform(*MUKA_AIR_M)
    return {"id": f"{split}-{i:05d}", "split": split, "seed": rng.randrange(2**31),
            **_air(tss, fe_mg_l, muka), **_cahaya(rng, k)}


def deret(seed: int, hari=1.0, selang_s=60.0) -> list[dict]:
    """Deret citra air NORMAL (skenario.normal_bervariasi) untuk mengukur alarm salah kamera per hari. Fe(OH)₃ air
    normal 0,5 mg/L (skenario._normal). Muka air KP4 berayun pelan 0,9–1,5 m (periode 1 hari, ASUMSI). Cahaya
    mengikuti siklus harian (ASUMSI): intensitas 0,4 (malam, lampu) sampai 1,6 (siang), rona hangat pagi/sore dan
    dingin siang, elevasi matahari 10–80°, getaran kamera kecil (geser 0–0,1 m). Rentang ini melampaui rentang latih."""
    from .skenario import normal_bervariasi
    air, rng, out = normal_bervariasi(seed), random.Random(seed), []
    for i in range(int(hari * 86400 / selang_s)):
        t = i * selang_s
        siang = max(0.0, math.sin(math.pi * ((t / 3600) % 24 - 6) / 12))   # 0 malam, 1 tengah hari
        a, rona = air(t), 0.1 + 0.8 * siang
        muka = 1.2 + 0.3 * math.sin(2 * math.pi * t / 86400)
        out.append({
            "id": f"deret-{i:05d}", "split": "deret", "seed": rng.randrange(2**31),
            "tss_mg_l": round(a.tss_mg_l, 1), "fe_oh3_mg_l": round(a.fe_oh3 * M_FE * 1000, 3), "muka_air_m": round(muka, 3),
            "air_normal": int(a.tss_mg_l <= TSS_NORMAL_MAKS), "warna": srgb(a),
            "intensitas": round(0.4 + 1.2 * siang, 3), "rona": round(rona, 3), "cahaya": _rona_hex(rona),
            "matahari_deg": round(10 + 70 * siang, 1), "geser_m": round(rng.uniform(0, 0.1), 3),
            "geser_arah_deg": round(rng.uniform(0, 360), 1),
        })
    return out


def buat(n: int, seed: int, porsi_uji=0.25) -> list[dict]:
    rng = random.Random(seed)
    n_uji = round(n * porsi_uji)
    return [sampel(i, "uji" if i >= n - n_uji else "latih", rng) for i in range(n)]


def tulis(daftar: list[dict], keluar: Path):
    keluar.mkdir(parents=True, exist_ok=True)
    (keluar / "sampel.json").write_text(json.dumps(daftar, indent=1))
    (keluar / "meta.json").write_text(json.dumps({"kolom": KOLOM, "tss_normal_maks_mg_l": TSS_NORMAL_MAKS}, indent=1,
                                                 ensure_ascii=False))
    with open(keluar / "label.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(KOLOM), extrasaction="ignore")
        w.writeheader()
        w.writerows(daftar)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=400)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--keluar", type=Path, default=Path("../../data/citra"))
    a = ap.parse_args()
    tulis(buat(a.n, a.seed), a.keluar)
    print(f"{a.n} sampel -> {a.keluar}/sampel.json, label.csv")
