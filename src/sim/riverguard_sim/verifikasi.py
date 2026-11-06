"""Verifikasi batch sebelum dilepas (proposal §4.3–4.4): kriteria lepas dengan margin k, zona abu-abu,
dan laboratorium virtual dengan jeda + galat.

Baku mutu: Permen LH 12/2025 Lampiran I, IPAL sistem tersendiri [R2]. Debit tepat 100 atau 1.000 m³/hari
tidak punya kelas di Lampiran I; di sini memakai kelas yang lebih ketat (asumsi, §4.4).
"""
import random
from dataclasses import dataclass


def baku_mutu(debit_m3_hari: float) -> dict:
    if debit_m3_hari < 100:
        cod, tss = 150, 50
    elif debit_m3_hari < 1000:     # 100 ≤ x < 1.000 -> kelas 100–1.000 (debit 100 = kelas lebih ketat)
        cod, tss = 125, 40
    else:                          # ≥ 1.000 -> kelas > 1.000 (debit 1.000 = kelas lebih ketat)
        cod, tss = 115, 30
    return {"ph": (6.0, 9.0), "suhu_c": 38.0, "warna_ptco": 200.0, "cod_mg_l": cod, "tss_mg_l": tss}


@dataclass
class KriteriaLepas:
    k: float = 0.85            # 0,8–0,9 (asumsi desain, masukan mentor Checkpoint 2)
    margin_ph: float = 0.3     # "untuk pH: di dalam rentang dengan margin" (§4.4); sama dengan margin L1


def kelas_parameter(nama, nilai, bm, kr: KriteriaLepas) -> str:
    """'lolos' (≤ k × BM), 'abu' (k × BM < nilai ≤ BM), atau 'gagal' (> BM)."""
    if nama == "ph":
        lo, hi = bm
        if lo + kr.margin_ph <= nilai <= hi - kr.margin_ph:
            return "lolos"
        return "abu" if lo <= nilai <= hi else "gagal"
    if nilai <= kr.k * bm:
        return "lolos"
    return "abu" if nilai <= bm else "gagal"


def nilai_kelas(nilai: dict, debit_m3_hari: float, kr: KriteriaLepas = KriteriaLepas()) -> dict:
    bm = baku_mutu(debit_m3_hari)
    return {n: kelas_parameter(n, v, bm[n], kr) for n, v in nilai.items() if n in bm}


def keputusan_sensor(kelas: dict) -> str:
    """Dari hasil sensor: 'lepas', 'lab' (ada parameter di zona abu-abu), atau 'tolak' (olah ulang / kembali ke IPAL)."""
    if "gagal" in kelas.values():
        return "tolak"
    return "lab" if "abu" in kelas.values() else "lepas"


class LabVirtual:
    """Uji laboratorium cepat untuk batch zona abu-abu. Jeda = COD refluks tertutup: digestasi 2 jam pada 150 °C
    [R18] + pendinginan dan pembacaan ≈ 2,5–3 jam di lokasi (§4.3). Galat relatif = asumsi (presisi metode belum
    diambil dari SNI)."""

    def __init__(self, jeda_s=(2.5 * 3600, 3.0 * 3600), galat_relatif_sd=0.05, seed=None):
        self.jeda_s, self.galat = jeda_s, galat_relatif_sd
        self._rng = random.Random(seed)
        self.jumlah_uji = 0     # tiap uji menghasilkan sisa pereaksi B3 (masukan mentor; untuk biaya RQ2)

    def uji(self, nilai_benar: dict) -> tuple[float, dict]:
        """-> (jeda_s, hasil). Hanya parameter yang diminta yang diukur."""
        self.jumlah_uji += 1
        jeda = self._rng.uniform(*self.jeda_s)
        hasil = {n: v * (1 + self._rng.gauss(0, self.galat)) if n != "ph" else v for n, v in nilai_benar.items()}
        return jeda, hasil


def verifikasi(nilai_sensor: dict, nilai_benar: dict, debit_m3_hari: float, lab: LabVirtual,
               kr: KriteriaLepas = KriteriaLepas()) -> dict:
    """Satu verifikasi batch. nilai_benar hanya dipakai oleh lab virtual (meniru sampel yang diuji),
    bukan oleh keputusan langsung."""
    kelas = nilai_kelas(nilai_sensor, debit_m3_hari, kr)
    k = keputusan_sensor(kelas)
    out = {"kelas_sensor": kelas, "keputusan": k, "jeda_s": 0.0, "hasil_lab": None}
    if k == "lab":
        abu = {n: nilai_benar[n] for n, c in kelas.items() if c == "abu"}
        jeda, hasil = lab.uji(abu)
        bm = baku_mutu(debit_m3_hari)
        lolos_lab = all(kelas_parameter(n, v, bm[n], KriteriaLepas(k=1.0, margin_ph=0.0)) != "gagal"
                        for n, v in hasil.items())   # lab = ukuran acuan: cukup ≤ baku mutu
        out.update(jeda_s=jeda, hasil_lab=hasil, keputusan="lepas" if lolos_lab else "tolak")
    return out
