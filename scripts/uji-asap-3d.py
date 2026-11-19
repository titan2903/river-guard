"""Uji asap scene 3D: tiap halaman dimuat di Chrome headless lalu diperiksa tidak ada galat, scene tergambar, model termuat,
dan label HTML muncul. Menangkap kegagalan yang tidak terlihat dari build (mis. halaman kosong karena galat runtime).

    (cd src/scene3d && npm run build && npx vite preview --port 4173) &   # atau ./scripts/demo.sh (BASE=http://127.0.0.1:8000/scene/)
    src/sim/.venv/bin/python scripts/uji-asap-3d.py [BASE]                # default http://127.0.0.1:4173/

Keluar dengan kode 1 bila ada halaman yang gagal. Memakai SwiftShader (tanpa GPU): yang diuji kebenaran, bukan FPS
(FPS: scripts/ukur-fps.py).
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

from websockets.sync.client import connect

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:4173/"
PORT = 9335
HALAMAN = ["?mock=demo-s1", "?mock=demo-s1&gaya=standar", "?demo=s11&mock=demo-s11", "?mock=demo-s8&presentasi", "?demo=s11&mock=demo-s11&presentasi"]
TUNGGU_S = 12
# label drei <Html>: div ber-transform translate3d berisi teks; status = <span role="status"> di header (kosong = model termuat)
PERIKSA = """(() => ({
  tergambar: (window.__info?.calls ?? 0) > 0,
  fps: window.__fps ?? 0,
  label: [...document.querySelectorAll('div')].filter((d) => d.style.transform.startsWith('translate3d') && d.innerText.trim()).length,
  status: document.querySelector('[role=status]')?.innerText ?? null,
}))()"""


def uji(cdp, ws, url):
    galat = []
    cdp("Page.navigate", url=url)
    akhir = time.time() + TUNGGU_S
    while time.time() < akhir:   # kumpulkan galat konsol dan exception selama halaman berjalan
        try:
            m = json.loads(ws.recv(timeout=0.5))
        except TimeoutError:
            continue
        if m.get("method") == "Runtime.exceptionThrown":
            d = m["params"]["exceptionDetails"]
            galat.append(d.get("exception", {}).get("description", d.get("text", "?")).splitlines()[0])
        elif m.get("method") == "Runtime.consoleAPICalled" and m["params"]["type"] == "error":
            galat.append(" ".join(str(a.get("value", a.get("description", ""))) for a in m["params"]["args"])[:200])
    r = cdp("Runtime.evaluate", expression=PERIKSA, returnByValue=True)["result"]["value"]
    if not r["tergambar"]:
        galat.append("scene tidak tergambar (renderer.info.calls = 0)")
    if r["status"] is None:
        galat.append("header tidak ada (halaman tidak termuat)")
    elif r["status"]:
        galat.append(f"status model: {r['status']}")
    if r["label"] == 0:
        galat.append("tidak ada label HTML")
    return r, galat


def main():
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    profil = tempfile.mkdtemp()
    proc = subprocess.Popen([chrome, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                             "--window-size=1280,800", f"--remote-debugging-port={PORT}", "--no-first-run",
                             f"--user-data-dir={profil}", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    gagal = 0
    try:
        for _ in range(40):
            try:
                tab = next(t for t in json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json")) if t["type"] == "page")
                break
            except Exception:
                time.sleep(0.25)
        with connect(tab["webSocketDebuggerUrl"], max_size=None) as ws:
            n = iter(range(1, 10**6))

            def cdp(metode, **p):
                i = next(n)
                ws.send(json.dumps({"id": i, "method": metode, "params": p}))
                while True:
                    m = json.loads(ws.recv(timeout=60))
                    if m.get("id") == i:
                        return m.get("result", {})

            cdp("Runtime.enable")
            cdp("Page.enable")
            for h in HALAMAN:
                r, galat = uji(cdp, ws, BASE + h)
                gagal += bool(galat)
                print(f"{'GAGAL' if galat else 'OK   '} {h}  label={r['label']} fps={r['fps']}")
                for g in galat:
                    print(f"      - {g}")
    finally:
        proc.terminate()
        proc.wait()
        shutil.rmtree(profil, ignore_errors=True)
    sys.exit(1 if gagal else 0)


if __name__ == "__main__":
    main()
