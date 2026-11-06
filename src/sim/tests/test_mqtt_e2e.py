"""Uji ujung-ke-ujung lewat broker nyata. Dilewati bila broker localhost:1883 tidak aktif
(jalankan `docker compose up -d` di src/sim)."""
import json
import socket
import subprocess
import sys
import time

import pytest

from riverguard_sim.mqtt_io import kirim, klien, topik

try:
    socket.create_connection(("localhost", 1883), timeout=0.5).close()
except OSError:
    pytest.skip("broker MQTT tidak aktif", allow_module_level=True)


def test_sim_node_telemetri_dan_perintah_gerbang():
    tp = topik("uji")
    got = {"telemetri": [], "gerbang": [], "status": []}
    c = klien("uji-pengamat", "localhost", 1883)
    c.on_message = lambda _c, _u, m: (
        got["telemetri" if "telemetri" in m.topic else "gerbang" if "gerbang/status" in m.topic else "status"]
        .append(json.loads(m.payload)))
    c.subscribe([(tp["telemetri"]("ukur-uji"), 0), (tp["gerbang_status"], 0), (tp["status_node"]("ukur-uji"), 1)])
    c.loop_start()
    py = sys.executable
    node = subprocess.Popen([py, "-m", "riverguard_sim.node_mqtt", "--node", "ukur-uji", "--lokasi", "uji", "--seed", "1"])
    time.sleep(1)
    sim = subprocess.Popen([py, "-m", "riverguard_sim.sim_mqtt", "--skenario", "s1", "--lokasi", "uji",
                            "--kecepatan", "100", "--durasi", "400"], stdout=subprocess.PIPE, text=True)
    try:
        # tunggu pH terbaca asam, lalu kirim perintah alih seperti interlock L1 nanti
        deadline = time.time() + 20
        while time.time() < deadline and not any(m["nilai"]["ph"] < 4 for m in got["telemetri"]):
            time.sleep(0.05)
        kirim(c, tp["gerbang_perintah"], {"skema": "gerbang-perintah/1", "ts": time.time(),
                                          "target": "alih", "sumber": "operator", "alasan": "uji"}, qos=1)
        out, _ = sim.communicate(timeout=30)
    finally:
        node.terminate(); node.wait()
        time.sleep(0.5)
        c.loop_stop(); c.disconnect()

    tel = got["telemetri"]
    assert len(tel) > 100 and [m["seq"] for m in tel] == sorted(m["seq"] for m in tel)
    assert tel[0]["skema"] == "telemetri/1" and set(tel[0]["nilai"]) == {"ph", "suhu_c", "debit_m3_hari"}
    assert abs(tel[0]["nilai"]["ph"] - 7.5) < 0.2 and min(m["nilai"]["ph"] for m in tel) < 3
    assert got["gerbang"][-1]["target"] == "alih" and got["gerbang"][-1]["posisi"] == 1.0
    online = [m["online"] for m in got["status"]]  # pesan pertama bisa retained dari run sebelumnya
    assert True in online and online[-1] is False      # online saat jalan, offline (LWT) setelah node mati
    ringkas = json.loads(out)
    # L = 31 m dirancang = L_min (§4.2): deteksi + aktuasi lebih cepat dari waktu tempuh 36 s titik ukur -> gerbang,
    # jadi idealnya 0 m³ lolos; batas atas memberi ruang untuk latensi broker pada kecepatan 100x.
    assert ringkas["sungai_tidak_memenuhi_m3"] < 0.1 * 1200 / 86400 * 600
