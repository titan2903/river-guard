"""Evaluasi offline deteksi L1 vs L1 + L2 (proposal §6.1–6.2: baris Deteksi, Drift; S1–S5, S9).

    python -m riverguard_edge.evaluasi_l2            # skenario kejadian, 20 seed
    python -m riverguard_edge.evaluasi_l2 s9         # S9: 7 hari normal bervariasi, 20 seed (±beberapa menit, paralel)
    python -m riverguard_edge.evaluasi_l2 ganda      # sama, dengan elektroda pH kedua (drift dari selisih A–B)
    python -m riverguard_edge.evaluasi_l2 s9 ganda

Latar air = normal bervariasi (skenario.normal_bervariasi, ASUMSI) dengan seed uji 0–19 (model anomali dilatih pada
seed 1000–1009, ambang dari 2000–2004). Kejadian disisipkan pada t = 30 menit selama 10 menit; gangguan sensor
mulai t = 30 menit. Logika keputusan = InterlockL1 (sama dengan node_mqtt) dan keputusan.KeputusanL2 (sama dengan
node_l2) pada telemetri yang sama.
S3 menaikkan debit ×DEBIT_HUJAN selama kejadian (skenario.FAKTOR_DEBIT). S4 ("yellow boy") di sini hanya dideteksi
lewat turbiditas/konduktivitas: kamera (indeks oranye) tidak dievaluasi di sini (butuh render); hasil CV ada di README
edge (set uji citra).
"""
import statistics as st
import sys
from multiprocessing import Pool


from .anomali import Anomali, fitur
from .drift import DeteksiSensor
from .evaluasi_sensor import ringkas
from .keputusan import KeputusanL2, masalah
from .offline import telemetri
from riverguard_sim.interlock import InterlockL1  # noqa: E402
from riverguard_sim.skenario import AIR_S1, AIR_S2, AIR_S3, AIR_S4, DEBIT_HUJAN, normal_bervariasi  # noqa: E402

N, T0, LAMA = 20, 1800.0, 600.0


def _kejadian(air):
    def buat(seed):
        latar = normal_bervariasi(seed)
        return lambda t: air if T0 <= t < T0 + LAMA else latar(t)
    return buat


def _hujan(t):
    return DEBIT_HUJAN if T0 <= t < T0 + LAMA else 1.0


J = (T0, T0 + LAMA + 120)
# nama: (pembuat sumber(seed), durasi s, gangguan sensor {nama: {atribut: nilai}}, jendela "benar" (mulai, akhir) atau
# None, faktor debit f(t) atau None)
SKEN = {
    "normal bervariasi 6 jam": (normal_bervariasi, 6 * 3600, None, None, None),
    "S1 AAT pH 2,6": (_kejadian(AIR_S1), 3600, None, J, None),
    "S2 pH 6,5 lolos L1, Mn 14 mg/L": (_kejadian(AIR_S2), 3600, None, J, None),
    "S3 hujan TSS 1.067 mg/L, debit ×6": (_kejadian(AIR_S3), 3600, None, J, _hujan),
    "S4 yellow boy (tanpa kamera)": (_kejadian(AIR_S4), 3600, None, J, None),
    "S5 drift pH +1/jam": (normal_bervariasi, 4 * 3600, {"ph": {"drift_per_jam": 1.0}}, (T0, 1e9), None),
    "S5b drift pH −0,5/jam": (normal_bervariasi, 4 * 3600, {"ph": {"drift_per_jam": -0.5}}, (T0, 1e9), None),
    "pH macet": (normal_bervariasi, 2 * 3600, {"ph": {"macet": True}}, (T0, 1e9), None),
}


def jalankan(args):
    """-> dict waktu deteksi (s sejak awal jendela) dan jumlah alarm salah per lapis untuk satu seed."""
    nama, seed, ganda = (*args, False)[:3]
    buat, durasi, gang, jendela, debit = SKEN[nama]
    data = list(telemetri(buat(seed), durasi, seed, gangguan=gang, t_gangguan=T0, ph_ganda=ganda, faktor_debit=debit))
    anom = Anomali()
    skor = anom.skor_batch([fitur(n) for _, n, _ in data])
    l1, det, kep = InterlockL1(), DeteksiSensor(), KeputusanL2()
    hasil = {"L1": None, "L2": None, "L2_sebab": None, "salah_L1": 0, "salah_L2": 0}
    def di(t):
        return jendela is not None and jendela[0] <= t < jendela[1]

    def catat(lapis, t, sebab=None):
        if di(t) and hasil[lapis] is None:
            hasil[lapis] = t - jendela[0]
            if sebab:
                hasil["L2_sebab"] = sebab
        elif not di(t):
            hasil[f"salah_{lapis}"] += 1

    for (t, n, _), s in zip(data, skor):
        k, _ = l1.proses(t, n)
        if k == "alih":
            catat("L1", t)
        status = det.proses(t, n["ph"], n["konduktivitas_us_cm"], n.get("ph_b"))
        anomali = anom.konfirmasi(s)
        if kep.proses(t, masalah(status, anomali, s, anom.ambang)) and kep.keputusan == "alih":
            catat("L2", t, "+".join([x for x in ("macet", "drift") if x in status] + (["anomali"] if anomali else [])))
    return hasil


def kejadian(ganda=False):
    baris = ["| Skenario | L1: terdeteksi · menit (IQR) | L2: terdeteksi · menit (IQR) · sebab | L1+L2 | Run dengan alarm salah L1 / L2 |",
             "| :-- | :-- | :-- | :-- | :-- |"]
    with Pool() as pool:
        for nama, (*_, jendela, _) in SKEN.items():
            hs = pool.map(jalankan, [(nama, s, ganda) for s in range(N)])
            sebab = sorted({h["L2_sebab"] for h in hs if h["L2_sebab"]})
            gab = [min([x for x in (h["L1"], h["L2"]) if x is not None], default=None) for h in hs]
            def j(k, hs=hs):
                return sum(h[k] is not None for h in hs)
            baris.append(f"| {nama} | {j('L1') if jendela else '-'}/{N} · {ringkas([h['L1'] for h in hs])} | "
                         f"{j('L2') if jendela else '-'}/{N} · {ringkas([h['L2'] for h in hs])} · {', '.join(sebab) or '-'} | "
                         f"{sum(g is not None for g in gab) if jendela else '-'}/{N} · {ringkas(gab)} | "
                         f"{sum(h['salah_L1'] > 0 for h in hs)}/{N} / {sum(h['salah_L2'] > 0 for h in hs)}/{N} |")
    return "\n".join(baris)


def s9(hari=7, ganda=False):
    SKEN["S9 normal 7 hari"] = (normal_bervariasi, hari * 86400, None, None, None)
    with Pool() as pool:
        hs = pool.map(jalankan, [("S9 normal 7 hari", s, ganda) for s in range(N)])
    def per_hari(k):
        return [h[k] / hari for h in hs]
    return (f"S9 ({hari} hari × {N} seed): alarm salah L1 per hari median {st.median(per_hari('salah_L1')):.2f} "
            f"(maks {max(per_hari('salah_L1')):.2f}); L2 median {st.median(per_hari('salah_L2')):.2f} "
            f"(maks {max(per_hari('salah_L2')):.2f}); run dengan ≥ 1 alarm salah: L1 {sum(h['salah_L1'] > 0 for h in hs)}/{N}, "
            f"L2 {sum(h['salah_L2'] > 0 for h in hs)}/{N}")


if __name__ == "__main__":
    ganda = "ganda" in sys.argv[1:]
    print(s9(ganda=ganda) if "s9" in sys.argv[1:] else kejadian(ganda))
