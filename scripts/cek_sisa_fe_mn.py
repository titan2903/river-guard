"""Asal lepas palsu Fe/Mn per komposisi (mode dengan pemicu, seed 7 + 101–105, k 0,85, TSS σ 15 %, lab σ 5 %); jalankan: src/sim/.venv/bin/python scripts/cek_sisa_fe_mn.py."""
import sys
import time
from collections import Counter
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "sim"))

from riverguard_sim import evaluasi as ev  # noqa: E402
from riverguard_sim.skenario import M_MN  # noqa: E402
from riverguard_sim.verifikasi import MENAHAN, nilai_kelas  # noqa: E402


def per_komposisi(seed, k=0.85):
    """_rq1_hitung apa adanya (rng, lab, urutan sama); verifikasi dibungkus untuk mencatat lepas per komposisi."""
    galat_tss, galat_lab, _ = ev.GALAT_RQ1[0]
    lepas = Counter()
    asli = ev.verifikasi

    def catat(sensor, benar, *a, **kw):
        v = asli(sensor, benar, *a, **kw)
        lepas[id(benar)] += v["keputusan_akhir"] == "lepas"
        return v

    with mock.patch.object(ev, "verifikasi", catat):
        c = ev._rq1_hitung(k, galat_tss, galat_lab, seed=seed, pemicu=True)
    rek = ev._rekaman(seed, ev.N_OLAH)
    baris = []
    for (air, _), r in zip(rek, ev.populasi(seed, ev.N_OLAH, True, "penambangan")):  # kunci cache = panggilan _rq1_hitung
        g = nilai_kelas(r["benar"], "penambangan", ev.ACUAN)
        baris.append({"seed": seed, "ph_masuk": r["ph_min"], "mn_masuk": (air.mn2 + air.mn_endap) * M_MN * 1000,
                      "mn_keluar": r["benar"]["mn"], "pemicu": r["pemicu"], "tahap": r["tahap"],
                      "gagal_fe": g["fe"] == "gagal", "gagal_mn": g["mn"] == "gagal",
                      "gagal_ph": g["ph"] == "gagal", "gagal_tss": g["tss"] == "gagal",
                      "lepas": lepas[id(r["benar"])]})
    assert sum(b["lepas"] for b in baris if b["gagal_fe"] or b["gagal_mn"]) == c["salah_lepas_fe_mn"]
    return baris, c


def main():
    t0 = time.time()
    semua, total_fm = [], 0
    for sd in (7, *ev.SEED_UJI):
        baris, c = per_komposisi(sd)
        semua += baris
        total_fm += c["salah_lepas_fe_mn"]
    gagal = [b for b in semua if b["gagal_fe"] or b["gagal_mn"]]
    tanpa = [b for b in gagal if not b["pemicu"] & MENAHAN]
    tanpa_lepas = [b for b in tanpa if b["lepas"]]
    berpemicu = [b for b in gagal if b["pemicu"] & MENAHAN]
    rentang = lambda xs, d=2: f"{min(xs):.{d}f}–{max(xs):.{d}f}" if xs else "–"  # noqa: E731
    print(f"# Cek sisa lepas palsu Fe/Mn\n\nPerintah: `src/sim/.venv/bin/python scripts/cek_sisa_fe_mn.py` · seed 7 + "
          f"101–105 · mode dengan pemicu · k = 0,85 · TSS σ 15 %, lab σ 5 % · {len(semua)} komposisi × {ev.N_ULANG} "
          f"ulangan.\n")
    print(f"- Lepas palsu Fe/Mn total: {total_fm} (harus sama dengan `rq1-fe-mn` mode 1)")
    print(f"- Komposisi gagal Fe/Mn: {len(gagal)} (Mn {sum(b['gagal_mn'] for b in gagal)}, Fe saja "
          f"{sum(b['gagal_fe'] and not b['gagal_mn'] for b in gagal)})")
    print(f"- Tanpa pemicu yang menahan: {len(tanpa)} komposisi ({sum(not b['pemicu'] for b in tanpa)} tanpa pemicu "
          f"sama sekali, {sum(b['pemicu'] == {'harian'} for b in tanpa)} hanya harian), lepas palsu "
          f"{sum(b['lepas'] for b in tanpa)}; {len(tanpa_lepas)} komposisi dengan ≥ 1 lepas")
    print(f"  - pH masuk {rentang([b['ph_masuk'] for b in tanpa])}, Mn masuk {rentang([b['mn_masuk'] for b in tanpa], 1)}"
          f" mg/L, Mn keluar {rentang([b['mn_keluar'] for b in tanpa])} mg/L, tahap: "
          f"{sorted({b['tahap'] for b in tanpa})}")
    print(f"- Berpemicu (menahan) yang tetap gagal: {len(berpemicu)} komposisi, lepas palsu "
          f"{sum(b['lepas'] for b in berpemicu)}")
    print(f"- pH/TSS keluar olah: gagal TSS {sum(b['gagal_tss'] for b in semua)}/{len(semua)}, gagal pH "
          f"{sum(b['gagal_ph'] for b in semua)}/{len(semua)}")
    print(f"\nWaktu jalan: {(time.time() - t0) / 60:.1f} mnt")


if __name__ == "__main__":
    main()
