"""Jalankan simulator secara live dan terbitkan state ke MQTT. Simulator juga berperan sebagai aktuator gerbang
(dengan fail-safe L0) dan pelapor status kolam penaatan KP4.

    python -m riverguard_sim.sim_mqtt --skenario s1 --kecepatan 10
    python -m riverguard_sim.sim_mqtt --skenario s11        # empat lokasi: s11-a, s11-b, s11-c, s11-d
    python -m riverguard_sim.sim_mqtt --kontrol --watchdog-edge   # demo: jalan terus, skenario diganti lewat MQTT

Gerbang menggabungkan perintah per sumber (L1, L2, operator): "alih" bila salah satu sumber terakhir meminta
alih, "lepas" hanya bila semua sumber yang pernah mengirim perintah meminta lepas. L0 mengesampingkan semuanya.
Mode --kontrol: topic sim/v1/{lokasi}/kontrol {"skenario": "s3", "kecepatan": 30, "jeda": true} memulai ulang simulator dengan
sumber air skenario.DEMO[...]["air"] (jam ts tetap maju, agar log dan L0 tidak mundur). Nama skenario ikut di
topic kebenaran; node virtual memakainya untuk menerapkan gangguan sensor/jaringan. "jeda": true membekukan waktu
simulasi (tidak ada kebenaran, jadi node berhenti bertelemetri); denyut L0 digeser selama jeda agar gerbang tidak
ditutup L0 karena node dianggap mati. Ganti skenario melanjutkan simulasi.
Simulator membaca `l2/status.kamera.oranye_indeks` (bacaan > 10 s atau `di_luar_rentang` diabaikan) sebagai pemicu logam (c) siklus KP4 (§5.3).
"""
import argparse
import json
import time

from .interlock import FailSafeL0
from .dosing import T_AERASI_JAR
from .kimia import oksidasi, ph, tambah_kapur
from .mqtt_io import kirim, klien, topik
from .simulator import Konfigurasi, Simulator
from .skenario import CATATAN_S11, DEMO, FAKTOR_DEBIT, S11, SKENARIO

KAMERA_KEDALUWARSA_S = 10.0   # = riverguard_edge.node_l2.KAMERA_KEDALUWARSA_S: bacaan kamera L2 lebih tua diabaikan


def kurva_kapur(air, maks_g_l=1.0, langkah=0.05):
    """Jar-test virtual S11: [[Ca(OH)₂ g/L, pH setelah aerasi T_AERASI_JAR], …] (§5.8, §5.11)."""
    return [[round(i * langkah, 3), round(ph(oksidasi(tambah_kapur(air, i * langkah), T_AERASI_JAR)), 3)]
            for i in range(round(maks_g_l / langkah) + 1)]


def geser_denyut(l0: FailSafeL0, jeda: float):
    """Majukan denyut terakhir L0 sebesar jeda CPU simulator sendiri (bukan node yang putus)."""
    if l0.terakhir is not None:
        l0.terakhir += jeda


class Lokasi:
    def __init__(self, nama, skenario, cfg, l0_batas_s, watchdog_edge=False, t0=None):
        self.nama, self.tp, self.cfg = nama, topik(nama), cfg
        self.l0 = FailSafeL0(l0_batas_s)
        self.l0_edge = FailSafeL0(l0_batas_s) if watchdog_edge else None   # watchdog proses edge (L2)
        self.permintaan = {}           # sumber -> "alih"/"lepas" terakhir
        self.sumber_perintah = "L0"
        self.ganti = None              # skenario baru dari topic kontrol (thread paho); dikerjakan di loop utama
        self.kamera = (0.0, 0.0)       # (oranye_indeks terakhir dari l2/status, waktu terima jam dinding)
        self.bacaan = None             # (pH, κ) telemetri node terakhir: pemicu logam (a), (b) §5.3
        self.t0 = time.time() if t0 is None else t0   # ts = t0 + waktu simulasi
        self.skenario, self.sim = skenario, Simulator(cfg, SKENARIO[skenario], FAKTOR_DEBIT[skenario])

    def ganti_skenario(self, nama):
        """Mulai ulang simulator dengan air skenario DEMO[nama]; jam ts tetap maju agar log dan L0 tidak mundur."""
        self.t0 += self.sim.t
        air = DEMO[nama]["air"]
        self.skenario, self.sim = nama, Simulator(self.cfg, SKENARIO[air], FAKTOR_DEBIT[air])
        self.permintaan, self.ganti, self.sumber_perintah = {}, None, "reset"   # posisi awal gerbang = alih (L0)
        self.kamera = (0.0, 0.0)       # bacaan oranye skenario lama tidak boleh memicu batch baru
        self.bacaan = None

    def oranye(self, now):
        """Indeks oranye kamera L2 terakhir untuk pemicu logam (c) §5.3; 0 bila kedaluwarsa."""
        nilai, diterima = self.kamera
        return nilai if now - diterima < KAMERA_KEDALUWARSA_S else 0.0

    def terhubung(self, ya):
        for l0 in (self.l0, self.l0_edge):
            if l0:
                l0.terhubung = ya

    def l0_aktif(self, now):
        return self.l0.aktif(now) or (self.l0_edge is not None and self.l0_edge.aktif(now))

    def gabung(self, now):
        """Target gabungan semua sumber; None bila belum ada perintah."""
        minta = dict(self.permintaan)   # salinan: thread paho bisa menambah sumber saat loop utama membaca
        if not minta:
            return None, None
        alih = [s for s, v in minta.items() if v == "alih"]
        if alih:
            return "alih", "+".join(sorted(alih))
        return ("lepas", "+".join(sorted(minta))) if not self.l0_aktif(now) else (None, None)


def baca_l2(L, p):
    """Simpan indeks oranye kamera dari l2/status; di luar rentang latih kamera (`di_luar_rentang`) dibaca sebagai 0."""
    kam = p.get("kamera")
    if isinstance(kam, dict) and isinstance(kam.get("oranye_indeks"), (int, float)):
        L.kamera = (0.0 if kam.get("di_luar_rentang") else float(kam["oranye_indeks"]), time.time())


def baca_telemetri(L, payload):
    """Simpan pH dan κ terbaca node (telemetri/1) untuk pemicu logam (a), (b) siklus KP4."""
    try:
        n = json.loads(payload).get("nilai", {})
    except (ValueError, AttributeError):
        return
    if isinstance(n, dict) and all(isinstance(n.get(x), (int, float)) for x in ("ph", "konduktivitas_us_cm")):
        L.bacaan = (float(n["ph"]), float(n["konduktivitas_us_cm"]))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--skenario", default="s1", choices=sorted(set(SKENARIO) - set(S11)) + ["s11"])
    ap.add_argument("--kecepatan", type=float, default=1.0, help="faktor waktu simulasi terhadap waktu nyata")
    ap.add_argument("--durasi", type=float, default=1200.0, help="detik simulasi")
    ap.add_argument("--lokasi", default="demo", help="diabaikan untuk s11")
    ap.add_argument("--l0", type=float, default=3.0, help="batas heartbeat L0, detik jam dinding")
    ap.add_argument("--dosing", default="jartest", choices=["jartest", "pid"])
    ap.add_argument("--kontrol", action="store_true", help="jalan terus; skenario diganti lewat topic kontrol")
    ap.add_argument("--watchdog-edge", action="store_true", help="L0 juga aktif bila heartbeat proses edge (L2) hilang")
    ap.add_argument("--kelas", default="penambangan", choices=["penambangan", "pengolahan"], help="baku mutu TSS")
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=1883)
    a = ap.parse_args(argv)

    cfg = Konfigurasi(gerbang_awal="alih", olah_otomatis=True, metode_dosing=a.dosing, kelas=a.kelas)  # default gerbang = alih (L0, §4.4)
    pasangan = [(k, k) for k in S11] if a.skenario == "s11" else [(a.lokasi, a.skenario)]
    t0 = time.time()
    lok = {n: Lokasi(n, sk, cfg, a.l0, a.watchdog_edge, t0) for n, sk in pasangan}
    kecepatan = [a.kecepatan]
    dijeda = [False]

    def on_connect(c, _u, _f, _rc, _p):
        for L in lok.values():
            L.terhubung(True)
            c.subscribe([(L.tp["gerbang_perintah"], 1), (L.tp["telemetri"]("+"), 0), (L.tp["status_edge"]("+"), 0),
                         (L.tp["kontrol"], 1), (L.tp["l2_status"], 0)])

    def on_disconnect(*_):
        for L in lok.values():
            L.terhubung(False)   # gerbang putus dari broker -> L0

    def on_message(_c, _u, msg):
        nama = msg.topic.split("/")[2]
        L = lok.get(nama)
        if L is None:
            return
        if msg.topic.endswith("/telemetri"):
            L.l0.denyut(time.time())
            baca_telemetri(L, msg.payload)
            return
        try:
            p = json.loads(msg.payload)
        except ValueError:
            return   # payload rusak / retained kosong
        if not isinstance(p, dict):
            return
        if "/edge/" in msg.topic:
            if L.l0_edge is not None and p.get("online"):
                L.l0_edge.denyut(time.time())
            return
        if msg.topic == L.tp["l2_status"]:
            return baca_l2(L, p)
        if msg.topic == L.tp["kontrol"]:
            if a.kontrol and p.get("skenario") in DEMO:
                L.ganti = p["skenario"]          # dikerjakan di loop utama (bukan di thread paho)
                dijeda[0] = False
            elif a.kontrol and isinstance(p.get("jeda"), bool):
                dijeda[0] = p["jeda"]
            # rentang sama dengan backend /api/demo; topic MQTT tetap divalidasi sendiri (batas kepercayaan simulator)
            if a.kontrol and isinstance(p.get("kecepatan"), (int, float)) and 0.1 <= p["kecepatan"] <= 120:
                kecepatan[0] = float(p["kecepatan"])
            return
        if p.get("target") in ("alih", "lepas"):
            L.permintaan[str(p.get("sumber", "?"))] = p["target"]
            target, sumber = L.gabung(time.time())
            if target:
                L.sim.perintah_gerbang(target)
                L.sumber_perintah = sumber

    c = klien(f"sim-{a.skenario}-{a.lokasi}", a.host, a.port, on_connect=on_connect)
    c.on_message, c.on_disconnect = on_message, on_disconnect
    c.loop_start()

    if a.skenario == "s11":
        for n, (sampel, air) in S11.items():
            kirim(c, lok[n].tp["jartest_hasil"], {"skema": "jartest-hasil/1", "ts": t0, "sampel": sampel,
                                                   "kurva": kurva_kapur(air), "keterangan": CATATAN_S11[n],
                                                   "catatan": "jar-test virtual: titrasi kapur, tiap titik diaerasi "
                                                              "30 menit, tanpa galat sampel"},
                  qos=1, retain=True)
    try:
        while a.kontrol or max(L.sim.t for L in lok.values()) < a.durasi:
            if dijeda[0]:
                # node diam karena simulator tidak menerbitkan kebenaran, bukan karena putus: geser denyut L0
                # (sama dengan jeda CPU di bawah). Putus broker (terhubung=False) tetap memicu L0 saat dilanjutkan.
                mulai = time.time()
                time.sleep(0.2)
                for L in lok.values():
                    geser_denyut(L.l0, time.time() - mulai)
                continue
            now = time.time()
            for L in lok.values():
                if L.ganti:
                    L.ganti_skenario(L.ganti)
                sim = L.sim
                sim.oranye, sim.bacaan = L.oranye(now), L.bacaan
                l0 = L.l0_aktif(now)
                if l0:
                    sim.perintah_gerbang("alih")
                    L.sumber_perintah = "L0"
                elif L.sumber_perintah == "L0":       # L0 pulih: kembali ke gabungan perintah terakhir
                    target, sumber = L.gabung(now)
                    if target:
                        sim.perintah_gerbang(target)
                        L.sumber_perintah = sumber
                mulai = time.time()
                sim.langkah()
                jeda = time.time() - mulai
                if jeda > L.l0.batas_s / 2:
                    # olah_batch di awal siklus KP4 memakan ±1–6 s CPU dan menahan loop ini (node tidak menerima
                    # kebenaran, jadi tidak bertelemetri); denyut L0 semua lokasi digeser sebesar jeda itu. Heartbeat
                    # edge tidak digeser: masuk lewat thread paho, tidak bergantung loop ini.
                    for M in lok.values():
                        geser_denyut(M.l0, jeda)
                ts = round(L.t0 + sim.t, 3)
                k = sim.kebenaran()
                kirim(c, L.tp["kebenaran"], {"ts": ts, "skenario": L.skenario, "kecepatan": kecepatan[0], **k})
                kirim(c, L.tp["gerbang_status"], {"skema": "gerbang-status/1", "ts": ts, "posisi": round(sim.posisi, 3),
                                                   "target": "alih" if sim.target >= 0.5 or sim.tutup_lab else "lepas",
                                                   "sumber": "lab" if sim.tutup_lab else L.sumber_perintah, "l0": l0},
                     retain=True)
                o, kl = k["olah"], k["kolam"]
                kirim(c, L.tp["kolam_status"], {"skema": "kolam-status/1", "ts": ts, "isi_m3": round(kl["isi_m3"], 3),
                                                 "kapasitas_m3": kl["kapasitas_m3"], "muka_air_m": round(kl["muka_air_m"], 3),
                                                 "fase": o["fase"], "sisa_fase_s": round(o["sisa_s"]), "alarm": o["alarm"],
                                                 "alarm_operator": o["alarm_operator"],
                                                 "keputusan": o["keputusan"],
                                                 "kapur_g_l": o["kapur_g_l"] and round(o["kapur_g_l"], 3),
                                                 "flokulan_mg_l": o["flokulan_mg_l"], "uji_lab": o["uji_lab"],
                                                 "lab_terakhir": o["lab_terakhir"],
                                                 "pemicu_logam": o["pemicu_logam"]}, retain=True)
            time.sleep(cfg.dt / kecepatan[0])
    finally:
        print(json.dumps({n: {"t": round(L.sim.t, 1), **L.sim.total} for n, L in lok.items()}))
        c.loop_stop()
        c.disconnect()


if __name__ == "__main__":
    main()
