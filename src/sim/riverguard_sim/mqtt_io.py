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
        "tangki_status": f"{root}/tangki/status",
        "kebenaran": f"sim/{V}/{lokasi}/kebenaran",   # hanya simulator -> node virtual & evaluasi
    }


def klien(client_id, host, port, will=None):
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
    if will:
        topic, payload = will
        c.will_set(topic, json.dumps(payload), qos=1, retain=True)
    c.connect(host, port, keepalive=10)
    return c


def kirim(c, topic, payload, qos=0, retain=False):
    c.publish(topic, json.dumps(payload, separators=(",", ":")), qos=qos, retain=retain)
