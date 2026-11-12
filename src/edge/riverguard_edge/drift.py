"""Deteksi kesehatan sensor pH di L2 (proposal §4.6 baris drift/fouling; skenario S5, S6).

Masukan per telemetri: t (s), pH, konduktivitas (µS/cm), dari node sensor (field `ph`, `konduktivitas_us_cm`).
Tiga aturan, semua ambang = ASUMSI desain (dipilih sebelum evaluasi, lihat AMBANG):

1. macet    : simpangan baku pH pada jendela 40 s < 0,25 × derau normal sensor (0,02 pH). Sensor sehat selalu berderau.
2. drift    : konsistensi silang pH–konduktivitas. pH air hanya berubah bila asam/basa (ion) masuk, dan itu mengubah
              konduktivitas. Acuan = rata-rata 2 menit (pH, κ). Bila κ bergeser > 3 µS/cm dari acuan, air dianggap
              berubah: acuan dihapus dan baru diambil lagi setelah κ stabil 5 menit (pH sensor yang lambat sempat
              menyusul). Bila pH bergeser > 0,3 dari acuan sementara κ tetap, pergeseran pH
              dianggap berasal dari sensor. Acuan tidak berjendela, jadi drift selambat apa pun terkumpul.
              Batasan: pertukaran CO₂ dengan udara (mengubah pH hampir tanpa mengubah κ) tidak dimodelkan.
   Opsi elektroda ganda (ph_b diberikan): drift = selisih rata-rata 2 menit pH elektroda A dan B > 0,3 selama
              ≥ 5 menit berturut-turut. Perubahan air memengaruhi kedua elektroda sama besar, jadi aturan ini tidak
              bergantung pada konduktivitas. Dua elektroda hanya menunjukkan bahwa bacaan tidak cocok, tidak menunjukkan
              mana yang salah; keputusan L2 tetap alih + alarm perawatan.
3. fouling  : waktu respons. Saat konduktivitas melompat (> 50 µS/cm dalam 10 s: air berubah), ukur waktu sampai pH
              mencapai 90% perubahannya. Bila t90 pH > 2 × t90 desain (15 s, §4.2) -> respons melambat.

Pemakaian: d = DeteksiSensor(); d.proses(t, ph, ec) -> set status aktif, mis. {"drift"}.
"""
import statistics as st
from collections import deque

AMBANG = {
    "macet_jendela_s": 40, "macet_sd": 0.005,
    "drift_rata_s": 120, "drift_ph": 0.3, "drift_ec": 3.0, "drift_tenang_s": 300, "ganda_tahan_s": 300,
    "lompat_ec": 50.0, "lompat_dt_s": 10, "respons_tunggu_s": 150, "t90_desain_s": 15.0, "t90_faktor": 2.0,
}


class DeteksiSensor:
    def __init__(self, ambang=None):
        self.a = {**AMBANG, **(ambang or {})}
        self.buf = deque()            # (t, ph, ec), cukup untuk rata-rata 2 menit dan pengukuran respons
        self.acuan = None             # (pH, κ) rata-rata saat air terakhir dianggap berubah
        self.pendek = deque()         # jendela macet
        self.kejadian = None          # (t_mulai, ph0) saat menunggu respons pH
        self.t90_terakhir = None
        self._t_drift = -1e18
        self._ec_tenang = None        # (t sejak κ stabil, κ rata-rata saat itu)
        self.buf_b = deque()          # (t, ph_b) elektroda kedua, bila dipasang
        self._beda_sejak = None       # t pertama selisih A–B > drift_ph
        self.aktif = set()

    @staticmethod
    def _potong(dq, t_min):
        while dq and dq[0][0] < t_min:
            dq.popleft()

    def proses(self, t: float, ph: float, ec: float, ph_b: float | None = None) -> set:
        a = self.a
        x = (t, ph, ec)
        self.buf.append(x)
        self.pendek.append(x)
        self._potong(self.buf, t - max(a["drift_rata_s"], a["respons_tunggu_s"]) - 10)
        if ph_b is not None:
            self.buf_b.append((t, ph_b))
            self._potong(self.buf_b, t - a["drift_rata_s"])
        self._potong(self.pendek, t - a["macet_jendela_s"])

        # 1. macet
        if t - self.buf[0][0] >= a["macet_jendela_s"] * 0.95 and len(self.pendek) > 2:
            self._set("macet", st.pstdev(v[1] for v in self.pendek) < a["macet_sd"])

        # 2. drift terhadap acuan (dihitung tiap 10 s; drift itu lambat)
        if ph_b is not None and t - self.buf_b[0][0] >= a["drift_rata_s"] * 0.95 and t - self._t_drift >= 10:
            self._t_drift = t
            beda = abs(st.fmean(v[1] for v in self.buf if v[0] >= t - a["drift_rata_s"]) - st.fmean(v[1] for v in self.buf_b))
            if beda <= a["drift_ph"]:
                self._beda_sejak = None
            elif self._beda_sejak is None:
                self._beda_sejak = t
            self._set("drift", self._beda_sejak is not None and t - self._beda_sejak >= a["ganda_tahan_s"])
        elif ph_b is None and t - self.buf[0][0] >= a["drift_rata_s"] and t - self._t_drift >= 10:
            self._t_drift = t
            akhir = [v for v in self.buf if v[0] >= t - a["drift_rata_s"]]
            kini = (st.fmean(v[1] for v in akhir), st.fmean(v[2] for v in akhir))
            if self._ec_tenang is None or abs(kini[1] - self._ec_tenang[1]) > a["drift_ec"]:
                self._ec_tenang, self.acuan = (t, kini[1]), None    # air berubah (atau awal)
                self._set("drift", False)
            elif self.acuan is None:
                if t - self._ec_tenang[0] >= a["drift_tenang_s"]:
                    self.acuan = kini                               # pH saat ini dianggap benar
            else:
                self._set("drift", abs(kini[0] - self.acuan[0]) > a["drift_ph"])

        # 3. fouling: t90 pH setelah lompatan konduktivitas (pembanding = bacaan tertua di jendela pendek ≥ 10 s lalu)
        if self.kejadian is None:
            lalu = next((v for v in reversed(self.pendek) if v[0] <= t - a["lompat_dt_s"]), None)
            if lalu and abs(ec - lalu[2]) > a["lompat_ec"]:
                self.kejadian = (lalu[0], lalu[1])
        elif t - self.kejadian[0] >= a["respons_tunggu_s"]:
            t_e, ph0 = self.kejadian
            seri = [v for v in self.buf if v[0] >= t_e]
            akhir = st.fmean(v[1] for v in seri[-8:])
            target = ph0 + 0.9 * (akhir - ph0)
            naik = akhir > ph0
            t90 = next((v[0] - t_e for v in seri if (v[1] >= target if naik else v[1] <= target)), None)
            if abs(akhir - ph0) > 0.5 and t90 is not None:   # perubahan pH cukup besar untuk mengukur respons
                self.t90_terakhir = t90
                self._set("fouling", t90 > a["t90_faktor"] * a["t90_desain_s"])
            self.kejadian = None
        return set(self.aktif)

    def _set(self, nama, aktif):
        (self.aktif.add if aktif else self.aktif.discard)(nama)
