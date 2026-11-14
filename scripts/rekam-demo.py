"""Rekam keluaran simulator live (WebSocket backend) per skenario -> src/scene3d/public/mock/demo-<id>.json.
Rekaman diputar scene 3D tanpa backend (?mock=demo-s1), sebagai cadangan presentasi offline.

    ./scripts/demo.sh &                                   # stack demo harus berjalan
    src/sim/.venv/bin/python scripts/rekam-demo.py [s7 …]  # ±25 menit (semua); Chrome headless membuka scene agar kamera
                                                          # virtual mengirim citra ke Edge AI (perlu untuk S4)
    REKAM_LOG=docs/hasil/live-2026-11-14 src/sim/.venv/bin/python scripts/rekam-demo.py  # + log MQTT ringkas (ringkas_live.py)
    REKAM_LOG=… REKAM_KEC=1 REKAM_DURASI=720 … rekam-demo.py s4   # kecepatan/durasi lain: hanya log, mock tidak ditimpa
"""
import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from websockets.sync.client import connect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "scene3d" / "public" / "mock"
API = "http://127.0.0.1:8000"
sys.path.insert(0, str(ROOT / "src" / "sim"))
from riverguard_sim.mqtt_io import klien  # noqa: E402
from riverguard_sim.skenario import DEMO  # noqa: E402

RENCANA = {k: v["rekam"] for k, v in DEMO.items() if "rekam" in v}   # id: (kecepatan, durasi s, selang s)


def post(path, body):
    req = urllib.request.Request(API + path, json.dumps(body).encode(), {"Content-Type": "application/json"}, method="POST")
    return json.load(urllib.request.urlopen(req))


def rekam(ws_path, durasi, selang, syarat=lambda d: True):
    frames, akhir, berikut = [], time.time() + durasi, 0.0
    with connect(f"ws://127.0.0.1:8000{ws_path}") as ws:
        while time.time() < akhir:
            d = json.loads(ws.recv(timeout=10))
            if time.time() >= berikut and syarat(d):
                frames.append(d)
                berikut = time.time() + selang
    return frames


def simpan(nama, frames, selang):
    p = OUT / f"demo-{nama}.json"
    p.write_text(json.dumps({"sumber": "rekaman keluaran simulator live (scripts/rekam-demo.py)",
                             "direkam": time.strftime("%Y-%m-%d %H:%M"), "selang_ms": int(selang * 1000),
                             "frames": frames}, separators=(",", ":"), ensure_ascii=False))
    print(f"{p.name}: {len(frames)} frame, {p.stat().st_size / 1024:.0f} KiB")


def ringkas(jenis, p, kb):
    """Satu pesan MQTT -> baris log ringkas (hanya field yang dibaca scripts/ringkas_live.py)."""
    if jenis == "l2/status":
        kam = p.get("kamera")
        p = {"keputusan": p.get("keputusan"), "alasan": p.get("alasan"), "pemicu_logam": p.get("pemicu_logam"),
             "kamera": kam and {x: kam.get(x) for x in ("oranye_indeks", "muka_air_m", "warna_tidak_wajar")}}
    elif jenis == "kolam/status":
        p = {x: p.get(x) for x in ("fase", "pemicu_logam", "uji_lab")}
    else:
        p = {x: p.get(x) for x in ("target", "posisi", "sumber")}
    return {"j": jenis, "p": p, "k": {x: kb.get(x) for x in ("sk", "t", "muka", "fe_oh3_s")}}


def logger(folder):
    """Catat l2/status, kolam/status, gerbang/status (+ kebenaran ringkas tiap ±1 s) lokasi demo ke <folder>/mqtt.jsonl.gz.
    Tiap pesan membawa `k` = kebenaran terakhir (skenario, t, muka benar, Fe(OH)₃ di S) untuk scripts/ringkas_live.py."""
    Path(folder).mkdir(parents=True, exist_ok=True)
    f, kb, lalu = gzip.open(Path(folder) / "mqtt.jsonl.gz", "wt"), {}, [0.0]

    def tulis(d):
        f.write(json.dumps(d, separators=(",", ":"), ensure_ascii=False) + "\n")

    def on_message(_c, _u, m):
        if not m.payload:
            return
        p, w, jenis = json.loads(m.payload), round(time.time(), 2), m.topic.split("/", 3)[3]
        if jenis == "kebenaran":
            tu, ko = p["titik_ukur"], p["kolam"]
            kb.update(sk=p["skenario"], t=round(p["t"], 1), muka=round(ko["muka_air_m"], 3),
                      fe_oh3_s=round(tu["fe_oh3_mg_l"], 2), posisi=round(p["gerbang"]["posisi"], 3),
                      **{x: round(p["total"][x], 2) for x in ("lolos_m3", "luapan_m3")})
            if w - lalu[0] >= 1.0:
                lalu[0] = w
                tulis({"w": w, "j": "kebenaran", **kb})
            return
        tulis({"w": w, **ringkas(jenis, p, kb)})

    c = klien(f"rekam-log-{os.getpid()}", "127.0.0.1", 1883, on_connect=lambda c, *_: c.subscribe(
        [(f"riverguard/v1/demo/{t}/status", 0) for t in ("l2", "kolam", "gerbang")] + [("sim/v1/demo/kebenaran", 0)]))
    c.on_message = on_message
    c.loop_start()
    return c, f


def main():
    log = logger(os.environ["REKAM_LOG"]) if os.environ.get("REKAM_LOG") else None
    profil = tempfile.mkdtemp(prefix="rg-rekam-")
    chrome = subprocess.Popen([os.environ.get("CHROME", "google-chrome"), "--headless=new", "--use-angle=swiftshader",
                               "--enable-unsafe-swiftshader", "--no-first-run", f"--user-data-dir={profil}",
                               "--window-size=1280,800", f"{API}/scene/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(8)
        pilih = sys.argv[1:] or [*RENCANA, "s11"]
        ganti = os.environ.get("REKAM_KEC")
        for sk, (kec, durasi, selang) in ((k, v) for k, v in RENCANA.items() if k in pilih):
            if ganti:
                kec, durasi = float(ganti), float(os.environ.get("REKAM_DURASI", durasi))
            post("/api/demo/demo", {"skenario": sk, "kecepatan": kec})
            time.sleep(1.5)
            frames = rekam("/ws/lokasi/demo", durasi, selang, lambda d, sk=sk: (d.get("demo") or {}).get("skenario") == sk)
            if not ganti:
                simpan(sk, frames, selang)
        if "s11" in pilih:
            simpan("s11", rekam("/ws/s11", 20, 1.0, lambda d: bool(d.get("s11"))), 1.0)
        post("/api/demo/demo", {"skenario": "normal", "kecepatan": 20})
    finally:
        if log:
            log[0].loop_stop()
            log[1].close()
        chrome.terminate()
        chrome.wait()
        time.sleep(1)
        shutil.rmtree(profil, ignore_errors=True)


if __name__ == "__main__":
    main()
