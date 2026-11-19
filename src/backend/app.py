"""Backend RIVER-GUARD (proposal §4.10): MQTT -> state + log kejadian (SQLite) -> WebSocket & dashboard.

    uvicorn app:app --port 8000          # dari src/backend; env MQTT_HOST, MQTT_PORT, DB_PATH

Backend hanya memakai topic perangkat (riverguard/v1/...) untuk angka dan keputusan perangkat. Topic simulator
sim/v1/.../kebenaran dipakai HANYA untuk tampilan scene 3D (warna air), nama/kecepatan skenario demo, dan
"metrik simulator" (volume lolos, luapan, lumpur) yang di scene diberi label terpisah sebagai nilai sebenarnya simulator. Kendali demo (POST /api/demo) menerbitkan sim/v1/{lokasi}/kontrol. Kamera virtual (scene 3D di
browser) mengirim citra ke POST /api/kamera/{lokasi}; backend meneruskannya ke topic kamera perangkat
(perangkat fisik akan menerbitkan langsung ke topic yang sama).
"""
import asyncio
import copy
import json
import os
import re
import sqlite3
import threading
import time
from pathlib import Path

import paho.mqtt.client as mqtt
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

HERE = Path(__file__).parent
DB = sqlite3.connect(os.environ.get("DB_PATH", HERE / "kejadian.sqlite"), check_same_thread=False)
DB.execute("CREATE TABLE IF NOT EXISTS kejadian (ts REAL, lokasi TEXT, jenis TEXT, detail TEXT)")
LOCK = threading.Lock()
STATE: dict = {}   # lokasi -> {telemetri, node, edge, gerbang, kolam, perintah{sumber}, jartest, l2, tampilan, demo, t0}
NAMA = re.compile(r"^[a-z0-9-]{1,32}$")   # lokasi / skenario: tidak boleh memuat / + # (topic MQTT)
MAKS_CITRA = 2_000_000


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
    ts = p["ts"] if isinstance(p.get("ts"), (int, float)) else time.time()   # payload tanpa ts: pakai jam backend
    with LOCK:
        s = STATE.setdefault(lokasi, {})
        lama = copy.deepcopy(s)
        if parts[0] == "sim":
            s["tampilan"] = p.get("tampilan")
            tot = p.get("total") or {}   # metrik simulator (kebenaran), ditampilkan terpisah dari data perangkat
            s["demo"] = {"skenario": p.get("skenario"), "kecepatan": p.get("kecepatan"), "t_sim": p.get("t"),
                         **{k: tot.get(k) for k in ("lolos_m3", "luapan_m3", "lumpur_kg")}}
        elif jenis.endswith("/telemetri"):
            s["telemetri"] = {**p, "ts": ts, "diterima": time.time()}
            if s.get("t0") is None:
                s["t0"] = ts
        elif jenis.endswith("/status") and jenis.startswith("node/"):
            s["node"] = {"id": parts[4], **p}
        elif jenis.endswith("/status") and jenis.startswith("edge/"):
            s["edge"] = {"id": parts[4], **p, "diterima": time.time()}
        elif jenis == "gerbang/status":
            s["gerbang"] = p
        elif jenis == "gerbang/perintah":
            s.setdefault("perintah", {})[str(p.get("sumber"))] = p
        elif jenis == "l2/status":
            s["l2"] = p
        elif jenis == "kolam/status":
            s["kolam"] = p
        elif jenis == "jartest/hasil":
            s["jartest"] = p
    # log transisi, bukan tiap pesan
    for kind in ("node", "edge"):
        if jenis.startswith(f"{kind}/") and jenis.endswith("/status") and lama.get(kind, {}).get("online") != p.get("online"):
            catat(time.time(), lokasi, kind, {kind: parts[4], "online": p.get("online")})
    if jenis == "l2/status":
        l2_lama = lama.get("l2", {})
        if (l2_lama.get("keputusan"), l2_lama.get("sensor_ph"), l2_lama.get("alarm")) != (p.get("keputusan"), p.get("sensor_ph"), p.get("alarm")):
            catat(ts, lokasi, "l2", {k: p.get(k) for k in ("keputusan", "alasan", "sensor_ph", "alarm")})
    if jenis == "gerbang/status":
        g0 = lama.get("gerbang", {})
        if (g0.get("target"), g0.get("l0")) != (p.get("target"), p.get("l0")):
            catat(ts, lokasi, "gerbang", {k: p.get(k) for k in ("target", "sumber", "l0")})
    if jenis == "kolam/status":
        k0 = lama.get("kolam", {})
        if k0.get("fase") != p.get("fase"):
            catat(ts, lokasi, "kolam", {k: p.get(k) for k in ("fase", "isi_m3", "keputusan", "kapur_g_l", "uji_lab")})
        if p.get("alarm") and not k0.get("alarm"):
            catat(ts, lokasi, "alarm", {"pesan": "KP4 ≥ 80%: kurangi aliran masuk", "isi_m3": p.get("isi_m3")})
        if p.get("alarm_operator") and not k0.get("alarm_operator"):
            catat(ts, lokasi, "alarm", {"pesan": "verifikasi gagal dua siklus: batch dipompa kembali ke KP1, periksa "
                                                 "operator", "isi_m3": p.get("isi_m3")})
    if jenis == "gerbang/perintah" and lama.get("perintah", {}).get(str(p.get("sumber")), {}).get("target") != p.get("target"):
        catat(ts, lokasi, "perintah", {k: p.get(k) for k in ("target", "sumber", "alasan")})


def mulai_mqtt():
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"backend-{os.getpid()}")
    c.on_connect = lambda c, *_: c.subscribe([("riverguard/v1/#", 0), ("sim/v1/+/kebenaran", 0)])   # citra biner: json gagal -> diabaikan
    c.on_message = on_message
    c.suppress_exceptions = True   # galat tak terduga di callback dicatat, thread MQTT backend tetap hidup
    c.enable_logger()
    c.connect_async(os.environ.get("MQTT_HOST", "localhost"), int(os.environ.get("MQTT_PORT", 1883)))
    c.loop_start()
    return c


app = FastAPI(title="RIVER-GUARD backend")
# scene 3D: bundle JS 1,2 MB dan rekaman mock JSON 0,2–1 MB (demo-s1: 830 KB → 22 KB gzip); WebSocket tidak terpengaruh
app.add_middleware(GZipMiddleware, minimum_size=1000)
MQTT = mulai_mqtt()


def snapshot():
    with LOCK:
        return copy.deepcopy(STATE)


JAM_SIM = {"gerbang", "kolam", "alarm", "perintah", "l2"}   # ts = jam simulasi perangkat; jenis lain = jam dinding


def _log(lokasi, t0, n=10):
    """Kejadian sejak skenario demo terakhir dimulai; `t` = detik simulasi sejak awal skenario (bila jam simulasi)."""
    with LOCK:
        rows = DB.execute("""SELECT ts, jenis, detail FROM kejadian WHERE lokasi = ? AND rowid >= COALESCE(
                               (SELECT MAX(rowid) FROM kejadian WHERE lokasi = ? AND jenis = 'demo'), 0)
                             ORDER BY rowid DESC LIMIT ?""", (lokasi, lokasi, n)).fetchall()
    return [{"ts": ts, "t": round(ts - t0) if j in JAM_SIM and t0 is not None else None, "jenis": j,
             "detail": json.loads(d)} for ts, j, d in rows]


def _angka(x):
    return isinstance(x, (int, float))


def _umur(x, now):
    return round(now - x["diterima"], 1) if x and "diterima" in x else None


AIR = "#3a7d6e"   # warna air jernih (tampilan.JERNIH di src/sim) sebelum simulator mengirim tampilan
KOLAM = ("isi_m3", "kapasitas_m3", "muka_air_m", "fase", "sisa_fase_s", "alarm", "alarm_operator", "keputusan", "kapur_g_l", "flokulan_mg_l",
         "uji_lab", "lab_terakhir", "pemicu_logam")


def ke_scene(s, lokasi=None):
    """State satu lokasi -> kontrak scene 3D (spek §5.10; src/scene3d/README.md)."""
    tel, g, k, tamp = s.get("telemetri"), s.get("gerbang", {}), s.get("kolam") or {}, s.get("tampilan") or {}
    if not tel or s.get("t0") is None:
        return None
    n = tel["nilai"] if isinstance(tel.get("nilai"), dict) else {}
    l2, perintah, now = s.get("l2") or {}, s.get("perintah", {}), time.time()
    isi, kap, fase = k.get("isi_m3"), k.get("kapasitas_m3"), str(k.get("fase") or "")
    return {
        "t": round(tel["ts"] - s["t0"], 1),
        "sensor": {x: n.get(x) for x in ("ph", "turbiditas_ntu", "tss_mg_l", "konduktivitas_us_cm", "debit_m3_hari",
                                          "muka_air_m")},
        # tss = TSS benar air yang tampak (kebenaran.tampilan, hanya opasitas scene); None -> scene memakai sensor.tss_mg_l
        "saluran": {"warna": tamp.get("saluran") or AIR, "tss": tamp.get("tss_saluran")},
        "gerbang": {"posisi": g.get("posisi", 1.0), "target": g.get("target"), "sumber": g.get("sumber"), "l0": g.get("l0")},
        "kolam": {"level": isi / kap if _angka(isi) and _angka(kap) and kap > 0 else 0, "warna": tamp.get("kolam") or AIR,
                  "tss": tamp.get("tss_kolam"), **{x: k.get(x) for x in KOLAM}},
        # pompa = representasi tahap olah KP4: kapur_*/asam_* dibubuhkan ke batch KP4 lewat loop resirkulasi, flokulan
        # di awal endap (bila dosis jar-test > 0), resirkulasi juga memompa batch gagal kembali ke KP1
        "pompa": {"kapur": fase.startswith("kapur"), "flokulan": fase == "endap" and bool(k.get("flokulan_mg_l")),
                  "resirkulasi": fase.startswith(("kapur", "asam")) or fase == "kembali", "asam": fase.startswith("asam")},
        "status": {"lapisan": "L0" if g.get("l0") else g.get("sumber", "-"), "keputusan": g.get("target", "-")},
        "lapis": {
            "L0": {"aktif": bool(g.get("l0"))},
            "L1": {x: perintah.get("L1", {}).get(x) for x in ("target", "alasan")},
            "L2": {"target": l2.get("keputusan"), **{x: l2.get(x) for x in ("alasan", "sensor_ph", "t90_ph_s", "alarm",
                                                                          "anomali", "kamera", "latensi_ms")}},
        },
        "perangkat": {"node": {"online": (s.get("node") or {}).get("online"), "umur_telemetri_s": _umur(s.get("telemetri"), now)},
                      "edge": {"online": (s.get("edge") or {}).get("online"), "umur_s": _umur(s.get("edge"), now)}},
        "demo": s.get("demo") and {**s["demo"], "jeda": s.get("jeda", False)},
        "log": _log(lokasi, s.get("t0")) if lokasi else [],
    }


def ke_s11(st):
    out = []
    for lok in ("s11-a", "s11-b", "s11-c", "s11-d"):
        s = st.get(lok, {})
        sc = ke_scene(s)
        if sc is None:
            return None
        g, p, j = s.get("gerbang", {}), s.get("perintah", {}), s.get("jartest", {})
        alasan = "L0: heartbeat node putus" if g.get("l0") else "; ".join(
            x["alasan"] for x in p.values() if x.get("target") == "alih" and x.get("alasan")) or (
            p.get("L1", {}).get("alasan") or "menunggu L1")
        out.append({"id": lok[-1].upper(), "nama": j.get("sampel", lok), "warna": sc["saluran"]["warna"], "sensor": sc["sensor"],
                    "keputusan": "tahan" if g.get("target") == "alih" else "lepas", "sumber": g.get("sumber"),
                    "alasan": alasan, "keterangan": j.get("keterangan"), "titrasi": j.get("kurva", [])})   # [[Ca(OH)₂ g/L, pH], …] dari simulator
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
    await siarkan(ws, lambda st: ke_scene(st.get(lokasi, {}), lokasi))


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
    return [{"ts": ts, "lokasi": lok, "jenis": j, "detail": json.loads(d)} for ts, lok, j, d in rows]


@app.post("/api/demo/{lokasi}")
def api_demo(lokasi: str, body: dict):
    """Ganti skenario demo (skenario.DEMO di src/sim), kecepatan, dan/atau jeda simulasi. Hanya untuk simulator."""
    sk, kec, jd = body.get("skenario"), body.get("kecepatan"), body.get("jeda")
    if not NAMA.match(lokasi) or (sk is not None and not (isinstance(sk, str) and NAMA.match(sk))):
        raise HTTPException(400, "nama lokasi/skenario tidak valid")
    # rentang sama dengan sim_mqtt: divalidasi di kedua batas kepercayaan (HTTP di sini, MQTT di simulator)
    if kec is not None and not (isinstance(kec, (int, float)) and 0.1 <= kec <= 120):
        raise HTTPException(400, "kecepatan 0,1–120")
    if jd is not None and not isinstance(jd, bool):
        raise HTTPException(400, "jeda harus true/false")
    MQTT.publish(f"sim/v1/{lokasi}/kontrol", json.dumps({"skema": "kontrol/1", "ts": time.time(), "skenario": sk,
                                                       "kecepatan": kec, "jeda": jd}), qos=1)
    if jd is not None or sk:
        with LOCK:   # di luar "demo": pesan kebenaran yang masih di jalan tidak menimpanya; ganti skenario = lanjut
            STATE.setdefault(lokasi, {})["jeda"] = bool(jd) and not sk
    if sk:
        with LOCK:
            s = STATE.setdefault(lokasi, {})
            for k in ("telemetri", "perintah", "l2", "t0"):    # state lama tidak berlaku untuk skenario baru
                s.pop(k, None)
        catat(time.time(), lokasi, "demo", {"skenario": sk, "kecepatan": kec})
    elif jd is not None:
        catat(time.time(), lokasi, "demo", {"jeda": jd})
    return {"ok": True}


@app.post("/api/kamera/{lokasi}")
async def api_kamera(lokasi: str, request: Request):
    """Citra kamera virtual (PNG/JPEG) dari scene 3D -> topic kamera perangkat (riverguard/v1/{lokasi}/kamera/...)."""
    if not NAMA.match(lokasi):
        raise HTTPException(400, "nama lokasi tidak valid")
    if int(request.headers.get("content-length") or 0) > MAKS_CITRA:
        raise HTTPException(413, "citra terlalu besar")
    data = await request.body()
    if not data or len(data) > MAKS_CITRA:
        raise HTTPException(413, "citra kosong/terlalu besar")
    if not (data.startswith(b"\x89PNG\r\n\x1a\n") or data.startswith(b"\xff\xd8\xff")):
        raise HTTPException(415, "hanya PNG/JPEG")
    MQTT.publish(f"riverguard/v1/{lokasi}/kamera/kam-01/citra", data, qos=0)
    return {"ok": True}


@app.get("/")
def dashboard():
    return FileResponse(HERE / "dashboard.html")


SCENE = HERE.parent / "scene3d" / "dist"   # hasil `npm run build` di src/scene3d
if SCENE.is_dir():
    app.mount("/scene", StaticFiles(directory=SCENE, html=True), name="scene")
