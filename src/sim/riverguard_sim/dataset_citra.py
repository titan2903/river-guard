"""Daftar sampel citra latih/uji modul CV (proposal §4.6, §4.7, §6.2 baris CV), dirender oleh src/scene3d.

    python -m riverguard_sim.dataset_citra --n 400 --keluar ../../data/citra
    cd ../scene3d && npm run citra -- ../../data/citra          # -> data/citra/img/<id>.png

Menulis sampel.json (masukan renderer), label.csv (nilai sebenarnya per citra), dan meta.json (ambang label). Warna air dihitung dari
spektrum zat warna (tampilan.srgb), bukan dipilih tangan. Set uji memakai pencahayaan dan sudut kamera di LUAR
rentang latih (§4.7: "rentang parameter yang tidak digunakan saat pelatihan"). Semua rentang = ASUMSI.
"""
import argparse
import csv
import json
import random
from pathlib import Path

from .spektral import EPSILON, ptco_acuan
from .tampilan import ALBEDO_DASAR, JALUR_TAMPAK_CM, delta_e, srgb

ZAT_WARNA = sorted(EPSILON)                     # MB, MO, RB5 [R22]
# Batas konsentrasi tiap zat warna = absorbansi puncak 0,2 per cm (ASUMSI), bukan batas Pt-Co: MB hampir tidak
# menyerap di 455 nm, jadi batas Pt-Co yang sama membuat air MB hampir hitam. Batas ini setara MO ±757, RB5 ±228,
# MB ±26 Pt-Co: air MB jelas biru walau jauh di bawah 200 Pt-Co (kasus S3 / alasan ADMI, §4.6).
A_PUNCAK = 0.2
C_MAKS = {z: A_PUNCAK / (max(EPSILON[z]) * 1e-6) for z in ZAT_WARNA}   # µmol/L

# Label deteksi CV (ASUMSI): "warna tidak wajar" = ΔE*ab air terhadap air bening > ΔE air MO pada 160 Pt-Co (ambang L1,
# 0,8 × 200); berlaku untuk corak apa pun. "Ada busa" = tutupan > 0,2 (sama dengan ambang tampilan scene).
DE_AMBANG = delta_e(srgb({"MO": 160 / ptco_acuan({"MO": 1.0})}))
BUSA_AMBANG = 0.2

# (latih, uji): uji = di luar rentang latih, di kedua sisi
INTENSITAS = ((0.7, 1.3), ((0.4, 0.7), (1.3, 1.6)))     # pengali cahaya
RONA = ((0.3, 0.7), ((0.0, 0.3), (0.7, 1.0)))           # 0 = hangat (#ffd2a0), 1 = dingin (#c8dcff)
GESER_M = ((0.0, 0.3), (0.3, 0.6))                      # geser titik bidik kamera (m), arah acak


def _dari(rng, rentang):
    a, b = rng.choice(rentang) if isinstance(rentang[0], tuple) else rentang
    return rng.uniform(a, b)


def _rona_hex(t):
    hangat, dingin = (0xff, 0xd2, 0xa0), (0xc8, 0xdc, 0xff)
    return "#" + "".join(f"{round(h + t * (d - h)):02x}" for h, d in zip(hangat, dingin))


def sampel(i: int, split: str, rng: random.Random) -> dict:
    k = 0 if split == "latih" else 1
    zat = {z: rng.uniform(0, C_MAKS[z]) for z in rng.sample(ZAT_WARNA, rng.choice((0, 1, 1, 2)))}
    busa = 0.0 if rng.random() < 0.5 else rng.uniform(0.05, 0.6)
    geser, arah = _dari(rng, GESER_M[k]), rng.uniform(0, 360)
    rona = _dari(rng, RONA[k])
    return {
        "id": f"{split}-{i:05d}", "split": split, "seed": rng.randrange(2**31),
        "zat_warna": {z: round(c, 4) for z, c in zat.items()},
        "ptco_acuan": round(ptco_acuan(zat), 1), "warna": srgb(zat, albedo=ALBEDO_DASAR), "delta_e": round(delta_e(srgb(zat)), 2),
        "busa": round(busa, 3),
        "intensitas": round(_dari(rng, INTENSITAS[k]), 3), "rona": round(rona, 3), "cahaya": _rona_hex(rona),
        "matahari_deg": round(rng.uniform(25, 80), 1),    # elevasi matahari
        "geser_m": round(geser, 3), "geser_arah_deg": round(arah, 1),
    }


def deret(seed: int, hari=1.0, selang_s=60.0) -> list[dict]:
    """Deret citra air NORMAL (skenario.normal_bervariasi, tanpa busa) untuk mengukur alarm salah kamera per hari.
    Cahaya mengikuti siklus harian (ASUMSI): intensitas 0,4 (malam, lampu) sampai 1,6 (siang), rona hangat pagi/sore
    dan dingin siang, elevasi matahari 10–80°, getaran kamera kecil (geser 0–0,1 m). Rentang ini melampaui rentang latih."""
    import math
    from .skenario import normal_bervariasi
    air, rng, out = normal_bervariasi(seed), random.Random(seed), []
    for i in range(int(hari * 86400 / selang_s)):
        t = i * selang_s
        siang = max(0.0, math.sin(math.pi * ((t / 3600) % 24 - 6) / 12))   # 0 malam, 1 tengah hari
        zat, rona = air(t).zat_warna, 0.1 + 0.8 * siang
        out.append({
            "id": f"deret-{i:05d}", "split": "deret", "seed": rng.randrange(2**31),
            "zat_warna": {z: round(c, 4) for z, c in zat.items()}, "ptco_acuan": round(ptco_acuan(zat), 1),
            "warna": srgb(zat, albedo=ALBEDO_DASAR), "delta_e": round(delta_e(srgb(zat)), 2), "busa": 0.0,
            "intensitas": round(0.4 + 1.2 * siang, 3), "rona": round(rona, 3), "cahaya": _rona_hex(rona),
            "matahari_deg": round(10 + 70 * siang, 1), "geser_m": round(rng.uniform(0, 0.1), 3),
            "geser_arah_deg": round(rng.uniform(0, 360), 1),
        })
    return out


def buat(n: int, seed: int, porsi_uji=0.25) -> list[dict]:
    rng = random.Random(seed)
    n_uji = round(n * porsi_uji)
    return [sampel(i, "uji" if i >= n - n_uji else "latih", rng) for i in range(n)]


KOLOM = ["id", "split", "seed", *[f"{z}_umol_l" for z in ZAT_WARNA], "ptco_acuan", "warna", "delta_e", "warna_tidak_wajar", "busa", "ada_busa",
         "intensitas", "rona", "matahari_deg", "geser_m", "geser_arah_deg", "jalur_tampak_cm"]


def tulis(daftar: list[dict], keluar: Path):
    keluar.mkdir(parents=True, exist_ok=True)
    (keluar / "sampel.json").write_text(json.dumps(daftar, indent=1))
    (keluar / "meta.json").write_text(json.dumps({"delta_e_ambang": DE_AMBANG, "busa_ambang": BUSA_AMBANG}))
    with open(keluar / "label.csv", "w", newline="") as f:
        w = csv.DictWriter(f, KOLOM, extrasaction="ignore")
        w.writeheader()
        for s in daftar:
            w.writerow({**s, **{f"{z}_umol_l": s["zat_warna"].get(z, 0) for z in ZAT_WARNA}, "jalur_tampak_cm": JALUR_TAMPAK_CM,
                        "warna_tidak_wajar": int(s["delta_e"] > DE_AMBANG), "ada_busa": int(s["busa"] > BUSA_AMBANG)})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=400)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--keluar", type=Path, default=Path("../../data/citra"))
    a = ap.parse_args()
    tulis(buat(a.n, a.seed), a.keluar)
    print(f"{a.n} sampel -> {a.keluar}/sampel.json, label.csv")
