"""Ukur FPS scene 3D (metrik §6.2: ≥ 30 FPS pada laptop uji) dengan Chrome headless + GPU, lewat DevTools Protocol.

    ./scripts/demo.sh &                                               # backend harus menyajikan /scene/
    src/sim/.venv/bin/python scripts/ukur-fps.py [URL] [lebar tinggi]  # default http://127.0.0.1:8000/scene/ 1920 1080

Melaporkan renderer WebGL (GPU yang benar-benar dipakai), median dan minimum FPS selama 30 detik setelah 10 detik
pemanasan. FPS dibaca dari window.__fps (penghitung di main.jsx); draw call, segitiga, geometri, tekstur, dan program
shader satu frame dari window.__info (renderer.info, pedoman threejs-performance). Chrome membatasi frame ke 60 per detik (seperti
layar 60 Hz). TANPA_BATAS=1 menambah --disable-frame-rate-limit untuk mengukur kapasitas render. Renderer dicetak
agar jelas GPU mana yang terukur (SwiftShader = tanpa GPU, tidak mewakili laptop).
"""
import json
import os
import shutil
import statistics as st
import subprocess
import sys
import tempfile
import time
import urllib.request

from websockets.sync.client import connect

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/scene/"
W, H = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ("1920", "1080")
PORT = 9333
RENDERER = """(() => { const g = document.createElement('canvas').getContext('webgl2');
  const e = g && g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : '?' })()"""


def main():
    profil = tempfile.mkdtemp(prefix="rg-fps-")
    chrome = subprocess.Popen([os.environ.get("CHROME", "google-chrome"), "--headless=new", "--use-angle=gl", "--enable-gpu",
                               "--ignore-gpu-blocklist", f"--window-size={W},{H}",
                               *(["--disable-frame-rate-limit"] if os.environ.get("TANPA_BATAS") else []),
                               f"--remote-debugging-port={PORT}", "--no-first-run", f"--user-data-dir={profil}", "about:blank"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        tab = None
        for _ in range(40):
            try:
                tab = next(t for t in json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json")) if t["type"] == "page")
                break
            except (OSError, StopIteration):
                time.sleep(0.25)
        if tab is None:
            raise SystemExit(f"Chrome DevTools tidak menjawab di port {PORT} (Chrome terpasang? env CHROME)")
        with connect(tab["webSocketDebuggerUrl"], max_size=None) as ws:
            n = iter(range(1, 10**6))

            def cdp(method, **params):
                i = next(n)
                ws.send(json.dumps({"id": i, "method": method, "params": params}))
                while True:
                    m = json.loads(ws.recv(timeout=30))
                    if m.get("id") == i:
                        return m.get("result", {})

            cdp("Page.navigate", url=URL)
            time.sleep(10)
            nilai = lambda expr: cdp("Runtime.evaluate", expression=expr, returnByValue=True)["result"].get("value")
            renderer = nilai(RENDERER)
            fps = []
            for _ in range(30):
                time.sleep(1)
                v = nilai("window.__fps")
                if v:
                    fps.append(v)
            info = nilai("window.__info")
        print(json.dumps({"url": URL, "ukuran": f"{W}×{H}", "renderer": renderer, "n": len(fps),
                          "fps_median": st.median(fps) if fps else None, "fps_min": min(fps) if fps else None, "info": info}, ensure_ascii=False))
    finally:
        chrome.terminate()
        chrome.wait()
        time.sleep(1)                                  # proses anak Chrome masih menulis profil sesaat
        shutil.rmtree(profil, ignore_errors=True)


if __name__ == "__main__":
    main()
