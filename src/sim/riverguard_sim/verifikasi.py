"""Verifikasi batch sebelum dilepas (spek pivot §5.2–5.3): kriteria lepas pH/TSS dengan margin k dan zona abu-abu,
pemicu logam yang mewajibkan uji lab Fe/Mn, dan laboratorium virtual dengan jeda + galat.

Baku mutu: Kepmen LH 113/2003 air limbah pertambangan batubara [R1]: pH 6–9, TSS 400 (penambangan) / 200
(pengolahan/pencucian), Fe total 7, Mn total 4 mg/L. Fe/Mn tidak terukur online: hanya dari lab.
"""
import random
from dataclasses import dataclass, field

# persentil 99 oranye_indeks 153 citra latih tanpa Fe(OH)₃ (data/citra seed 1; cv.json oranye_ambang, Task 9). Syarat §5.6
# "di atas persentil 99 air normal S9" terpenuhi: indeks maks deret air normal (Fe(OH)₃ 0,5 mg/L) 0,111 (seed 2), 0,14 (seed 1)
ORANYE_AMBANG = 0.188
LOGAM = ("fe", "mn")
DARI_SENSOR = ("ph", "tss")
# pemicu logam yang menahan batch sampai hasil lab (§5.3); "lab_harian" = hasil lab harian terakhir melanggar, diberi
# simulator ke batch berikutnya ("batch berikutnya wajib lab")
MENAHAN = frozenset({"ph", "konduktivitas", "kamera", "lab_harian"})


TSS_KELAS = {"penambangan": 400, "pengolahan": 200}


def baku_mutu(kelas: str = "penambangan") -> dict:
    if kelas not in TSS_KELAS:
        raise ValueError(f"kelas {kelas!r} tidak dikenal; pilihan: {', '.join(TSS_KELAS)}")
    return {"ph": (6.0, 9.0), "tss": TSS_KELAS[kelas], "fe": 7.0, "mn": 4.0}


@dataclass
class KriteriaLepas:
    k: float = 0.85            # 0,8–0,9 (asumsi desain, masukan mentor Checkpoint 2)
    margin_ph: float = 0.3     # "untuk pH: di dalam rentang dengan margin" (§4.4); sama dengan margin L1
    margin_lab: float = 1.0    # hasil lab harus ≤ margin_lab × BM; 1,0 = dibandingkan langsung dengan baku mutu
    ulangan_lab: int = 1       # 2 = uji duplo, keputusan dari rata-rata
    lab_semua: bool = False    # True = batch yang masuk lab diuji untuk semua parameter, bukan hanya yang abu-abu
    k_per: dict = field(default_factory=dict)  # k khusus per parameter, mis. {"tss": 0.7} untuk estimasi yang lebih bergalat
    pemicu_konduktivitas: float = 0.5   # lonjakan κ > +50 % dari median 1 jam memicu lab Fe/Mn (ASUMSI, §5.3)
    jam_lab_fe_mn: float = 24.0         # swapantau harian Fe/Mn (pengetatan RIVER-GUARD, ASUMSI, §5.3)

    def __post_init__(self):
        if self.ulangan_lab < 1:
            raise ValueError(f"ulangan_lab harus ≥ 1, bukan {self.ulangan_lab}")


def kelas_parameter(nama, nilai, bm, kr: KriteriaLepas) -> str:
    """'lolos' (≤ k × BM), 'abu' (k × BM < nilai ≤ BM), atau 'gagal' (> BM)."""
    if nama == "ph":
        lo, hi = bm
        if lo + kr.margin_ph <= nilai <= hi - kr.margin_ph:
            return "lolos"
        return "abu" if lo <= nilai <= hi else "gagal"
    if nilai <= kr.k_per.get(nama, kr.k) * bm:
        return "lolos"
    return "abu" if nilai <= bm else "gagal"


def nilai_kelas(nilai: dict, kelas: str = "penambangan", kr: KriteriaLepas = KriteriaLepas()) -> dict:
    bm = baku_mutu(kelas)
    return {n: kelas_parameter(n, v, bm[n], kr) for n, v in nilai.items() if n in bm}


def keputusan_sensor(kelas: dict) -> str:
    """Dari hasil sensor: 'lepas', 'lab' (ada parameter di zona abu-abu), atau 'kembali' (ke KP1, olah ulang)."""
    if "gagal" in kelas.values():
        return "kembali"
    return "lab" if "abu" in kelas.values() else "lepas"


def pemicu_logam(ph_min: float, kond_rasio: float, oranye: float, umur_lab_s: float, kr: KriteriaLepas) -> set[str]:
    """Pemicu uji lab Fe/Mn selama batch (§5.3). kond_rasio = κ / median κ 1 jam; umur_lab_s = umur hasil lab Fe/Mn
    terakhir. "harian" hanya menjadwalkan sampel; tiga lainnya menahan batch sampai hasil lab keluar."""
    return {n for n, aktif in (("ph", ph_min < baku_mutu()["ph"][0]), ("konduktivitas", kond_rasio > 1 + kr.pemicu_konduktivitas),
                               ("kamera", oranye > ORANYE_AMBANG), ("harian", umur_lab_s > kr.jam_lab_fe_mn * 3600))
            if aktif}


class LabVirtual:
    """Uji laboratorium. Jeda pH/TSS 2,5–3 jam (TSS gravimetri: pengeringan 103–105 °C + pendinginan + penimbangan;
    ASUMSI). Jeda bila ada Fe/Mn (spektrofotometri/AAS) 2–4 jam (ASUMSI, §5.3). Galat relatif 5 % (ASUMSI)."""

    def __init__(self, jeda_s=(2.5 * 3600, 3.0 * 3600), galat_relatif_sd=0.05, seed=None,
                 jeda_logam_s=(2.0 * 3600, 4.0 * 3600)):
        self.jeda_s, self.jeda_logam_s, self.galat = jeda_s, jeda_logam_s, galat_relatif_sd
        self._rng = random.Random(seed)
        self.jumlah_uji = 0     # tiap uji menghasilkan sisa pereaksi B3 (masukan mentor; untuk biaya RQ2)

    def uji(self, nilai_benar: dict, parameter: list[str]) -> tuple[float, dict]:
        """-> (jeda_s, hasil). Hanya parameter yang diminta yang diukur."""
        self.jumlah_uji += 1
        jeda = self._rng.uniform(*(self.jeda_logam_s if set(parameter) & set(LOGAM) else self.jeda_s))
        hasil = {n: nilai_benar[n] * (1 + self._rng.gauss(0, self.galat)) if n != "ph" else nilai_benar[n]
                 for n in parameter}
        return jeda, hasil


def verifikasi(nilai_sensor: dict, nilai_benar: dict, kelas: str, lab: LabVirtual,
               kr: KriteriaLepas = KriteriaLepas(), pemicu: set[str] = frozenset()) -> dict:
    """Satu verifikasi batch. nilai_sensor: ph, tss (mg/L); nilai_benar: ph, tss, fe, mn (mg/L total), hanya dipakai
    lab virtual (meniru sampel yang diuji). keputusan = keputusan saat verifikasi ('lab'/'tahan' = batch ditahan
    selama uji_lab["jeda_s"]); keputusan_akhir = setelah hasil lab ('lepas' atau 'kembali' ke KP1).
    Pemicu "harian" saja: bila sensor 'lepas', batch dilepas dan uji_lab hanya untuk tindak lanjut
    (lab_tanpa_tahan); bila sensor 'lab' (zona abu-abu), fe/mn ikut diuji dalam uji yang sama sehingga jeda bisa
    sampai 4 jam; bila sensor 'kembali', batch dikembalikan dan sampel harian tidak diambil dari batch ini."""
    kls = nilai_kelas({n: v for n, v in nilai_sensor.items() if n in DARI_SENSOR}, kelas, kr)   # Fe/Mn bukan dari sensor
    k = keputusan_sensor(kls)
    menahan = bool(pemicu & MENAHAN)
    out = {"keputusan": k, "keputusan_akhir": k, "kelas": kls, "uji_lab": None, "pemicu_logam": sorted(pemicu),
           "lab_tanpa_tahan": False}
    if k == "kembali" or not (k == "lab" or pemicu):
        return out
    if menahan:
        k = out["keputusan"] = "tahan"
    parameter = [n for n, c in kls.items() if kr.lab_semua or c == "abu"] + (list(LOGAM) if pemicu else [])
    uji = [lab.uji(nilai_benar, parameter) for _ in range(kr.ulangan_lab)]   # duplo bersamaan: jeda = yang terlama
    hasil = {n: sum(h[n] for _, h in uji) / len(uji) for n in parameter}
    bm = baku_mutu(kelas)
    acuan_lab = KriteriaLepas(k=kr.margin_lab, margin_ph=0.0)   # tanpa k_per: margin lab sama untuk semua
    lolos = all(kelas_parameter(n, v, bm[n], acuan_lab) == "lolos" for n, v in hasil.items())
    out["uji_lab"] = {"parameter": parameter, "jeda_s": max(j for j, _ in uji), "hasil": hasil,
                      "keputusan": "lepas" if lolos else "kembali"}
    if k == "lepas":    # hanya pemicu harian: batch sudah dilepas, hasil lab untuk tindak lanjut (§5.3)
        out["lab_tanpa_tahan"] = True
    else:
        out["keputusan_akhir"] = out["uji_lab"]["keputusan"]
    return out
