"""Node sensor IoT virtual (proposal §4.8): baca kebenaran simulator, tambah karakteristik sensor,
terbitkan telemetri dengan topic/payload yang sama dengan perangkat fisik. Interlock L1 berjalan di node ini.

    python -m riverguard_sim.node_mqtt --node ukur-01 --lokasi demo
    python -m riverguard_sim.node_mqtt --lokasi s11-a,s11-b,s11-c,s11-d

Gangguan demo: nama skenario di topic kebenaran -> skenario.DEMO (kunci = nama sensor di sensor_default, nilainya
atribut SensorOrde1 yang diubah sejak t_gangguan, mis. S6 turbiditas fouling ×10; putus_s = node berhenti mengirim
telemetri N detik jam dinding, S8: koneksi/proses mati, memicu L0).
Saat waktu simulasi mundur (skenario dimulai ulang), sensor, L1, dan seq direset.
"""
import argparse
import json
import time

from .interlock import InterlockL1, ambang_l1
from .kimia import K_NTU
from .mqtt_io import kirim, klien, topik
from .sensor import sensor_default
from .skenario import DEMO

KIRIM_ULANG = 20  # keputusan L1 dikirim ulang tiap N pesan (idempoten) agar gerbang pulih setelah L0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--node", default="ukur-01")
    ap.add_argument("--lokasi", default="demo", help="satu atau beberapa, dipisah koma")
    ap.add_argument("--kelas", default="penambangan", choices=["penambangan", "pengolahan"],
                    help="ambang turbiditas L1: 227 NTU (penambangan) / 113 NTU (pengolahan), §5.7")
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--fouling", type=float, default=1.0, help="pengali t90 pH (S5/S10)")
    a = ap.parse_args(argv)

    lok = {}

    def reset(n, i):
        sensor = sensor_default(None if a.seed is None else a.seed + 10 * i)
        sensor["ph"].faktor_fouling = a.fouling
        lok[n] = {"tp": topik(n), "sensor": sensor, "l1": InterlockL1(ambang_l1(a.kelas)), "t": None, "seq": 0, "alasan": "",
                  "i": i, "diam_sampai": 0.0, "gangguan": False}

    for i, n in enumerate(a.lokasi.split(",")):
        reset(n, i)
    first = next(iter(lok.values()))["tp"]

    def on_connect(c, _u, _f, _rc, _p):
        for L in lok.values():
            kirim(c, L["tp"]["status_node"](a.node), {"skema": "status/1", "online": True, "ts": time.time()}, qos=1, retain=True)
            c.subscribe(L["tp"]["kebenaran"])

    def gangguan(L, spec):
        for nama, atribut in spec.items():
            if nama in L["sensor"]:
                for k, v in atribut.items():
                    setattr(L["sensor"][nama], k, v)
        if spec.get("putus_s"):
            L["diam_sampai"] = time.time() + spec["putus_s"]

    def on_message(c, _u, msg):
        n = msg.topic.split("/")[2]
        if n not in lok:
            return
        try:
            k = json.loads(msg.payload)
        except ValueError:
            return
        if not isinstance(k, dict) or "t" not in k:
            return
        L = lok[n]
        if L["t"] is not None and k["t"] < L["t"]:      # skenario dimulai ulang
            reset(n, L["i"])
            L = lok[n]
        spec = DEMO.get(k.get("skenario"), {})
        if not L["gangguan"] and spec and k["t"] >= spec.get("t_gangguan", 0.0):
            gangguan(L, spec)
            L["gangguan"] = True
        if time.time() < L["diam_sampai"]:               # S8: node "mati", tidak ada telemetri/heartbeat
            L["t"] = k["t"]
            return
        dt = 0.0 if L["t"] is None else k["t"] - L["t"]
        L["t"] = k["t"]
        L["seq"] += 1
        tu, s = k["titik_ukur"], L["sensor"]
        turbiditas = s["turbiditas"].baca(tu["turbiditas_ntu"], dt)
        nilai = {
            "ph": round(s["ph"].baca(tu["ph"], dt), 3),
            # flume tanpa aliran (gerbang tertutup) membaca 0, tanpa derau (§5.6)
            "debit_m3_hari": round(s["debit"].baca(tu["debit_m3_hari"], dt), 1) if tu["debit_m3_hari"] > 0 else 0.0,
            "turbiditas_ntu": round(turbiditas, 1),
            "tss_mg_l": round(K_NTU * turbiditas, 1),                                # estimasi dari turbiditas (§5.2)
            "konduktivitas_us_cm": round(s["konduktivitas"].baca(tu["konduktivitas_us_cm"], dt), 1),
            "muka_air_m": round(s["muka_air"].baca(tu["muka_air_m"], dt), 3),        # muka air KP4 (rambu duga)
        }
        kirim(c, L["tp"]["telemetri"](a.node),
              {"skema": "telemetri/1", "node": a.node, "ts": k["ts"], "seq": L["seq"], "nilai": nilai})
        keputusan, alasan = L["l1"].proses(k["t"], nilai)
        if keputusan:
            L["alasan"] = alasan
        if keputusan or (L["l1"].keputusan and L["seq"] % KIRIM_ULANG == 0):
            kirim(c, L["tp"]["gerbang_perintah"], {"skema": "gerbang-perintah/1", "ts": k["ts"],
                                                   "target": L["l1"].keputusan, "sumber": "L1",
                                                   "alasan": L["alasan"]}, qos=1)

    # shortcut: Last Will hanya untuk lokasi pertama (paho: satu will per klien); cukup selama node = satu proses
    c = klien(f"{a.node}-{a.lokasi}", a.host, a.port, will=(first["status_node"](a.node), {"skema": "status/1", "online": False}),
              on_connect=on_connect)
    c.on_message = on_message
    c.loop_forever()


if __name__ == "__main__":
    main()
