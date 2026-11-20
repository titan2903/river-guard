#!/usr/bin/env bash
# Jalankan seluruh rangkaian uji pytest: simulator (src/sim), Edge AI (src/edge), dan backend (src/backend).
#
#   ./scripts/test.sh                 # nyalakan broker MQTT sementara (bila belum aktif), jalankan semua pytest
#   KEEP_BROKER=1 ./scripts/test.sh   # biarkan broker Mosquitto tetap menyala setelah uji selesai
#   NO_BROKER=1 ./scripts/test.sh     # lewati menyalakan Docker broker (uji MQTT/backend akan di-skip bila port 1883 mati)
#
# Prasyarat: venv src/sim/.venv (simulator + backend) dan src/edge/.venv, serta Docker untuk broker MQTT.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SIM="$ROOT/src/sim"
EDGE_DIR="$ROOT/src/edge"
BACKEND_DIR="$ROOT/src/backend"
PY_SIM="$SIM/.venv/bin/python"
PY_EDGE="$EDGE_DIR/.venv/bin/python"

for f in "$PY_SIM" "$PY_EDGE"; do
  [[ -x "$f" ]] || { echo "tidak ada $f: buat venv dulu (lihat README.md)"; exit 1; }
done

broker_aktif() {
  (exec 3<>/dev/tcp/127.0.0.1/1883) 2>/dev/null
}

BROKER_DIMULAI=0
bersihkan() {
  if [[ "$BROKER_DIMULAI" == 1 && "${KEEP_BROKER:-0}" != 1 ]]; then
    echo
    echo "menghentikan broker MQTT sementara..."
    (cd "$SIM" && docker compose stop >/dev/null 2>&1) || true
  fi
}
trap bersihkan EXIT INT TERM

if [[ "${NO_BROKER:-0}" != 1 ]] && ! broker_aktif; then
  if command -v docker >/dev/null; then
    echo "0/3 menyalakan broker MQTT (Docker, localhost:1883)..."
    if (cd "$SIM" && docker compose up -d >/dev/null 2>&1); then
      BROKER_DIMULAI=1
      for _ in $(seq 20); do
        broker_aktif && break
        sleep 0.5
      done
    else
      echo "peringatan: gagal menyalakan broker Docker; uji MQTT/backend akan dilewati."
    fi
  else
    echo "peringatan: docker tidak ditemukan dan port 1883 mati; uji MQTT/backend akan dilewati."
  fi
fi

echo "1/4 uji simulator (src/sim/tests)"
(cd "$SIM" && "$PY_SIM" -m pytest -q tests "$@")

echo "2/4 uji Edge AI (src/edge/tests)"
(cd "$EDGE_DIR" && "$PY_EDGE" -m pytest -q tests "$@")

echo "3/4 uji backend (src/backend/test_backend.py)"
# kode 5 = semua uji di-skip (broker mati, NO_BROKER=1): bukan kegagalan
(cd "$BACKEND_DIR" && "$PY_SIM" -m pytest -q test_backend.py "$@") || [[ $? == 5 ]]

echo "4/4 uji scene 3D (src/scene3d/src/frame.test.js)"
(cd "$ROOT/src/scene3d" && node --test src/frame.test.js)

echo
echo "Semua rangkaian uji selesai."
