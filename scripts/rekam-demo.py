"""Rekam keluaran simulator live (WebSocket backend) per skenario -> src/scene3d/public/mock/demo-<id>.json.
Rekaman diputar scene 3D tanpa backend (?mock=demo-s1), sebagai cadangan presentasi offline.

    ./scripts/demo.sh &                                   # stack demo harus berjalan
    src/sim/.venv/bin/python scripts/rekam-demo.py [s7 …]  # ±15 menit (semua); Chrome headless membuka scene agar kamera
                                                          # virtual mengirim citra ke Edge AI (perlu untuk S4)
"""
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


def main():
    profil = tempfile.mkdtemp(prefix="rg-rekam-")
    chrome = subprocess.Popen([os.environ.get("CHROME", "google-chrome"), "--headless=new", "--use-angle=swiftshader",
                               "--enable-unsafe-swiftshader", "--no-first-run", f"--user-data-dir={profil}",
                               "--window-size=1280,800", f"{API}/scene/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(8)
        pilih = sys.argv[1:] or [*RENCANA, "s11"]
        for sk, (kec, durasi, selang) in ((k, v) for k, v in RENCANA.items() if k in pilih):
            post("/api/demo/demo", {"skenario": sk, "kecepatan": kec})
            time.sleep(1.5)
            simpan(sk, rekam("/ws/lokasi/demo", durasi, selang, lambda d, sk=sk: (d.get("demo") or {}).get("skenario") == sk), selang)
        if "s11" in pilih:
            simpan("s11", rekam("/ws/s11", 20, 1.0, lambda d: bool(d.get("s11"))), 1.0)
        post("/api/demo/demo", {"skenario": "normal", "kecepatan": 20})
    finally:
        chrome.terminate()
        chrome.wait()
        time.sleep(1)
        shutil.rmtree(profil, ignore_errors=True)


if __name__ == "__main__":
    main()
