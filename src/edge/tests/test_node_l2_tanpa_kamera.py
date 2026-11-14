import json
import random

from riverguard_edge.anomali import MODEL
from riverguard_edge.node_l2 import Lokasi, telemetri


class Klien:
    """Pengganti klien MQTT: mencatat publish."""
    def __init__(self):
        self.pesan = []

    def publish(self, topik, payload, qos=0, retain=False):
        self.pesan.append((topik.rsplit("/", 2)[-2:], json.loads(payload)))


def test_telemetri_tanpa_ph_b_dan_kamera_diproses():
    k, rng = Klien(), random.Random(0)
    L = Lokasi("uji", None, MODEL, k, "edge-01")      # tanpa model kamera
    telemetri(L, {"ts": 0.0, "seq": 0, "nilai": {"ph": 7.2}})   # field kurang: diabaikan (dicatat), tidak galat
    assert k.pesan == []
    for i in range(1, 70):   # 86 s air normal > TAHAN_S
        nilai = {"ph": 7.2 + rng.gauss(0, 0.02), "debit_m3_hari": 5000 + rng.gauss(0, 12),
                 "turbiditas_ntu": 40 + rng.gauss(0, 0.5), "konduktivitas_us_cm": 800 + rng.gauss(0, 5),
                 "muka_air_m": 0.0}
        telemetri(L, {"skema": "telemetri/1", "ts": i * 1.25, "seq": i, "nilai": nilai})
    status = [p for t, p in k.pesan if t == ["l2", "status"]]
    perintah = [p for t, p in k.pesan if t == ["gerbang", "perintah"]]
    assert status and status[-1]["keputusan"] == "lepas" and status[-1]["kamera"] is None
    assert status[-1]["pemicu_logam"] == []
    assert perintah and perintah[-1]["target"] == "lepas" and perintah[-1]["sumber"] == "L2"


def test_status_membawa_kamera_dan_kedaluwarsa():
    """Cabang kamera di telemetri: kunci kontrak §5.10 + umur_s, pemicu logam (c) dari indeks oranye; citra > 10 s = null."""
    import time
    from riverguard_edge.node_l2 import KAMERA_KEDALUWARSA_S, KUNCI_KAMERA
    k, rng = Klien(), random.Random(1)
    L = Lokasi("uji", None, MODEL, k, "edge-01")
    kam = {"kekeruhan_indeks": 0.2, "oranye_indeks": 0.9, "muka_air_m": 1.2, "warna_tidak_wajar": False}

    def status(i, diterima):
        L.kamera = kam | {"diterima": diterima}
        nilai = {"ph": 7.2 + rng.gauss(0, 0.02), "debit_m3_hari": 5000.0, "turbiditas_ntu": 40.0,
                 "konduktivitas_us_cm": 800.0, "muka_air_m": 1.2}
        for j in range(2):   # status terbit tiap 2 pesan
            telemetri(L, {"skema": "telemetri/1", "ts": (2 * i + j) * 1.25, "seq": 2 * i + j, "nilai": nilai})
        return [p for t, p in k.pesan if t == ["l2", "status"]][-1]

    s = status(1, time.time())
    assert set(s["kamera"]) == set(KUNCI_KAMERA) | {"umur_s", "di_luar_rentang"} and s["pemicu_logam"] == ["kamera"]
    s = status(2, time.time() - KAMERA_KEDALUWARSA_S - 1)
    assert s["kamera"] is None and s["pemicu_logam"] == []


def test_reset_membuang_bacaan_kamera():
    """Node dimulai ulang (seq mundur, mis. ganti skenario): citra skenario lama tidak boleh terbawa."""
    k = Klien()
    L = Lokasi("uji", None, MODEL, k, "edge-01")
    L.kamera = {"oranye_indeks": 0.9, "diterima": 0.0}
    L.lat_kam.append(1.0)
    L.reset()
    assert L.kamera is None and list(L.lat_kam) == [1.0]


def test_gerbang_tutup_kamera_tetap_pemicu_tidak_menahan():
    """I-3: setelah gerbang/status = tutup, kamera oranye hanya dilaporkan di pemicu_logam; L2 kembali lepas."""
    import time
    from riverguard_edge.node_l2 import KAMERA_SEGAR_S, gerbang
    k, rng = Klien(), random.Random(2)
    L = Lokasi("uji", None, MODEL, k, "edge-01")
    gerbang(L, {"posisi": 1.0, "target": "alih"})
    for i in range(70):
        nilai = {"ph": 7.2 + rng.gauss(0, 0.02), "debit_m3_hari": 5000.0, "turbiditas_ntu": 40.0,
                 "konduktivitas_us_cm": 800.0, "muka_air_m": 1.2}
        L.kamera = {"kekeruhan_indeks": 0.2, "oranye_indeks": 0.9, "muka_air_m": 1.2, "warna_tidak_wajar": True,
                    "diterima": time.time()}
        telemetri(L, {"skema": "telemetri/1", "ts": i * 1.25, "seq": i, "nilai": nilai})
    s = [p for t, p in k.pesan if t == ["l2", "status"]][-1]
    assert s["keputusan"] == "lepas" and s["pemicu_logam"] == ["kamera"]
    gerbang(L, {"posisi": 0.0, "target": "lepas"})
    L.kamera["diterima"] = time.time() + KAMERA_SEGAR_S                                  # citra segar setelah terbuka
    telemetri(L, {"skema": "telemetri/1", "ts": 100.0, "seq": 100, "nilai": nilai})
    assert [p for t, p in k.pesan if t == ["l2", "status"]][-1]["keputusan"] == "alih"   # gerbang buka: kamera berlaku


def test_citra_sebelum_gerbang_terbuka_tidak_menutup_lagi():
    """Citra yang dirender saat gerbang masih tertutup (air yang ditahan) tiba setelah gerbang terbuka: diabaikan
    sampai citra segar (KAMERA_SEGAR_S); rekaman live 60× sempat berosilasi buka-tutup karena ini."""
    import time
    from riverguard_edge.node_l2 import KAMERA_SEGAR_S, gerbang
    k, rng = Klien(), random.Random(3)
    L = Lokasi("uji", None, MODEL, k, "edge-01")

    def kirim(i):
        telemetri(L, {"skema": "telemetri/1", "ts": i * 1.25, "seq": i,
                      "nilai": {"ph": 7.2 + rng.gauss(0, 0.02), "debit_m3_hari": 5000.0, "turbiditas_ntu": 40.0,
                                "konduktivitas_us_cm": 800.0, "muka_air_m": 0.8}})
        return ([None] + [p for t, p in k.pesan if t == ["l2", "status"]])[-1]

    kam = {"kekeruhan_indeks": 0.2, "oranye_indeks": 0.0, "muka_air_m": 0.8, "warna_tidak_wajar": True}
    gerbang(L, {"posisi": 1.0, "target": "alih"})
    L.kamera = kam | {"diterima": time.time()}            # citra air yang ditahan
    gerbang(L, {"posisi": 0.4, "target": "lepas"})       # gerbang terbuka sesudahnya
    for i in range(70):
        s = kirim(i)
    assert s["keputusan"] == "lepas"
    L.kamera = kam | {"diterima": time.time() + KAMERA_SEGAR_S}   # citra segar setelah terbuka: berlaku lagi
    assert kirim(70)["keputusan"] == "alih"


def test_kamera_diabaikan_di_atas_rentang_latih():
    """Ronde 4: muka air node > MUKA_KAMERA_MAKS_M -> kamera tidak ikut keputusan dan pemicu, ditandai di_luar_rentang."""
    import time
    from riverguard_edge.keputusan import MUKA_KAMERA_MAKS_M
    k, rng = Klien(), random.Random(4)
    L = Lokasi("uji", None, MODEL, k, "edge-01")

    def kirim(i, muka):
        L.kamera = {"kekeruhan_indeks": 0.2, "oranye_indeks": 0.9, "muka_air_m": -0.5, "warna_tidak_wajar": True,
                    "diterima": time.time()}
        telemetri(L, {"skema": "telemetri/1", "ts": i * 1.25, "seq": i,
                      "nilai": {"ph": 7.2 + rng.gauss(0, 0.02), "debit_m3_hari": 5000.0, "turbiditas_ntu": 40.0,
                                "konduktivitas_us_cm": 800.0, "muka_air_m": muka}})
        return ([None] + [p for t, p in k.pesan if t == ["l2", "status"]])[-1]

    for i in range(70):
        s = kirim(i, MUKA_KAMERA_MAKS_M + 0.4)
    assert s["keputusan"] == "lepas" and s["pemicu_logam"] == []
    assert s["kamera"]["di_luar_rentang"] is True and s["kamera"]["warna_tidak_wajar"] is True   # tetap diterbitkan
    s = [kirim(70 + j, MUKA_KAMERA_MAKS_M - 0.4) for j in range(2)][-1]
    assert s["keputusan"] == "alih" and s["pemicu_logam"] == ["kamera"] and s["kamera"]["di_luar_rentang"] is False
