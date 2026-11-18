"""Inti simulator: saluran plug-flow, gerbang dengan waktu aktuasi, kolam penaatan KP4 sebagai batch tertutup
(spek pivot §5.1, §5.10; proposal §4.2–4.5, §4.7).

Saluran dibagi sel 1 m dan langkah waktu dt = dx / v, sehingga tiap langkah air bergeser tepat satu sel
(adveksi plug-flow tanpa difusi numerik). Air tidak bereaksi di saluran, jadi pH, κ, dan status baku mutu tiap sel
dihitung sekali saat masuk. Air yang tiba di hulu = keluaran KP3 menurut skenario (KP1–KP3 tidak disimulasikan).

KP4 selalu berair sampai muka dasar (Konfigurasi.muka_dasar_m, volume mati di bawah ambang outlet); tanpa batch KP4
alir-lewat (warna dan pH = air masuk). Gerbang tertutup ("alih", posisi 1) = aliran ditahan di KP4 di atas muka dasar
(isi_m3 = volume batch di atas dasar); sensor debit (flume di S) membaca 0. KP4 penuh saat
gerbang tertutup -> pelimpah ke sungai (`luapan_m3`, S7). Debit = Konfigurasi.debit_m3_hari × faktor_debit(t)
(skenario.FAKTOR_DEBIT); kecepatan saluran tetap v (shortcut: waktu tempuh tidak bergantung debit, cukup selama
L1 diuji pada waktu tempuh rancangan).

Siklus KP4 (bila olah_otomatis): menampung -> tahap olah.olah_batch (kapur_8.5 | kapur_10.5, endap, [asam_8.5],
verifikasi; diulang sekali bila gagal) -> "lepas" (ke sungai lewat gerbang) atau "kembali" (pompa resirkulasi ke
KP1). olah_batch dipanggil sekali di awal siklus dengan pemicu logam online; fase lalu dimajukan menurut durasinya.
Bila air baru masuk ke KP4 sebelum siklus selesai, batch dibatalkan dan diulang setelah aliran kembali normal.
"""
import math
from bisect import bisect_left, insort
from collections import deque
from dataclasses import dataclass, field

from .interlock import AmbangL1, InterlockL1, ambang_l1
from .kimia import M_FE_OH3, Air, campur, konduktivitas_us_cm, ph
from .olah import nilai_benar, olah_batch
from .sensor import sensor_default
from .skenario import M_FE, M_MN
from .tampilan import srgb
from .verifikasi import KriteriaLepas, nilai_kelas, pemicu_logam

AMBANG_ALARM = 0.8   # isi KP4 ≥ 80 % -> alarm operator (§4.3; Kepmen 1827 Lamp. II: pengendalian isi ≥ 80 %)
MUKA_DASAR_M = 0.8   # m, ASUMSI: volume mati KP4 di bawah ambang outlet/penstock (kolam pengendap selalu berair)
TUTUP_LAB_HARIAN_S = 3600.0   # ASUMSI: gerbang ditutup 1 jam setelah hasil lab harian melanggar (§5.3); air tertampung = batch berikutnya
TOTAL_KONTRAK = ("kapur_kg", "flokulan_g", "lolos_m3", "luapan_m3", "lumpur_kg")   # kebenaran.total (§5.10)


@dataclass
class Konfigurasi:
    L: float = 31.0               # m, saluran titik ukur -> gerbang (contoh L_min §4.2)
    v: float = 0.8                # m/s (contoh §4.2)
    dx: float = 1.0               # m per sel
    x_sensor: float = 2.0         # m dari hulu
    debit_m3_hari: float = 5000.0 # debit rancangan satu titik penaatan [T7][T8] (§5.1)
    t_aktuasi: float = 20.0       # s, pintu bergerak penuh (contoh §4.2)
    kapasitas_kolam_m3: float = 2000.0   # volume kerja KP4 di atas muka dasar (ASUMSI, §5.1)
    luas_kolam_m2: float = 1200.0        # ASUMSI: muka air maks 0,8 + 2.000/1.200 ≈ 2,47 m (rambu duga 0–2,5 m)
    muka_dasar_m: float = MUKA_DASAR_M
    kelas: str = "penambangan"           # baku mutu TSS (verifikasi.baku_mutu)
    gerbang_awal: str = "lepas"   # posisi awal; sim_mqtt memakai "alih" (default fail-safe L0)
    olah_otomatis: bool = False   # jalankan siklus olah batch KP4
    metode_dosing: str = "jartest"   # atau "pid" (baseline)
    galat_sampel: float = 0.05
    kriteria: KriteriaLepas = field(default_factory=KriteriaLepas)
    q_kuras_m3_jam: float = 500.0    # pompa kembali KP4 -> KP1; ASUMSI
    # Lepas lewat gerbang dibatasi: PP 22/2021 Pasal 138(2)(h) angka 1 melarang pelepasan dadakan. Batas sebenarnya
    # dari persetujuan teknis; ASUMSI: pengosongan setara debit rancangan, jadi debit gerbang <= 2x rancangan.
    q_lepas_m3_jam: float = 5000.0 / 24
    tunda_olah_s: float = 60.0       # gerbang harus "lepas" penuh selama ini sebelum batch dimulai
    seed: int | None = None

    @property
    def dt(self):
        return self.dx / self.v

    @property
    def q(self):  # m³/s pada faktor debit 1
        return self.debit_m3_hari / 86400


POSISI = {"lepas": 0.0, "alih": 1.0}
_BM = KriteriaLepas(k=1.0, margin_ph=0.0)


class Simulator:
    def __init__(self, cfg: Konfigurasi, sumber, faktor_debit=None):
        self.cfg, self.sumber = cfg, sumber
        self.faktor_debit = faktor_debit or (lambda t: 1.0)
        n = round(cfg.L / cfg.dx)
        assert n >= 2 and 0 <= cfg.x_sensor < cfg.L
        self.i_sensor = int(cfg.x_sensor / cfg.dx)
        self._sel_lalu = (None, None)
        self.sel = [self._sel(sumber(0.0))] * n   # sel[0] = hulu, sel[-1] = di gerbang
        self.t = 0.0
        self.posisi = self.target = POSISI[cfg.gerbang_awal]
        self.kolam_m3, self.kolam_air = 0.0, None
        self._ph_kolam = (None, None)
        # lolos_m3 = air tidak memenuhi baku mutu (nilai benar, termasuk Fe/Mn) yang masuk sungai
        self.total = dict.fromkeys(TOTAL_KONTRAK, 0.0) | dict(
            sungai_m3=0.0, kolam_m3=0.0, dilepas_setelah_olah_m3=0.0, salah_lepas_m3=0.0, kembali_m3=0.0,
            asam_mol=0.0, batch_selesai=0, batch_batal=0, batch_kembali=0, uji_lab=0, alarm_kolam=0,
            lab_harian_gagal=0)
        self.fase, self.antrian, self.sisa_fase, self.batch = "menampung", [], 0.0, None
        self._terverifikasi = False
        self._lepas_sejak = None
        self._alarm = False
        self._n_batch = 0
        # pemicu logam online (§5.3): median κ 1 jam di S (jendela geser terurut), pH min, rasio κ maks, dan indeks
        # oranye kamera maks selama KP4 terisi. `oranye` = bacaan kamera L2 terakhir (diisi sim_mqtt; offline 0).
        self.oranye, self._oranye_maks = 0.0, 0.0
        self._n_jam = math.ceil(3600 / cfg.dt)
        self._kappa_jejak, self._kappa_urut = deque(), []
        self._ph_min, self._kond_rasio = math.inf, 0.0
        self._lab_fe_mn_t = 0.0   # ASUMSI: hasil lab Fe/Mn harian terakhir pada t = 0
        # tindak lanjut sampel harian yang tidak menahan batch (§5.3): (t hasil keluar, keputusan lab)
        self._tindak_lab, self._wajib_lab, self._tutup_lab_sampai = None, False, -math.inf
        self._lab_terakhir = None   # hasil lab Fe/Mn terakhir yang sudah keluar (panel §5.11)
        # (pH, κ) terbaca node sensor, diisi kendali_l1 / sim_mqtt; pemicu logam (a), (b) memakainya (§5.3).
        # shortcut: None (run tanpa node) -> nilai sebenarnya di S
        self.bacaan = None

    def _ok(self, air: Air) -> bool:
        return "gagal" not in nilai_kelas(nilai_benar(air), self.cfg.kelas, _BM).values()

    def _sel(self, air):
        if air is not self._sel_lalu[0]:   # sumber skenario mengembalikan objek Air yang sama selama kejadian
            b = nilai_benar(air)
            ok = "gagal" not in nilai_kelas(b, self.cfg.kelas, _BM).values()
            self._sel_lalu = (air, (air, b["ph"], ok, konduktivitas_us_cm(air)))
        return self._sel_lalu[1]

    def perintah_gerbang(self, target: str):
        self.target = POSISI[target]

    @property
    def tutup_lab(self) -> bool:
        """Gerbang ditahan "alih" karena hasil lab harian melanggar (mengesampingkan perintah L1/L2/operator)."""
        return self.t < self._tutup_lab_sampai

    def _pemicu(self) -> set[str]:
        p = pemicu_logam(self._ph_min, self._kond_rasio, self._oranye_maks, self.t - self._lab_fe_mn_t, self.cfg.kriteria)
        return p | {"lab_harian"} if self._wajib_lab else p

    # --- siklus olah KP4 -----------------------------------------------------------------------------------
    def _mulai_olah(self):
        c = self.cfg
        self._n_batch += 1
        seed = None if c.seed is None else c.seed * 1000 + self._n_batch
        h = olah_batch(self.kolam_air, c.kelas, metode=c.metode_dosing, pemicu=self._pemicu(), seed=seed,
                       kr=c.kriteria, galat_sampel=c.galat_sampel)
        self.batch, self._vol_batch, self._ok_akhir = h, self.kolam_m3, self._ok(h.air_akhir)
        v = h.verifikasi
        # shortcut: olah_batch hanya memberi total waktu per jenis; dibagi rata antar-tahap sejenis. Jeda lab terakhir
        # milik verifikasi terakhir, sisanya verifikasi siklus pertama.
        n_net = sum(s.startswith(("kapur", "asam")) for s in h.tahap)
        n_ver = h.tahap.count("verifikasi")
        akhir = v["uji_lab"]["jeda_s"] if v["uji_lab"] and not v["lab_tanpa_tahan"] else 0.0
        lab = iter([(h.t_lab_s - akhir) / max(1, n_ver - 1)] * (n_ver - 1) + [akhir])
        self.antrian = [(s, h.t_endap_s / h.tahap.count("endap") if s == "endap" else next(lab) if s == "verifikasi"
                         else h.t_netralisasi_s / n_net) for s in h.tahap]
        tujuan = "lepas" if v["keputusan_akhir"] == "lepas" else "kembali"
        self.antrian.append((tujuan, self.kolam_m3 / (self._q_kuras(tujuan) / 3600)))
        self._fase_berikut()

    def _fase_berikut(self):
        if self.fase == "verifikasi" and all(f != "verifikasi" for f, _ in self.antrian):   # hasil lab keluar
            lab = self.batch.verifikasi["uji_lab"]
            if lab and "fe" in lab["parameter"] and not self.batch.verifikasi["lab_tanpa_tahan"]:
                self._lab_terakhir = lab
        if not self.antrian:
            self.fase, self.batch, self._terverifikasi = "menampung", None, False
            return
        self.fase, self.sisa_fase = self.antrian.pop(0)
        # hasil verifikasi baru tampak sejak verifikasi terakhir dimulai (bukan sejak batch dihitung)
        self._terverifikasi |= self.fase == "verifikasi" and all(f != "verifikasi" for f, _ in self.antrian)
        lab = self.batch.verifikasi["uji_lab"]
        if self.fase == "verifikasi" and lab and "fe" in lab["parameter"]:
            self._lab_fe_mn_t = self.t   # sampel Fe/Mn diambil saat verifikasi (batch batal sebelumnya tidak dihitung)
            if self.batch.verifikasi["lab_tanpa_tahan"]:   # batch tetap dilepas; hasil harian keluar setelah jeda lab
                self._tindak_lab = (self.t + lab["jeda_s"], lab)
        if self._terverifikasi:
            # isi KP4 = hasil olah sejak verifikasi terakhir (shortcut: olah_batch tidak memberi isi antar-tahap, jadi
            # pH/warna KP4 sebelum itu = air masuk)
            self.kolam_air = self.batch.air_akhir

    def _q_kuras(self, fase):
        c = self.cfg
        return c.q_kuras_m3_jam if fase == "kembali" else min(c.q_kuras_m3_jam, c.q_lepas_m3_jam)

    def _batalkan(self):
        self.total["batch_batal"] += 1
        self.fase, self.antrian, self.batch, self._terverifikasi = "menampung", [], None, False

    def _langkah_kolam(self, dt):
        c, t = self.cfg, self.total
        if self.fase == "menampung":
            lepas_penuh = self.posisi == 0.0 and self.target == 0.0
            self._lepas_sejak = (self._lepas_sejak if self._lepas_sejak is not None else self.t) if lepas_penuh else None
            if (c.olah_otomatis and self.kolam_m3 > 1e-6 and self._lepas_sejak is not None
                    and self.t - self._lepas_sejak >= c.tunda_olah_s):
                self._mulai_olah()
            return
        if self.fase in ("lepas", "kembali"):
            keluar = min(self.kolam_m3, self._q_kuras(self.fase) / 3600 * dt)
            self.kolam_m3 -= keluar
            if self.fase == "lepas":
                t["dilepas_setelah_olah_m3"] += keluar
                if not self._ok_akhir:
                    t["salah_lepas_m3"] += keluar        # RQ1: dilepas padahal nilai sebenarnya > baku mutu
                    t["lolos_m3"] += keluar
            else:
                t["kembali_m3"] += keluar
            if self.kolam_m3 <= 1e-9:
                h, v = self.batch, self._vol_batch
                t["batch_selesai"] += 1
                t["batch_kembali"] += self.fase == "kembali"
                t["uji_lab"] += h.verifikasi["uji_lab"] is not None
                t["kapur_kg"] += h.kapur_g_l * v          # g/L = kg/m³
                t["flokulan_g"] += h.flokulan_mg_l * v    # mg/L × m³ = g
                t["lumpur_kg"] += h.lumpur_kg_m3 * v
                t["asam_mol"] += h.asam_mmol_l * v        # mmol/L × m³ = mol
                self.kolam_m3, self.kolam_air = 0.0, None
                self._ph_min, self._kond_rasio, self._oranye_maks = math.inf, 0.0, 0.0
                self._wajib_lab &= "lab_harian" not in h.verifikasi["pemicu_logam"]   # batch wajib lab sudah diuji
                self.antrian = []
                self._fase_berikut()
            return
        self.sisa_fase -= dt
        if self.sisa_fase <= 0:
            self._fase_berikut()

    # --- langkah utama -------------------------------------------------------------------------------------
    def langkah(self):
        c, dt, t = self.cfg, self.cfg.dt, self.total
        self.t += dt
        keluar, _, ok_keluar, _ = self.sel.pop()
        self.sel.insert(0, self._sel(self.sumber(self.t)))

        if self._tindak_lab and self.t >= self._tindak_lab[0]:
            self._lab_terakhir = self._tindak_lab[1]
            if self._lab_terakhir["keputusan"] == "kembali":   # hasil harian melanggar: gerbang ditutup, batch berikutnya wajib lab
                self._wajib_lab, self._tutup_lab_sampai = True, self.t + TUTUP_LAB_HARIAN_S
                t["lab_harian_gagal"] += 1
            self._tindak_lab = None

        # gerbang bergerak menuju target dengan laju 1/t_aktuasi
        langkah_maks = dt / c.t_aktuasi if c.t_aktuasi > 0 else 1.0
        target = POSISI["alih"] if self.tutup_lab else self.target
        self.posisi += max(-langkah_maks, min(langkah_maks, target - self.posisi))

        _, ph_s, _, kappa = self.sel[self.i_sensor]
        if self.bacaan:
            ph_s, kappa = self.bacaan
        self._kappa_jejak.append(kappa)
        insort(self._kappa_urut, kappa)
        if len(self._kappa_jejak) > self._n_jam:
            self._kappa_urut.pop(bisect_left(self._kappa_urut, self._kappa_jejak.popleft()))

        vol = c.q * self.faktor_debit(self.t) * dt
        ke_kolam = vol * self.posisi
        luapan = max(0.0, ke_kolam - (c.kapasitas_kolam_m3 - self.kolam_m3))   # KP4 penuh -> pelimpah ke sungai (S7)
        ke_kolam -= luapan
        ke_sungai = vol - ke_kolam
        if ke_kolam > 0:
            if self.fase != "menampung":
                self._batalkan()        # isi KP4 berubah -> hasil jar-test batch ini tidak berlaku lagi
            median = self._kappa_urut[len(self._kappa_urut) // 2]
            self._ph_min = min(self._ph_min, ph_s)
            self._kond_rasio = max(self._kond_rasio, kappa / median if median > 0 else 1.0)
            self._oranye_maks = max(self._oranye_maks, self.oranye)
            bagian = [(ke_kolam, keluar)] + ([(self.kolam_m3, self.kolam_air)] if self.kolam_m3 > 0 else [])
            self.kolam_air = campur(bagian)
            self.kolam_m3 += ke_kolam
        t["sungai_m3"] += ke_sungai
        t["kolam_m3"] += ke_kolam
        t["luapan_m3"] += luapan
        if not ok_keluar:
            t["lolos_m3"] += ke_sungai

        alarm = self.kolam_m3 >= AMBANG_ALARM * c.kapasitas_kolam_m3
        if alarm and not self._alarm:
            t["alarm_kolam"] += 1
        self._alarm = alarm
        self._langkah_kolam(dt)

    def _ph_kolam_kini(self):
        if self.kolam_air is not self._ph_kolam[0]:
            self._ph_kolam = (self.kolam_air, ph(self.kolam_air) if self.kolam_air else None)
        return self._ph_kolam[1]

    def kebenaran(self) -> dict:
        """Ground truth (spek §5.10; untuk node sensor virtual, evaluasi, scene 3D; dashboard/AI tidak boleh memakainya)."""
        c, b = self.cfg, self.batch
        air, ph_, _, kappa = self.sel[self.i_sensor]
        muka = c.muka_dasar_m + self.kolam_m3 / c.luas_kolam_m2
        warna = srgb(air)
        v = b.verifikasi if b and self._terverifikasi else None
        lab = v and v["uji_lab"]
        kolam = self.kolam_air if self.kolam_air and (self.posisi >= 0.5 or self._terverifikasi) else None
        if lab and self.fase == "verifikasi":
            lab = {**lab, "hasil": None, "keputusan": None}   # sampel sedang di lab
        return {
            "t": round(self.t, 3),
            "titik_ukur": {"ph": ph_, "debit_m3_hari": c.debit_m3_hari * self.faktor_debit(self.t) * (1 - self.posisi),
                           "turbiditas_ntu": air.turbiditas_ntu, "tss_mg_l": air.tss_mg_l, "konduktivitas_us_cm": kappa,
                           "fe_mg_l": (air.fe2 + air.fe3 + air.fe_oh3) * M_FE * 1000,
                           "mn_mg_l": (air.mn2 + air.mn_endap) * M_MN * 1000,
                           "fe_oh3_mg_l": air.fe_oh3 * M_FE_OH3 * 1000, "muka_air_m": muka},
            # warna tampak (tampilan.py, ASUMSI); hanya untuk scene 3D dan citra kamera virtual
            # permukaan KP4 = batch saat gerbang menahan atau setelah verifikasi (hasil olah), selain itu air alir-lewat
            # (shortcut: batch yang sedang diolah saat gerbang terbuka tidak tampak; cukup selama warna KP4 hanya untuk
            # scene/kamera, ganti dengan campuran volume dasar + batch bila kamera dipakai menilai hasil olah)
            # tss_* = TSS benar air yang tampak (opasitas scene), sama aturannya dengan warna
            "tampilan": {"saluran": warna, "kolam": srgb(kolam) if kolam else warna, "tss_saluran": air.tss_mg_l,
                         "tss_kolam": kolam.tss_mg_l if kolam else air.tss_mg_l},
            "gerbang": {"posisi": self.posisi, "target": POSISI["alih"] if self.tutup_lab else self.target},
            "kolam": {"isi_m3": self.kolam_m3, "kapasitas_m3": c.kapasitas_kolam_m3,
                      "ph": self._ph_kolam_kini() if self.kolam_air else ph_,
                      "muka_air_m": muka},
            # alarm_operator: verifikasi gagal dua siklus, batch dipompa kembali ke KP1 (§5.8)
            "olah": {"fase": self.fase, "alarm": self._alarm, "alarm_operator": self.fase == "kembali",
                     "sisa_s": (self.kolam_m3 / (self._q_kuras(self.fase) / 3600) if self.fase in ("lepas", "kembali")
                                else max(0.0, self.sisa_fase) if b else 0.0),
                     "keputusan": v and (v["keputusan_akhir"] if self.fase in ("lepas", "kembali") else v["keputusan"]),
                     "kapur_g_l": b.kapur_g_l if b else None, "flokulan_mg_l": b.flokulan_mg_l if b else None,
                     "kelas_sensor": v and v["kelas"], "uji_lab": lab, "lab_terakhir": self._lab_terakhir,
                     "pemicu_logam": b.verifikasi["pemicu_logam"] if b else sorted(self._pemicu())},
            "total": {k: self.total[k] for k in TOTAL_KONTRAK},
        }


def kendali_l1(seed=0, fouling=1.0, ambang: AmbangL1 | None = None):
    """Sensor virtual + interlock L1 seperti node_mqtt, untuk run offline (`jalankan(..., kendali)`).
    fouling = pengali t90 sensor pH dan turbiditas (S10). ambang None = ambang_l1(kelas simulator) (§5.7).
    Bacaan pH dan κ juga diberikan ke simulator sebagai masukan pemicu logam (sim.bacaan)."""
    sen, l1 = sensor_default(seed), None
    for n in ("ph", "turbiditas"):
        sen[n].faktor_fouling = fouling

    def k(sim):
        nonlocal l1
        l1 = l1 or InterlockL1(ambang or ambang_l1(sim.cfg.kelas))
        tu, dt = sim.kebenaran()["titik_ukur"], sim.cfg.dt
        ph_ = sen["ph"].baca(tu["ph"], dt)
        sim.bacaan = (ph_, sen["konduktivitas"].baca(tu["konduktivitas_us_cm"], dt))
        keputusan, _ = l1.proses(sim.t, {"ph": ph_, "turbiditas_ntu": sen["turbiditas"].baca(tu["turbiditas_ntu"], dt)})
        if keputusan:
            sim.perintah_gerbang(keputusan)
    return k


def jalankan(cfg: Konfigurasi, sumber, durasi_s: float, kendali=None, faktor_debit=None):
    """Jalankan offline. `kendali(sim)` dipanggil tiap langkah (tempat interlock L1)."""
    sim = Simulator(cfg, sumber, faktor_debit)
    while sim.t < durasi_s:
        if kendali:
            kendali(sim)
        sim.langkah()
    return sim
