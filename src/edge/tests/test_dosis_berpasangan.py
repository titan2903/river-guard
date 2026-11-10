from types import SimpleNamespace as H

from riverguard_edge.dosis_ml import ACUAN, berpasangan


def test_berpasangan_tanda_selisih_dan_p():
    ref = [H(waktu_s=600.0 + i, basa_mmol_l=1.0, asam_mmol_l=0.0) for i in range(12)]
    lambat = [H(waktu_s=h.waktu_s + 600 + 60 * i, basa_mmol_l=1.0, asam_mmol_l=0.0) for i, h in enumerate(ref)]
    b = {r["besaran"]: r for r in berpasangan({"kasus": {ACUAN: ref, "lambat": lambat}})}
    assert b["waktu (menit)"]["selisih_median"] > 0 and b["waktu (menit)"]["p"] < 0.01
    assert b["waktu (menit)"]["metode_lebih_kecil"] == 0
    assert b["bahan kimia (mmol/L)"]["p"] == 1.0       # selisih nol semua
