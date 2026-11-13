"""Evaluasi offline (spek pivot §5.12, proposal §6). Semua hasil = kinerja DI BAWAH ASUMSI MODEL.

    python -m riverguard_sim.evaluasi dosing            # RQ2: jar-test kapur + umpan balik vs PID (S1, S2, S11-a, S11-c)
    python -m riverguard_sim.evaluasi s7                # KP4 penuh saat AAT + hujan 4 jam
    python -m riverguard_sim.evaluasi s10               # fouling sensor pH & turbiditas
    python -m riverguard_sim.evaluasi rq1               # RQ1: lepas palsu pH/TSS dan Fe/Mn, tahan palsu, uji lab vs k
    python -m riverguard_sim.evaluasi rq1-tanpa-pemicu  # RQ1 tanpa pemicu logam (pembanding)
    python -m riverguard_sim.evaluasi matriks           # RQ1: confusion matrix lepas/tahan (jumlah batch)
    python -m riverguard_sim.evaluasi lab               # RQ1: kebijakan lab, seed desain 7 vs seed uji 101–105
    python -m riverguard_sim.evaluasi sampel            # lapis 3: ≥ 20 sampel bernilai diketahui per parameter (virtual)
    python -m riverguard_sim.evaluasi kolam             # RQ2: kebutuhan KP4 vs debit
    python -m riverguard_sim.evaluasi keputusan         # RQ2: KP4 untuk sensor online vs lab
    python -m riverguard_sim.evaluasi siklus            # RQ2: kapur, flokulan, lumpur, waktu siklus, lolos siklus pertama
    python -m riverguard_sim.evaluasi sensitivitas      # volume lolos vs L dan fouling
    python -m riverguard_sim.evaluasi hidroksida        # sensitivitas v_s hidroksida × 0,5 (siklus S1/S2)

Waktu jalan terukur (8 inti; olah_batch ±1–2 s per panggilan, dijalankan paralel per proses): dosing ±3 mnt,
s7 ±10 s, s10 ±20 s, rq1 ±1,7 mnt, rq1-tanpa-pemicu ±1,7 mnt, matriks ±1,7 mnt, lab ±10 mnt (6 populasi), sampel < 1 s,
kolam ±20 s, keputusan < 1 s, siklus ±2 mnt, sensitivitas ±2 mnt, hidroksida ±1 mnt.
"""
import random
import statistics as st
import sys
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from functools import lru_cache
from multiprocessing import get_context
from unittest import mock

from . import pengendapan
from .dosing import jartest_umpan_balik, pid
from .kimia import M_FE_OH3, PH_FE_OH3, Air, konduktivitas_us_cm, ph
from .olah import T_JAR_S, nilai_benar, olah_batch
from .simulator import Konfigurasi, jalankan, kendali_l1
from .skenario import (AIR_NORMAL, AIR_S1, AIR_S2, DASAR, FAKTOR_DEBIT, LAMA, LAMA_S7, MULAI, S11, SKENARIO, SULFAT_NORMAL,
                       _lonjakan, _seimbang, _tss)
from .verifikasi import KriteriaLepas, LabVirtual, baku_mutu, kelas_parameter, nilai_kelas, pemicu_logam, verifikasi

N = 20
T_JARTEST_S = 30 * 60   # s, satu seri titrasi teraerasi jar-test kapur (ASUMSI; titik titrasi diaerasi paralel)
DERAU_PH, GALAT_TSS = 0.05, 0.15   # sensor KP4, sama dengan olah.py (TSS dari turbiditas; ASUMSI)
ACUAN = KriteriaLepas(k=1.0, margin_ph=0.0)   # kondisi sebenarnya: dibandingkan langsung dengan baku mutu
KAPPA_NORMAL = konduktivitas_us_cm(AIR_NORMAL)
AIR_RQ2 = (("S1 AAT pH 2,57 [T3]", AIR_S1), ("S2 AAT separuh ternetral pH 6,5", AIR_S2),
           ("S11-a AAT keasaman laten [T2]", S11["s11-a"][1]), ("S11-c AAT Mn tinggi [T2]", S11["s11-c"][1]))
NAMA_METODE = {"jartest": "jar-test + umpan balik", "pid": "PID"}


# --- alat bantu -------------------------------------------------------------------------------------------------
@contextmanager
def _v_hidroksida(faktor):
    """Kalikan v_s hidroksida (tanpa dan dengan flokulan) dengan faktor; olah_batch memakai yang dengan flokulan
    bila dosis > 0, jadi keduanya harus ikut agar sensitivitas terlihat."""
    with mock.patch.dict(pengendapan.V_S, hidroksida=pengendapan.V_S["hidroksida"] * faktor), \
            mock.patch.object(pengendapan, "V_HIDROKSIDA_FLOK", pengendapan.V_HIDROKSIDA_FLOK * faktor):
        yield


def _jalan(tugas):
    f, kw, faktor = tugas
    with _v_hidroksida(faktor):
        return f(**kw)


def _peta(f, kws, faktor_hidroksida=1.0):
    """f(**kw) untuk tiap kw, paralel per proses (forkserver: aman bila proses induk punya thread, mis. pytest + MQTT)."""
    with ProcessPoolExecutor(mp_context=get_context("forkserver")) as ex:
        return list(ex.map(_jalan, [(f, kw, faktor_hidroksida) for kw in kws], chunksize=2))


def _mi(xs, d=2):
    """'median (Q1–Q3)'."""
    q1, q2, q3 = st.quantiles(xs, n=4, method="inclusive") if len(xs) > 1 else xs * 3
    return f"{q2:.{d}f} ({q1:.{d}f}–{q3:.{d}f})"


def _pct(a, b, d=2):
    return round(100 * a / b, d) if b else "–"


def cetak(baris):
    kol = list(baris[0][2])
    print("| Air | Metode | " + " | ".join(kol) + " |")
    print("| :-- | :-- | " + " | ".join("--:" for _ in kol) + " |")
    for a, m, r in baris:
        print(f"| {a} | {m} | " + " | ".join(str(r[k]) for k in kol) + " |")


# --- RQ2: netralisasi kapur ---------------------------------------------------------------------------------------
def _ringkas(hs, tambah_s=0.0):
    return {"tercapai": f"{sum(h.tercapai for h in hs)}/{len(hs)}",
            "menit": _mi([(h.waktu_s + tambah_s) / 60 for h in hs], 0),
            "kapur_kg_m3": _mi([h.kapur_g_l for h in hs], 3),
            "asam_mmol_l": _mi([h.asam_mmol_l for h in hs]),
            "ph_maks_transien": round(max(h.ph_maks for h in hs), 2),
            "ph_akhir": round(st.mean(h.ph_akhir for h in hs), 2)}


def dosing(n=N):
    """Netralisasi satu tahap ke pH 8,5 (tanpa endap/verifikasi), median (IQR) dari seed 0..n-1. Waktu jar-test =
    waktu dosing di KP4 + T_JARTEST_S (satu seri titrasi teraerasi 30 menit sebelum dosis feedforward; titrasi ulang umpan
    balik tidak ditambahkan, ASUMSI)."""
    baris = []
    for nama, air in AIR_RQ2:
        for g in (0.05, 0.15):
            hs = _peta(jartest_umpan_balik, [dict(air=air, galat_sampel=g, seed=s) for s in range(n)])
            baris.append((nama, f"jar-test + umpan balik (galat sampel {g:.0%})", _ringkas(hs, T_JARTEST_S)))
        baris.append((nama, "PID (disetel pada S1)", _ringkas(_peta(pid, [dict(air=air, seed=s) for s in range(n)]))))
    return baris


# --- Proteksi + siklus KP4 di simulator -------------------------------------------------------------------------
def _run(sk, durasi, fouling=1.0, seed=1, **cfg):
    return jalankan(Konfigurasi(olah_otomatis=True, seed=seed, **cfg), SKENARIO[sk], durasi, kendali_l1(seed, fouling),
                    FAKTOR_DEBIT[sk]).total


def _kol(t):
    return {"lolos_tak_memenuhi_m3": round(t["lolos_m3"], 2), "luapan_m3": round(t["luapan_m3"], 1),
            "ditampung_m3": round(t["kolam_m3"], 1), "dilepas_setelah_olah_m3": round(t["dilepas_setelah_olah_m3"], 1),
            "salah_lepas_m3": round(t["salah_lepas_m3"], 2), "kembali_kp1_m3": round(t["kembali_m3"], 1),
            "batch": t["batch_selesai"], "batch_batal": t["batch_batal"], "alarm": t["alarm_kolam"],
            "kapur_kg": round(t["kapur_kg"], 1), "lumpur_kg": round(t["lumpur_kg"], 1)}


def s7(kapasitas=(2000, 6000)):
    """S7: AAT S1 + debit hujan 6× selama 4 jam (±5.000 m³), lalu 18 jam agar siklus KP4 dan pengurasan selesai."""
    return [("S7 AAT + hujan 4 jam", f"KP4 {k} m³", _kol(_run("s7", MULAI + LAMA_S7 + 18 * 3600, kapasitas_kolam_m3=k)))
            for k in kapasitas]


def s10(fouling=(1.0, 2.0, 5.0, 10.0, 20.0)):
    """S1 dengan t90 sensor pH dan turbiditas × faktor fouling; 10 jam setelah kejadian agar siklus KP4 selesai."""
    return [("S1 + fouling pH & turbiditas", f"t90 × {f:g}, galat sampel {g:.0%}",
             _kol(_run("s1", MULAI + LAMA + 10 * 3600, fouling=f, galat_sampel=g)))
            for f in fouling for g in (0.05, 0.15)]


# --- RQ1: ketepatan keputusan lepas -------------------------------------------------------------------------------
def batch_acak(rng) -> Air:
    """AAT acak yang masuk KP4. ASUMSI sebaran (seragam, independen), rentang dari [T1]–[T7], [T10]–[T13]:
    sulfat 1–30 mM, Fe 0–1 mM (0–56 mg/L), Mn 0–0,5 mM (0–27 mg/L), TSS 100–2.000 mg/L (40 % halus), pH 2,5–8,0;
    bila pH ≥ 3,5 sebagian Fe (seragam 0–1) sudah Fe(OH)₃ ("yellow boy" [T17]). Muatan diimbangi Ca²⁺ (AAT yang sudah
    sebagian ternetral, seperti S2); bila Ca²⁺ negatif (sulfat terlalu sedikit untuk asam pH ini), sulfat dinaikkan
    sebagai penyeimbang (AAT murni, seperti S1)."""
    p = rng.uniform(2.5, 8.0)
    sulfat, fe, mn, tss = rng.uniform(1e-3, 30e-3), rng.uniform(0, 1e-3), rng.uniform(0, 5e-4), rng.uniform(100, 2000)
    f_oks = rng.random() if p >= PH_FE_OH3 else 0.0
    lain = dict(fe2=fe * (1 - f_oks), fe_oh3=fe * f_oks, mn2=mn, **_tss(tss))
    try:
        return _seimbang(p, DASAR, "kalsium", sulfat=sulfat, **lain)
    except AssertionError:
        return _seimbang(p, DASAR, "sulfat", **lain)


def baca_sensor(benar, rng, galat_tss_sd=GALAT_TSS):
    """Bacaan sensor KP4 untuk air keluar olah: pH ±0,05; TSS dari turbiditas dengan galat relatif (sama dengan olah.py)."""
    return {"ph": benar["ph"] + rng.gauss(0, DERAU_PH), "tss": benar["tss"] * (1 + rng.gauss(0, galat_tss_sd))}


@lru_cache(maxsize=None)
def populasi(seed=7, n_olah=200, pemicu=True, kelas="penambangan"):
    """n_olah komposisi keluar olah_batch dari AAT acak (batch_acak). Catatan pemicu per batch: ph_min = pH masuk,
    kond_rasio = κ masuk / κ air normal, oranye = min(1, Fe(OH)₃ mg/L ÷ 20) (proksi indeks kamera, ASUMSI), umur_lab_s
    seragam 0–48 jam (ASUMSI). pemicu=False: olah dan verifikasi tanpa pemicu logam (frozenset()). Masukan dan seed
    olah sama untuk kedua mode. Di-cache per (seed, n_olah, pemicu, kelas)."""
    rng, kr = random.Random(seed), KriteriaLepas()
    rek = []
    for _ in range(n_olah):
        air = batch_acak(rng)
        r = {"ph_min": ph(air), "kond_rasio": konduktivitas_us_cm(air) / KAPPA_NORMAL,
             "oranye": min(1.0, air.fe_oh3 * M_FE_OH3 * 1000 / 20), "umur_lab_s": rng.uniform(0, 48 * 3600),
             "seed": rng.randrange(1 << 30)}
        r["pemicu"] = frozenset(pemicu_logam(r["ph_min"], r["kond_rasio"], r["oranye"], r["umur_lab_s"], kr)
                                if pemicu else ())
        rek.append((air, r))
    hs = _peta(olah_batch, [dict(air=a, kelas=kelas, pemicu=r["pemicu"], seed=r["seed"]) for a, r in rek])
    return tuple({**r, "benar": nilai_benar(h.air_akhir), "tahap": tuple(h.tahap)} for (_, r), h in zip(rek, hs))


def _rq1_hitung(k, galat_tss, galat_lab, n_olah=200, n_ulang=20, seed=7, pemicu=True, kelas="penambangan",
                margin_lab=1.0, ulangan_lab=1, k_per=None, lab_semua=False):
    """Aturan lepas diterapkan pada air KELUAR olah. Agar cepat, olah_batch dijalankan sekali untuk n_olah komposisi
    (populasi), lalu tiap komposisi diverifikasi n_ulang kali dengan galat sensor dan lab independen: n = n_olah ×
    n_ulang 'batch'. Populasi diolah dengan kriteria bawaan (k 0,85); hanya keputusan lepas yang dihitung ulang per k.
    'tahan' = tidak dilepas (ditahan lalu gagal lab, atau kembali ke KP1)."""
    rng = random.Random(seed + 1)   # derau sensor terpisah dari populasi
    lab = LabVirtual(galat_relatif_sd=galat_lab, seed=seed)
    kr = KriteriaLepas(k=k, margin_lab=margin_lab, ulangan_lab=ulangan_lab, k_per=k_per or {}, lab_semua=lab_semua)
    c = dict.fromkeys(("n", "memenuhi", "tidak", "tidak_ph_tss", "tidak_fe_mn", "salah_lepas", "salah_lepas_ph_tss",
                       "salah_lepas_fe_mn", "salah_lepas_keduanya", "salah_lepas_lewat_lab", "tahan_palsu", "lab",
                       "uji_lab", "salah_lepas_tanpa_lab", "salah_lepas_fe_mn_tanpa_lab", "tahan_palsu_tanpa_lab"), 0)
    for r in populasi(seed, n_olah, pemicu, kelas):
        b = r["benar"]
        g = nilai_kelas(b, kelas, ACUAN)
        gagal_pt, gagal_fm = "gagal" in (g["ph"], g["tss"]), "gagal" in (g["fe"], g["mn"])
        ok = not (gagal_pt or gagal_fm)
        for _ in range(n_ulang):
            uji0 = lab.jumlah_uji
            v = verifikasi(baca_sensor(b, rng, galat_tss), b, kelas, lab, kr, r["pemicu"])
            lepas = v["keputusan_akhir"] == "lepas"
            lepas_tl = v["keputusan"] == "lepas"   # tanpa lab: zona abu-abu dan batch berpemicu yang menahan ditolak
            c["n"] += 1
            c["memenuhi"] += ok
            c["tidak"] += not ok
            c["tidak_ph_tss"] += gagal_pt
            c["tidak_fe_mn"] += gagal_fm
            c["salah_lepas"] += lepas and not ok
            c["salah_lepas_ph_tss"] += lepas and gagal_pt
            c["salah_lepas_fe_mn"] += lepas and gagal_fm
            c["salah_lepas_keduanya"] += lepas and gagal_pt and gagal_fm
            c["salah_lepas_lewat_lab"] += lepas and not ok and v["uji_lab"] is not None
            c["tahan_palsu"] += ok and not lepas
            c["lab"] += v["uji_lab"] is not None
            c["uji_lab"] += lab.jumlah_uji - uji0
            c["salah_lepas_tanpa_lab"] += lepas_tl and not ok
            c["salah_lepas_fe_mn_tanpa_lab"] += lepas_tl and gagal_fm
            c["tahan_palsu_tanpa_lab"] += ok and not lepas_tl
    return c


GALAT_RQ1 = ((0.15, 0.05, "TSS σ 15%, lab σ 5%"), (0.15, 0.02, "TSS σ 15%, lab σ 2%"), (0.25, 0.05, "TSS σ 25%, lab σ 5%"))


def rq1(n_olah=200, n_ulang=20, seed=7, pemicu=True):
    """Lepas palsu (dari batch yang sebenarnya TIDAK memenuhi; terpisah untuk pH/TSS dan Fe/Mn), tahan palsu (dari batch
    yang memenuhi), dan uji lab, terhadap k dan galat. Populasi: n_olah komposisi × n_ulang ulangan galat."""
    baris = []
    for galat_tss, galat_lab, label in GALAT_RQ1:
        for k in (0.7, 0.8, 0.85, 0.9, 1.0):
            c = _rq1_hitung(k, galat_tss, galat_lab, n_olah, n_ulang, seed, pemicu)
            baris.append((label, f"k = {k}", {
                "lepas_palsu_%": _pct(c["salah_lepas"], c["tidak"]),
                "lepas_palsu_ph_tss_%": _pct(c["salah_lepas_ph_tss"], c["tidak_ph_tss"]),
                "lepas_palsu_fe_mn_%": _pct(c["salah_lepas_fe_mn"], c["tidak_fe_mn"]),
                "tahan_palsu_%": _pct(c["tahan_palsu"], c["memenuhi"], 1),
                "uji_lab_%": _pct(c["lab"], c["n"], 1),
                "uji_lab_per_batch": round(c["uji_lab"] / c["n"], 2),
                "tanpa_lab_lepas_palsu_%": _pct(c["salah_lepas_tanpa_lab"], c["tidak"]),
                "tanpa_lab_tahan_palsu_%": _pct(c["tahan_palsu_tanpa_lab"], c["memenuhi"], 1),
                "batch_memenuhi_%": _pct(c["memenuhi"], c["n"], 1)}))
    return baris


def matriks(n_olah=200, n_ulang=20, seed=7, k_list=(0.8, 0.85, 0.9), pemicu=True):
    """Confusion matrix keputusan lepas/tahan (jumlah batch) terhadap kondisi sebenarnya, galat dasar (TSS σ 15%,
    lab σ 5%). Lepas palsu = dilepas padahal sebenarnya TIDAK memenuhi baku mutu (pH, TSS, Fe, atau Mn)."""
    galat_tss, galat_lab, _ = GALAT_RQ1[0]
    baris = []
    for k in k_list:
        c = _rq1_hitung(k, galat_tss, galat_lab, n_olah, n_ulang, seed, pemicu)
        for nama, sl, fm, tp in (("dengan lab", c["salah_lepas"], c["salah_lepas_fe_mn"], c["tahan_palsu"]),
                                 ("tanpa lab", c["salah_lepas_tanpa_lab"], c["salah_lepas_fe_mn_tanpa_lab"],
                                  c["tahan_palsu_tanpa_lab"])):
            baris.append((f"k = {k}", nama, {
                "lepas & memenuhi": c["memenuhi"] - tp, "lepas palsu": sl,
                "lepas palsu Fe/Mn": fm,
                "tahan palsu": tp, "tahan & tidak memenuhi": c["tidak"] - sl,
                "lepas_palsu_%": _pct(sl, c["tidak"]), "tahan_palsu_%": _pct(tp, c["memenuhi"], 1)}))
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


def kebijakan_lab(n_olah=200, n_ulang=20, k=0.85, seed_desain=7, seed_uji=(101, 102, 103, 104, 105)):
    """Kebijakan untuk menekan lepas palsu (galat dasar TSS σ 15%, lab σ 5%; k = 0,85; dengan pemicu logam). Kebijakan
    dipilih dengan melihat seed 7 (dipakai juga di §6.4); angka 'uji' dihitung pada populasi seed lain (5 × n batch)
    yang tidak dipakai saat memilih, agar tidak terlalu optimistis. 'lewat lab' = lepas palsu pada batch yang sempat
    diuji lab. 'uji lab per batch' = jumlah uji ÷ jumlah batch (duplo = 2 uji; 'lab semua parameter' menambah uji pH
    dan TSS). Margin lab berlaku juga untuk Fe/Mn. Pembanding: tanpa lab, zona abu-abu ditolak, k = 0,8."""
    galat_tss, galat_lab, _ = GALAT_RQ1[0]

    def hitung(seed, m=1.0, u=1, kt=None, ls=False, kk=k):
        return _rq1_hitung(kk, galat_tss, galat_lab, n_olah, n_ulang, seed, margin_lab=m, ulangan_lab=u,
                           k_per={"tss": kt} if kt else None, lab_semua=ls)

    def jumlah(cs):
        return {key: sum(c[key] for c in cs) for key in cs[0]}
    baris = []
    for nama, m, u, kt, ls in KEBIJAKAN_LAB:
        d, tot = hitung(seed_desain, m, u, kt, ls), jumlah([hitung(sd, m, u, kt, ls) for sd in seed_uji])
        baris.append((nama, f"k = {k}", {
            "lepas_palsu_desain": f"{d['salah_lepas']}/{d['tidak']}",
            "lepas_palsu_uji": f"{tot['salah_lepas']}/{tot['tidak']}",
            "lepas_palsu_uji_%": _pct(tot["salah_lepas"], tot["tidak"]),
            "lepas_palsu_fe_mn_uji": tot["salah_lepas_fe_mn"],
            "lewat_lab_uji": tot["salah_lepas_lewat_lab"],
            "tahan_palsu_uji_%": _pct(tot["tahan_palsu"], tot["memenuhi"], 1),
            "uji_lab_per_batch": round(tot["uji_lab"] / tot["n"], 2)}))
    d, tot = hitung(seed_desain, kk=0.8), jumlah([hitung(sd, kk=0.8) for sd in seed_uji])
    baris.append(("pembanding: tanpa lab, abu-abu ditolak", "k = 0.8", {
        "lepas_palsu_desain": f"{d['salah_lepas_tanpa_lab']}/{d['tidak']}",
        "lepas_palsu_uji": f"{tot['salah_lepas_tanpa_lab']}/{tot['tidak']}",
        "lepas_palsu_uji_%": _pct(tot["salah_lepas_tanpa_lab"], tot["tidak"]),
        "lepas_palsu_fe_mn_uji": tot["salah_lepas_fe_mn_tanpa_lab"],
        "lewat_lab_uji": 0, "tahan_palsu_uji_%": _pct(tot["tahan_palsu_tanpa_lab"], tot["memenuhi"], 1),
        "uji_lab_per_batch": 0}))
    return baris


# --- Lapis 3: sampel buatan bernilai diketahui (virtual) ---------------------------------------------------------
def sampel_diketahui(n=20, seed=11, k=0.85):
    """n sampel bernilai diketahui per parameter online (setara uji bench larutan standar, tetapi VIRTUAL), dibaca
    sekali oleh model sensor KP4 yang sama dengan baca_sensor/olah_batch. Melaporkan galat dan kesesuaian kelas
    lolos/abu/gagal (§4.4) antara bacaan sensor dan nilai sebenarnya. Galat hanya mengulang derau yang diasumsikan
    model. Fe/Mn tidak diukur online (hanya lab), jadi tidak ada baris Fe/Mn."""
    rng, kr = random.Random(seed), KriteriaLepas(k=k)

    def lin(a, b):
        return [a + (b - a) * i / (n - 1) for i in range(n)]

    uji = [("ph", "pH 5,5–9,5", baku_mutu()["ph"], [(v, v + rng.gauss(0, DERAU_PH)) for v in lin(5.5, 9.5)])]
    for kelas in ("penambangan", "pengolahan"):
        bm = baku_mutu(kelas)["tss"]
        uji.append(("tss", f"TSS 0,5–1,2 × {bm} mg/L ({kelas})", bm,
                    [(v, v * (1 + rng.gauss(0, GALAT_TSS))) for v in lin(0.5 * bm, 1.2 * bm)]))
    baris = []
    for nama, label, bm, ps in uji:
        e = [b - a for a, b in ps]
        kelas = [(kelas_parameter(nama, a, bm, kr), kelas_parameter(nama, b, bm, kr)) for a, b in ps]
        baris.append((label, f"n = {len(ps)}", {
            "bias_median": round(st.median(e), 2), "galat_abs_maks": round(max(map(abs, e)), 2),
            "galat_rel_median_%": round(100 * st.median(abs(b - a) / a for a, b in ps), 1),
            "kelas_sama": f"{sum(a == b for a, b in kelas)}/{len(kelas)}",
            "sensor_lolos_padahal_gagal": sum(b == "lolos" and a == "gagal" for a, b in kelas)}))
    return baris


# --- RQ2: kebutuhan KP4 terhadap debit ---------------------------------------------------------------------------
def kolam(debit_list=(1000, 2000, 5000, 10000, 30000), durasi_menit=(10, 30, 60, 240)):
    """Volume tertampung (simulasi, KP4 tak terbatas) untuk satu kejadian AAT S1 berdurasi D, dibandingkan dengan
    rumus §4.3 V = Q × t_kejadian. Selisihnya = tambahan karena jeda deteksi, konfirmasi L1, waktu aktuasi, dan masa
    tahan 60 s sebelum gerbang kembali 'lepas'. Kolom terakhir: bila gerbang ditahan 'alih' sampai hasil lab
    (TSS 3 jam; Fe/Mn 4 jam), V = Q × t_lab. KP4 rancangan = 2.000 m³."""
    baris = []
    for q in debit_list:
        r = {}
        for d in durasi_menit:
            sim = jalankan(Konfigurasi(debit_m3_hari=q, kapasitas_kolam_m3=1e9), _lonjakan(AIR_S1, d * 60),
                           MULAI + d * 60 + 400, kendali_l1(1))
            r[f"{d} mnt: simulasi / rumus (m³)"] = f"{sim.total['kolam_m3']:.1f} / {q / 1440 * d:.1f}"
        r["tahan sampai lab TSS 3 jam (m³)"] = round(q / 24 * 3, 1)
        r["tahan sampai lab Fe/Mn 4 jam (m³)"] = round(q / 24 * 4, 1)
        baris.append((f"{q} m³/hari", "", r))
    return baris


T_ONLINE_S = 60 + 120     # SK 3441 [R19] §6.2.9: waktu respons ≤ 60 s; data dikirim tiap 2 menit -> ±3 menit (pembulatan = ASUMSI)
T_LAB_LOKASI_S = 3 * 3600   # TSS gravimetri 2,5–3 jam (verifikasi.LabVirtual)
T_LAB_FE_MN_S = 4 * 3600    # Fe/Mn spektrofotometri/AAS 2–4 jam (verifikasi.LabVirtual, §5.3)
T_LAB_LUAR_S = 2 * 86400    # "hitungan hari" (masukan mentor); 2 hari = ASUMSI


def kolam_keputusan(debit_list=(1000, 2000, 5000, 10000), t_kejadian_menit=30):
    """Volume KP4 untuk dua cara kerja gerbang (§4.3), dari rumus V = Q × t (tanpa cadangan):
    (a) alih hanya saat kejadian: V ≈ Q × (t_kejadian + ±65 s jeda deteksi/aktuasi/masa tahan, dari `kolam`);
        verifikasi isi KP4 memperpanjang t_siklus, bukan V;
    (b) tahan setiap batch sampai keputusan: V = Q × t_keputusan, dengan pH/TSS dari sensor online (±3 menit) atau dari
        lab (TSS 3 jam, Fe/Mn 4 jam di lokasi; 2 hari lab luar). Pada (b) aliran tidak berhenti selama uji, sehingga
        kolam pengisian dan kolam uji harus terpisah (tidak dihitung di sini)."""
    baris = []
    for q in debit_list:
        qs = q / 86400
        baris.append((f"{q} m³/hari", "", {
            f"(a) kejadian {t_kejadian_menit} mnt": round(qs * (t_kejadian_menit * 60 + 65), 1),
            "(b) pH/TSS sensor online ±3 mnt": round(qs * T_ONLINE_S, 1),
            "(b) lab TSS lokasi 3 jam": round(qs * T_LAB_LOKASI_S, 1),
            "(b) lab Fe/Mn lokasi 4 jam": round(qs * T_LAB_FE_MN_S, 1),
            "(b) lab luar 2 hari": round(qs * T_LAB_LUAR_S, 0)}))
    return baris


# --- Siklus olah: kapur, flokulan, lumpur, waktu, lolos siklus pertama --------------------------------------------
def _t_siklus_s(h):
    """t_siklus olah_batch + jar-test flokulan 30 mnt per tahap endap (kedua metode) + seri titrasi kapur 30 mnt per
    tahap netralisasi (hanya jar-test)."""
    n_netral = sum(s.startswith(("kapur", "asam")) for s in h.tahap)
    return h.t_siklus_s + T_JAR_S * h.tahap.count("endap") + (T_JARTEST_S * n_netral if h.metode == "jartest" else 0)


def siklus(n=N, air=AIR_RQ2, metode=("jartest", "pid"), kelas="penambangan", faktor_hidroksida=1.0):
    """olah_batch (kapur -> jar-test flokulan -> endap -> [asam] -> verifikasi; diulang sekali bila gagal) per batch,
    seed 0..n-1 per air, median (IQR). 'lolos siklus 1' = dilepas setelah satu siklus; 'kembali' = ke KP1 setelah dua
    siklus. Catatan biaya: flokulan_mg_l = 4 (dosis uji tertinggi) bila Fe/Mn tak bisa diturunkan flokulan (mis. Mn
    terlarut pada pH 8,5 tanpa tahap logam), jadi median flokulan bisa melebih-lebihkan pemakaian."""
    baris = []
    for nama, a in air:
        for m in metode:
            hs = _peta(olah_batch, [dict(air=a, kelas=kelas, metode=m, seed=s) for s in range(n)], faktor_hidroksida)
            lolos1 = sum(h.verifikasi["keputusan_akhir"] == "lepas" and h.tahap.count("verifikasi") == 1 for h in hs)
            baris.append((nama, NAMA_METODE[m], {
                "lolos_siklus_1_%": round(100 * lolos1 / n),
                "kembali_kp1": sum(h.verifikasi["keputusan_akhir"] == "kembali" for h in hs),
                "kapur_kg_m3": _mi([h.kapur_g_l for h in hs], 3), "asam_mmol_l": _mi([h.asam_mmol_l for h in hs]),
                "flokulan_mg_l": _mi([h.flokulan_mg_l for h in hs], 1),
                "lumpur_kg_m3": _mi([h.lumpur_kg_m3 for h in hs], 3),
                "jam_siklus": _mi([_t_siklus_s(h) / 3600 for h in hs]),
                "fe_mg_l": _mi([h.fe_mg_l for h in hs]), "mn_mg_l": _mi([h.mn_mg_l for h in hs]),
                "tss_mg_l": _mi([h.tss_mg_l for h in hs], 0)}))
    return baris


def hidroksida(n=N):
    """Sensitivitas asumsi pengendapan hidroksida: siklus jar-test S1/S2 dengan v_s hidroksida (tanpa dan dengan
    flokulan) × 1 dan × 0,5."""
    kol = ("lolos_siklus_1_%", "kembali_kp1", "fe_mg_l", "mn_mg_l", "tss_mg_l", "lumpur_kg_m3", "jam_siklus")
    return [(nama, f"v_s hidroksida × {f:g}".replace(".", ","), {c: r[c] for c in kol})
            for f in (1.0, 0.5) for nama, _, r in siklus(n, AIR_RQ2[:2], ("jartest",), faktor_hidroksida=f)]


# --- Sensitivitas proteksi: volume lolos vs L dan t_sensor (§6.2 baris Proteksi, metrik utama) -------------------
def sensitivitas(L_list=(10.0, 20.0, 31.0, 45.0), fouling=(1.0, 2.0, 5.0, 10.0, 20.0), n=N):
    """Volume air tidak memenuhi baku mutu yang lolos ke sungai per kejadian (median dan maks dari n seed), untuk AAT
    S1 pH 2,57 dan lonjakan ringan pH 5,5 (dekat ambang L1 6,3). t90 desain pH 15 s, turbiditas 5 s, keduanya × faktor
    fouling; L = 31 m adalah contoh L_min §4.2. Hanya proteksi (tanpa siklus olah)."""
    baris = []
    for nama, air in (("S1 pH 2,57", AIR_S1), ("lonjakan pH 5,5", _seimbang(5.5, DASAR, "kalsium", sulfat=SULFAT_NORMAL, **_tss(60)))):
        for L in L_list:
            r = {}
            for f in fouling:
                v = [jalankan(Konfigurasi(L=L, seed=s), _lonjakan(air), MULAI + LAMA + 300, kendali_l1(s, f)).total["lolos_m3"]
                     for s in range(n)]
                r[f"t90 × {f:g}"] = f"{st.median(v):.2f} (maks {max(v):.2f})"
            baris.append((nama, f"L = {L:g} m", r))
    return baris


PERINTAH = {"dosing": dosing, "s7": s7, "s10": s10, "rq1": rq1, "rq1-tanpa-pemicu": lambda: rq1(pemicu=False),
            "matriks": matriks, "lab": kebijakan_lab, "sampel": sampel_diketahui, "kolam": kolam,
            "keputusan": kolam_keputusan, "siklus": siklus, "sensitivitas": sensitivitas, "hidroksida": hidroksida}
_POP = "Populasi RQ1: 200 komposisi keluar olah_batch × 20 ulangan galat sensor/lab = 4.000 batch per seed (AAT acak, ASUMSI)."
CATATAN = {
    "dosing": "Waktu jar-test termasuk satu seri titrasi teraerasi 30 menit (ASUMSI); PID tanpa jar-test.",
    "rq1": _POP, "rq1-tanpa-pemicu": _POP + " Olah dan verifikasi tanpa pemicu logam.", "matriks": _POP,
    "lab": _POP + " Seed desain 7, seed uji 101–105.",
    "siklus": "Jam siklus = netralisasi + endap + jeda lab + jar-test flokulan 30 mnt per endap + (jar-test kapur) "
              "titrasi 30 mnt per tahap netralisasi. flokulan_mg_l jatuh ke 4 mg/L (dosis uji tertinggi) bila Fe/Mn tak "
              "bisa diturunkan flokulan (mis. Mn terlarut): biaya flokulan bisa terlalu tinggi.",
    "hidroksida": "v_s hidroksida tanpa flokulan (2,0e-5 m/s) dan dengan flokulan (3,0e-4 m/s) keduanya dikali faktor.",
}

if __name__ == "__main__":
    cetak(PERINTAH[sys.argv[1]]())
    if sys.argv[1] in CATATAN:
        print(f"\n{CATATAN[sys.argv[1]]}")
