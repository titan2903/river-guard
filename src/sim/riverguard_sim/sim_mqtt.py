"""Jalankan simulator secara live dan terbitkan state ke MQTT.

    python -m riverguard_sim.sim_mqtt --skenario s1 --kecepatan 10
"""
import argparse
import json
import time

from .mqtt_io import kirim, klien, topik
from .simulator import Konfigurasi, Simulator
from .skenario import SKENARIO


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--skenario", default="s1", choices=sorted(SKENARIO))
    ap.add_argument("--kecepatan", type=float, default=1.0, help="faktor waktu simulasi terhadap waktu nyata")
    ap.add_argument("--durasi", type=float, default=1200.0, help="detik simulasi")
    ap.add_argument("--lokasi", default="demo")
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=1883)
    a = ap.parse_args(argv)

    cfg = Konfigurasi()
    sim = Simulator(cfg, SKENARIO[a.skenario])
    tp = topik(a.lokasi)
    c = klien(f"sim-{a.lokasi}", a.host, a.port)

    def on_message(_c, _u, msg):
        target = json.loads(msg.payload).get("target")
        if target in ("lepas", "alih"):
            sim.perintah_gerbang(target)
    c.on_message = on_message
    c.subscribe(tp["gerbang_perintah"], qos=1)
    c.loop_start()

    t0 = time.time()  # ts = jam simulasi: t0 + t_sim
    try:
        while sim.t < a.durasi:
            sim.langkah()
            k = sim.kebenaran()
            ts = round(t0 + sim.t, 3)
            kirim(c, tp["kebenaran"], {"ts": ts, **k})
            kirim(c, tp["gerbang_status"], {"skema": "gerbang-status/1", "ts": ts,
                                             "posisi": round(sim.posisi, 3),
                                             "target": "alih" if sim.target >= 0.5 else "lepas"}, retain=True)
            kirim(c, tp["tangki_status"], {"skema": "tangki-status/1", "ts": ts,
                                            "isi_m3": round(sim.tangki_m3, 3),
                                            "kapasitas_m3": cfg.kapasitas_tangki_m3}, retain=True)
            time.sleep(cfg.dt / a.kecepatan)
    finally:
        print(json.dumps({"skenario": a.skenario, "t": round(sim.t, 1), **sim.total}, indent=1))
        c.loop_stop()
        c.disconnect()


if __name__ == "__main__":
    main()
