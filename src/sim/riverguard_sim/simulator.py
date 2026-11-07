"""Inti simulator: saluran plug-flow, gerbang 3-arah dengan waktu aktuasi, tangki karantina dengan siklus olah
(proposal §4.2–4.5, §4.7).

Saluran dibagi sel 1 m dan langkah waktu dt = dx / v, sehingga tiap langkah air bergeser tepat satu sel
(adveksi plug-flow tanpa difusi numerik). Air tidak bereaksi di saluran, jadi pH dan status baku mutu tiap sel
dihitung sekali saat masuk.

Siklus tangki (bila olah_otomatis): menampung -> netralisasi -> koagulasi -> endap -> verifikasi -> kuras
(ke sungai bila lolos, ke inlet IPAL bila gagal). Durasi fase dari olah.olah_batch. Bila air baru masuk ke tangki
sebelum fase kuras, batch dibatalkan dan diulang setelah aliran kembali normal (isi tangki berubah).
"""
from dataclasses import dataclass

from .kimia import Air, campur, konduktivitas_us_cm, ph
from .spektral import ptco_acuan
from .tampilan import ALBEDO_DASAR, srgb
from .verifikasi import KriteriaLepas, nilai_kelas

AMBANG_ALARM = 0.8   # isi tangki > 80% -> alarm operator + permintaan pengurangan debit (§4.3)


@dataclass
class Konfigurasi:
    L: float = 31.0               # m, saluran titik ukur -> gerbang (contoh L_min §4.2)
    v: float = 0.8                # m/s (contoh §4.2)
    dx: float = 1.0               # m per sel
    x_sensor: float = 2.0         # m dari ujung IPAL
    debit_m3_hari: float = 1200.0 # contoh §4.3
    t_aktuasi: float = 20.0       # s, pintu bergerak penuh (contoh §4.2)
    kapasitas_tangki_m3: float = 150.0
    gerbang_awal: str = "lepas"   # posisi awal; sim_mqtt memakai "alih" (default fail-safe L0)
    olah_otomatis: bool = False   # jalankan siklus olah batch tangki
    metode_dosing: str = "jartest"   # atau "pid" (baseline)
    galat_sampel: float = 0.05
    q_kuras_m3_jam: float = 100.0    # pompa pengosongan tangki (ASUMSI)
    tunda_olah_s: float = 60.0       # gerbang harus "lepas" penuh selama ini sebelum batch dimulai
    seed: int | None = None

    @property
    def dt(self):
        return self.dx / self.v

    @property
    def q(self):  # m³/s
        return self.debit_m3_hari / 86400


POSISI = {"lepas": 0.0, "alih": 1.0}
_BM = KriteriaLepas(k=1.0, margin_ph=0.0)


def nilai_air(air: Air) -> dict:
    return {"ph": ph(air), "suhu_c": air.suhu, "warna_ptco": ptco_acuan(air.zat_warna),
            "cod_mg_l": air.cod_mg_l, "tss_mg_l": air.tss_mg_l}


class Simulator:
    def __init__(self, cfg: Konfigurasi, sumber):
        self.cfg, self.sumber = cfg, sumber
        n = round(cfg.L / cfg.dx)
        assert n >= 2 and 0 <= cfg.x_sensor < cfg.L
        self.i_sensor = int(cfg.x_sensor / cfg.dx)
        self.sel = [self._sel(sumber(0.0))] * n   # sel[0] = dekat IPAL, sel[-1] = di gerbang
        self.t = 0.0
        self.posisi = self.target = POSISI[cfg.gerbang_awal]
        self.tangki_m3, self.tangki_air = 0.0, None
        self.total = dict(sungai_m3=0.0, sungai_tidak_memenuhi_m3=0.0, tangki_m3=0.0, luapan_m3=0.0,
                          dilepas_setelah_olah_m3=0.0, salah_lepas_m3=0.0, kembali_ipal_m3=0.0,
                          batch_selesai=0, batch_batal=0, uji_lab=0, alarm_tangki=0, basa_mol=0.0, asam_mol=0.0,
                          pac_al_g=0.0)
        self.fase, self.antrian, self.sisa_fase, self.batch = "menampung", [], 0.0, None
        self._lepas_sejak = None
        self._alarm = False
        self._n_batch = 0

    def _sel(self, air):
        nilai = nilai_air(air)
        ok = "gagal" not in nilai_kelas(nilai, self.cfg.debit_m3_hari, _BM).values()
        return air, nilai["ph"], ok

    def perintah_gerbang(self, target: str):
        self.target = POSISI[target]

    # --- siklus olah tangki --------------------------------------------------------------------------------
    def _mulai_olah(self):
        from .olah import olah_batch   # impor lambat: olah -> dosing -> kimia (hindari siklus impor)
        c = self.cfg
        self._n_batch += 1
        seed = None if c.seed is None else c.seed * 1000 + self._n_batch
        h = olah_batch(self.tangki_air, c.debit_m3_hari, seed=seed, metode=c.metode_dosing, galat_sampel=c.galat_sampel)
        self.batch, self._vol_batch = h, self.tangki_m3   # batch dibatalkan bila ada air masuk, jadi volume tetap
        kuras =self.tangki_m3 / (c.q_kuras_m3_jam / 3600)
        tujuan = "kuras_sungai" if h.verifikasi["keputusan"] == "lepas" else "kuras_ipal"
        self.antrian = [(f, d) for f, d in h.fase_s.items() if d > 0] + [(tujuan, kuras)]
        self._fase_berikut()

    def _fase_berikut(self):
        if not self.antrian:
            self.fase, self.batch = "menampung", None
            return
        self.fase, self.sisa_fase = self.antrian.pop(0)
        if self.fase.startswith("kuras"):
            self.tangki_air = self.batch.air_akhir   # isi tangki = hasil olah

    def _batalkan(self):
        self.total["batch_batal"] += 1
        self.fase, self.antrian, self.batch = "menampung", [], None

    def _langkah_tangki(self, dt):
        c, t = self.cfg, self.total
        if self.fase == "menampung":
            lepas_penuh = self.posisi == 0.0 and self.target == 0.0
            self._lepas_sejak = (self._lepas_sejak if self._lepas_sejak is not None else self.t) if lepas_penuh else None
            if (c.olah_otomatis and self.tangki_m3 > 1e-6 and self._lepas_sejak is not None
                    and self.t - self._lepas_sejak >= c.tunda_olah_s):
                self._mulai_olah()
            return
        if self.fase.startswith("kuras"):
            keluar = min(self.tangki_m3, c.q_kuras_m3_jam / 3600 * dt)
            self.tangki_m3 -= keluar
            if self.fase == "kuras_sungai":
                t["dilepas_setelah_olah_m3"] += keluar
                if "gagal" in nilai_kelas(nilai_air(self.batch.air_akhir), c.debit_m3_hari, _BM).values():
                    t["salah_lepas_m3"] += keluar        # RQ1: dilepas padahal nilai sebenarnya > baku mutu
            else:
                t["kembali_ipal_m3"] += keluar
            if self.tangki_m3 <= 1e-9:
                self.tangki_m3, self.tangki_air = 0.0, None
                h = self.batch
                t["batch_selesai"] += 1
                t["uji_lab"] += h.verifikasi["hasil_lab"] is not None
                t["basa_mol"] += h.basa_mmol_l * 1e-3 * 1e3 * self._vol_batch   # mmol/L × m³ × 1000 L/m³
                t["asam_mol"] += h.asam_mmol_l * 1e-3 * 1e3 * self._vol_batch
                t["pac_al_g"] += (h.dosis_al_mg_l or 0) * self._vol_batch          # mg/L × m³ = g
                self.antrian = []
                self._fase_berikut()
            return
        self.sisa_fase -= dt
        if self.sisa_fase <= 0:
            self._fase_berikut()

    # --- langkah utama -------------------------------------------------------------------------------------
    def langkah(self):
        c, dt = self.cfg, self.cfg.dt
        self.t += dt
        keluar, ph_keluar, ok_keluar = self.sel.pop()
        self.sel.insert(0, self._sel(self.sumber(self.t)))

        # gerbang bergerak menuju target dengan laju 1/t_aktuasi
        langkah_maks = dt / c.t_aktuasi if c.t_aktuasi > 0 else 1.0
        self.posisi += max(-langkah_maks, min(langkah_maks, self.target - self.posisi))

        vol = c.q * dt
        ke_tangki = vol * self.posisi
        if self.fase.startswith("kuras"):
            ruang = 0.0                 # tangki sedang dikuras: aliran alih tidak bisa ditampung
        else:
            ruang = c.kapasitas_tangki_m3 - self.tangki_m3
        luapan = max(0.0, ke_tangki - ruang)   # tangki penuh -> sisa ke sungai (dicatat, S7)
        ke_tangki -= luapan
        ke_sungai = vol - ke_tangki
        if ke_tangki > 0:
            if self.fase != "menampung":
                self._batalkan()        # isi tangki berubah -> hasil jar-test batch ini tidak berlaku lagi
            bagian = [(ke_tangki, keluar)] + ([(self.tangki_m3, self.tangki_air)] if self.tangki_m3 > 0 else [])
            self.tangki_air = campur(bagian)
            self.tangki_m3 += ke_tangki
        t = self.total
        t["sungai_m3"] += ke_sungai
        t["tangki_m3"] += ke_tangki
        t["luapan_m3"] += luapan
        if not ok_keluar:
            t["sungai_tidak_memenuhi_m3"] += ke_sungai

        alarm = self.tangki_m3 > AMBANG_ALARM * c.kapasitas_tangki_m3
        if alarm and not self._alarm:
            t["alarm_tangki"] += 1
        self._alarm = alarm
        self._langkah_tangki(dt)

    def kebenaran(self) -> dict:
        """Ground truth (untuk node sensor virtual dan evaluasi; dashboard/AI tidak boleh memakainya)."""
        air, ph_, _ = self.sel[self.i_sensor]
        b = self.batch
        return {
            "t": round(self.t, 3),
            "titik_ukur": {"ph": ph_, "suhu": air.suhu, "debit_m3_hari": self.cfg.debit_m3_hari,
                           "turbiditas_ntu": air.turbiditas_ntu, "warna_ptco": ptco_acuan(air.zat_warna),
                           "konduktivitas_us_cm": konduktivitas_us_cm(air), "busa": air.busa,
                           "zat_warna": air.zat_warna, "cod_mg_l": air.cod_mg_l, "tss_mg_l": air.tss_mg_l},
            # warna tampak dari spektrum zat warna (tampilan.py); busa = tutupan permukaan. Hanya untuk scene 3D.
            "tampilan": {"saluran": srgb(air.zat_warna, albedo=ALBEDO_DASAR), "busa": air.busa,
                         "tangki": srgb(self.tangki_air.zat_warna, albedo=ALBEDO_DASAR) if self.tangki_air else None},
            "gerbang": {"posisi": self.posisi, "target": self.target},
            "tangki": {"isi_m3": self.tangki_m3, "kapasitas_m3": self.cfg.kapasitas_tangki_m3,
                       "ph": ph(self.tangki_air) if self.tangki_air else None},
            "olah": {"fase": self.fase, "sisa_s": max(0.0, self.sisa_fase), "alarm": self._alarm,
                     "keputusan": b.verifikasi["keputusan"] if b else None,
                     "dosis_al_mg_l": b.dosis_al_mg_l if b else None,
                     "basa_mmol_l": b.basa_mmol_l if b else None,
                     "kelas_sensor": b.verifikasi["kelas_sensor"] if b else None,
                     "uji_lab": b is not None and b.verifikasi["hasil_lab"] is not None},
            "total": dict(self.total),
        }


def jalankan(cfg: Konfigurasi, sumber, durasi_s: float, kendali=None):
    """Jalankan offline. `kendali(sim)` dipanggil tiap langkah (tempat interlock L1)."""
    sim = Simulator(cfg, sumber)
    while sim.t < durasi_s:
        if kendali:
            kendali(sim)
        sim.langkah()
    return sim
