"""Telemetri offline: simulator (src/sim) dijalankan tanpa MQTT, `kebenaran.titik_ukur` dibaca sensor virtual seperti
node_mqtt. Field `nilai` sama dengan payload telemetri/1 (docs/skema-mqtt.md), sehingga modul L2 dilatih dan dievaluasi
dengan masukan yang sama seperti saat live."""
import sys
from pathlib import Path

# shortcut: impor simulator lewat path repo (tanpa paket terpasang); ganti dengan paket bila src/sim dipaketkan
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sim"))
from riverguard_sim.kimia import K_NTU  # noqa: E402
from riverguard_sim.sensor import SensorOrde1, sensor_default  # noqa: E402
from riverguard_sim.simulator import Konfigurasi, Simulator  # noqa: E402

DT = Konfigurasi().dt   # 1,25 s, langkah simulator (dx / v)
DEBIT = 5000.0          # m³/hari, = Konfigurasi.debit_m3_hari (§5.1)


def telemetri(sumber, durasi_s, seed, gangguan=None, t_gangguan=0.0, setiap=1, ph_ganda=False, faktor_debit=None,
              gerbang=None):
    """Yield (t, nilai, benar). gangguan = {nama sensor di sensor_default: {atribut SensorOrde1: nilai}} mulai
    t_gangguan (sama dengan skenario.DEMO di node_mqtt). setiap = kirim tiap N langkah (sensor tetap diperbarui tiap
    langkah). benar = kebenaran.titik_ukur (untuk evaluasi saja). ph_ganda = elektroda pH kedua (field `ph_b`, model
    sama, derau independen); gangguan hanya dipasang pada elektroda pertama. faktor_debit = pengali debit f(t)
    (skenario.FAKTOR_DEBIT); gerbang = f(t) -> "lepas"/"alih" (perintah gerbang; default tetap "lepas")."""
    sim = Simulator(Konfigurasi(debit_m3_hari=DEBIT), sumber, faktor_debit)
    s = sensor_default(seed)
    ph_b = SensorOrde1(t90=15, derau_sd=0.02, seed=seed + 7) if ph_ganda else None
    i, terpasang = 0, False
    while sim.t < durasi_s:
        t = sim.t
        if gangguan and not terpasang and t >= t_gangguan:
            for nama, atribut in gangguan.items():
                for k, v in atribut.items():
                    setattr(s[nama], k, v)
            terpasang = True
        if gerbang:
            sim.perintah_gerbang(gerbang(t))
        tu = sim.kebenaran()["titik_ukur"]
        turbiditas = s["turbiditas"].baca(tu["turbiditas_ntu"], DT)
        nilai = {   # sama dengan node_mqtt (pembulatan, debit 0 tanpa derau saat gerbang tertutup)
            "ph": round(s["ph"].baca(tu["ph"], DT), 3),
            "debit_m3_hari": round(s["debit"].baca(tu["debit_m3_hari"], DT), 1) if tu["debit_m3_hari"] > 0 else 0.0,
            "turbiditas_ntu": round(turbiditas, 1),
            "tss_mg_l": round(K_NTU * turbiditas, 1),
            "konduktivitas_us_cm": round(s["konduktivitas"].baca(tu["konduktivitas_us_cm"], DT), 1),
            "muka_air_m": round(s["muka_air"].baca(tu["muka_air_m"], DT), 3),
        }
        if ph_b:
            nilai["ph_b"] = round(ph_b.baca(tu["ph"], DT), 3)
        if i % setiap == 0:
            yield t, nilai, tu
        sim.langkah()
        i += 1
