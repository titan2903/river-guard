"""Uji ujung-ke-ujung lewat broker nyata. Dilewati bila broker localhost:1883 tidak aktif
(jalankan `docker compose up -d` di src/sim)."""
import json
import socket
import subprocess
import sys
import time

import pytest

from riverguard_sim.mqtt_io import hapus_retained, klien, topik

try:
    socket.create_connection(("localhost", 1883), timeout=0.5).close()
except OSError:
    pytest.skip("broker MQTT tidak aktif", allow_module_level=True)

PY = sys.executable


class Pengamat:
    def __init__(self, lokasi):
        tp = topik(lokasi)
        self.lokasi = lokasi
        self.telemetri, self.gerbang, self.kolam = [], [], []
        self.c = klien(f"uji-{lokasi}", "localhost", 1883)
        self.c.on_message = lambda _c, _u, m: m.payload and (
            self.telemetri if m.topic.endswith("telemetri") else self.kolam if m.topic.endswith("kolam/status")
            else self.gerbang).append(json.loads(m.payload))
        self.c.subscribe([(tp["telemetri"]("+"), 0), (tp["gerbang_status"], 0), (tp["kolam_status"], 0)])
        self.c.loop_start()

    def tunggu(self, cond, batas=20):
        akhir = time.time() + batas
        while time.time() < akhir:
            if self.gerbang and cond(self.gerbang[-1]):
                return self.gerbang[-1]
            time.sleep(0.02)
        raise AssertionError(f"timeout; status terakhir {self.gerbang[-1:] }")

    def tutup(self):
        time.sleep(0.3)  # biarkan Last Will node terkirim dulu
        hapus_retained(self.c, self.lokasi)
        self.c.loop_stop()
        self.c.disconnect()


def node(lokasi):
    return subprocess.Popen([PY, "-m", "riverguard_sim.node_mqtt", "--lokasi", lokasi, "--seed", "1"])


def sim(lokasi, skenario, durasi, kecepatan=50):
    return subprocess.Popen([PY, "-m", "riverguard_sim.sim_mqtt", "--skenario", skenario, "--lokasi", lokasi,
                             "--kecepatan", str(kecepatan), "--durasi", str(durasi)], stdout=subprocess.PIPE, text=True)


def test_s1_live_l0_lalu_l1_lepas_lalu_l1_alih():
    p, n = Pengamat("uji-s1"), node("uji-s1")
    time.sleep(0.5)
    s = sim("uji-s1", "s1", 400)
    try:
        assert p.tunggu(lambda g: True)["sumber"] in ("L0", "L1")      # mulai di posisi default alih
        p.tunggu(lambda g: g["target"] == "lepas" and g["sumber"] == "L1")  # normal 60 s -> L1 lepas
        p.tunggu(lambda g: g["target"] == "alih" and g["sumber"] == "L1" and g["posisi"] == 1.0)  # lonjakan
        hasil = json.loads(s.communicate(timeout=30)[0])["uji-s1"]
    finally:
        n.terminate()
        n.wait()
        s.kill()
        p.tutup()
    assert min(m["nilai"]["ph"] for m in p.telemetri) < 3
    assert set(p.telemetri[-1]["nilai"]) == {"ph", "debit_m3_hari", "turbiditas_ntu", "tss_mg_l", "konduktivitas_us_cm",
                                             "muka_air_m"}                                     # spek §5.10
    nilai = p.telemetri[-1]["nilai"]
    assert nilai["debit_m3_hari"] < 50 and nilai["muka_air_m"] > 0                                  # gerbang tutup, KP4 terisi
    assert set(p.kolam[-1]) == {"skema", "ts", "isi_m3", "kapasitas_m3", "muka_air_m", "fase", "sisa_fase_s", "alarm",
                                "alarm_operator", "keputusan", "kapur_g_l", "flokulan_mg_l", "uji_lab", "lab_terakhir",
                                "pemicu_logam"}
    assert "ph" in p.kolam[-1]["pemicu_logam"]                                                  # pH < 6 saat KP4 terisi
    assert hasil["lolos_m3"] < 0.05   # L = L_min: idealnya 0; ruang kecil untuk latensi broker


def test_s8_node_mati_l0_alih_lalu_pulih():
    p, n = Pengamat("uji-s8"), node("uji-s8")
    time.sleep(0.5)
    s = sim("uji-s8", "normal", 3000, kecepatan=20)
    try:
        p.tunggu(lambda g: g["target"] == "lepas")
        n.terminate()
        n.wait()
        mati = time.time()
        g = p.tunggu(lambda g: g["l0"] and g["target"] == "alih", batas=6)
        # L0 menghitung 3 s dari telemetri TERAKHIR, yang bisa tiba sesaat sebelum `mati` (terminate + wait):
        # selisih dari `mati` boleh sedikit < 3 s (teramati 2,997 s). Batas bawah tetap menangkap L0 yang terlalu cepat.
        assert 2.9 <= time.time() - mati < 4.5 and g["sumber"] == "L0"   # N = 3 s
        n = node("uji-s8")                                                  # node hidup lagi
        p.tunggu(lambda g: not g["l0"] and g["target"] == "lepas" and g["sumber"] == "L1", batas=15)
    finally:
        n.terminate()
        n.wait()
        s.kill()
        p.tutup()
