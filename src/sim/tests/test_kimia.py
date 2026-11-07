from riverguard_sim.kimia import Air, air_dengan_ph, campur, ph, tambah_kuat


def test_air_murni_netral():
    assert abs(ph(Air()) - 7.0) < 1e-6


def test_asam_kuat_1mM():
    assert abs(ph(Air(kuat=-1e-3)) - 3.0) < 0.01


def test_air_dengan_ph_bolak_balik():
    for target in (2.0, 4.5, 7.0, 9.3, 12.0):
        a = air_dengan_ph(target, {"fosfat": 0.01, "karbonat": 0.002})
        assert abs(ph(a) - target) < 1e-6


def test_penyangga_fosfat_henderson_hasselbalch():
    # pH = pKa2 bila HPO4²⁻ = H2PO4⁻; tambah 1 mM asam ke 10 mM fosfat pH 7,0 -> 6,80 (HH)
    a = air_dengan_ph(7.0, {"fosfat": 0.01})
    assert abs(ph(tambah_kuat(a, -1e-3)) - 6.80) < 0.01


def test_campur_air_dan_asam_kuat_tidak_linear_pada_ph():
    asam = Air(kuat=-1e-2)          # pH 2
    netral = Air()
    c = campur([(1, asam), (9, netral)])
    assert abs(ph(c) - 3.0) < 0.01  # pengenceran 10x -> pH 3, bukan rata-rata (2+7*9)/10


def test_konduktivitas_ion():
    from riverguard_sim.kimia import konduktivitas_us_cm
    assert abs(konduktivitas_us_cm(Air()) - 0.055) < 0.005               # air murni 25 °C
    assert abs(konduktivitas_us_cm(Air(garam=1e-3)) - 126.2) < 0.5      # NaCl 1 mM: Λ⁰ Na⁺ + Cl⁻
    asam = Air(kuat=-1e-3)
    netral = tambah_kuat(asam, 1e-3)                                      # HCl + NaOH -> NaCl, pH 7
    assert abs(ph(netral) - 7.0) < 1e-6 and abs(netral.garam - 1e-3) < 1e-12
    assert konduktivitas_us_cm(asam) > 3 * konduktivitas_us_cm(netral)   # H⁺ jauh lebih konduktif dari Na⁺
    c = campur([(1, asam), (1, Air(kuat=1e-3))])                          # asam + basa bercampur -> garam
    assert abs(c.kuat) < 1e-15 and abs(c.garam - 5e-4) < 1e-12
