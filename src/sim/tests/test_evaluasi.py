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


def test_matriks_konsisten_dengan_rq1():
    from riverguard_sim.evaluasi import matriks
    rq = {m: r for label, m, r in rq1(n=400) if label.startswith("COD σ 5%, TSS σ 15%, lab σ 5%")}
    for k, cara, r in matriks(n=400):
        assert r["lepas & memenuhi"] + r["lepas palsu"] + r["tahan palsu"] + r["tahan & tidak memenuhi"] == 400
        kunci = "salah_lepas_%" if cara == "dengan lab" else "tanpa_lab_salah_lepas_%"
        assert r["lepas_palsu_%"] == rq[k][kunci]


def test_sampel_diketahui_minimal_20_per_parameter():
    from riverguard_sim.evaluasi import sampel_diketahui
    baris = sampel_diketahui()
    assert {m for _, m, _ in baris} == {"n = 20"} and len(baris) == 8


def test_tangki_keputusan_mengikuti_rumus():
    from riverguard_sim.evaluasi import tangki_keputusan
    (_, _, r), = tangki_keputusan(debit_list=(100,))
    assert r["(b) COD lab lokasi 3 jam"] == 12.5          # contoh mentor: 100 m³/hari × 3 jam
    assert r["(b) COD sensor online ±3 mnt"] < r["(b) COD lab lokasi 3 jam"] < r["(b) COD lab luar 2 hari"]


def test_siklus_melaporkan_lolos_siklus_pertama():
    from riverguard_sim.evaluasi import siklus
    baris = siklus(n=2)
    assert len(baris) == 8 and all(r["lolos_siklus_1"].endswith("/2") for _, _, r in baris)


def test_margin_lab_menurunkan_lepas_palsu():
    from riverguard_sim.evaluasi import _rq1_hitung
    dasar = _rq1_hitung(0.85, 0.05, 0.15, 0.05, n=1500)
    ketat = _rq1_hitung(0.85, 0.05, 0.15, 0.05, n=1500, margin_lab=0.9, ulangan_lab=2,
                        k_per={"tss_mg_l": 0.7}, lab_semua=True)
    assert ketat["tidak"] == dasar["tidak"]                     # batch yang sama
    assert ketat["salah_lepas"] < dasar["salah_lepas"] / 5
    assert ketat["salah_tahan"] > dasar["salah_tahan"]           # harga: lebih banyak batch memenuhi yang ditahan
