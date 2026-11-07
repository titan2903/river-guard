from riverguard_edge.anomali import KONFIRMASI, Anomali
from riverguard_edge.offline import telemetri
from riverguard_sim.skenario import AIR_S3, normal_bervariasi


def test_onnx_anomali_s3_vs_normal():
    a = Anomali()
    normal = [a.proses(n)[0] for _, n, _ in telemetri(normal_bervariasi(42), 900, 42)]
    assert not any(normal)
    a = Anomali()
    s3 = [a.proses(n)[0] for _, n, _ in telemetri(lambda t: AIR_S3, 120, 42)]
    assert all(s3[KONFIRMASI + 10:])     # warna biru di bawah ambang Pt-Co tetap terdeteksi (setelah respons sensor)
