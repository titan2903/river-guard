from dataclasses import replace

import pytest

from riverguard_sim.simulator import Konfigurasi, Simulator, jalankan, kendali_l1
from riverguard_sim.skenario import AIR_NORMAL, FAKTOR_DEBIT, LAMA, LAMA_S7, MULAI, SKENARIO
from riverguard_sim.verifikasi import KriteriaLepas


def catat_fase(kendali):
    """Bungkus kendali: catat urutan fase KP4 yang dilalui."""
    fase = []
    def k(sim):
        if not fase or fase[-1] != sim.fase:
            fase.append(sim.fase)
        kendali(sim)
    return k, fase


def test_siklus_s1_sampai_lepas():
    cfg = Konfigurasi(olah_otomatis=True, seed=1)
    k, fase = catat_fase(kendali_l1())
    sim = jalankan(cfg, SKENARIO["s1"], 9 * 3600, k)
    t = sim.total
    assert t["lolos_m3"] == 0 and t["luapan_m3"] == 0
    assert t["batch_selesai"] == 1 and t["salah_lepas_m3"] == 0 and t["batch_kembali"] == 0
    assert t["dilepas_setelah_olah_m3"] == pytest.approx(t["kolam_m3"], rel=1e-6)
    assert sim.fase == "menampung" and sim.kolam_m3 == 0
    # pH minimum < 6 selama KP4 terisi -> pemicu logam -> dua tahap (kapur pH 10,5, asam ke 8,5) + lab Fe/Mn
    assert fase == ["menampung", "kapur_10.5", "endap", "asam_8.5", "verifikasi", "lepas", "menampung"]
    assert t["kapur_kg"] > 0 and t["lumpur_kg"] > 0 and t["uji_lab"] == 1
    assert 0.05 <= t["kapur_kg"] / t["kolam_m3"] <= 2.7      # kg/m³, rentang MEND [T14]
    lab = sim.kebenaran()["olah"]["lab_terakhir"]             # §5.11: hasil lab Fe/Mn tetap tampil setelah batch selesai
    assert sim.batch is None and lab["keputusan"] == "lepas" and set(lab["hasil"]) >= {"fe", "mn"}


def test_s2_dikembalikan_bila_gagal_dua_kali():
    # S2 (pH 6,5) lolos L1; operator menahan gerbang selama kejadian. Lonjakan κ -> pemicu logam -> lab Fe/Mn,
    # yang dipaksa gagal (margin_lab sangat ketat) -> siklus diulang sekali -> gagal lagi -> pompa kembali ke KP1.
    cfg = Konfigurasi(olah_otomatis=True, seed=1, gerbang_awal="alih", kriteria=KriteriaLepas(margin_lab=0.001))
    k, fase = catat_fase(lambda sim: sim.perintah_gerbang("alih" if sim.t < MULAI + LAMA + 120 else "lepas"))
    sim = jalankan(cfg, SKENARIO["s2"], 16 * 3600, k)
    t = sim.total
    dua = ["kapur_10.5", "endap", "asam_8.5", "verifikasi"]
    assert fase == ["menampung", *dua, *dua, "kembali", "menampung"]
    assert t["batch_selesai"] == 1 and t["batch_kembali"] == 1 and t["dilepas_setelah_olah_m3"] == 0
    assert t["kembali_m3"] == pytest.approx(t["kolam_m3"], rel=1e-6) and sim.kolam_m3 == 0
    assert t["lolos_m3"] == 0


def test_alarm_operator_selama_batch_dipompa_kembali():
    # §5.8: gagal dua siklus -> "tahan + alarm operator", batch dipompa kembali ke KP1
    cfg = Konfigurasi(olah_otomatis=True, seed=1, gerbang_awal="alih", kriteria=KriteriaLepas(margin_lab=0.001))
    sim = Simulator(cfg, SKENARIO["s2"])
    alarm = set()
    while sim.t < 16 * 3600 and sim.total["batch_selesai"] == 0:
        sim.perintah_gerbang("alih" if sim.t < MULAI + LAMA + 120 else "lepas")
        sim.langkah()
        alarm.add((sim.fase, sim.kebenaran()["olah"]["alarm_operator"]))
    assert ("kembali", True) in alarm and not any(a for f, a in alarm if f != "kembali")


def test_pemicu_logam_dari_bacaan_node_bukan_nilai_sebenarnya():
    # §5.3 (a): pH minimum yang terbaca node; elektroda yang membaca 5,5 pada air normal memicu, nilai benar tidak dipakai
    def pemicu(bacaan):
        sim = Simulator(Konfigurasi(gerbang_awal="alih"), SKENARIO["normal"])
        sim.bacaan = bacaan
        for _ in range(10):
            sim.langkah()
        return sim.kebenaran()["olah"]["pemicu_logam"]
    assert pemicu((5.5, 800.0)) == ["ph"] and pemicu((7.2, 800.0)) == [] and pemicu(None) == []


def test_kendali_l1_memakai_ambang_kelas():
    # §5.7: turbiditas ≤ 227 NTU (penambangan) atau ≤ 113 NTU (pengolahan)
    air = replace(AIR_NORMAL, tss_kasar_mg_l=AIR_NORMAL.tss_kasar_mg_l + 165)
    assert 113 < air.turbiditas_ntu < 227
    posisi = {k: jalankan(Konfigurasi(kelas=k), lambda t: air, 120, kendali_l1()).posisi for k in ("penambangan", "pengolahan")}
    assert posisi == {"penambangan": 0.0, "pengolahan": 1.0}


def test_lab_harian_melanggar_tutup_gerbang_dan_batch_berikutnya_wajib_lab():
    # §5.3: pemicu (d) harian tidak menahan batch; bila hasilnya melanggar, gerbang ditutup dan batch berikutnya wajib lab
    cfg = Konfigurasi(olah_otomatis=True, seed=1, gerbang_awal="alih", kriteria=KriteriaLepas(margin_lab=0.001))
    sim = Simulator(cfg, SKENARIO["s4"], FAKTOR_DEBIT["s4"])
    sim._lab_fe_mn_t = -25 * 3600          # hasil lab Fe/Mn terakhir > 24 jam -> pemicu harian saja
    while sim.batch is None:
        sim.perintah_gerbang("alih" if sim.t < MULAI + LAMA + 120 else "lepas")
        sim.langkah()
    v = sim.batch.verifikasi
    assert v["pemicu_logam"] == ["harian"] and v["lab_tanpa_tahan"] and v["uji_lab"]["keputusan"] == "kembali"
    assert sim.batch.tahap[0] == "kapur_8.5"
    while sim.total["lab_harian_gagal"] == 0:
        sim.langkah()                       # gerbang "lepas" dari operator; hasil lab keluar setelah batch dilepas
    assert sim.tutup_lab and sim.kebenaran()["gerbang"]["target"] == 1.0
    while sim.tutup_lab:
        sim.langkah()
    assert sim.posisi > 0.9 and sim.kolam_m3 > 0    # langkah terakhir gerbang mulai dibuka; air tertampung = batch berikutnya
    while sim.batch is None:
        sim.langkah()
    assert "lab_harian" in sim.batch.verifikasi["pemicu_logam"] and sim.batch.tahap[0] == "kapur_10.5"
    assert sim.batch.verifikasi["keputusan"] == "tahan"   # batch ditahan sampai hasil lab


def test_s7_kolam_penuh_alarm_dan_luapan_tercatat():
    cfg = Konfigurasi(olah_otomatis=True, seed=1)
    sim = jalankan(cfg, SKENARIO["s7"], MULAI + LAMA_S7 + 600, kendali_l1(), FAKTOR_DEBIT["s7"])
    t = sim.total
    assert t["alarm_kolam"] >= 1
    assert t["luapan_m3"] == pytest.approx(cfg.q * 6 * LAMA_S7 - cfg.kapasitas_kolam_m3, rel=0.05)
    assert t["lolos_m3"] == pytest.approx(t["luapan_m3"], rel=0.02)   # luapan = AAT ke sungai


def test_batch_dibatalkan_bila_air_masuk_saat_diolah():
    cfg = Konfigurasi(olah_otomatis=True, seed=1)
    def dua(t):   # lonjakan kedua di tengah olah
        return SKENARIO["s1"](t) if t < 3000 else SKENARIO["s1"](t - 2400)
    sim = jalankan(cfg, dua, 4 * 3600, kendali_l1())
    assert sim.total["batch_batal"] >= 1


def _batch_s4(oranye):
    """S4 (air oranye, pH 7) ditahan operator selama kejadian; kamera memberi indeks oranye selama KP4 terisi."""
    cfg = Konfigurasi(olah_otomatis=True, seed=1, gerbang_awal="alih")
    sim = Simulator(cfg, SKENARIO["s4"], FAKTOR_DEBIT["s4"])
    while sim.batch is None:
        sim.oranye = oranye
        sim.perintah_gerbang("alih" if sim.t < MULAI + LAMA + 120 else "lepas")
        sim.langkah()
    return sim


def test_pemicu_kamera_sampai_ke_siklus_kp4():
    # pemicu logam (c) §5.3: indeks oranye kamera > ORANYE_AMBANG selama KP4 terisi -> kapur pH 10,5 + lab Fe/Mn
    sim = _batch_s4(0.32)
    assert "kamera" in sim.batch.verifikasi["pemicu_logam"]
    assert sim.batch.tahap[0] == "kapur_10.5"
    assert "kamera" in sim.kebenaran()["olah"]["pemicu_logam"]
    assert "kamera" not in _batch_s4(0.0).batch.verifikasi["pemicu_logam"]   # offline: oranye 0
