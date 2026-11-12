"""Telemetri offline: air di titik ukur dari skenario simulator (src/sim) dibaca sensor virtual, tanpa MQTT.
Field `nilai` sama dengan payload telemetri/1 (docs/skema-mqtt.md), sehingga modul L2 dilatih dan dievaluasi
dengan masukan yang sama seperti saat live."""
import sys
from pathlib import Path

# shortcut: impor simulator lewat path repo (tanpa paket terpasang); ganti dengan paket bila src/sim dipaketkan
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sim"))
from riverguard_sim.kimia import konduktivitas_us_cm, ph  # noqa: E402
from riverguard_sim.sensor import SensorOrde1, sensor_default  # noqa: E402
from riverguard_sim.spektral import ptco_acuan, ptco_dari_kanal  # noqa: E402

DT = 1.25   # s, sama dengan langkah simulator (dx / v)
DEBIT = 1200.0


def telemetri(sumber, durasi_s, seed, gangguan=None, t_gangguan=0.0, setiap=1, spektral=True, ph_ganda=False):
    """Yield (t, nilai, benar). gangguan = {atribut sensor pH: nilai} mulai t_gangguan. setiap = kirim tiap N langkah
    (sensor tetap diperbarui tiap langkah). benar = nilai sebenarnya (untuk evaluasi saja). ph_ganda = elektroda pH
    kedua (field `ph_b`, model sama, derau independen); gangguan hanya dipasang pada elektroda pertama."""
    s = sensor_default(seed)
    ph_b = SensorOrde1(t90=15, derau_sd=0.02, seed=seed + 7) if ph_ganda else None
    t, i, akhir, terpasang = 0.0, 0, None, False
    while t < durasi_s:
        if gangguan and not terpasang and t >= t_gangguan:
            for k, v in gangguan.items():
                setattr(s["ph"], k, v)
            terpasang = True
        air = sumber(t)
        if akhir is None or akhir[0] is not air:   # sumber memberi objek Air yang sama selama air tidak berubah
            akhir = (air, {"ph": ph(air), "ec": konduktivitas_us_cm(air), "ptco": ptco_acuan(air.zat_warna),
                           "busa": air.busa, "zat_warna": air.zat_warna})
        _, b = akhir
        nilai = {"ph": s["ph"].baca(b["ph"], DT), "suhu_c": s["suhu"].baca(air.suhu, DT),
                 "debit_m3_hari": s["debit"].baca(DEBIT, DT), "turbiditas_ntu": s["turbiditas"].baca(air.turbiditas_ntu, DT),
                 "konduktivitas_us_cm": s["konduktivitas"].baca(b["ec"], DT)}
        if ph_b:
            nilai["ph_b"] = ph_b.baca(b["ph"], DT)
        if spektral:
            kanal = s["warna"].baca(air.zat_warna, DT)
            nilai["spektral"], nilai["warna_ptco"] = kanal, ptco_dari_kanal(kanal)
        if i % setiap == 0:
            yield t, nilai, b
        t += DT
        i += 1
