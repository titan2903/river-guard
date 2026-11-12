#!/usr/bin/env bash
# Matikan semua proses demo, termasuk yang tertinggal bila demo.sh tidak dihentikan dengan Ctrl+C
# (terminal ditutup, proses dibunuh, dsb.).
#
#   ./scripts/stop-demo.sh                 # hentikan backend, node, simulator, edge L2, dan broker MQTT
#   KEEP_BROKER=1 ./scripts/stop-demo.sh   # broker Mosquitto tetap jalan
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# pola = perintah yang dijalankan demo.sh (lihat fungsi `jalan` di sana)
POLA=(
  "uvicorn app:app"
  "riverguard_sim.node_mqtt"
  "riverguard_sim.sim_mqtt"
  "riverguard_edge.node_l2"
)

hentikan() {   # hentikan <pola>: SIGTERM, lalu SIGKILL bila masih hidup setelah 5 s
  local pola=$1
  pgrep -f -- "$pola" >/dev/null || return 0
  echo "  menghentikan: $pola"
  pkill -TERM -f -- "$pola"
  for _ in $(seq 10); do pgrep -f -- "$pola" >/dev/null || return 0; sleep 0.5; done
  pkill -KILL -f -- "$pola" || true
}

echo "proses demo:"
for p in "${POLA[@]}"; do hentikan "$p"; done

if command -v docker >/dev/null; then
  echo "container edge L2"
  (cd "$ROOT/src/edge" && docker compose stop >/dev/null 2>&1) || true
  if [[ "${KEEP_BROKER:-0}" != 1 ]]; then
    echo "broker MQTT"
    (cd "$ROOT/src/sim" && docker compose stop >/dev/null 2>&1) || true
  fi
fi

sisa=$(for p in "${POLA[@]}"; do pgrep -f -- "$p"; done)
if [[ -n "$sisa" ]]; then
  echo "masih berjalan (PID): $sisa"; exit 1
fi
if (exec 3<>/dev/tcp/127.0.0.1/8000) 2>/dev/null; then
  echo "peringatan: port 8000 masih dipakai proses lain"
fi
echo "demo berhenti."
