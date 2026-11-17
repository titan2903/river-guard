from riverguard_sim.evaluasi import _rq1_hitung, rq1

KECIL = dict(n_olah=45, n_ulang=5)    # 45 komposisi × 5 ulangan galat; seed 7 #44 = berpemicu dan gagal Mn setelah olah
N_KECIL = 45 * 5


def test_rq1_pemicu_menurunkan_lepas_palsu_fe_mn():
    # populasi sama (olah dengan pemicu); hanya verifikasi akhir berbeda -> efek lab pemicu saja (kolom 1 vs 2)
    dengan = _rq1_hitung(0.85, 0.15, 0.05, **KECIL, pemicu=True)
    terisolasi = _rq1_hitung(0.85, 0.15, 0.05, **KECIL, pemicu=True, verifikasi_pemicu=False)
    assert dengan["n"] == terisolasi["n"] == N_KECIL and dengan["tidak_fe_mn"] == terisolasi["tidak_fe_mn"] > 0
    assert dengan["salah_lepas_fe_mn"] < terisolasi["salah_lepas_fe_mn"]
    assert dengan["salah_lepas"] == dengan["salah_lepas_ph_tss"] + dengan["salah_lepas_fe_mn"] - dengan["salah_lepas_keduanya"]


def test_rq1_tradeoff_monoton_terhadap_k():
    baris = [r for label, _, r in rq1(**KECIL) if label == "TSS σ 15%, lab σ 5%"]
    sl = [r["tanpa_lab_lepas_palsu_%"] for r in baris]
    tp = [r["tanpa_lab_tahan_palsu_%"] for r in baris]
    lab = [r["uji_lab_%"] for r in baris]
    assert len(baris) == 5 and sl == sorted(sl) and tp == sorted(tp, reverse=True) and lab == sorted(lab, reverse=True)


def test_matriks_jumlah_n():
    from riverguard_sim.evaluasi import matriks
    rq = {m: r for label, m, r in rq1(**KECIL) if label == "TSS σ 15%, lab σ 5%"}
    for k, cara, r in matriks(**KECIL):
        assert r["lepas & memenuhi"] + r["lepas palsu"] + r["tahan palsu"] + r["tahan & tidak memenuhi"] == N_KECIL
        assert r["lepas palsu Fe/Mn"] <= r["lepas palsu"]
        kunci = "lepas_palsu_%" if cara == "dengan lab" else "tanpa_lab_lepas_palsu_%"
        assert r["lepas_palsu_%"] == rq[k][kunci]


def test_margin_lab_menurunkan_lepas_palsu():
    kw = dict(n_olah=45, n_ulang=20)
    dasar = _rq1_hitung(0.85, 0.15, 0.05, **kw)
    ketat = _rq1_hitung(0.85, 0.15, 0.05, **kw, margin_lab=0.9, ulangan_lab=2, k_per={"tss": 0.7}, lab_semua=True)
    assert ketat["tidak"] == dasar["tidak"]                     # batch yang sama
    # kebijakan lab menekan lepas palsu pH/TSS; Fe/Mn batch tanpa pemicu yang menahan tidak pernah dilihat lab
    assert ketat["salah_lepas_ph_tss"] < dasar["salah_lepas_ph_tss"] / 2 and ketat["salah_lepas"] < dasar["salah_lepas"]
    assert ketat["tahan_palsu"] > dasar["tahan_palsu"]           # harga: lebih banyak batch memenuhi yang ditahan


def test_siklus_s2_mn():
    from riverguard_sim.evaluasi import siklus
    from riverguard_sim.skenario import AIR_S2
    baris = siklus(n=2, air=(("S2", AIR_S2),))
    assert [m for _, m, _ in baris] == ["jar-test + umpan balik", "PID"]
    for _, _, r in baris:
        assert float(r["mn_mg_l"].split()[0]) < 4 and r["lolos_siklus_1_%"] == 100


def test_kolam_simulasi_sedikit_di_atas_rumus():
    from riverguard_sim.evaluasi import kolam
    for _, _, r in kolam(debit_list=(5000,), durasi_menit=(10, 30)):
        for kolom, v in r.items():
            if "simulasi" in kolom:
                sim, rumus = map(float, v.split(" / "))
                tambah_s = (sim - rumus) / (5000 / 86400)
                assert 0 <= tambah_s < 150   # deteksi + konfirmasi + aktuasi + masa tahan 60 s


def test_kolam_keputusan_mengikuti_rumus():
    from riverguard_sim.evaluasi import kolam_keputusan
    (_, _, r), = kolam_keputusan(debit_list=(1000,))
    assert r["(b) lab TSS lokasi 3 jam"] == 125.0          # 1.000 m³/hari × 3 jam
    assert r["(b) pH/TSS sensor online ±3 mnt"] < r["(b) lab TSS lokasi 3 jam"] < r["(b) lab Fe/Mn lokasi 4 jam"] \
        < r["(b) lab luar 2 hari"]


def test_sampel_diketahui_minimal_20_per_parameter():
    from riverguard_sim.evaluasi import sampel_diketahui
    baris = sampel_diketahui()
    assert {m for _, m, _ in baris} == {"n = 20"} and len(baris) == 3


def test_rq1_fe_mn_ringkasan_mini():
    from riverguard_sim.evaluasi import MODE_FE_MN, N_ULANG, _SIFAT, rq1_fe_mn
    (label, _, r), = rq1_fe_mn(seeds=(7, 101), n_olah=10, n_ulang=2)
    n = int(label.split("(")[1].split()[0])
    assert n == 2 * 10 * 2 and str(N_ULANG) in _SIFAT
    gagal = [int(x.split("/")[0]) for x in r["komposisi_gagal_fe_mn (1,2; 3)"].split("; ")]
    memenuhi = [float(x) for x in r["memenuhi_% (1; 2; 3)"].split("; ")]
    for (nama, _, _), g, m in zip(MODE_FE_MN, (gagal[0], gagal[0], gagal[1]), memenuhi):
        x, penyebut = map(int, r[f"fe_mn {nama}"].split("/"))
        # penyebut = batch tidak memenuhi Fe/Mn = komposisi gagal × n_ulang ≤ n − batch memenuhi (pH/TSS ikut di 'tidak')
        assert x <= penyebut == g * 2 <= n - round(n * m / 100)


def test_simpangan_maks():
    from riverguard_sim.evaluasi import simpangan_maks
    assert simpangan_maks([9.0, 10.0, 11.0]) == 0.1            # |11 − 10| / 10
    assert simpangan_maks([0.1, 0.3], acuan=4.0) == 0.025       # relatif terhadap baku mutu, bukan rata-rata
    assert simpangan_maks([0.0, 0.0]) == 0.0
