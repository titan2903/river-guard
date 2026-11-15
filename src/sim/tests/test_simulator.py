import pytest

from riverguard_sim.sensor import SensorOrde1
from riverguard_sim.simulator import MUKA_DASAR_M, Konfigurasi, Simulator, jalankan
from riverguard_sim.skenario import FAKTOR_DEBIT, LAMA, LAMA_S7, MULAI, SKENARIO

CFG = Konfigurasi()


def test_tanpa_kendali_seluruh_lonjakan_lolos_ke_sungai():
    sim = jalankan(CFG, SKENARIO["s1"], durasi_s=MULAI + LAMA + 200)
    assert sim.total["lolos_m3"] == pytest.approx(CFG.q * LAMA, rel=0.01)


def test_gerbang_alih_sejak_awal_tidak_ada_yang_lolos():
    cfg = Konfigurasi(gerbang_awal="alih")
    sim = jalankan(cfg, SKENARIO["s1"], durasi_s=MULAI + LAMA + 200)
    assert sim.total["lolos_m3"] == 0
    assert sim.kolam_m3 == pytest.approx(CFG.q * sim.t, rel=0.01)


def test_waktu_tempuh_plug_flow():
    # air asam masuk di t = MULAI, tiba di titik ukur setelah x_sensor / v
    sim = Simulator(CFG, SKENARIO["s1"])
    while sim.kebenaran()["titik_ukur"]["ph"] > 3:
        sim.langkah()
    assert sim.t == pytest.approx(MULAI + CFG.x_sensor / CFG.v, abs=CFG.dt)


def test_volume_lolos_bila_gerbang_diperintah_tepat_saat_tiba_di_gerbang():
    # perintah tepat saat air asam tiba di gerbang -> yang lolos ~ volume selama setengah waktu aktuasi
    tiba = MULAI + CFG.L / CFG.v
    def kendali(sim):
        if sim.t >= tiba:
            sim.perintah_gerbang("alih")
    sim = jalankan(CFG, SKENARIO["s1"], MULAI + LAMA + 200, kendali)
    assert sim.total["lolos_m3"] == pytest.approx(CFG.q * CFG.t_aktuasi / 2, rel=0.15)


def test_gerbang_tutup_debit_nol_muka_air_naik():
    sim = Simulator(Konfigurasi(gerbang_awal="alih"), SKENARIO["normal"])
    muka = []
    for _ in range(40):
        sim.langkah()
        k = sim.kebenaran()
        assert k["titik_ukur"]["debit_m3_hari"] == 0                 # flume di S: tidak ada aliran ke sungai
        assert k["kolam"]["muka_air_m"] == k["titik_ukur"]["muka_air_m"] == pytest.approx(
            MUKA_DASAR_M + sim.kolam_m3 / CFG.luas_kolam_m2)
        muka.append(k["kolam"]["muka_air_m"])
    assert all(b > a for a, b in zip(muka, muka[1:]))
    sim.perintah_gerbang("lepas")
    for _ in range(20):                                               # t_aktuasi 20 s = 16 langkah
        sim.langkah()
    terbuka = sim.kebenaran()
    sim.langkah()
    assert terbuka["titik_ukur"]["debit_m3_hari"] == pytest.approx(5000)
    assert sim.kebenaran()["kolam"]["muka_air_m"] == terbuka["kolam"]["muka_air_m"]   # gerbang buka: KP4 tidak terisi


def test_muka_air_dasar_saat_gerbang_terbuka():
    # KP4 kolam alir-lewat saat gerbang terbuka tanpa batch: muka air = volume mati di bawah ambang outlet
    sim = Simulator(CFG, SKENARIO["s4"])
    for _ in range(round((MULAI + 60) / CFG.dt)):
        sim.langkah()
    k = sim.kebenaran()
    assert sim.kolam_m3 == 0 and MUKA_DASAR_M == 0.8
    assert k["kolam"]["muka_air_m"] == k["titik_ukur"]["muka_air_m"] == MUKA_DASAR_M
    assert k["tampilan"]["kolam"] == k["tampilan"]["saluran"]          # air di KP4 = air yang masuk
    assert k["kolam"]["ph"] == k["titik_ukur"]["ph"]


def test_kamera_melihat_air_masuk_saat_gerbang_terbuka_walau_ada_batch():
    # demo live: gerbang mulai "alih" (fail-safe L0) -> batch kecil diolah berjam-jam; selama gerbang terbuka dan batch
    # belum terverifikasi, permukaan KP4 = air alir-lewat (S4 harus tampak oranye di kamera)
    sim = Simulator(Konfigurasi(gerbang_awal="alih", olah_otomatis=True, seed=1), SKENARIO["s4"])
    sim.perintah_gerbang("lepas")
    for _ in range(round((MULAI + 60) / CFG.dt)):
        sim.langkah()
    k = sim.kebenaran()
    assert sim.kolam_m3 > 0 and sim.fase != "menampung" and not sim._terverifikasi
    assert k["tampilan"]["kolam"] == k["tampilan"]["saluran"] != Simulator(CFG, SKENARIO["normal"]).kebenaran()["tampilan"]["saluran"]


def test_tampilan_tss_kolam_dari_isi_kp4_bukan_sensor():
    # review scene C-1: opasitas KP4 = TSS air yang ditahan, saluran = TSS benar air yang tiba di S (hanya tampilan)
    sim = Simulator(Konfigurasi(gerbang_awal="alih"), SKENARIO["s1"])
    for _ in range(round((MULAI + LAMA + 120) / CFG.dt)):
        sim.langkah()
    k = sim.kebenaran()
    assert k["tampilan"]["tss_saluran"] == pytest.approx(k["titik_ukur"]["tss_mg_l"])
    assert k["tampilan"]["tss_kolam"] == pytest.approx(sim.kolam_air.tss_mg_l)
    assert k["tampilan"]["tss_kolam"] > 1.5 * k["tampilan"]["tss_saluran"]   # batch berisi AAT, saluran sudah normal
    lintas = Simulator(CFG, SKENARIO["normal"]).kebenaran()["tampilan"]      # gerbang terbuka: KP4 = air alir-lewat
    assert lintas["tss_kolam"] == lintas["tss_saluran"]


def test_muka_air_naik_di_atas_dasar():
    sim = Simulator(Konfigurasi(gerbang_awal="alih"), SKENARIO["normal"])
    for _ in range(100):
        sim.langkah()
    assert sim.kebenaran()["kolam"]["muka_air_m"] == pytest.approx(MUKA_DASAR_M + sim.kolam_m3 / CFG.luas_kolam_m2)
    penuh = jalankan(Konfigurasi(gerbang_awal="alih"), SKENARIO["normal"], 12 * 3600)   # 5.000 m³/hari × 12 jam > 2.000
    assert penuh.kolam_m3 == pytest.approx(CFG.kapasitas_kolam_m3)
    assert 2.4 <= penuh.kebenaran()["kolam"]["muka_air_m"] <= 2.5   # rentang rambu duga scene 0–2,5 m


@pytest.mark.parametrize("kapasitas, meluap", [(2000.0, True), (20000.0, False)])
def test_luapan_hanya_saat_penuh(kapasitas, meluap):
    # S7: AAT + hujan 4 jam, debit ×6 [T1]; gerbang tertutup sepanjang kejadian
    cfg = Konfigurasi(gerbang_awal="alih", kapasitas_kolam_m3=kapasitas)
    sim = jalankan(cfg, SKENARIO["s7"], MULAI + LAMA_S7, faktor_debit=FAKTOR_DEBIT["s7"])
    masuk = cfg.q * (MULAI + 6 * LAMA_S7)
    t = sim.total
    if meluap:
        assert t["luapan_m3"] == pytest.approx(masuk - kapasitas, rel=0.01)
        assert t["lolos_m3"] == pytest.approx(t["luapan_m3"], rel=0.01)   # pelimpah KP4 = AAT ke sungai
        assert sim.kolam_m3 == pytest.approx(kapasitas) and sim.kebenaran()["olah"]["alarm"]
    else:
        assert t["luapan_m3"] == 0 and t["lolos_m3"] == 0
        assert sim.kolam_m3 == pytest.approx(masuk, rel=0.01)


def test_kolam_penuh_meluap():
    cfg = Konfigurasi(gerbang_awal="alih", kapasitas_kolam_m3=1.0)
    sim = jalankan(cfg, SKENARIO["normal"], 600)
    assert sim.kolam_m3 == pytest.approx(1.0) and sim.total["luapan_m3"] > 0


def test_kebenaran_kunci_kontrak():
    # spek §5.10 (kontrak antar-subagent)
    k = Simulator(Konfigurasi(), SKENARIO["normal"]).kebenaran()
    assert set(k) == {"t", "titik_ukur", "tampilan", "gerbang", "kolam", "olah", "total"}
    assert set(k["titik_ukur"]) == {"ph", "debit_m3_hari", "turbiditas_ntu", "tss_mg_l", "konduktivitas_us_cm",
                                    "fe_mg_l", "mn_mg_l", "fe_oh3_mg_l", "muka_air_m"}
    assert set(k["tampilan"]) == {"saluran", "kolam", "tss_saluran", "tss_kolam"} and k["tampilan"]["saluran"].startswith("#")
    assert set(k["gerbang"]) == {"posisi", "target"}
    assert set(k["kolam"]) == {"isi_m3", "kapasitas_m3", "ph", "muka_air_m"}
    assert set(k["olah"]) == {"fase", "sisa_s", "alarm", "alarm_operator", "keputusan", "kapur_g_l", "flokulan_mg_l", "kelas_sensor",
                              "uji_lab", "lab_terakhir", "pemicu_logam"}
    assert set(k["total"]) == {"kapur_kg", "flokulan_g", "lolos_m3", "luapan_m3", "lumpur_kg"}
    assert k["titik_ukur"]["fe_mg_l"] == pytest.approx(0.5) and k["titik_ukur"]["mn_mg_l"] == pytest.approx(0.3)
    assert k["titik_ukur"]["konduktivitas_us_cm"] == pytest.approx(800) and k["olah"]["pemicu_logam"] == []


def test_sensor_t90():
    s = SensorOrde1(t90=15)
    s.baca(0.0, 1.0)
    t, y = 0.0, 0.0
    while y < 0.9:
        y = s.baca(1.0, 0.25)
        t += 0.25
    assert t == pytest.approx(15, abs=0.25)


def test_sensor_macet_membeku():
    s = SensorOrde1(t90=0)
    s.baca(7.0, 1)
    s.macet = True
    assert s.baca(2.0, 1) == 7.0
