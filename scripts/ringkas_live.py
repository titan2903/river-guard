"""Ringkas log MQTT rekaman live (rekam-demo.py + REKAM_LOG) jadi angka live hasil-evaluasi: ringkas_live.py [mqtt.jsonl.gz]."""
import gzip
import json
import statistics as st
import sys
from collections import defaultdict

ORANYE_AMBANG = 0.188      # = riverguard_sim.verifikasi.ORANYE_AMBANG (cv.json seed 1)
JEDA_GANTI_S = 2.0         # pesan L2 ≤ 2 s jam dinding setelah ganti skenario masih membawa citra skenario lama
NORMAL = ("normal", "s5", "s8")   # air sebenarnya normal sepanjang skenario (gangguan hanya pada sensor/node)
MUKA_LATIH_M = 2.0         # batas atas rentang latih CV muka air (0,5–2,0 m)
FE_ORANYE = 1.0            # mg/L Fe(OH)₃ di titik ukur: "air oranye tiba"


def baca(path):
    with (gzip.open if str(path).endswith(".gz") else open)(path, "rt") as f:
        rec = [json.loads(x) for x in f if x.strip()]
    mulai, posisi = {}, 0.0   # skenario -> jam dinding kebenaran pertama; posisi gerbang benar terakhir
    for r in rec:
        posisi = r["posisi"] if r["j"] == "kebenaran" else posisi
        r["tutup"] = posisi >= 0.5
        sk = r.get("sk") if r["j"] == "kebenaran" else r["k"].get("sk")
        if sk:
            mulai.setdefault(sk, r["w"])
    return rec, mulai


def oranye(p):
    return bool(p.get("kamera")) and p["kamera"]["oranye_indeks"] > ORANYE_AMBANG


def main(path="docs/hasil/live-2026-11-14/mqtt.jsonl.gz"):
    rec, mulai = baca(path)
    l2 = defaultdict(list)
    for r in rec:
        sk = r["k"].get("sk") if "k" in r else None
        if r["j"] == "l2/status" and sk and r["w"] - mulai[sk] > JEDA_GANTI_S:
            l2[sk].append(r)
    print(f"# Ringkasan {path} (pesan L2 ≤ {JEDA_GANTI_S:.0f} s setelah ganti skenario tidak dihitung)\n")

    print("| Skenario | Pesan L2 | Oranye > ambang (saat gerbang tutup) | warna_tidak_wajar (saat tutup) | "
          "Pemicu `kamera` (l2) | Lolos m³ | Luapan m³ |")
    print("| :-- | --: | --: | --: | --: | --: | --: |")
    akhir = {r["sk"]: r for r in rec if r["j"] == "kebenaran"}
    for sk in mulai:
        xs = l2[sk]
        o = [r for r in xs if oranye(r["p"])]
        w = [r for r in xs if r["p"].get("kamera") and r["p"]["kamera"]["warna_tidak_wajar"]]
        print(f"| {sk} | {len(xs)} | {len(o)} ({sum(r['tutup'] for r in o)}) | {len(w)} ({sum(r['tutup'] for r in w)}) | "
              f"{sum('kamera' in (r['p'].get('pemicu_logam') or []) for r in xs)} | "
              f"{akhir[sk]['lolos_m3']:.2f} | {akhir[sk]['luapan_m3']:.1f} |")

    print("\n## Air normal (" + ", ".join(NORMAL) + ")")
    xs = [r for sk in NORMAL for r in l2[sk] if r["p"].get("kamera")]
    if xs:
        print(f"pesan dengan kamera {len(xs)}; oranye > ambang {sum(oranye(r['p']) for r in xs)}; oranye maks "
              f"{max(r['p']['kamera']['oranye_indeks'] for r in xs):.3f}; warna_tidak_wajar "
              f"{sum(r['p']['kamera']['warna_tidak_wajar'] for r in xs)}")

    if "s4" in mulai:
        print("\n## S4")
        s4 = [r for r in l2["s4"] if r["k"].get("fe_oh3_s", 0) > FE_ORANYE]
        if s4:
            ix = [r["p"]["kamera"]["oranye_indeks"] for r in s4 if r["p"].get("kamera")]
            print(f"selama air oranye di titik ukur (Fe(OH)₃ > {FE_ORANYE} mg/L): {len(s4)} pesan, oranye > ambang "
                  f"{sum(oranye(r['p']) for r in s4)}, median {st.median(ix):.2f}, maks {max(ix):.2f}")
            tiba = next(r["w"] for r in rec if r["j"] == "kebenaran" and r["sk"] == "s4" and r["fe_oh3_s"] > FE_ORANYE)
            det = next((r["w"] for r in s4 if oranye(r["p"])), None)
            print(f"deteksi pertama: {det - tiba:.1f} s jam dinding setelah air oranye tiba di titik ukur" if det else "tidak terdeteksi")
        alasan = sorted({a.split(" (")[0] for r in l2["s4"] if r["p"].get("keputusan") == "alih"
                         for a in (r["p"].get("alasan") or "").split("; ") if a})
        print(f"alasan L2 alih: {alasan}")

    print("\n## Muka air kamera vs benar (semua skenario, pesan dengan kamera)")
    for nama, cocok in ((f"muka benar ≤ {MUKA_LATIH_M} m", lambda m: m <= MUKA_LATIH_M),
                        (f"muka benar > {MUKA_LATIH_M} m", lambda m: m > MUKA_LATIH_M)):
        d = [(r["p"]["kamera"]["muka_air_m"] - r["k"]["muka"], r["k"]["muka"]) for sk in l2 for r in l2[sk]
             if r["p"].get("kamera") and "muka" in r["k"] and cocok(r["k"]["muka"])]
        if d:
            e = [abs(x) for x, _ in d]
            print(f"{nama}: {len(d)} pesan, muka benar {min(m for _, m in d):.2f}–{max(m for _, m in d):.2f} m, "
                  f"|selisih| median {st.median(e):.3f} m, maks {max(e):.2f} m, selisih min {min(x for x, _ in d):+.2f} m")

    print("\n## Gerbang (gerbang/status: perubahan target, t = menit simulasi sejak skenario mulai)")
    for sk in mulai:
        g = [r for r in rec if r["j"] == "gerbang/status" and r["k"].get("sk") == sk]
        lalu, ubah, tutup = None, [], []   # tutup = [(w, t) mulai alih, (w, t) mulai lepas berikutnya]
        for r in g:
            if r["p"].get("target") != lalu:
                lalu = r["p"]["target"]
                ubah.append(f"{r['k'].get('t', 0) / 60:.1f}′ {lalu} ({r['p'].get('sumber')})")
                if lalu == "alih" and r["p"].get("sumber") != "reset":
                    tutup.append([(r["w"], r["k"].get("t", 0)), None])
                elif lalu == "lepas" and tutup and tutup[-1][1] is None:
                    tutup[-1][1] = (r["w"], r["k"].get("t", 0))
        print(f"{sk}: " + " → ".join(ubah))
        muka = [r["muka"] for r in rec if r["j"] == "kebenaran" and r["sk"] == sk]
        print(f"   tutup {len(tutup)}×, dibuka lagi {sum(b is not None for _, b in tutup)}×; lama tutup (jam dinding s / menit "
              "simulasi): " + ", ".join(f"{b[0] - a[0]:.0f} s / {(b[1] - a[1]) / 60:.1f}′" if b else "sampai akhir log"
                                        for a, b in tutup)
              + f"; muka KP4 maks {max(muka):.2f} m (isi ≈ {(max(muka) - 0.8) * 1200:.0f} m³ di atas muka dasar)")

    print("\n## Siklus KP4 (kolam/status: perubahan fase, t = menit simulasi)")
    for sk in mulai:
        k = [r for r in rec if r["j"] == "kolam/status" and r["k"].get("sk") == sk]
        lalu, ubah, pemicu, lab = None, [], set(), None
        for r in k:
            p = r["p"]
            pemicu |= set(p.get("pemicu_logam") or [])
            if (p.get("uji_lab") or {}).get("hasil"):
                lab = p["uji_lab"]
            if p.get("fase") != lalu:
                lalu = p["fase"]
                ubah.append(f"{r['k'].get('t', 0) / 60:.0f}′ {lalu}")
        print(f"{sk}: " + " → ".join(ubah) + f" · pemicu {sorted(pemicu)}"
              + (f" · lab {lab['parameter']} {lab['hasil']} {lab['keputusan']}" if lab else ""))


if __name__ == "__main__":
    main(*sys.argv[1:])
