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
