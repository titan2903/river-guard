"""Jalankan simulator secara live dan terbitkan state ke MQTT. Simulator juga berperan sebagai aktuator gerbang
(dengan fail-safe L0) dan sensor level tangki.

    python -m riverguard_sim.sim_mqtt --skenario s1 --kecepatan 10
    python -m riverguard_sim.sim_mqtt --skenario s11        # tiga lokasi: s11-a, s11-b, s11-c
"""
import argparse
import json
import time

from .interlock import FailSafeL0
from .kimia import kurva_titrasi
from .mqtt_io import kirim, klien, topik
from .simulator import Konfigurasi, Simulator
from .skenario import S11, SKENARIO


class Lokasi:
    def __init__(self, nama, sumber, cfg, l0_batas_s):
        self.nama, self.tp = nama, topik(nama)
        self.sim = Simulator(cfg, sumber)
        self.l0 = FailSafeL0(l0_batas_s)
        self.sumber_perintah = "L0"
        self.l0_sebelumnya = None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--skenario", default="s1", choices=sorted(set(SKENARIO) - set(S11)) + ["s11"])
    ap.add_argument("--kecepatan", type=float, default=1.0, help="faktor waktu simulasi terhadap waktu nyata")
    ap.add_argument("--durasi", type=float, default=1200.0, help="detik simulasi")
    ap.add_argument("--lokasi", default="demo", help="diabaikan untuk s11")
    ap.add_argument("--l0", type=float, default=3.0, help="batas heartbeat L0, detik jam dinding")
    ap.add_argument("--dosing", default="jartest", choices=["jartest", "pid"])
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=1883)
    a = ap.parse_args(argv)

    cfg = Konfigurasi(gerbang_awal="alih", olah_otomatis=True, metode_dosing=a.dosing)  # default gerbang = alih (L0, §4.4)
    pasangan = [(k, SKENARIO[k]) for k in S11] if a.skenario == "s11" else [(a.lokasi, SKENARIO[a.skenario])]
    lok = {n: Lokasi(n, s, cfg, a.l0) for n, s in pasangan}

    def on_connect(c, _u, _f, _rc, _p):
        for L in lok.values():
            L.l0.terhubung = True
            c.subscribe([(L.tp["gerbang_perintah"], 1), (L.tp["telemetri"]("+"), 0)])

    def on_disconnect(*_):
        for L in lok.values():
            L.l0.terhubung = False   # gerbang putus dari broker -> L0

    def on_message(_c, _u, msg):
        nama = msg.topic.split("/")[2]
        L = lok.get(nama)
        if L is None:
            return
        if msg.topic.endswith("/telemetri"):
            L.l0.denyut(time.time())
            return
        p = json.loads(msg.payload)
        if p.get("target") == "alih" or (p.get("target") == "lepas" and not L.l0.aktif(time.time())):
            L.sim.perintah_gerbang(p["target"])
            L.sumber_perintah = p.get("sumber", "?")

    c = klien(f"sim-{a.skenario}-{a.lokasi}", a.host, a.port, on_connect=on_connect)
    c.on_message, c.on_disconnect = on_message, on_disconnect
    c.loop_start()

    t0 = time.time()  # ts = jam simulasi: t0 + t_sim
    if a.skenario == "s11":
        for n, (sampel, air) in S11.items():
            kirim(c, lok[n].tp["jartest_hasil"], {"skema": "jartest-hasil/1", "ts": t0, "sampel": sampel,
                                                   "kurva": kurva_titrasi(air),
                                                   "catatan": "jar-test virtual: titrasi asam kuat, tanpa galat sampel"},
                  qos=1, retain=True)
    try:
        while max(L.sim.t for L in lok.values()) < a.durasi:
            now = time.time()
            for L in lok.values():
                sim = L.sim
                l0 = L.l0.aktif(now)
                if l0:
                    sim.perintah_gerbang("alih")
                    L.sumber_perintah = "L0"
                sim.langkah()
                ts = round(t0 + sim.t, 3)
                kirim(c, L.tp["kebenaran"], {"ts": ts, **sim.kebenaran()})
                kirim(c, L.tp["gerbang_status"], {"skema": "gerbang-status/1", "ts": ts, "posisi": round(sim.posisi, 3),
                                                   "target": "alih" if sim.target >= 0.5 else "lepas",
                                                   "sumber": L.sumber_perintah, "l0": l0}, retain=True)
                o = sim.kebenaran()["olah"]
                kirim(c, L.tp["tangki_status"], {"skema": "tangki-status/1", "ts": ts, "isi_m3": round(sim.tangki_m3, 3),
                                                  "kapasitas_m3": cfg.kapasitas_tangki_m3, "fase": o["fase"],
                                                  "sisa_fase_s": round(o["sisa_s"]), "alarm": o["alarm"],
                                                  "keputusan": o["keputusan"], "dosis_al_mg_l": o["dosis_al_mg_l"],
                                                  "basa_mmol_l": o["basa_mmol_l"] and round(o["basa_mmol_l"], 2),
                                                  "uji_lab": o["uji_lab"]}, retain=True)
            time.sleep(cfg.dt / a.kecepatan)
    finally:
        print(json.dumps({n: {"t": round(L.sim.t, 1), **L.sim.total} for n, L in lok.items()}))
        c.loop_stop()
        c.disconnect()


if __name__ == "__main__":
    main()
