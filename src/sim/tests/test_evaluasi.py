from riverguard_sim.evaluasi import rq1, tangki


def test_rq1_tradeoff_monoton_terhadap_k():
    baris = [r for label, _, r in rq1(n=600) if "lab σ 5%" in label and "COD σ 5%" in label]
    sl = [r["tanpa_lab_salah_lepas_%"] for r in baris]
    st = [r["tanpa_lab_salah_tahan_%"] for r in baris]
    lab = [r["uji_lab_%"] for r in baris]
    assert sl == sorted(sl) and st == sorted(st, reverse=True) and lab == sorted(lab, reverse=True)


def test_tangki_simulasi_sedikit_di_atas_rumus():
    for label, _, r in tangki(debit_list=(1200,), durasi_menit=(10, 30)):
        for kolom, v in r.items():
            if "simulasi" in kolom:
                sim, rumus = map(float, v.split(" / "))
                tambah_s = (sim - rumus) / (1200 / 86400)
                assert 0 <= tambah_s < 150   # deteksi + konfirmasi + aktuasi + masa tahan 60 s
