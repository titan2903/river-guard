"""Inti simulator: saluran plug-flow, gerbang 3-arah dengan waktu aktuasi, tangki karantina (proposal §4.2–4.3, §4.7).

Saluran dibagi sel 1 m dan langkah waktu dt = dx / v, sehingga tiap langkah air bergeser tepat satu sel
(adveksi plug-flow tanpa difusi numerik). Air tidak bereaksi di saluran, jadi pH tiap sel dihitung sekali saat masuk.
"""
from dataclasses import dataclass, asdict

from .kimia import Air, campur, ph
from .spektral import ptco_acuan


@dataclass
class Konfigurasi:
    L: float = 31.0               # m, saluran titik ukur -> gerbang (contoh L_min §4.2)
    v: float = 0.8                # m/s (contoh §4.2)
    dx: float = 1.0               # m per sel
    x_sensor: float = 2.0         # m dari ujung IPAL
    debit_m3_hari: float = 1200.0 # contoh §4.3
    t_aktuasi: float = 20.0       # s, pintu bergerak penuh (contoh §4.2)
    kapasitas_tangki_m3: float = 150.0
    gerbang_awal: str = "lepas"   # posisi awal; default fail-safe "alih" diatur L0 (minggu 2)
    ph_min: float = 6.0           # baku mutu [R2]
    ph_maks: float = 9.0
    suhu_maks: float = 38.0

    @property
    def dt(self):
        return self.dx / self.v

    @property
    def q(self):  # m³/s
        return self.debit_m3_hari / 86400


POSISI = {"lepas": 0.0, "alih": 1.0}


class Simulator:
    def __init__(self, cfg: Konfigurasi, sumber):
        self.cfg, self.sumber = cfg, sumber
        n = round(cfg.L / cfg.dx)
        assert n >= 2 and 0 <= cfg.x_sensor < cfg.L
        self.i_sensor = int(cfg.x_sensor / cfg.dx)
        a0 = sumber(0.0)
        self.sel = [(a0, ph(a0))] * n   # sel[0] = dekat IPAL, sel[-1] = di gerbang
        self.t = 0.0
        self.posisi = self.target = POSISI[cfg.gerbang_awal]
        self.tangki_m3, self.tangki_air = 0.0, None
        self.total = dict(sungai_m3=0.0, sungai_tidak_memenuhi_m3=0.0, tangki_m3=0.0, luapan_m3=0.0)

    def perintah_gerbang(self, target: str):
        self.target = POSISI[target]

    def memenuhi(self, ph_, suhu):
        c = self.cfg
        return c.ph_min <= ph_ <= c.ph_maks and suhu <= c.suhu_maks

    def langkah(self):
        c, dt = self.cfg, self.cfg.dt
        self.t += dt
        keluar, ph_keluar = self.sel.pop()
        masuk = self.sumber(self.t)
        self.sel.insert(0, (masuk, ph(masuk)))

        # gerbang bergerak menuju target dengan laju 1/t_aktuasi
        langkah_maks = dt / c.t_aktuasi if c.t_aktuasi > 0 else 1.0
        self.posisi += max(-langkah_maks, min(langkah_maks, self.target - self.posisi))

        vol = c.q * dt
        ke_tangki = vol * self.posisi
        ruang = c.kapasitas_tangki_m3 - self.tangki_m3
        luapan = max(0.0, ke_tangki - ruang)   # tangki penuh -> sisa ke sungai (dicatat, S7)
        ke_tangki -= luapan
        ke_sungai = vol - ke_tangki
        if ke_tangki > 0:
            bagian = [(ke_tangki, keluar)] + ([(self.tangki_m3, self.tangki_air)] if self.tangki_m3 > 0 else [])
            self.tangki_air = campur(bagian)
            self.tangki_m3 += ke_tangki
        t = self.total
        t["sungai_m3"] += ke_sungai
        t["tangki_m3"] += ke_tangki
        t["luapan_m3"] += luapan
        if not self.memenuhi(ph_keluar, keluar.suhu):
            t["sungai_tidak_memenuhi_m3"] += ke_sungai

    def kebenaran(self) -> dict:
        """Ground truth (untuk node sensor virtual dan evaluasi; dashboard/AI tidak boleh memakainya)."""
        air, ph_ = self.sel[self.i_sensor]
        return {
            "t": round(self.t, 3),
            "titik_ukur": {"ph": ph_, "suhu": air.suhu, "debit_m3_hari": self.cfg.debit_m3_hari,
                           "turbiditas_ntu": air.turbiditas_ntu, "warna_ptco": ptco_acuan(air.zat_warna), "zat_warna": air.zat_warna,
                           "cod_mg_l": air.cod_mg_l, "tss_mg_l": air.tss_mg_l},
            "tampilan": {"saluran": air.tampak, "tangki": self.tangki_air.tampak if self.tangki_air else None},
            "gerbang": {"posisi": self.posisi, "target": self.target},
            "tangki": {"isi_m3": self.tangki_m3, "kapasitas_m3": self.cfg.kapasitas_tangki_m3,
                       "ph": ph(self.tangki_air) if self.tangki_air else None},
            "total": dict(self.total),
        }


def jalankan(cfg: Konfigurasi, sumber, durasi_s: float, kendali=None):
    """Jalankan offline. `kendali(sim)` dipanggil tiap langkah (tempat interlock L1 nanti)."""
    sim = Simulator(cfg, sumber)
    while sim.t < durasi_s:
        if kendali:
            kendali(sim)
        sim.langkah()
    return sim
