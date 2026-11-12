import pytest

from riverguard_sim.sensor import SensorCOD
from riverguard_sim.verifikasi import KriteriaLepas, LabVirtual, baku_mutu, keputusan_sensor, nilai_kelas, verifikasi

BAIK = {"ph": 7.2, "suhu_c": 30, "warna_ptco": 100, "cod_mg_l": 80, "tss_mg_l": 15}


@pytest.mark.parametrize("debit, cod, tss", [(50, 150, 50), (100, 125, 40), (500, 125, 40), (1000, 115, 30), (1200, 115, 30)])
def test_kelas_debit(debit, cod, tss):
    bm = baku_mutu(debit)
    assert (bm["cod_mg_l"], bm["tss_mg_l"]) == (cod, tss)


def test_zona():
    kr = KriteriaLepas(k=0.8)
    assert nilai_kelas({**BAIK, "cod_mg_l": 92}, 1200, kr)["cod_mg_l"] == "lolos"   # 0,8 × 115 = 92
    assert nilai_kelas({**BAIK, "cod_mg_l": 93}, 1200, kr)["cod_mg_l"] == "abu"
    assert nilai_kelas({**BAIK, "cod_mg_l": 116}, 1200, kr)["cod_mg_l"] == "gagal"
    assert nilai_kelas({**BAIK, "ph": 6.2}, 1200, kr)["ph"] == "abu"
    assert nilai_kelas({**BAIK, "ph": 5.9}, 1200, kr)["ph"] == "gagal"
    assert keputusan_sensor(nilai_kelas(BAIK, 1200, kr)) == "lepas"


def test_abu_ke_lab_dengan_jeda_dan_putusan_lab():
    lab = LabVirtual(galat_relatif_sd=0.0, seed=1)
    sensor = {**BAIK, "cod_mg_l": 105}
    lepas = verifikasi(sensor, {**BAIK, "cod_mg_l": 110}, 1200, lab)
    tolak = verifikasi(sensor, {**BAIK, "cod_mg_l": 130}, 1200, lab)   # sensor meremehkan; lab menangkap
    assert lepas["keputusan"] == "lepas" and tolak["keputusan"] == "tolak"
    assert 2.5 * 3600 <= lepas["jeda_s"] <= 3 * 3600 and lab.jumlah_uji == 2


def test_lab_hanya_untuk_abu():
    lab = LabVirtual(seed=1)
    assert verifikasi(BAIK, BAIK, 1200, lab)["jeda_s"] == 0 and lab.jumlah_uji == 0


def test_sensor_cod_galat_dan_bias_warna():
    s = SensorCOD(galat_relatif_sd=0.05, bias_per_ptco=0.0, seed=2)
    xs = [s.baca(100, 0) for _ in range(4000)]
    dalam = sum(90 <= x <= 110 for x in xs) / len(xs)
    assert 0.93 < dalam < 0.97                                   # ±10% [R19] diperlakukan sebagai ±2σ
    s2 = SensorCOD(galat_relatif_sd=0.0, bias_per_ptco=0.05)
    assert s2.baca(100, 400) == pytest.approx(120)


def test_kalibrasi_cod_hanya_berlaku_pada_warna_saat_kalibrasi():
    s = SensorCOD(galat_relatif_sd=0.0, bias_per_ptco=0.05)
    s.kalibrasi(nilai_lab=100, bacaan_sensor=s.baca(100, 400))   # sensor 120, lab 100 -> koreksi 20
    assert s.baca(100, 400) == pytest.approx(100)
    assert s.baca(100, 0) == pytest.approx(80)                   # warna berubah -> bias kembali (salah arah)


def test_duplo_dan_margin_lab():
    from riverguard_sim.verifikasi import KriteriaLepas, LabVirtual, verifikasi
    benar = {"ph": 7.5, "suhu_c": 30.0, "warna_ptco": 100.0, "cod_mg_l": 105.0, "tss_mg_l": 20.0}
    sensor = dict(benar)                                         # COD 105 > 0,85 × 115 -> zona abu-abu -> lab
    lab = LabVirtual(galat_relatif_sd=0.0, seed=1)
    assert verifikasi(sensor, benar, 1200.0, lab, KriteriaLepas())["keputusan"] == "lepas"
    v = verifikasi(sensor, benar, 1200.0, lab, KriteriaLepas(margin_lab=0.9, ulangan_lab=2))
    assert v["keputusan"] == "tolak" and lab.jumlah_uji == 3     # 105 > 0,9 × 115; duplo = 2 uji
    v = verifikasi(sensor, benar, 1200.0, lab, KriteriaLepas(lab_semua=True))
    assert set(v["hasil_lab"]) == set(benar)
