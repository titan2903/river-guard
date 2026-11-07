"""Time-to-detect kamera L2 pada demo live (§6.2 baris Deteksi), skenario S4 (busa) pada kecepatan 1× (jam nyata).

    ./scripts/demo.sh &                                         # stack demo harus berjalan
    src/sim/.venv/bin/python scripts/ukur-kamera.py [n=5]       # ±2,5 menit per ulangan

Membuka scene di Chrome headless (GPU) agar kamera virtual mengirim citra tiap 1 s, lalu tiap ulangan memulai S4 dan
mencatat jam dinding saat: busa muncul di titik ukur (topic simulator, acuan), CV L2 pertama kali melaporkan busa,
dan perintah gerbang L2 "alih". Jalur yang diukur: render + kirim citra (browser) -> backend -> MQTT -> edge CV ->
keputusan L2 (dievaluasi pada telemetri berikutnya, tiap 1,25 s) -> perintah gerbang.
"""
import json
import os
import shutil
import statistics as st
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

import paho.mqtt.client as mqtt

API, LOK = "http://127.0.0.1:8000", "demo"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5


def main():
    profil = tempfile.mkdtemp(prefix="rg-kam-")
    chrome = subprocess.Popen([os.environ.get("CHROME", "google-chrome"), "--headless=new", "--use-angle=gl", "--enable-gpu",
                               "--ignore-gpu-blocklist", "--no-first-run", f"--user-data-dir={profil}",
                               "--window-size=1600,900", f"{API}/scene/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    waktu, kunci = {}, threading.Lock()

    def on_message(_c, _u, m):
        try:
            p = json.loads(m.payload)
        except ValueError:
            return
        now = time.time()
        with kunci:
            if m.topic.endswith("/kebenaran") and p.get("skenario") == "s4" and (p.get("tampilan") or {}).get("busa", 0) > 0.2:
                waktu.setdefault("busa", now)
            elif m.topic.endswith("/l2/status") and ((p.get("kamera") or {}).get("ada_busa")) and "busa" in waktu:
                waktu.setdefault("cv", now)
            elif m.topic.endswith("/gerbang/perintah") and p.get("sumber") == "L2" and p.get("target") == "alih" \
                    and "busa" in p.get("alasan", "") and "busa" in waktu:
                waktu.setdefault("l2", now)

    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="ukur-kamera")
    c.on_message = on_message
    c.connect("127.0.0.1", 1883)
    c.subscribe([(f"sim/v1/{LOK}/kebenaran", 0), (f"riverguard/v1/{LOK}/l2/status", 0),
                 (f"riverguard/v1/{LOK}/gerbang/perintah", 1)])
    c.loop_start()
    hasil = []
    try:
        time.sleep(10)                            # scene + kamera virtual siap
        for i in range(N):
            with kunci:
                waktu.clear()
            req = urllib.request.Request(f"{API}/api/demo/{LOK}", json.dumps({"skenario": "s4", "kecepatan": 1}).encode(),
                                         {"Content-Type": "application/json"}, method="POST")
            urllib.request.urlopen(req).read()
            batas = time.time() + 200
            while time.time() < batas and "l2" not in waktu:
                time.sleep(0.2)
            with kunci:
                w = dict(waktu)
            if "busa" not in w or "cv" not in w:
                raise SystemExit(f"ulangan {i}: tidak terdeteksi ({w}); tab scene/kamera berjalan?")
            r = {"cv_s": round(w["cv"] - w["busa"], 2), "perintah_l2_s": round(w.get("l2", float("nan")) - w["busa"], 2)}
            hasil.append(r)
            print(f"ulangan {i + 1}/{N}: {r}", flush=True)
        med = lambda k: round(st.median(h[k] for h in hasil), 2)
        print(json.dumps({"n": N, "kecepatan": 1, "cv_median_s": med("cv_s"), "cv_maks_s": max(h["cv_s"] for h in hasil),
                          "perintah_l2_median_s": med("perintah_l2_s"),
                          "perintah_l2_maks_s": max(h["perintah_l2_s"] for h in hasil)}))
    finally:
        urllib.request.urlopen(urllib.request.Request(f"{API}/api/demo/{LOK}", json.dumps(
            {"skenario": "normal", "kecepatan": 20}).encode(), {"Content-Type": "application/json"}, method="POST")).read()
        c.loop_stop()
        chrome.terminate()
        chrome.wait()
        time.sleep(1)
        shutil.rmtree(profil, ignore_errors=True)


if __name__ == "__main__":
    main()
