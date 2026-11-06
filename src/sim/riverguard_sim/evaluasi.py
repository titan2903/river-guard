"""Evaluasi offline (proposal §6). Semua hasil = kinerja DI BAWAH ASUMSI MODEL.

    python -m riverguard_sim.evaluasi dosing      # RQ2: jar-test + umpan balik vs PID
    python -m riverguard_sim.evaluasi s7          # tangki penuh
    python -m riverguard_sim.evaluasi s10         # fouling sensor pH
"""
import statistics as st
import sys

from .dosing import jartest_umpan_balik, pid
from .skenario import AIR_S1, AIR_S2

N = 20


def _ringkas(hs):
    return {"tercapai": f"{sum(h.tercapai for h in hs)}/{len(hs)}",
            "menit_median": round(st.median(h.waktu_s for h in hs) / 60, 1),
            "menit_maks": round(max(h.waktu_s for h in hs) / 60, 1),
            "kimia_mmol_l": round(st.mean(h.basa_mmol_l + h.asam_mmol_l for h in hs), 1),
            "ph_maks_transien": round(max(h.ph_maks for h in hs), 2),
            "ph_akhir": round(st.mean(h.ph_akhir for h in hs), 2)}


def dosing():
    baris = []
    for nama, air in (("S1 asam kuat", AIR_S1), ("S2 asam lemah ber-penyangga", AIR_S2)):
        for g in (0.05, 0.15):
            baris.append((nama, f"jar-test + umpan balik (galat sampel {g:.0%})",
                          _ringkas([jartest_umpan_balik(air, galat_sampel=g, seed=s) for s in range(N)])))
        baris.append((nama, "PID (disetel pada S1)", _ringkas([pid(air, seed=s) for s in range(N)])))
    return baris


def kendali_l1(seed=0, fouling=1.0):
    """Sensor virtual + L1 seperti node_mqtt, untuk run offline."""
    from .interlock import InterlockL1
    from .sensor import sensor_default
    from .spektral import ptco_dari_kanal
    sen, l1 = sensor_default(seed), InterlockL1()
    sen["ph"].faktor_fouling = fouling

    def k(sim):
        tu = sim.kebenaran()["titik_ukur"]
        n = {"ph": sen["ph"].baca(tu["ph"], sim.cfg.dt), "suhu_c": tu["suhu"], "turbiditas_ntu": tu["turbiditas_ntu"],
             "warna_ptco": ptco_dari_kanal(sen["warna"].baca(tu["zat_warna"]))}
        keputusan, _ = l1.proses(sim.t, n)
        if keputusan:
            sim.perintah_gerbang(keputusan)
    return k


def _run(sk, durasi, fouling=1.0, seed=1, **cfg):
    from .simulator import Konfigurasi, jalankan
    from .skenario import SKENARIO
    return jalankan(Konfigurasi(olah_otomatis=True, seed=seed, **cfg), SKENARIO[sk], durasi, kendali_l1(seed, fouling)).total


def _kol(t):
    return {"lolos_tak_memenuhi_m3": round(t["sungai_tidak_memenuhi_m3"], 2), "luapan_m3": round(t["luapan_m3"], 2),
            "ditampung_m3": round(t["tangki_m3"], 1), "dilepas_setelah_olah_m3": round(t["dilepas_setelah_olah_m3"], 1),
            "salah_lepas_m3": round(t["salah_lepas_m3"], 2), "kembali_ipal_m3": round(t["kembali_ipal_m3"], 1),
            "batch": t["batch_selesai"], "alarm": t["alarm_tangki"]}


def s7():
    from .skenario import LAMA_S7, MULAI
    return [("S7 asam kuat 4 jam", f"tangki {k} m³", _kol(_run("s7", MULAI + LAMA_S7 + 6 * 3600, kapasitas_tangki_m3=k)))
            for k in (150, 250)]


def s10():
    from .skenario import LAMA, MULAI
    out = []
    for f in (1.0, 1.5, 2.0, 5.0, 10.0):
        for g in (0.05, 0.15):
            out.append(("S1 + fouling pH", f"t90 × {f}, galat sampel {g:.0%}",
                        _kol(_run("s1", MULAI + LAMA + 3 * 3600, fouling=f, galat_sampel=g))))
    return out


def cetak(baris):
    kol = list(baris[0][2])
    print("| Air | Metode | " + " | ".join(kol) + " |")
    print("| :-- | :-- | " + " | ".join("--:" for _ in kol) + " |")
    for a, m, r in baris:
        print(f"| {a} | {m} | " + " | ".join(str(r[k]) for k in kol) + " |")


if __name__ == "__main__":
    cetak({"dosing": dosing, "s7": s7, "s10": s10}[sys.argv[1]]())
