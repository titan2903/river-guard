import json
from types import SimpleNamespace

from riverguard_sim import node_mqtt


def test_payload_kebenaran_rusak_diabaikan(monkeypatch):
    """Payload valid JSON tetapi bukan objek atau tanpa "t" tidak boleh menjatuhkan callback node."""
    terkirim = []

    class Klien:
        def loop_forever(self):
            pass

    c = Klien()
    monkeypatch.setattr(node_mqtt, "klien", lambda *a, **kw: c)
    monkeypatch.setattr(node_mqtt, "kirim", lambda *a, **kw: terkirim.append(a))
    node_mqtt.main(["--lokasi", "uji"])
    for payload in ([1, 2], 5, {"skenario": "s1"}):
        c.on_message(c, None, SimpleNamespace(topic=node_mqtt.topik("uji")["kebenaran"], payload=json.dumps(payload)))
    assert terkirim == []
