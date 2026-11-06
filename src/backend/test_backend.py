"""Uji ujung-ke-ujung: simulator + node virtual -> MQTT -> backend -> WebSocket/API.
Butuh broker localhost:1883 (`docker compose up -d` di src/sim). Jalankan dari src/backend:
    ../sim/.venv/bin/python -m pytest -q test_backend.py
"""
import json
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest
from websockets.sync.client import connect

try:
    socket.create_connection(("localhost", 1883), timeout=0.5).close()
except OSError:
    pytest.skip("broker MQTT tidak aktif", allow_module_level=True)

PY, SIM = sys.executable, Path(__file__).parent.parent / "sim"
PORT = 8765


@pytest.fixture(scope="module")
def stack(tmp_path_factory):
    db = tmp_path_factory.mktemp("db") / "kejadian.sqlite"
    run = lambda args, cwd: subprocess.Popen([PY, *args], cwd=cwd, env={"DB_PATH": str(db), "PATH": "/usr/bin"},
                                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    procs = [run(["-m", "uvicorn", "app:app", "--port", str(PORT)], Path(__file__).parent),
             run(["-m", "riverguard_sim.node_mqtt", "--lokasi", "uji-be,s11-a,s11-b,s11-c", "--seed", "3"], SIM)]
    time.sleep(1.5)
    procs += [run(["-m", "riverguard_sim.sim_mqtt", "--skenario", "s11", "--kecepatan", "20", "--durasi", "600"], SIM),
              run(["-m", "riverguard_sim.sim_mqtt", "--skenario", "s1", "--lokasi", "uji-be", "--kecepatan", "20",
                   "--durasi", "600"], SIM)]
    yield
    for p in procs:
        p.terminate(); p.wait()
    sys.path.insert(0, str(SIM))
    from riverguard_sim.mqtt_io import hapus_retained, klien
    c = klien("uji-bersih", "localhost", 1883)
    c.loop_start()
    time.sleep(0.3)
    hapus_retained(c, "uji-be")   # s11-* sengaja dibiarkan: lokasi demo yang sah
    c.loop_stop(); c.disconnect()


def tunggu_ws(path, cond, batas=25):
    akhir = time.time() + batas
    with connect(f"ws://localhost:{PORT}{path}") as ws:
        while time.time() < akhir:
            d = json.loads(ws.recv(timeout=batas))
            if cond(d):
                return d
    raise AssertionError(f"timeout {path}: {d}")


def test_s11_live(stack):
    d = tunggu_ws("/ws/s11", lambda d: [a["keputusan"] for a in d["s11"]] == ["lepas", "lepas", "tahan"])
    a, b, c = d["s11"]
    assert "warna" in c["alasan"]
    ph1 = {x["id"]: dict(map(tuple, x["titrasi"]))[1.0] for x in d["s11"]}
    assert ph1["A"] > 6.5 > 3.5 > ph1["B"]
    assert c["warna"] == "#5b3a7a"  # warna tampilan dari simulator


def test_lokasi_scene_contract_dan_l1(stack):
    d = tunggu_ws("/ws/lokasi/uji-be", lambda d: d["status"]["keputusan"] == "alih" and d["status"]["lapisan"] == "L1",
                  batas=40)
    assert set(d) == {"t", "sensor", "saluran", "gerbang", "tangki", "pompa", "status"}
    assert d["sensor"]["ph"] < 6.3


def test_api_kejadian_dan_status_tanpa_data_simulator(stack):
    log = json.load(urllib.request.urlopen(f"http://localhost:{PORT}/api/kejadian?limit=500"))
    perintah = [e for e in log if e["jenis"] == "perintah" and e["lokasi"] == "uji-be"]
    assert {e["detail"]["target"] for e in perintah} >= {"lepas", "alih"}
    assert all(e["detail"]["sumber"] == "L1" for e in perintah)
    st = json.load(urllib.request.urlopen(f"http://localhost:{PORT}/api/status"))
    assert all("tampilan" not in s for s in st.values())
    html = urllib.request.urlopen(f"http://localhost:{PORT}/").read().decode()
    assert "Command Center" in html


def test_siklus_olah_live_tercatat_di_log():
    """Satu lonjakan S1 pada kecepatan tinggi: tangki melewati fase olah sampai dikuras ke sungai."""
    db = Path(__file__).parent / "_uji_siklus.sqlite"
    db.unlink(missing_ok=True)
    env = {"DB_PATH": str(db), "PATH": "/usr/bin"}
    port = PORT + 1
    procs = [subprocess.Popen([PY, "-m", "uvicorn", "app:app", "--port", str(port)], cwd=Path(__file__).parent, env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
             subprocess.Popen([PY, "-m", "riverguard_sim.node_mqtt", "--lokasi", "uji-olah", "--seed", "4"], cwd=SIM,
                              env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)]
    time.sleep(1.5)
    procs.append(subprocess.Popen([PY, "-m", "riverguard_sim.sim_mqtt", "--skenario", "s1", "--lokasi", "uji-olah",
                                   "--kecepatan", "300", "--durasi", "7200", "--l0", "10"], cwd=SIM, env=env,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    try:
        akhir, fase = time.time() + 60, []
        while time.time() < akhir and "kuras_sungai" not in fase:
            time.sleep(1)
            log = json.load(urllib.request.urlopen(f"http://localhost:{port}/api/kejadian?limit=500"))
            fase = [e["detail"]["fase"] for e in reversed(log) if e["jenis"] == "tangki" and e["lokasi"] == "uji-olah"]
    finally:
        for p in procs:
            p.terminate(); p.wait()
        db.unlink(missing_ok=True)
        sys.path.insert(0, str(SIM))
        from riverguard_sim.mqtt_io import hapus_retained, klien
        c = klien("uji-bersih-olah", "localhost", 1883); c.loop_start(); time.sleep(0.3)
        hapus_retained(c, "uji-olah"); c.loop_stop(); c.disconnect()
    urut = [f for f in ("netralisasi", "koagulasi", "endap", "kuras_sungai") if f in fase]
    assert urut == ["netralisasi", "koagulasi", "endap", "kuras_sungai"], fase
