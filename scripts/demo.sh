#!/usr/bin/env bash
# Jalankan seluruh purwarupa virtual untuk presentasi, lalu buka http://localhost:8000/scene/
#
#   ./scripts/demo.sh              # edge L2 di container terbatas (1 CPU, 1 GiB); fallback ke venv bila Docker gagal
#   EDGE=venv ./scripts/demo.sh    # edge L2 sebagai proses biasa
#   Ctrl+C                         # hentikan semua proses demo
#
# Prasyarat: Docker (broker Mosquitto), venv src/sim/.venv (simulator + backend) dan src/edge/.venv,
# serta build scene (src/scene3d: npm install && npm run build). Lihat README.md.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SIM="$ROOT/src/sim" EDGE_DIR="$ROOT/src/edge" LOG="$ROOT/build/demo-log"
PY_SIM="$SIM/.venv/bin/python" PY_EDGE="$EDGE_DIR/.venv/bin/python"
KECEPATAN="${KECEPATAN:-20}" EDGE="${EDGE:-docker}"
mkdir -p "$LOG"

for f in "$PY_SIM" "$PY_EDGE"; do [[ -x "$f" ]] || { echo "tidak ada $f: buat venv dulu (README)"; exit 1; }; done
[[ -f "$ROOT/src/scene3d/dist/index.html" ]] || (cd "$ROOT/src/scene3d" && npm run build >/dev/null)

PIDS=()
berhenti() {
  echo; echo "menghentikan demo…"
  for p in "${PIDS[@]}"; do kill "$p" 2>/dev/null || true; done
  [[ "$EDGE" == docker ]] && (cd "$EDGE_DIR" && docker compose stop >/dev/null 2>&1 || true)
  wait 2>/dev/null || true
}
trap berhenti EXIT INT TERM
jalan() {   # jalan <nama-log> <direktori> <perintah...>
  local nama=$1 dir=$2; shift 2
  (cd "$dir" && exec "$@") >"$LOG/$nama.log" 2>&1 &
  PIDS+=($!)
}

echo "1/5 broker MQTT (Docker, localhost:1883)"
(cd "$SIM" && docker compose up -d >/dev/null)
for _ in $(seq 20); do (exec 3<>/dev/tcp/127.0.0.1/1883) 2>/dev/null && break; sleep 0.5; done

echo "2/5 backend + dashboard (http://localhost:8000)"
jalan backend "$ROOT/src/backend" "$PY_SIM" -m uvicorn app:app --host 127.0.0.1 --port 8000

echo "3/5 node sensor virtual + L1 (lokasi demo, s11-a/b/c/d)"
jalan node "$SIM" "$PY_SIM" -m riverguard_sim.node_mqtt --lokasi demo,s11-a,s11-b,s11-c,s11-d
sleep 1

echo "4/5 edge AI L2 ($EDGE)"
if [[ "$EDGE" == docker ]] && (cd "$EDGE_DIR" && docker compose up -d --build >"$LOG/edge-build.log" 2>&1); then
  (cd "$EDGE_DIR" && docker compose logs -f >"$LOG/edge.log" 2>&1 &)
else
  EDGE=venv
  echo "   (edge sebagai proses biasa)"
  jalan edge "$EDGE_DIR" "$PY_EDGE" -m riverguard_edge.node_l2 --lokasi demo
fi

echo "5/5 simulator (demo: skenario dari scene, kecepatan ${KECEPATAN}×; S11: empat air)"
jalan sim-demo "$SIM" "$PY_SIM" -m riverguard_sim.sim_mqtt --kontrol --watchdog-edge --lokasi demo --skenario normal --kecepatan "$KECEPATAN"
jalan sim-s11 "$SIM" "$PY_SIM" -m riverguard_sim.sim_mqtt --skenario s11 --kecepatan 10 --durasi 100000000

for _ in $(seq 30); do curl -fs http://127.0.0.1:8000/api/status >/dev/null && break; sleep 0.5; done
cat <<EOF

Demo berjalan. Buka:
  Scene 3D + panel kendali : http://localhost:8000/scene/
  Empat air pembanding (S11): http://localhost:8000/scene/?demo=s11
  Dashboard 2D             : http://localhost:8000/
Log proses: $LOG   ·   Ctrl+C untuk berhenti.
EOF
wait
