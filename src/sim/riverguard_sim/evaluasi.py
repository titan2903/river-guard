"""Evaluasi offline (proposal §6). Semua hasil = kinerja DI BAWAH ASUMSI MODEL.

    python -m riverguard_sim.evaluasi dosing      # RQ2: jar-test + umpan balik vs PID
    python -m riverguard_sim.evaluasi s7          # tangki penuh
    python -m riverguard_sim.evaluasi s10         # fouling sensor pH
    python -m riverguard_sim.evaluasi rq1         # RQ1: salah lepas / salah tahan / uji lab vs k
    python -m riverguard_sim.evaluasi matriks     # RQ1: confusion matrix lepas/tahan (jumlah batch)
    python -m riverguard_sim.evaluasi sampel      # lapis 3: ≥ 20 sampel bernilai diketahui per parameter (virtual)
    python -m riverguard_sim.evaluasi keputusan   # RQ2: tangki untuk COD sensor online vs lab
    python -m riverguard_sim.evaluasi siklus      # RQ2: batch lolos siklus pertama, waktu sampai lepas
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


def _rq1_hitung(k, galat_cod, galat_tss, galat_lab, n=4000, debit=1200.0, seed=7, margin_lab=1.0, ulangan_lab=1, k_per=None, lab_semua=False):
    """Hitungan per batch untuk satu k. Batch yang sama (seed) untuk semua k. 'tahan' = tidak dilepas
    (zona abu-abu yang gagal lab, olah ulang, atau kembali ke IPAL)."""
    import random
    from .verifikasi import KriteriaLepas, LabVirtual, keputusan_sensor, nilai_kelas, verifikasi
    acuan = KriteriaLepas(k=1.0, margin_ph=0.0)
    rng = random.Random(seed)
    lab = LabVirtual(galat_relatif_sd=galat_lab, seed=seed)
    kr = KriteriaLepas(k=k, margin_lab=margin_lab, ulangan_lab=ulangan_lab, k_per=k_per or {},
                       lab_semua=lab_semua)
    c = dict(n=0, memenuhi=0, tidak=0, salah_lepas=0, salah_lepas_lewat_lab=0, salah_tahan=0, lab=0,
             salah_lepas_tanpa_lab=0, salah_tahan_tanpa_lab=0)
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
        c["salah_lepas_lewat_lab"] += lepas and not ok and v["hasil_lab"] is not None
        # pembanding tanpa lab: zona abu-abu langsung ditolak
        lepas_tl = keputusan_sensor(v["kelas_sensor"]) == "lepas"
        c["salah_lepas_tanpa_lab"] += lepas_tl and not ok
        c["salah_tahan_tanpa_lab"] += (not lepas_tl) and ok
    return c


GALAT_RQ1 = ((0.05, 0.15, 0.05, "COD σ 5%, TSS σ 15%, lab σ 5%"),
             (0.05, 0.15, 0.02, "COD σ 5%, TSS σ 15%, lab σ 2%"),
             (0.10, 0.25, 0.05, "COD σ 10%, TSS σ 25%, lab σ 5%"))


def rq1(n=4000, debit=1200.0, seed=7):
    """Laju salah lepas (dari batch yang sebenarnya TIDAK memenuhi), salah tahan (dari batch yang memenuhi), dan
    porsi batch yang diuji lab, terhadap k, galat sensor, dan galat lab. Batch yang sama dipakai untuk semua k."""
    baris = []
    for galat_cod, galat_tss, galat_lab, label in GALAT_RQ1:
        for k in (0.7, 0.8, 0.85, 0.9, 1.0):
            c = _rq1_hitung(k, galat_cod, galat_tss, galat_lab, n, debit, seed)
            baris.append((label, f"k = {k}", {
                "salah_lepas_%": round(100 * c["salah_lepas"] / c["tidak"], 2),
                "salah_tahan_%": round(100 * c["salah_tahan"] / c["memenuhi"], 1),
                "uji_lab_%": round(100 * c["lab"] / c["n"], 1),
                "tanpa_lab_salah_lepas_%": round(100 * c["salah_lepas_tanpa_lab"] / c["tidak"], 2),
                "tanpa_lab_salah_tahan_%": round(100 * c["salah_tahan_tanpa_lab"] / c["memenuhi"], 1),
                "batch_memenuhi_%": round(100 * c["memenuhi"] / c["n"], 1)}))
    return baris


def matriks(n=4000, debit=1200.0, seed=7, k_list=(0.8, 0.85, 0.9)):
    """Confusion matrix keputusan lepas/tahan (jumlah batch) terhadap kondisi sebenarnya, galat dasar
    (COD σ 5%, TSS σ 15%, lab σ 5%). Lepas palsu = dilepas padahal sebenarnya TIDAK memenuhi baku mutu."""
    galat_cod, galat_tss, galat_lab, _ = GALAT_RQ1[0]
    baris = []
    for k in k_list:
        c = _rq1_hitung(k, galat_cod, galat_tss, galat_lab, n, debit, seed)
        for nama, sl, stn in (("dengan lab", c["salah_lepas"], c["salah_tahan"]),
                              ("tanpa lab", c["salah_lepas_tanpa_lab"], c["salah_tahan_tanpa_lab"])):
            baris.append((f"k = {k}", nama, {
                "lepas & memenuhi": c["memenuhi"] - stn, "lepas palsu": sl,
                "tahan palsu": stn, "tahan & tidak memenuhi": c["tidak"] - sl,
                "lepas_palsu_%": round(100 * sl / c["tidak"], 2), "tahan_palsu_%": round(100 * stn / c["memenuhi"], 1)}))
    return baris


KEBIJAKAN_LAB = (   # (nama, margin_lab, ulangan_lab, k TSS, lab_semua); baris pertama = kebijakan dasar §6.4
    ("dasar: lab tunggal ≤ BM", 1.0, 1, None, False),
    ("lab tunggal ≤ 0,9 BM", 0.9, 1, None, False),
    ("duplo ≤ 0,9 BM", 0.9, 2, None, False),
    ("duplo ≤ 0,9 BM + k TSS 0,7", 0.9, 2, 0.7, False),
    ("duplo ≤ 0,9 BM + k TSS 0,7 + lab semua parameter", 0.9, 2, 0.7, True),
    ("lab tunggal ≤ 0,9 BM + k TSS 0,7 + lab semua parameter", 0.9, 1, 0.7, True),
    ("duplo ≤ 0,85 BM + k TSS 0,7 + lab semua parameter", 0.85, 2, 0.7, True),
)


def kebijakan_lab(n=4000, debit=1200.0, k=0.85, seed_desain=7, seed_uji=(101, 102, 103, 104, 105)):
    """Kebijakan untuk menekan lepas palsu (galat dasar COD σ 5%, TSS σ 15%, lab σ 5%; k = 0,85). Kebijakan dipilih
    dengan melihat seed 7 (dipakai juga di §6.4); angka 'uji' dihitung pada seed lain (5 × n batch) yang tidak
    dipakai saat memilih, agar tidak terlalu optimistis. 'lewat lab' = lepas palsu pada batch yang sempat diuji lab.
    'uji lab per batch' = jumlah uji ÷ jumlah batch (duplo = 2 uji; 'lab semua parameter' menambah uji TSS dan
    warna, yang biayanya belum dihitung). Pembanding: tanpa lab, zona abu-abu langsung ditolak, k = 0,8."""
    galat_cod, galat_tss, galat_lab, _ = GALAT_RQ1[0]
    def hitung(seed, m, u, kt, ls, kk=k):
        return _rq1_hitung(kk, galat_cod, galat_tss, galat_lab, n, debit, seed, margin_lab=m, ulangan_lab=u,
                           k_per={"tss_mg_l": kt} if kt else None, lab_semua=ls)
    baris = []
    for nama, m, u, kt, ls in KEBIJAKAN_LAB:
        d = hitung(seed_desain, m, u, kt, ls)
        cs = [hitung(sd, m, u, kt, ls) for sd in seed_uji]
        tot = {key: sum(c[key] for c in cs) for key in cs[0]}
        baris.append((nama, f"k = {k}", {
            "lepas_palsu_desain": f"{d['salah_lepas']}/{d['tidak']}",
            "lepas_palsu_uji": f"{tot['salah_lepas']}/{tot['tidak']}",
            "lepas_palsu_uji_%": round(100 * tot["salah_lepas"] / tot["tidak"], 2),
            "lewat_lab_uji": tot["salah_lepas_lewat_lab"],
            "tahan_palsu_uji_%": round(100 * tot["salah_tahan"] / tot["memenuhi"], 1),
            "uji_lab_per_batch": round(tot["lab"] * u / tot["n"], 2)}))
    d = hitung(seed_desain, 1.0, 1, None, False, kk=0.8)
    cs = [hitung(sd, 1.0, 1, None, False, kk=0.8) for sd in seed_uji]
    tot = {key: sum(c[key] for c in cs) for key in cs[0]}
    baris.append(("pembanding: tanpa lab, abu-abu ditolak", "k = 0.8", {
        "lepas_palsu_desain": f"{d['salah_lepas_tanpa_lab']}/{d['tidak']}",
        "lepas_palsu_uji": f"{tot['salah_lepas_tanpa_lab']}/{tot['tidak']}",
        "lepas_palsu_uji_%": round(100 * tot["salah_lepas_tanpa_lab"] / tot["tidak"], 2), "lewat_lab_uji": 0,
        "tahan_palsu_uji_%": round(100 * tot["salah_tahan_tanpa_lab"] / tot["memenuhi"], 1), "uji_lab_per_batch": 0}))
    return baris


# --- Lapis 3: sampel buatan bernilai diketahui (virtual) ---------------------------------------------------------
def sampel_diketahui(n=20, debit=1200.0, seed=11, k=0.85):
    """n sampel bernilai diketahui per parameter (setara uji bench larutan standar, tetapi VIRTUAL), dibaca sekali
    oleh model sensor tangki yang sama dengan baca_sensor/olah_batch. Melaporkan galat dan kesesuaian kelas
    lolos/abu/gagal (§4.4) antara bacaan sensor dan nilai sebenarnya. Untuk pH, suhu, TSS, dan COD, galat hanya
    mengulang derau yang diasumsikan model; untuk warna, galat juga memuat efek lebar pita kanal per zat warna."""
    import random
    from .sensor import SensorCOD
    from .spektral import SensorSpektral, ptco_acuan, ptco_dari_kanal
    from .verifikasi import KriteriaLepas, baku_mutu, kelas_parameter
    rng, bm, kr = random.Random(seed), baku_mutu(debit), KriteriaLepas(k=k)

    def lin(a, b):
        return [a + (b - a) * i / (n - 1) for i in range(n)]

    uji = []   # (parameter, label, [(benar, bacaan)])
    uji.append(("ph", "pH 5,5–9,5", [(v, v + rng.gauss(0, 0.05)) for v in lin(5.5, 9.5)]))
    uji.append(("suhu_c", "suhu 30–42 °C", [(v, v + rng.gauss(0, 0.2)) for v in lin(30, 42)]))
    uji.append(("tss_mg_l", f"TSS 0,5–1,2 × {bm['tss_mg_l']} mg/L", [(v, v * (1 + rng.gauss(0, 0.15)))
                                                                      for v in lin(0.5 * bm["tss_mg_l"], 1.2 * bm["tss_mg_l"])]))
    for w in (0.0, 150.0):   # setara KHP (tanpa warna) dan KHP + zat warna 150 Pt-Co
        uji.append(("cod_mg_l", f"COD 0,5–1,2 × {bm['cod_mg_l']} mg/L, warna {w:g} Pt-Co",
                    [(v, SensorCOD(seed=rng.randrange(1 << 30)).baca(v, w)) for v in lin(0.5 * bm["cod_mg_l"], 1.2 * bm["cod_mg_l"])]))
    for zat in ("MO", "RB5", "MB"):
        satuan = ptco_acuan({zat: 1.0})
        pasangan = []
        for target in lin(40, 300):
            zw = {zat: target / satuan}
            pasangan.append((ptco_acuan(zw), ptco_dari_kanal(SensorSpektral(seed=rng.randrange(1 << 30)).baca(zw))))
        uji.append(("warna_ptco", f"warna {zat} 40–300 Pt-Co", pasangan))
    baris = []
    for nama, label, ps in uji:
        e = [b - a for a, b in ps]
        rel = [abs(b - a) / a for a, b in ps if a]
        kelas = [(kelas_parameter(nama, a, bm[nama], kr), kelas_parameter(nama, b, bm[nama], kr)) for a, b in ps]
        baris.append((label, f"n = {len(ps)}", {
            "bias_median": round(st.median(e), 2), "galat_abs_maks": round(max(map(abs, e)), 2),
            "galat_rel_median_%": round(100 * st.median(rel), 1),
            "kelas_sama": f"{sum(a == b for a, b in kelas)}/{len(kelas)}",
            "sensor_lolos_padahal_gagal": sum(b == "lolos" and a == "gagal" for a, b in kelas)}))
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


T_ONLINE_S = 60 + 120    # SK 3441 [R19] §6.2.9: waktu respons ≤ 60 s; data dikirim tiap 2 menit -> ±3 menit (pembulatan = ASUMSI)
T_LAB_LUAR_S = 2 * 86400  # "hitungan hari" (masukan mentor); 2 hari = ASUMSI


def tangki_keputusan(debit_list=(100, 500, 1000, 1200), t_kejadian_menit=30):
    """Volume tangki untuk dua cara kerja gerbang (§4.3), dari rumus V = Q × t (tanpa cadangan):
    (a) alih hanya saat kejadian: V ≈ Q × (t_kejadian + ±65 s jeda deteksi/aktuasi/masa tahan, dari `tangki`);
        verifikasi isi tangki memperpanjang t_siklus, bukan V;
    (b) tahan setiap batch sampai keputusan: V = Q × t_keputusan, dengan COD dari sensor online (±3 menit)
        atau dari lab (3 jam di lokasi; 2 hari lab luar). Pada (b) aliran tidak berhenti selama uji, sehingga
        tangki pengisian dan tangki uji harus terpisah (tidak dihitung di sini)."""
    baris = []
    for q in debit_list:
        qs = q / 86400
        baris.append((f"{q} m³/hari", "", {
            f"(a) kejadian {t_kejadian_menit} mnt": round(qs * (t_kejadian_menit * 60 + 65), 1),
            "(b) COD sensor online ±3 mnt": round(qs * T_ONLINE_S, 1),
            "(b) COD lab lokasi 3 jam": round(qs * 3 * 3600, 1),
            "(b) COD lab luar 2 hari": round(qs * T_LAB_LUAR_S, 0)}))
    return baris


# --- Siklus olah: waktu sampai memenuhi kriteria dan batch lolos siklus pertama -------------------------------
def siklus(n=N, debit=1200.0):
    """Satu siklus olah_batch (netralisasi -> jar-test PAC -> koagulasi -> endap -> verifikasi) per batch, n seed per
    air. 'Lolos siklus pertama' = keputusan verifikasi 'lepas' setelah satu siklus (tanpa olah ulang); 'tolak' =
    kembali ke inlet IPAL. Waktu = t_siklus (termasuk jeda lab bila zona abu-abu)."""
    from .olah import olah_batch
    from .skenario import AIR_S3, S11
    baris = []
    for nama, air in (("S1 asam kuat", AIR_S1), ("S2 asam lemah ber-penyangga", AIR_S2), ("S3 zat warna biru", AIR_S3),
                      ("S11-C surfaktan + zat warna", S11["s11-c"][1])):
        for metode in ("jartest", "pid"):
            hs = [olah_batch(air, debit, seed=s, metode=metode) for s in range(n)]
            kep = [h.verifikasi["keputusan"] for h in hs]
            lolos = [h.t_siklus_s / 60 for h in hs if h.verifikasi["keputusan"] == "lepas"]
            baris.append((nama, "jar-test + umpan balik" if metode == "jartest" else "PID", {
                "lolos_siklus_1": f"{kep.count('lepas')}/{n}", "lewat_lab": sum(h.verifikasi["hasil_lab"] is not None for h in hs),
                "kembali_ipal": kep.count("tolak"),
                "menit_sampai_lepas_median": round(st.median(lolos), 1) if lolos else "–",
                "menit_siklus_median": round(st.median(h.t_siklus_s / 60 for h in hs), 1)}))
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
    cetak({"dosing": dosing, "s7": s7, "s10": s10, "rq1": rq1, "matriks": matriks, "lab": kebijakan_lab, "sampel": sampel_diketahui,
           "tangki": tangki, "keputusan": tangki_keputusan, "siklus": siklus, "sensitivitas": sensitivitas}[sys.argv[1]]())
