import pytest

from riverguard_sim.kimia import ph
from riverguard_sim.skenario import AIR_S2
from riverguard_sim.verifikasi import (ORANYE_AMBANG, KriteriaLepas, LabVirtual, baku_mutu, keputusan_sensor, nilai_kelas,
                                       pemicu_logam, verifikasi)

BAIK = {"ph": 7.2, "tss": 60.0}                   # dari sensor: tanpa Fe/Mn
BENAR = {**BAIK, "fe": 0.5, "mn": 0.3}            # sampel sebenarnya (untuk lab virtual)


def test_baku_mutu_kelas():
    assert baku_mutu() == {"ph": (6.0, 9.0), "tss": 400, "fe": 7.0, "mn": 4.0}
    assert baku_mutu("pengolahan")["tss"] == 200
    with pytest.raises(ValueError, match="penambangan"):
        baku_mutu("tidak_ada")
    with pytest.raises(ValueError):
        KriteriaLepas(ulangan_lab=0)


def test_zona():
    kr = KriteriaLepas(k=0.8)
    assert nilai_kelas({**BAIK, "tss": 320}, "penambangan", kr)["tss"] == "lolos"   # 0,8 × 400 = 320
    assert nilai_kelas({**BAIK, "tss": 321}, "penambangan", kr)["tss"] == "abu"
    assert nilai_kelas({**BAIK, "tss": 401}, "penambangan", kr)["tss"] == "gagal"
    assert nilai_kelas({**BAIK, "tss": 201}, "pengolahan", kr)["tss"] == "gagal"
    assert nilai_kelas({**BAIK, "ph": 6.2}, "penambangan", kr)["ph"] == "abu"
    assert nilai_kelas({**BAIK, "ph": 5.9}, "penambangan", kr)["ph"] == "gagal"
    assert keputusan_sensor(nilai_kelas(BAIK, "penambangan", kr)) == "lepas"
    assert keputusan_sensor({"ph": "gagal", "tss": "lolos"}) == "kembali"


def test_pemicu_logam():
    kr = KriteriaLepas()
    assert pemicu_logam(7.0, 1.2, 0.1, 3600, kr) == set()
    assert pemicu_logam(5.9, 1.51, ORANYE_AMBANG + 0.01, 25 * 3600, kr) == {"ph", "konduktivitas", "kamera", "harian"}
    assert pemicu_logam(6.0, 1.5, ORANYE_AMBANG, 24 * 3600, kr) == set()   # tepat di ambang: tidak memicu


def test_abu_ke_lab_dengan_jeda_dan_putusan_lab():
    lab = LabVirtual(galat_relatif_sd=0.0, seed=1)
    sensor = {**BAIK, "tss": 360}                                   # > 0,85 × 400 = 340
    lepas = verifikasi(sensor, {**BENAR, "tss": 380}, "penambangan", lab)
    kembali = verifikasi(sensor, {**BENAR, "tss": 420}, "penambangan", lab)   # sensor meremehkan; lab menangkap
    assert lepas["keputusan"] == kembali["keputusan"] == "lab"
    assert lepas["keputusan_akhir"] == "lepas" and kembali["keputusan_akhir"] == "kembali"
    assert lepas["uji_lab"]["parameter"] == ["tss"]
    assert 2.5 * 3600 <= lepas["uji_lab"]["jeda_s"] <= 3 * 3600 and lab.jumlah_uji == 2


def test_lab_hanya_untuk_abu():
    lab = LabVirtual(seed=1)
    v = verifikasi(BAIK, BENAR, "penambangan", lab)
    assert v["keputusan"] == v["keputusan_akhir"] == "lepas" and v["uji_lab"] is None and lab.jumlah_uji == 0


def test_pemicu_ph_menahan_sampai_lab():
    lab = LabVirtual(galat_relatif_sd=0.0, seed=1)
    v = verifikasi(BAIK, BENAR, "penambangan", lab, pemicu={"ph"})
    assert v["keputusan"] == "tahan" and not v["lab_tanpa_tahan"] and v["pemicu_logam"] == ["ph"]
    assert {"fe", "mn"} <= set(v["uji_lab"]["parameter"])
    assert 2 * 3600 <= v["uji_lab"]["jeda_s"] <= 4 * 3600
    assert v["keputusan_akhir"] == "lepas"
    v = verifikasi(BAIK, {**BENAR, "fe": 9.0}, "penambangan", lab, pemicu={"kamera"})
    assert v["keputusan"] == "tahan" and v["keputusan_akhir"] == "kembali"


def test_pemicu_harian_tidak_menahan():
    lab = LabVirtual(galat_relatif_sd=0.0, seed=1)
    v = verifikasi(BAIK, {**BENAR, "mn": 6.0}, "penambangan", lab, pemicu={"harian"})
    assert v["keputusan"] == v["keputusan_akhir"] == "lepas" and v["lab_tanpa_tahan"]
    assert set(v["uji_lab"]["parameter"]) == {"fe", "mn"}
    assert v["uji_lab"]["keputusan"] == "kembali"        # hasil harian melanggar -> tindak lanjut di pemanggil


def test_mn_tinggi_ph_lolos_tertangkap_lewat_pemicu():
    # S2 (AIR_S2): pH 6,5 dan TSS 112 lolos, tetapi Mn 13,95 > 4 mg/L [T2]
    a = AIR_S2
    sensor = {"ph": ph(a), "tss": a.tss_mg_l}
    benar = {**sensor, "fe": (a.fe2 + a.fe3 + a.fe_oh3) * 55_850, "mn": (a.mn2 + a.mn_endap) * 54_940}
    lab = LabVirtual(galat_relatif_sd=0.0, seed=1)
    tanpa = verifikasi(sensor, benar, "penambangan", lab)
    assert tanpa["keputusan"] == "lepas" and tanpa["uji_lab"] is None   # lepas palsu: Mn tidak diuji
    dengan = verifikasi(sensor, benar, "penambangan", lab, pemicu={"konduktivitas"})
    assert dengan["keputusan"] == "tahan" and dengan["keputusan_akhir"] == "kembali"
    assert {"fe", "mn"} <= set(dengan["uji_lab"]["parameter"])


def test_ph_abu_tanpa_pemicu_lab_ph_saja():
    # pH 6,2 di zona abu-abu (6,0–6,3): lab hanya menguji pH, Mn tinggi tetap lolos tanpa pemicu
    sensor = {"ph": 6.2, "tss": 112.0}
    v = verifikasi(sensor, {**sensor, "fe": 2.12, "mn": 13.95}, "penambangan", LabVirtual(galat_relatif_sd=0.0, seed=1))
    assert v["keputusan"] == "lab" and v["uji_lab"]["parameter"] == ["ph"] and v["keputusan_akhir"] == "lepas"


def test_sensor_gagal_langsung_kembali_tanpa_lab():
    lab = LabVirtual(seed=1)
    v = verifikasi({**BAIK, "tss": 450}, BENAR, "penambangan", lab, pemicu={"ph"})
    assert v["keputusan"] == v["keputusan_akhir"] == "kembali" and v["uji_lab"] is None and lab.jumlah_uji == 0


def test_duplo_dan_margin_lab():
    benar = {"ph": 7.5, "tss": 370.0, "fe": 0.5, "mn": 0.3}
    sensor = {"ph": 7.5, "tss": 370.0}                           # TSS 370 > 0,85 × 400 -> zona abu-abu -> lab
    lab = LabVirtual(galat_relatif_sd=0.0, seed=1)
    assert verifikasi(sensor, benar, "penambangan", lab, KriteriaLepas())["keputusan_akhir"] == "lepas"
    v = verifikasi(sensor, benar, "penambangan", lab, KriteriaLepas(margin_lab=0.9, ulangan_lab=2))
    assert v["keputusan_akhir"] == "kembali" and lab.jumlah_uji == 3   # 370 > 0,9 × 400; duplo = 2 uji
    v = verifikasi(sensor, benar, "penambangan", lab, KriteriaLepas(lab_semua=True))
    assert set(v["uji_lab"]["hasil"]) == {"ph", "tss"}
    v = verifikasi(sensor, benar, "penambangan", lab, KriteriaLepas(lab_semua=True), pemicu={"ph"})
    assert set(v["uji_lab"]["hasil"]) == set(benar)


def test_k_per_tss():
    kr = KriteriaLepas(k_per={"tss": 0.5})
    assert nilai_kelas({**BAIK, "tss": 250}, "penambangan", kr)["tss"] == "abu"
