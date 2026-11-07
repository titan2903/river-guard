"""Evaluasi offline (proposal §6). Semua hasil = kinerja DI BAWAH ASUMSI MODEL.

    python -m riverguard_sim.evaluasi dosing      # RQ2: jar-test + umpan balik vs PID
    python -m riverguard_sim.evaluasi s7          # tangki penuh
    python -m riverguard_sim.evaluasi s10         # fouling sensor pH
    python -m riverguard_sim.evaluasi rq1         # RQ1: salah lepas / salah tahan / uji lab vs k
    python -m riverguard_sim.evaluasi tangki      # RQ2: kebutuhan tangki vs debit
    python -m riverguard_sim.evaluasi sensitivitas  # volume lolos vs L dan t_sensor (fouling)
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




# --- RQ1: ketepatan keputusan lepas ------------------------------------------------------------------------
def batch_acak(rng, debit):
    """Nilai SEBENARNYA satu batch setelah olah. ASUMSI sebaran (tanpa data pabrik): tiap parameter independen,
    seragam 0,5–1,2 × baku mutu (COD, TSS, warna), pH seragam 5,8–9,2, suhu 26–40 °C; zat warna = campuran acak
    MO/RB5/MB yang diskalakan ke Pt-Co sasaran. Sebaran ini sengaja menaruh banyak batch di sekitar baku mutu."""
    from .spektral import ptco_acuan
    from .verifikasi import baku_mutu
    bm = baku_mutu(debit)
    bobot = {n: rng.random() for n in ("MO", "RB5", "MB")}
    satuan = ptco_acuan(bobot)
    sasaran = rng.uniform(0.5, 1.2) * bm["warna_ptco"]
    zw = {n: w * sasaran / satuan for n, w in bobot.items()}
    return {"ph": rng.uniform(5.8, 9.2), "suhu_c": rng.uniform(26, 40), "warna_ptco": ptco_acuan(zw),
            "cod_mg_l": rng.uniform(0.5, 1.2) * bm["cod_mg_l"], "tss_mg_l": rng.uniform(0.5, 1.2) * bm["tss_mg_l"]}, zw


def baca_sensor(benar, zw, rng, galat_cod_sd, galat_tss_sd):
    """Pembacaan sensor tangki sesuai model §4.8 (pH ±0,05; suhu ±0,2; warna dari sensor spektral F2/F3;
    COD online dengan galat relatif + bias warna; TSS perkiraan dari turbiditas)."""
    from .sensor import SensorCOD
    from .spektral import SensorSpektral, ptco_dari_kanal
    return {"ph": benar["ph"] + rng.gauss(0, 0.05), "suhu_c": benar["suhu_c"] + rng.gauss(0, 0.2),
            "warna_ptco": ptco_dari_kanal(SensorSpektral(seed=rng.randrange(1 << 30)).baca(zw)),
            "cod_mg_l": SensorCOD(galat_relatif_sd=galat_cod_sd, seed=rng.randrange(1 << 30)).baca(benar["cod_mg_l"], benar["warna_ptco"]),
            "tss_mg_l": benar["tss_mg_l"] * (1 + rng.gauss(0, galat_tss_sd))}


def rq1(n=4000, debit=1200.0, seed=7):
    """Laju salah lepas (dari batch yang sebenarnya TIDAK memenuhi), salah tahan (dari batch yang memenuhi), dan
    porsi batch yang diuji lab, terhadap k, galat sensor, dan galat lab. Batch yang sama dipakai untuk semua k."""
    import random
    from .verifikasi import KriteriaLepas, LabVirtual, keputusan_sensor, nilai_kelas, verifikasi
    acuan = KriteriaLepas(k=1.0, margin_ph=0.0)
    baris = []
    for galat_cod, galat_tss, galat_lab, label in ((0.05, 0.15, 0.05, "COD σ 5%, TSS σ 15%, lab σ 5%"),
                                                   (0.05, 0.15, 0.02, "COD σ 5%, TSS σ 15%, lab σ 2%"),
                                                   (0.10, 0.25, 0.05, "COD σ 10%, TSS σ 25%, lab σ 5%")):
        for k in (0.7, 0.8, 0.85, 0.9, 1.0):
            rng = random.Random(seed)            # batch yang sama untuk semua k
            lab = LabVirtual(galat_relatif_sd=galat_lab, seed=seed)
            kr = KriteriaLepas(k=k)
            c = dict(n=0, memenuhi=0, tidak=0, salah_lepas=0, salah_tahan=0, lab=0, salah_lepas_tanpa_lab=0, salah_tahan_tanpa_lab=0)
            for _ in range(n):
                benar, zw = batch_acak(rng, debit)
                sensor = baca_sensor(benar, zw, rng, galat_cod, galat_tss)
                ok = "gagal" not in nilai_kelas(benar, debit, acuan).values()
                v = verifikasi(sensor, benar, debit, lab, kr)
                lepas = v["keputusan"] == "lepas"
                c["n"] += 1; c["memenuhi"] += ok; c["tidak"] += not ok
                c["salah_lepas"] += lepas and not ok
                c["salah_tahan"] += (not lepas) and ok
                c["lab"] += v["hasil_lab"] is not None
                # pembanding tanpa lab: zona abu-abu langsung ditolak
                lepas_tl = keputusan_sensor(v["kelas_sensor"]) == "lepas"
                c["salah_lepas_tanpa_lab"] += lepas_tl and not ok
                c["salah_tahan_tanpa_lab"] += (not lepas_tl) and ok
            baris.append((label, f"k = {k}", {
                "salah_lepas_%": round(100 * c["salah_lepas"] / c["tidak"], 2),
                "salah_tahan_%": round(100 * c["salah_tahan"] / c["memenuhi"], 1),
                "uji_lab_%": round(100 * c["lab"] / c["n"], 1),
                "tanpa_lab_salah_lepas_%": round(100 * c["salah_lepas_tanpa_lab"] / c["tidak"], 2),
                "tanpa_lab_salah_tahan_%": round(100 * c["salah_tahan_tanpa_lab"] / c["memenuhi"], 1),
                "batch_memenuhi_%": round(100 * c["memenuhi"] / c["n"], 1)}))
    return baris


# --- RQ2: kebutuhan tangki terhadap debit -----------------------------------------------------------------
def tangki(debit_list=(50, 100, 500, 1200, 3000), durasi_menit=(10, 30, 60, 240)):
    """Volume tertampung maksimum (simulasi, tangki tak terbatas) untuk satu kejadian asam kuat berdurasi D,
    dibandingkan dengan rumus §4.3 V = Q × t_kejadian. Selisihnya = tambahan karena jeda deteksi, konfirmasi L1,
    waktu aktuasi, dan masa tahan 60 s sebelum gerbang kembali 'lepas'. Kolom terakhir: bila gerbang ditahan
    'alih' sampai hasil lab COD (t_keputusan ≈ 3 jam, §4.3), V = Q × 3 jam."""
    from .simulator import Konfigurasi, jalankan
    from .skenario import AIR_NORMAL, AIR_S1, MULAI
    baris = []
    for q in debit_list:
        r = {}
        for d in durasi_menit:
            lama = d * 60
            sumber = lambda t, lama=lama: AIR_S1 if MULAI <= t < MULAI + lama else AIR_NORMAL
            cfg = Konfigurasi(debit_m3_hari=q, kapasitas_tangki_m3=1e9)
            sim = jalankan(cfg, sumber, MULAI + lama + 400, kendali_l1(1))
            r[f"{d} mnt: simulasi / rumus (m³)"] = f"{sim.total['tangki_m3']:.1f} / {q / 1440 * d:.1f}"
        r["tahan sampai lab 3 jam (m³)"] = round(q / 24 * 3, 1)
        baris.append((f"{q} m³/hari", "", r))
    return baris


# --- Sensitivitas proteksi: volume lolos vs L dan t_sensor (§6.2 baris Proteksi, metrik utama) -------------
def sensitivitas(L_list=(10.0, 20.0, 31.0, 45.0), fouling=(1.0, 2.0, 5.0, 10.0), n=N):
    """Volume air tidak memenuhi baku mutu yang lolos ke sungai per kejadian (median dan maks dari n seed), untuk
    lonjakan asam kuat pH 2 (S1) dan lonjakan ringan pH 5,5 (dekat ambang L1 6,3). t90 desain pH = 15 s; L = 31 m
    adalah contoh L_min §4.2. Hanya proteksi (tanpa siklus olah)."""
    from .kimia import air_dengan_ph
    from .simulator import Konfigurasi, jalankan
    from .skenario import AIR_NORMAL, DASAR, LAMA, MULAI, UMUM
    ringan = air_dengan_ph(5.5, DASAR, **UMUM)
    baris = []
    for nama, air in (("S1 pH 2", AIR_S1), ("lonjakan pH 5,5", ringan)):
        for L in L_list:
            r = {}
            for f in fouling:
                sumber = lambda t, air=air: air if MULAI <= t < MULAI + LAMA else AIR_NORMAL
                v = [jalankan(Konfigurasi(L=L, seed=s), sumber, MULAI + LAMA + 300, kendali_l1(s, f)).total["sungai_tidak_memenuhi_m3"]
                     for s in range(n)]
                r[f"t90 × {f:g}"] = f"{st.median(v):.2f} (maks {max(v):.2f})"
            baris.append((nama, f"L = {L:g} m", r))
    return baris


if __name__ == "__main__":
    cetak({"dosing": dosing, "s7": s7, "s10": s10, "rq1": rq1, "tangki": tangki, "sensitivitas": sensitivitas}[sys.argv[1]]())
