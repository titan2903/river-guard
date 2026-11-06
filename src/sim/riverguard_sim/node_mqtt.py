"""Node sensor IoT virtual (proposal §4.8): baca kebenaran simulator, tambah karakteristik sensor,
terbitkan telemetri dengan topic/payload yang sama dengan perangkat fisik.

    python -m riverguard_sim.node_mqtt --node ukur-01
"""
import argparse
import json
import time

from .mqtt_io import kirim, klien, topik
from .sensor import sensor_default


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--node", default="ukur-01")
    ap.add_argument("--lokasi", default="demo")
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--fouling", type=float, default=1.0, help="pengali t90 pH (S5/S10)")
    a = ap.parse_args(argv)

    tp = topik(a.lokasi)
    sensor = sensor_default(a.seed)
    sensor["ph"].faktor_fouling = a.fouling
    st = {"t": None, "seq": 0}
    c = klien(a.node, a.host, a.port, will=(tp["status_node"](a.node), {"online": False}))

    def on_connect(c, _u, _f, _rc, _p):
        kirim(c, tp["status_node"](a.node), {"online": True, "ts": time.time()}, qos=1, retain=True)
        c.subscribe(tp["kebenaran"])

    def on_message(c, _u, msg):
        k = json.loads(msg.payload)
        dt = 0.0 if st["t"] is None else k["t"] - st["t"]
        st["t"] = k["t"]
        st["seq"] += 1
        tu = k["titik_ukur"]
        kirim(c, tp["telemetri"](a.node), {
            "skema": "telemetri/1", "node": a.node, "ts": k["ts"], "seq": st["seq"],
            "nilai": {
                "ph": round(sensor["ph"].baca(tu["ph"], dt), 3),
                "suhu_c": round(sensor["suhu"].baca(tu["suhu"], dt), 2),
                "debit_m3_hari": round(sensor["debit"].baca(tu["debit_m3_hari"], dt), 1),
            },
        })

    c.on_connect, c.on_message = on_connect, on_message
    c.loop_forever()


if __name__ == "__main__":
    main()
