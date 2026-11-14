"""Node Edge AI L2 (proposal §4.4–4.6): berlangganan telemetri dan citra kamera, menerbitkan status L2, perintah
gerbang (sumber "L2"), dan heartbeat untuk watchdog L0. Telemetri cukup berisi pH, konduktivitas, turbiditas, debit,
dan muka air; `ph_b` dan kamera opsional (tanpa kamera: `kamera` = null di l2/status). Status gerbang (gerbang/status)
dibaca agar kamera tidak menahan gerbang yang sudah tertutup (keputusan.masalah), dan citra yang tiba < KAMERA_SEGAR_S
setelah gerbang terbuka (masih menampilkan air yang ditahan) tidak menutupnya lagi.

    python -m riverguard_edge.node_l2 --lokasi demo

Aturan keputusan L2: keputusan.py (dipakai juga oleh evaluasi_l2, jadi yang dievaluasi = yang berjalan).
"""
import argparse
import json
import logging
import signal
import time
from collections import deque
from pathlib import Path

import cv2
import numpy as np
import paho.mqtt.client as mqtt

from .anomali import MODEL, NAMA_FITUR, Anomali, fitur
from .cv import analisis
from .drift import DeteksiSensor
from .keputusan import MUKA_KAMERA_MAKS_M, KeputusanL2, masalah, oranye

V = "v1"
KIRIM_ULANG = 20
KAMERA_KEDALUWARSA_S = 10.0     # citra lebih tua dari ini (jam dinding) tidak dipakai
KAMERA_SEGAR_S = 2.0            # ASUMSI: citra diterima < 2 s (dua citra) setelah gerbang terbuka bisa masih menampilkan air yang ditahan
MAKS_CITRA = 2_000_000          # byte
KUNCI_KAMERA = ("kekeruhan_indeks", "oranye_indeks", "muka_air_m", "warna_tidak_wajar")   # l2/status.kamera (§5.10)
LOG = logging.getLogger(__name__)


def _persentil(xs, q):
    return round(float(np.percentile(xs, q)), 3) if xs else None


def kirim(c, t, p, qos=0, retain=False):
    return c.publish(t, json.dumps(p, separators=(",", ":")), qos=qos, retain=retain)


class Lokasi:
    def __init__(self, nama, model_cv, dir_model, klien, node):
        self.nama, self.model_cv, self.dir_model, self.klien, self.node = nama, model_cv, dir_model, klien, node
        self.root = f"riverguard/{V}/{nama}"
        self.anom = Anomali(dir_model)   # sesi ONNX dibuat sekali: membuatnya di callback MQTT menunda heartbeat (L0)
        self.lat_kam = deque(maxlen=200)
        self.gerbang_tutup, self.buka_w = False, 0.0   # dari gerbang/status; tidak direset bersama node sensor
        self.reset()
        self.dicatat = set()             # jenis masukan yang sudah dicatat ke log (sekali per jenis)

    def reset(self):
        self.det, self.anom.berturut, self.kep = DeteksiSensor(), 0, KeputusanL2()
        self.seq, self.n = -1, 0
        self.lat_tel = deque(maxlen=500)
        self.kamera = None               # citra skenario lama tidak terbawa setelah node dimulai ulang

    def catat_sekali(self, jenis, pesan, *arg):
        if jenis not in self.dicatat:
            self.dicatat.add(jenis)
            LOG.debug(f"[{self.nama}] {pesan}", *arg)


def telemetri(L, p):
    if not isinstance(p.get("nilai"), dict) or not isinstance(p.get("ts"), (int, float)):
        return L.catat_sekali("payload", "telemetri tanpa nilai/ts diabaikan")
    try:   # field yang dipakai L2; ph_b opsional; field baru di telemetri/1 tidak menaikkan versi
        fitur(p["nilai"])
    except (KeyError, TypeError, ValueError):
        return L.catat_sekali("fitur", "telemetri tanpa field %s diabaikan", NAMA_FITUR)
    if p.get("seq", 0) < L.seq:          # node dimulai ulang (seq mundur) -> state deteksi direset
        L.reset()
    L.seq, L.n = p.get("seq", 0), L.n + 1
    n, ts = p["nilai"], p["ts"]
    t0 = time.perf_counter()
    sensor = L.det.proses(ts, n["ph"], n["konduktivitas_us_cm"], n.get("ph_b"))
    anomali, skor = L.anom.proses(n)
    L.lat_tel.append((time.perf_counter() - t0) * 1e3)
    kam = L.kamera if L.kamera and time.time() - L.kamera["diterima"] < KAMERA_KEDALUWARSA_S else None
    luar = n["muka_air_m"] > MUKA_KAMERA_MAKS_M   # di atas rentang latih kamera: kamera hanya dilaporkan (I-4)
    abaikan_kamera = L.gerbang_tutup or luar or bool(kam) and kam["diterima"] < L.buka_w + KAMERA_SEGAR_S
    berubah = L.kep.proses(ts, masalah(sensor, anomali, skor, L.anom.ambang, kam, abaikan_kamera), time.time())
    kep, alasan = L.kep.keputusan, L.kep.alasan
    if kep and (berubah or L.n % KIRIM_ULANG == 0):
        kirim(L.klien, f"{L.root}/gerbang/perintah", {"skema": "gerbang-perintah/1", "ts": ts, "target": kep,
                                                       "sumber": "L2", "alasan": alasan}, qos=1)
    if L.n % 2 == 0 or berubah:
        alarm = (["respons sensor pH melambat (fouling): bersihkan/kalibrasi probe"] if "fouling" in sensor else [])
        alarm += ["periksa/kalibrasi sensor pH"] if {"macet", "drift"} & sensor else []
        kirim(L.klien, f"{L.root}/l2/status", {
            "skema": "l2-status/1", "ts": ts, "node": L.node, "keputusan": kep, "alasan": alasan,
            "sensor_ph": sorted(sensor), "t90_ph_s": L.det.t90_terakhir, "alarm": alarm,
            "anomali": {"skor": round(skor, 4), "ambang": round(L.anom.ambang, 4), "aktif": anomali},
            "kamera": kam and {k: kam[k] for k in KUNCI_KAMERA} | {"umur_s": round(time.time() - kam["diterima"], 1),
                                                                  "di_luar_rentang": luar},
            "pemicu_logam": ["kamera"] if oranye(kam) and not luar else [],   # pemicu logam (c) §5.3 untuk simulator/KP4
            "latensi_ms": {"telemetri_p50": _persentil(L.lat_tel, 50), "telemetri_p95": _persentil(L.lat_tel, 95),
                           "kamera_p50": _persentil(L.lat_kam, 50), "kamera_p95": _persentil(L.lat_kam, 95)},
        })


def gerbang(L, p):
    # tutup = sedang/akan menahan; sama dengan ambang simulator (posisi ≥ 0,5 -> KP4 tampak sebagai air yang ditahan)
    tutup = p.get("target") == "alih" or (p.get("posisi") or 0) >= 0.5
    if L.gerbang_tutup and not tutup:
        L.buka_w = time.time()
    L.gerbang_tutup = tutup


def citra(L, data):
    if not data or len(data) > MAKS_CITRA:
        return                            # payload kosong (retained dihapus) / terlalu besar: abaikan
    if L.model_cv is None:
        return L.catat_sekali("cv", "model kamera (cv.json) tidak ada: citra diabaikan")
    t0 = time.perf_counter()
    try:
        img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    except cv2.error:
        return
    if img is None:
        return                            # bukan citra: abaikan
    try:
        h = analisis(img, L.model_cv)
        kam = {k: round(float(h[k]), 3) for k in KUNCI_KAMERA if k != "warna_tidak_wajar"}
        kam["warna_tidak_wajar"] = bool(h["warna_tidak_wajar"])
    except Exception:   # model/keluaran CV belum sesuai kontrak §5.10 (Task 9): kamera = null, node tetap jalan
        LOG.debug("analisis citra gagal", exc_info=True)
        L.kamera = None
        return
    L.lat_kam.append((time.perf_counter() - t0) * 1e3)
    L.kamera = kam | {"diterima": time.time()}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--lokasi", default="demo", help="satu atau beberapa, dipisah koma")
    ap.add_argument("--node", default="edge-01")
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--model", default=None, help="folder model (default riverguard_edge/model)")
    a = ap.parse_args(argv)
    dir_model = Path(a.model) if a.model else MODEL
    f_cv = dir_model / "cv.json"
    model_cv = json.loads(f_cv.read_text()) if f_cv.exists() else None

    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"{a.node}-{a.lokasi}")
    lok = {n: Lokasi(n, model_cv, dir_model, c, a.node) for n in a.lokasi.split(",")}

    def status(L):
        return f"{L.root}/edge/{a.node}/status"
    first = next(iter(lok.values()))
    # shortcut: Last Will hanya untuk lokasi pertama (paho: satu will per klien); cukup selama edge = satu proses
    c.will_set(status(first), json.dumps({"skema": "status/1", "online": False}), qos=1, retain=True)

    def on_connect(c, *_):
        for L in lok.values():
            c.subscribe([(f"{L.root}/node/+/telemetri", 0), (f"{L.root}/kamera/+/citra", 0), (f"{L.root}/gerbang/status", 0)])

    def on_message(_c, _u, msg):
        parts = msg.topic.split("/")
        L = lok.get(parts[2])
        if L is None:
            return
        if msg.topic.endswith("/citra"):
            return citra(L, msg.payload)
        try:
            p = json.loads(msg.payload)
        except ValueError:
            return
        if isinstance(p, dict):
            (gerbang if msg.topic.endswith("/gerbang/status") else telemetri)(L, p)

    def berhenti(*_):   # SIGTERM (docker stop): keluar rapi dan umumkan offline; PID 1 di container mengabaikannya bila tanpa handler
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, berhenti)
    c.on_connect, c.on_message = on_connect, on_message
    c.suppress_exceptions = True   # galat tak terduga di callback dicatat, thread jaringan (dan heartbeat L0) tetap hidup
    c.enable_logger()
    c.connect(a.host, a.port, keepalive=10)
    c.loop_start()
    try:
        while True:                           # heartbeat untuk watchdog L0 di gerbang
            for L in lok.values():
                kirim(c, status(L), {"skema": "status/1", "online": True, "ts": time.time()}, qos=1, retain=True)
            time.sleep(1.0)
    except KeyboardInterrupt:
        pass
    finally:
        for L in lok.values():
            kirim(c, status(L), {"skema": "status/1", "online": False, "ts": time.time()}, qos=1, retain=True)
        c.loop_stop()
        c.disconnect()


if __name__ == "__main__":
    main()
