"""Topic MQTT (lihat docs/skema-mqtt.md) dan pembungkus klien paho."""
import json

import paho.mqtt.client as mqtt

V = "v1"


def topik(lokasi):
    root = f"riverguard/{V}/{lokasi}"
    return {
        "telemetri": lambda node: f"{root}/node/{node}/telemetri",
        "status_node": lambda node: f"{root}/node/{node}/status",
        "gerbang_perintah": f"{root}/gerbang/perintah",
        "gerbang_status": f"{root}/gerbang/status",
        "kolam_status": f"{root}/kolam/status",          # kolam penaatan KP4
        "jartest_hasil": f"{root}/jartest/hasil",
        "l2_status": f"{root}/l2/status",
        "status_edge": lambda node: f"{root}/edge/{node}/status",
        "kamera": lambda node: f"{root}/kamera/{node}/citra",
        # kendali demo (hanya simulator): ganti skenario (skenario.DEMO); gangguan sensor diterapkan node virtual
        "kontrol": f"sim/{V}/{lokasi}/kontrol",
        "kebenaran": f"sim/{V}/{lokasi}/kebenaran",   # hanya simulator -> node virtual, evaluasi, dan visual scene 3D
    }


def klien(client_id, host, port, will=None, on_connect=None):
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
    if will:
        topic, payload = will
        c.will_set(topic, json.dumps(payload), qos=1, retain=True)
    if on_connect:
        c.on_connect = on_connect  # dipasang sebelum connect: dipanggil ulang tiap reconnect (subscribe ulang)
    c.connect(host, port, keepalive=10)
    return c


def hapus_retained(c, lokasi, node="ukur-01"):
    """Kosongkan pesan retained satu lokasi (dipakai uji agar tidak meninggalkan lokasi palsu di dashboard)."""
    tp = topik(lokasi)
    for t in (tp["gerbang_status"], tp["kolam_status"], tp["jartest_hasil"], tp["status_node"](node)):
        c.publish(t, b"", qos=1, retain=True).wait_for_publish(2)


def kirim(c, topic, payload, qos=0, retain=False):
    c.publish(topic, json.dumps(payload, separators=(",", ":")), qos=qos, retain=retain)
