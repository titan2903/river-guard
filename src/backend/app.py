"""Backend RIVER-GUARD (proposal §4.10): MQTT -> state + log kejadian (SQLite) -> WebSocket & dashboard.

    uvicorn app:app --port 8000          # dari src/backend; env MQTT_HOST, MQTT_PORT, DB_PATH

Backend hanya memakai topic perangkat (riverguard/v1/...). Topic simulator sim/v1/.../kebenaran dipakai
HANYA untuk warna tampilan scene 3D, bukan untuk angka atau keputusan yang ditampilkan.
"""
import asyncio
import copy
import json
import os
import sqlite3
import threading
import time
from pathlib import Path

import paho.mqtt.client as mqtt
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

HERE = Path(__file__).parent
DB = sqlite3.connect(os.environ.get("DB_PATH", HERE / "kejadian.sqlite"), check_same_thread=False)
DB.execute("CREATE TABLE IF NOT EXISTS kejadian (ts REAL, lokasi TEXT, jenis TEXT, detail TEXT)")
LOCK = threading.Lock()
STATE: dict = {}   # lokasi -> {telemetri, node, gerbang, tangki, perintah, jartest, tampilan, t0}


def catat(ts, lokasi, jenis, detail):
    with LOCK:
        DB.execute("INSERT INTO kejadian VALUES (?,?,?,?)", (ts, lokasi, jenis, json.dumps(detail, ensure_ascii=False)))
        DB.commit()


def on_message(_c, _u, msg):
    parts = msg.topic.split("/")       # riverguard/v1/{lokasi}/...  atau  sim/v1/{lokasi}/kebenaran
    lokasi, jenis = parts[2], "/".join(parts[3:])
    if not msg.payload:
        return  # retained dihapus
    try:
        p = json.loads(msg.payload)
    except ValueError:
        return  # payload rusak dari jaringan: abaikan
    if not isinstance(p, dict):
        return
    with LOCK:
        s = STATE.setdefault(lokasi, {})
        lama = copy.deepcopy(s)
        if parts[0] == "sim":
            s["tampilan"] = p.get("tampilan")
        elif jenis.endswith("/telemetri"):
            s["telemetri"] = p
            s.setdefault("t0", p["ts"])
        elif jenis.endswith("/status") and jenis.startswith("node/"):
            s["node"] = {"id": parts[4], **p}
        elif jenis == "gerbang/status":
            s["gerbang"] = p
        elif jenis == "gerbang/perintah":
            s["perintah"] = p
        elif jenis == "tangki/status":
            s["tangki"] = p
        elif jenis == "jartest/hasil":
            s["jartest"] = p
    # log transisi, bukan tiap pesan
    if jenis.startswith("node/") and jenis.endswith("/status") and lama.get("node", {}).get("online") != p.get("online"):
        catat(time.time(), lokasi, "node", {"node": parts[4], "online": p.get("online")})
    if jenis == "gerbang/status":
        g0 = lama.get("gerbang", {})
        if (g0.get("target"), g0.get("l0")) != (p.get("target"), p.get("l0")):
            catat(p["ts"], lokasi, "gerbang", {k: p.get(k) for k in ("target", "sumber", "l0")})
    if jenis == "tangki/status":
        t0 = lama.get("tangki", {})
        if t0.get("fase") != p.get("fase"):
            catat(p["ts"], lokasi, "tangki", {k: p.get(k) for k in ("fase", "isi_m3", "keputusan", "dosis_al_mg_l", "uji_lab")})
        if p.get("alarm") and not t0.get("alarm"):
            catat(p["ts"], lokasi, "alarm", {"pesan": "tangki > 80%: minta pabrik kurangi debit", "isi_m3": p.get("isi_m3")})
    if jenis == "gerbang/perintah" and lama.get("perintah", {}).get("target") != p.get("target"):
        catat(p["ts"], lokasi, "perintah", {k: p.get(k) for k in ("target", "sumber", "alasan")})


def mulai_mqtt():
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"backend-{os.getpid()}")
    c.on_connect = lambda c, *_: c.subscribe([("riverguard/v1/#", 0), ("sim/v1/+/kebenaran", 0)])
    c.on_message = on_message
    c.connect_async(os.environ.get("MQTT_HOST", "localhost"), int(os.environ.get("MQTT_PORT", 1883)))
    c.loop_start()
    return c


app = FastAPI(title="RIVER-GUARD backend")
MQTT = mulai_mqtt()


def snapshot():
    with LOCK:
        return copy.deepcopy(STATE)


def ke_scene(s):
    """State satu lokasi -> kontrak scene 3D (src/scene3d/README.md)."""
    tel, g, tk, tamp = s.get("telemetri"), s.get("gerbang", {}), s.get("tangki", {}), s.get("tampilan") or {}
    if not tel:
        return None
    n = tel["nilai"]
    return {
        "t": round(tel["ts"] - s["t0"], 1),
        "sensor": {"ph": n.get("ph"), "turbiditas_ntu": n.get("turbiditas_ntu"), "warna_ptco": n.get("warna_ptco")},
        "saluran": {"warna": tamp.get("saluran") or "#8f8a6a", "busa": 0},          # busa: kamera/CV belum ada
        "gerbang": {"posisi": g.get("posisi", 1.0)},
        "tangki": {"level": tk["isi_m3"] / tk["kapasitas_m3"] if tk else 0, "warna": tamp.get("tangki") or "#8f8a6a",
                   "flok": 1 if tk.get("fase") in ("koagulasi", "endap") else 0},      # flok = representasi fase
        "pompa": {"netralisasi": tk.get("fase") == "netralisasi", "pac": tk.get("fase") == "koagulasi"},
        "status": {"lapisan": "L0" if g.get("l0") else g.get("sumber", "-"), "keputusan": g.get("target", "-")},
    }


def ke_s11(st):
    out = []
    for lok in ("s11-a", "s11-b", "s11-c"):
        s = st.get(lok, {})
        sc = ke_scene(s)
        if sc is None:
            return None
        g, p, j = s.get("gerbang", {}), s.get("perintah", {}), s.get("jartest", {})
        alasan = "L0: heartbeat node putus" if g.get("l0") else p.get("alasan") or "menunggu L1"
        out.append({"id": lok[-1].upper(), "nama": j.get("sampel", lok), "warna": sc["saluran"]["warna"], "busa": 0,
                    "sensor": sc["sensor"], "keputusan": "tahan" if g.get("target") == "alih" else "lepas",
                    "alasan": alasan, "titrasi": j.get("kurva", [])})
    return {"t": out and ke_scene(st["s11-a"])["t"], "s11": out,
            "catatan": "Data live simulator. Komposisi air = asumsi; jar-test virtual tanpa galat sampel."}


async def siarkan(ws: WebSocket, buat):
    await ws.accept()
    try:
        while True:
            data = buat(snapshot())
            if data:
                await ws.send_text(json.dumps(data))
            await asyncio.sleep(0.2)
    except WebSocketDisconnect:
        pass


@app.websocket("/ws/lokasi/{lokasi}")
async def ws_lokasi(ws: WebSocket, lokasi: str):
    await siarkan(ws, lambda st: ke_scene(st.get(lokasi, {})))


@app.websocket("/ws/s11")
async def ws_s11(ws: WebSocket):
    await siarkan(ws, ke_s11)


@app.get("/api/status")
def api_status():
    st = snapshot()
    for s in st.values():
        s.pop("tampilan", None)   # dashboard tidak menerima data simulator
    return st


@app.get("/api/kejadian")
def api_kejadian(limit: int = 50):
    limit = max(1, min(limit, 500))
    with LOCK:
        rows = DB.execute("SELECT ts, lokasi, jenis, detail FROM kejadian ORDER BY rowid DESC LIMIT ?", (limit,)).fetchall()
    return [{"ts": ts, "lokasi": l, "jenis": j, "detail": json.loads(d)} for ts, l, j, d in rows]


@app.get("/")
def dashboard():
    return FileResponse(HERE / "dashboard.html")
