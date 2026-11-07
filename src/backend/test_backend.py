"""Uji ujung-ke-ujung: simulator + node virtual -> MQTT -> backend -> WebSocket/API.
Butuh broker localhost:1883 (`docker compose up -d` di src/sim). Jalankan dari src/backend:
    ../sim/.venv/bin/python -m pytest -q test_backend.py
"""
import json
import socket
import subprocess
import sys
import time
import urllib.error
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
    sys.path.insert(0, str(SIM))
    from riverguard_sim.skenario import S11
    from riverguard_sim.tampilan import ALBEDO_DASAR, srgb
    assert c["warna"] == srgb(S11["s11-c"][1].zat_warna, albedo=ALBEDO_DASAR)  # warna tampilan dari spektrum simulator


def test_lokasi_scene_contract_dan_l1(stack):
    d = tunggu_ws("/ws/lokasi/uji-be", lambda d: d["status"]["keputusan"] == "alih" and d["status"]["lapisan"] == "L1",
                  batas=40)
    assert set(d) == {"t", "sensor", "saluran", "gerbang", "tangki", "pompa", "status", "lapis", "perangkat", "demo", "log"}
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


EDGE_PY = Path(__file__).parent.parent / "edge" / ".venv" / "bin" / "python"


def _png_busa():
    """Citra kamera sintetis: air dengan banyak gumpalan putih di bagian bawah citra (mencakup semua KANDIDAT_ROI cv.py)."""
    import struct
    import zlib
    w, h = 320, 240
    rows = []
    for y in range(h):
        r = bytearray([0])
        for x in range(w):
            di_roi = 0.60 * h <= y < 0.98 * h and 0.30 * w <= x < 0.56 * w
            busa = di_roi and (x // 6 + y // 6) % 2 == 0
            r += bytes((245, 245, 245) if busa else ((90, 160, 150) if di_roi else (150, 150, 150)))
        rows.append(bytes(r))
    chunk = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))


@pytest.mark.skipif(not EDGE_PY.exists(), reason="venv edge belum dibuat (src/edge)")
def test_demo_l2_kamera_dan_watchdog(stack):
    """Kendali demo -> S3 dialihkan L2 (bukan L1); citra kamera diproses L2; edge mati -> watchdog L0."""
    env = {"PATH": "/usr/bin"}
    lok = "uji-demo"
    jalan = lambda py, args, cwd: subprocess.Popen([str(py), *args], cwd=cwd, env=env,
                                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sim = jalan(PY, ["-m", "riverguard_sim.sim_mqtt", "--kontrol", "--watchdog-edge", "--lokasi", lok,
                     "--skenario", "normal", "--kecepatan", "20"], SIM)
    node = jalan(PY, ["-m", "riverguard_sim.node_mqtt", "--lokasi", lok, "--seed", "5"], SIM)
    edge = jalan(EDGE_PY, ["-m", "riverguard_edge.node_l2", "--lokasi", lok], Path(__file__).parent.parent / "edge")
    post = lambda path, data, ct="application/json": json.load(urllib.request.urlopen(urllib.request.Request(
        f"http://localhost:{PORT}{path}", data=data, headers={"Content-Type": ct}, method="POST")))
    try:
        tunggu_ws(f"/ws/lokasi/{lok}", lambda d: d["lapis"]["L2"]["target"] == "lepas", batas=40)
        assert post(f"/api/demo/{lok}", json.dumps({"skenario": "s3"}).encode())["ok"]
        d = tunggu_ws(f"/ws/lokasi/{lok}", lambda d: d["demo"]["skenario"] == "s3" and d["gerbang"]["sumber"] == "L2"
                      and d["gerbang"]["target"] == "alih", batas=60)
        assert "anomali" in d["lapis"]["L2"]["alasan"] and d["lapis"]["L1"]["target"] != "alih"
        assert d["sensor"]["warna_ptco"] < 160          # L1 tidak melihat warna biru ini
        # payload rusak/tidak lengkap dari jaringan tidak boleh menjatuhkan edge maupun backend
        from riverguard_sim.mqtt_io import klien as _klien
        r = _klien("uji-rusak", "localhost", 1883); r.loop_start(); time.sleep(0.3)
        for topik, isi in ((f"riverguard/v1/{lok}/kamera/kam-01/citra", b""),
                           (f"riverguard/v1/{lok}/kamera/kam-01/citra", b"bukan citra"),
                           (f"riverguard/v1/{lok}/node/rusak/telemetri", json.dumps({"skema": "telemetri/1", "ts": time.time(),
                                                                                      "seq": 0, "nilai": {"ph": 7.0}})),
                           (f"riverguard/v1/{lok}/tangki/status", json.dumps({"fase": "menampung"}))):   # tanpa ts
            r.publish(topik, isi).wait_for_publish(2)
        r.loop_stop(); r.disconnect()
        assert post(f"/api/kamera/{lok}", _png_busa(), "image/png")["ok"]
        d = tunggu_ws(f"/ws/lokasi/{lok}", lambda d: (d["lapis"]["L2"]["kamera"] or {}).get("ada_busa"), batas=20)
        assert d["perangkat"]["edge"]["online"]
        post(f"/api/demo/{lok}", json.dumps({"skenario": "s6"}).encode())        # sensor pH macet mulai t = 180 s
        d = tunggu_ws(f"/ws/lokasi/{lok}", lambda d: "macet" in (d["lapis"]["L2"].get("sensor_ph") or []), batas=60)
        assert d["gerbang"]["target"] == "alih" and "L2" in d["gerbang"]["sumber"]
        edge.terminate(); edge.wait()
        tunggu_ws(f"/ws/lokasi/{lok}", lambda d: d["gerbang"]["l0"], batas=20)   # watchdog edge
    finally:
        for p in (sim, node, edge):
            p.terminate(); p.wait()
        sys.path.insert(0, str(SIM))
        from riverguard_sim.mqtt_io import hapus_retained, klien
        c = klien("uji-bersih-demo", "localhost", 1883); c.loop_start(); time.sleep(0.3)
        hapus_retained(c, lok)
        c.publish(f"riverguard/v1/{lok}/edge/edge-01/status", b"", qos=1, retain=True).wait_for_publish(2)
        c.loop_stop(); c.disconnect()


def test_kamera_tolak_masukan_tidak_valid(stack):
    for path, data in (("/api/kamera/a%2Fb", b"\x89PNG\r\n\x1a\n"), ("/api/kamera/ok", b"bukan citra")):
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(urllib.request.Request(f"http://localhost:{PORT}{path}", data=data, method="POST"))
