"""Uji ujung-ke-ujung: simulator + node virtual -> MQTT -> backend -> WebSocket/API.
Butuh broker localhost:1883 (`docker compose up -d` di src/sim). Jalankan dari src/backend:
    ../sim/.venv/bin/python -m pytest -q test_backend.py
"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import pytest
from websockets.sync.client import connect

try:
    socket.create_connection(("localhost", 1883), timeout=0.5).close()
except OSError:
    pytest.skip("broker MQTT tidak aktif", allow_module_level=True)

PY, SIM = sys.executable, Path(__file__).parent.parent / "sim"
PORT = 8765


def jalan(args, cwd=SIM, env=None, py=PY):
    return subprocess.Popen([str(py), *args], cwd=cwd, env=env or {"PATH": "/usr/bin"},
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def henti(procs):
    for p in procs:
        p.terminate()
        p.wait()


def bersihkan(lokasi, *topik_lain):
    """Hapus pesan retained lokasi uji (dan topic lain) di broker."""
    sys.path.insert(0, str(SIM))
    from riverguard_sim.mqtt_io import hapus_retained, klien
    c = klien(f"uji-bersih-{lokasi}", "localhost", 1883)
    c.loop_start()
    time.sleep(0.3)   # biarkan Last Will node terkirim dulu
    hapus_retained(c, lokasi)
    for t in topik_lain:
        c.publish(t, b"", qos=1, retain=True).wait_for_publish(2)
    c.loop_stop()
    c.disconnect()


@pytest.fixture(scope="module")
def stack(tmp_path_factory):
    env = {"DB_PATH": str(tmp_path_factory.mktemp("db") / "kejadian.sqlite"), "PATH": "/usr/bin"}
    procs = [jalan(["-m", "uvicorn", "app:app", "--port", str(PORT)], Path(__file__).parent, env),
             jalan(["-m", "riverguard_sim.node_mqtt", "--lokasi", "uji-be,s11-a,s11-b,s11-c,s11-d", "--seed", "3"], env=env)]
    time.sleep(1.5)
    procs += [jalan(["-m", "riverguard_sim.sim_mqtt", "--skenario", "s11", "--kecepatan", "20", "--durasi", "600"], env=env),
              jalan(["-m", "riverguard_sim.sim_mqtt", "--skenario", "s1", "--lokasi", "uji-be", "--kecepatan", "20",
                     "--durasi", "600"], env=env)]
    yield
    henti(procs)
    bersihkan("uji-be")   # s11-* sengaja dibiarkan: lokasi demo yang sah


def tunggu_ws(path, cond, batas=25):
    akhir = time.time() + batas
    with connect(f"ws://localhost:{PORT}{path}") as ws:
        while time.time() < akhir:
            d = json.loads(ws.recv(timeout=batas))
            if cond(d):
                return d
    raise AssertionError(f"timeout {path}: {d}")


# --- uji unit ke_scene: on_message dengan payload §5.10, tanpa simulator ----------------------------------------------
@pytest.fixture(scope="module")
def be(tmp_path_factory):
    os.environ["DB_PATH"] = str(tmp_path_factory.mktemp("unit") / "kejadian.sqlite")   # jangan sentuh DB runtime
    import app
    app.MQTT.loop_stop()      # STATE uji hanya dari kirim() di bawah
    app.MQTT.disconnect()
    return app


def kirim(be, topik, p):
    be.on_message(None, None, SimpleNamespace(topic=topik, payload=json.dumps(p).encode()))


TELEMETRI = {"skema": "telemetri/1", "node": "ukur-01", "ts": 1000.0, "seq": 1,
             "nilai": {"ph": 3.1, "debit_m3_hari": 0.0, "turbiditas_ntu": 74.7, "tss_mg_l": 112.0,
                       "konduktivitas_us_cm": 2500.0, "muka_air_m": 0.4}}
UJI_LAB = {"parameter": ["fe", "mn"], "jeda_s": 9000.0, "hasil": {"fe": 0.4, "mn": 1.2}, "keputusan": "lepas"}
KOLAM = {"skema": "kolam-status/1", "ts": 1010.0, "isi_m3": 500.0, "kapasitas_m3": 2000, "muka_air_m": 0.5,
         "fase": "kapur_10.5", "sisa_fase_s": 1200, "alarm": False, "keputusan": None, "kapur_g_l": 0.292,
         "flokulan_mg_l": 1.0, "uji_lab": UJI_LAB, "pemicu_logam": ["ph"]}
KEBENARAN = {"ts": 1010.0, "skenario": "s1", "kecepatan": 20, "t": 10.0,
             "tampilan": {"saluran": "#8a6a3a", "kolam": "#d9822b", "tss_saluran": 60.0, "tss_kolam": 480.0},
             "total": {"kapur_kg": 1.0, "flokulan_g": 2.0, "lolos_m3": 0.0, "luapan_m3": 0.5, "lumpur_kg": 42.0}}
SENSOR = {"ph", "turbiditas_ntu", "tss_mg_l", "konduktivitas_us_cm", "debit_m3_hari", "muka_air_m"}
KUNCI_KOLAM = {"level", "warna", "tss", "isi_m3", "kapasitas_m3", "muka_air_m", "fase", "sisa_fase_s", "alarm",
               "alarm_operator", "keputusan",
               "kapur_g_l", "flokulan_mg_l", "uji_lab", "lab_terakhir", "pemicu_logam"}


def test_ke_scene_kontrak(be):
    lok, rg = "uji-unit", "riverguard/v1/uji-unit"
    kirim(be, f"{rg}/node/ukur-01/telemetri", TELEMETRI)
    kirim(be, f"{rg}/gerbang/status", {"skema": "gerbang-status/1", "ts": 1010.0, "posisi": 1.0, "target": "alih",
                                       "sumber": "L1", "l0": False})
    kirim(be, f"{rg}/kolam/status", KOLAM)
    kirim(be, "sim/v1/uji-unit/kebenaran", KEBENARAN)
    d = be.ke_scene(be.STATE[lok], lok)
    assert set(d) == {"t", "sensor", "saluran", "kolam", "gerbang", "pompa", "status", "lapis", "perangkat", "demo", "log"}
    assert set(d["sensor"]) == SENSOR and d["sensor"]["tss_mg_l"] == 112.0
    assert d["saluran"] == {"warna": "#8a6a3a", "tss": 60.0}   # TSS benar air tampak (opasitas), bukan sensor 112
    assert set(d["kolam"]) == KUNCI_KOLAM
    assert d["kolam"]["level"] == 0.25 and d["kolam"]["warna"] == "#d9822b" and d["kolam"]["tss"] == 480.0
    assert d["kolam"]["uji_lab"] == UJI_LAB and d["kolam"]["pemicu_logam"] == ["ph"]   # diteruskan apa adanya
    assert d["pompa"] == {"kapur": True, "flokulan": False, "resirkulasi": True, "asam": False}   # kapur lewat resirkulasi
    assert d["demo"] == {"skenario": "s1", "kecepatan": 20, "t_sim": 10.0, "lolos_m3": 0.0, "luapan_m3": 0.5,
                         "lumpur_kg": 42.0, "jeda": False}
    assert [e["detail"]["fase"] for e in d["log"] if e["jenis"] == "kolam"] == ["kapur_10.5"]
    for fase, pompa in (("endap", {"flokulan"}), ("asam_8.5", {"asam", "resirkulasi"}), ("kembali", {"resirkulasi"}),
                        ("verifikasi", set()), ("lepas", set())):
        kirim(be, f"{rg}/kolam/status", {**KOLAM, "fase": fase})
        assert {k for k, v in be.ke_scene(be.STATE[lok], lok)["pompa"].items() if v} == pompa, fase
    kirim(be, f"{rg}/kolam/status", {**KOLAM, "fase": "endap", "flokulan_mg_l": 0})   # dosis jar-test 0: pompa diam
    assert not be.ke_scene(be.STATE[lok], lok)["pompa"]["flokulan"]


def test_frame_tanpa_kolam_default(be):
    lok, rg = "uji-tanpa-kolam", "riverguard/v1/uji-tanpa-kolam"
    kirim(be, f"{rg}/node/ukur-01/telemetri", TELEMETRI)
    d = be.ke_scene(be.STATE[lok], lok)
    assert d["kolam"] == {k: None for k in KUNCI_KOLAM} | {"level": 0, "warna": "#3a7d6e"}
    assert d["saluran"] == {"warna": "#3a7d6e", "tss": None} and d["demo"] is None
    assert d["pompa"] == {"kapur": False, "flokulan": False, "resirkulasi": False, "asam": False}
    kirim(be, f"{rg}/kolam/status", {"fase": "menampung"})   # payload tidak lengkap dari jaringan
    assert be.ke_scene(be.STATE[lok], lok)["kolam"]["level"] == 0


def test_status_tanpa_simulator(be):
    kirim(be, "riverguard/v1/uji-status/node/ukur-01/telemetri", TELEMETRI)   # tanpa topic simulator sama sekali
    kirim(be, "sim/v1/uji-unit/kebenaran", KEBENARAN)
    st = be.api_status()
    assert st["uji-status"]["telemetri"]["nilai"] == TELEMETRI["nilai"] and "demo" not in st["uji-status"]
    assert all("tampilan" not in s for s in st.values())


def test_s11_live(stack):
    # status L0 retained dari run sebelumnya (Last Will node s11-*) bisa tiba lebih dulu: tunggu keputusan L1 baru
    # A–C melanggar L1 (tahan); D (endapan besi pH 7, 80 NTU) lolos L1 setelah masa tahan 60 s (lepas)
    harap = {"A": "tahan", "B": "tahan", "C": "tahan", "D": "lepas"}
    d = tunggu_ws("/ws/s11", lambda d: len(d["s11"]) == 4 and all(
        a["keputusan"] == harap[a["id"]] and a["alasan"] != "menunggu L1" and not a["alasan"].startswith("L0")
        for a in d["s11"]))
    a, b, c, dd = d["s11"]
    assert "pH" in a["alasan"] and "turbiditas" in b["alasan"] and "pH" in c["alasan"]   # L1 node virtual
    assert "normal" in dd["alasan"] and "Fe 7,39" in dd["keterangan"] and "TIDAK" in b["keterangan"]
    sys.path.insert(0, str(SIM))
    from riverguard_sim.skenario import S11
    from riverguard_sim.tampilan import srgb
    assert [x["nama"] for x in d["s11"]] == [S11[k][0] for k in ("s11-a", "s11-b", "s11-c", "s11-d")]   # dari jartest/hasil
    assert b["warna"] == srgb(S11["s11-b"][1])                    # warna tampilan dari simulator (coklat TSS)
    kurva = {x["id"]: dict(map(tuple, x["titrasi"])) for x in d["s11"]}   # {Ca(OH)₂ g/L: pH}
    assert kurva["A"][0.0] < 4 and kurva["C"][0.0] < 4 and kurva["B"][0.0] > 6 and kurva["D"][0.0] > 6
    assert all(max(k) == 1.0 and k[1.0] > k[0.0] for k in kurva.values())


def test_lokasi_scene_contract_dan_l1(stack):
    d = tunggu_ws("/ws/lokasi/uji-be", lambda d: d["status"]["keputusan"] == "alih" and d["status"]["lapisan"] == "L1",
                  batas=40)
    assert set(d) == {"t", "sensor", "saluran", "gerbang", "kolam", "pompa", "status", "lapis", "perangkat", "demo", "log"}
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
    """Satu lonjakan S1 pada kecepatan tinggi: KP4 ditahan, diolah (kapur, endap, asam), diverifikasi, lalu dilepas."""
    db = Path(__file__).parent / "_uji_siklus.sqlite"
    db.unlink(missing_ok=True)
    env = {"DB_PATH": str(db), "PATH": "/usr/bin"}
    port = PORT + 1
    procs = [jalan(["-m", "uvicorn", "app:app", "--port", str(port)], Path(__file__).parent, env),
             jalan(["-m", "riverguard_sim.node_mqtt", "--lokasi", "uji-olah", "--seed", "4"], env=env)]
    time.sleep(1.5)
    procs.append(jalan(["-m", "riverguard_sim.sim_mqtt", "--skenario", "s1", "--lokasi", "uji-olah", "--kecepatan", "1000",
                        "--durasi", str(9 * 3600), "--l0", "10"], env=env))
    try:
        akhir, kolam, fase = time.time() + 120, [], []
        while time.time() < akhir and ("verifikasi", "lepas") not in zip(fase, fase[1:]):   # lepas sesudah verifikasi
            time.sleep(1)
            log = json.load(urllib.request.urlopen(f"http://localhost:{port}/api/kejadian?limit=500"))
            kolam = [e["detail"] for e in reversed(log) if e["jenis"] == "kolam" and e["lokasi"] == "uji-olah"]
            fase = [e["fase"] for e in kolam]
    finally:
        henti(procs)
        db.unlink(missing_ok=True)
        bersihkan("uji-olah")
    urut = ["menampung", "kapur_10.5", "endap", "asam_8.5", "verifikasi", "lepas"]   # pH S1 < 6: pemicu logam, dua tahap
    # batch air normal (KP4 terisi saat L0 di awal) boleh dibatalkan lonjakan; sesudah lepas boleh menampung lagi
    i = fase.index("kapur_10.5") - 1 if "kapur_10.5" in fase else 0
    assert fase[i:i + len(urut)] == urut, fase
    e = {d["fase"]: d for d in kolam[i:i + len(urut)]}
    assert e["kapur_10.5"]["kapur_g_l"] > 0
    assert e["verifikasi"]["keputusan"] == "tahan" and e["verifikasi"]["uji_lab"]["hasil"] is None   # tahan: lab Fe/Mn
    assert e["lepas"]["keputusan"] == "lepas" and set(e["lepas"]["uji_lab"]["hasil"]) >= {"fe", "mn"}


def post(path, data, ct="application/json"):
    return json.load(urllib.request.urlopen(urllib.request.Request(
        f"http://localhost:{PORT}{path}", data=data, headers={"Content-Type": ct}, method="POST")))


def _png_oranye():
    """Citra kamera sintetis air oranye Fe(OH)₃ (tampilan.ORANYE): `bench.citra_sintetis` (rambu duga + garis air, dapat
    dibaca cv.analisis) lewat venv edge (numpy/OpenCV tidak ada di venv ini). Tanpa venv edge: persegi oranye di atas
    abu-abu (PNG sah, tetapi tanpa rambu duga sehingga L2 menerbitkan kamera = null)."""
    edge_py = Path(__file__).parent.parent / "edge" / ".venv" / "bin" / "python"
    if edge_py.exists():
        return subprocess.run([str(edge_py), "-c", "import sys, cv2; from riverguard_edge.bench import citra_sintetis; "
                               "sys.stdout.buffer.write(cv2.imencode('.png', citra_sintetis(air=(43, 130, 217)))[1].tobytes())"],
                              cwd=edge_py.parents[2], capture_output=True, check=True).stdout
    import struct
    import zlib
    w, h = 320, 240
    rows = []
    for y in range(h):
        r = bytearray([0])
        for x in range(w):
            r += bytes((217, 130, 43) if 0.60 * h <= y < 0.98 * h and 0.30 * w <= x < 0.56 * w else (150, 150, 150))
        rows.append(bytes(r))

    def chunk(k, d):
        return struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))


def test_demo_kontrol_dan_payload_rusak(stack):
    """Kendali demo mengganti skenario simulator; payload rusak/tidak lengkap dari jaringan tidak menjatuhkan backend."""
    lok = "uji-kontrol"
    procs = [jalan(["-m", "riverguard_sim.sim_mqtt", "--kontrol", "--lokasi", lok, "--skenario", "normal",
                    "--kecepatan", "20"]),
             jalan(["-m", "riverguard_sim.node_mqtt", "--lokasi", lok, "--seed", "5"])]
    try:
        tunggu_ws(f"/ws/lokasi/{lok}", lambda d: d["demo"] and d["demo"]["skenario"] == "normal", batas=20)
        assert post(f"/api/demo/{lok}", json.dumps({"skenario": "s4"}).encode())["ok"]
        sys.path.insert(0, str(SIM))
        from riverguard_sim.mqtt_io import klien
        r = klien("uji-rusak", "localhost", 1883)
        r.loop_start()
        time.sleep(0.3)
        for topik, isi in ((f"riverguard/v1/{lok}/kamera/kam-01/citra", b""),
                           (f"riverguard/v1/{lok}/kamera/kam-01/citra", b"bukan citra"),
                           (f"riverguard/v1/{lok}/node/rusak/telemetri", json.dumps({"skema": "telemetri/1", "ts": time.time(),
                                                                                     "seq": 0, "nilai": {"ph": 7.0}})),
                           (f"riverguard/v1/{lok}/kolam/status", json.dumps({"fase": "menampung"}))):   # tanpa ts
            r.publish(topik, isi).wait_for_publish(2)
        r.loop_stop()
        r.disconnect()
        d = tunggu_ws(f"/ws/lokasi/{lok}", lambda d: d["demo"]["skenario"] == "s4" and d["kolam"]["kapasitas_m3"], batas=20)
        assert d["sensor"]["tss_mg_l"] is not None and d["saluran"]["warna"].startswith("#")
        assert post(f"/api/kamera/{lok}", _png_oranye(), "image/png")["ok"]
    finally:
        henti(procs)
        bersihkan(lok)


def test_demo_jeda_tidak_memicu_l0(stack):
    """Simulasi dijeda lebih lama dari batas L0 (node ikut diam): waktu simulasi beku, dan setelah dilanjutkan gerbang
    tidak ditutup L0 karena node dianggap mati."""
    lok = "uji-jeda"
    procs = [jalan(["-m", "riverguard_sim.sim_mqtt", "--kontrol", "--lokasi", lok, "--skenario", "normal",
                    "--kecepatan", "20"]),
             jalan(["-m", "riverguard_sim.node_mqtt", "--lokasi", lok, "--seed", "5"])]
    try:
        tunggu_ws(f"/ws/lokasi/{lok}", lambda d: d["demo"] and d["gerbang"].get("l0") is False and d["sensor"].get("ph"),
                  batas=20)
        with pytest.raises(urllib.error.HTTPError):
            post(f"/api/demo/{lok}", json.dumps({"jeda": "ya"}).encode())
        assert post(f"/api/demo/{lok}", json.dumps({"jeda": True}).encode())["ok"]
        d = tunggu_ws(f"/ws/lokasi/{lok}", lambda d: d["demo"]["jeda"])
        beku, t_beku = d["demo"]["t_sim"], d["t"]
        time.sleep(6)                                      # > batas L0 3 s
        d = tunggu_ws(f"/ws/lokasi/{lok}", lambda d: True)
        assert d["demo"]["jeda"] and d["demo"]["t_sim"] - beku < 2   # sisa pesan yang sudah di jalan saat jeda
        assert post(f"/api/demo/{lok}", json.dumps({"jeda": False}).encode())["ok"]
        d = tunggu_ws(f"/ws/lokasi/{lok}", lambda d: not d["demo"]["jeda"] and d["demo"]["t_sim"] > beku + 2)
        # log mencatat tiap perubahan gerbang: L0 yang aktif sesaat lalu pulih tetap tercatat
        l0 = [e for e in d["log"] if e["jenis"] == "gerbang" and e["detail"]["l0"] and (e["t"] or 0) >= t_beku]
        assert d["gerbang"]["l0"] is False and not l0, l0
    finally:
        henti(procs)
        bersihkan(lok)


EDGE_PY = Path(__file__).parent.parent / "edge" / ".venv" / "bin" / "python"


@pytest.mark.skipif(not EDGE_PY.exists(), reason="venv edge belum dibuat (src/edge)")
def test_demo_l2_kamera_dan_watchdog(stack):
    """L2 memutuskan pada air normal; citra kamera diproses L2 (indeks oranye); edge mati -> watchdog L0."""
    lok = "uji-demo"
    sim = jalan(["-m", "riverguard_sim.sim_mqtt", "--kontrol", "--watchdog-edge", "--lokasi", lok,
                 "--skenario", "normal", "--kecepatan", "20"])
    node = jalan(["-m", "riverguard_sim.node_mqtt", "--lokasi", lok, "--seed", "5"])
    edge = jalan(["-m", "riverguard_edge.node_l2", "--lokasi", lok], Path(__file__).parent.parent / "edge", py=EDGE_PY)
    try:
        tunggu_ws(f"/ws/lokasi/{lok}", lambda d: d["lapis"]["L2"]["target"] == "lepas", batas=40)
        assert post(f"/api/kamera/{lok}", _png_oranye(), "image/png")["ok"]
        d = tunggu_ws(f"/ws/lokasi/{lok}", lambda d: d["lapis"]["L2"]["kamera"], batas=20)
        assert set(d["lapis"]["L2"]["kamera"]) >= {"kekeruhan_indeks", "oranye_indeks", "muka_air_m", "warna_tidak_wajar",
                                                    "umur_s"}
        assert d["perangkat"]["edge"]["online"]
        edge.terminate()
        edge.wait()
        tunggu_ws(f"/ws/lokasi/{lok}", lambda d: d["gerbang"]["l0"], batas=20)   # watchdog edge
    finally:
        henti((sim, node, edge))
        bersihkan(lok, f"riverguard/v1/{lok}/edge/edge-01/status")


def test_kamera_validasi(stack):
    for path, data in (("/api/kamera/a%2Fb", b"\x89PNG\r\n\x1a\n"), ("/api/kamera/ok", b"bukan citra")):
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(urllib.request.Request(f"http://localhost:{PORT}{path}", data=data, method="POST"))
