#!/usr/bin/env bash
# Dijalankan DI VPS oleh .github/workflows/deploy-vps.yml (atau manual) setelah berkas terbaru dikirim:
# perbarui venv dan build scene, mulai ulang layanan systemd river-guard (deploy/river-guard.service), cek kesehatan.
# Persiapan VPS sekali saja: docs/deploy-vps.md.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

venv() {   # venv <folder> <argumen pip...>: buat .venv bila belum ada, lalu pasang dependensi
  local dir=$1; shift
  [[ -x "$dir/.venv/bin/python" ]] || python3 -m venv "$dir/.venv"
  "$dir/.venv/bin/pip" install -q --disable-pip-version-check "$@"
}

echo "1/4 dependensi Python"
venv src/sim -r src/sim/requirements.txt -r src/backend/requirements.txt
venv src/edge -r src/edge/requirements-runtime.txt   # edge jalan di container; venv = cadangan demo.sh (EDGE=venv)

echo "2/4 build scene 3D"
(cd src/scene3d && npm ci --no-audit --no-fund --loglevel=error && npm run build >/dev/null)

echo "3/4 mulai ulang layanan"
sudo systemctl restart river-guard   # sudoers: hanya perintah ini (docs/deploy-vps.md)

echo "4/4 cek kesehatan"
for _ in $(seq 60); do
  curl -fs http://127.0.0.1:8000/api/status >/dev/null && { echo "OK: backend menjawab"; exit 0; }
  sleep 1
done
echo "GAGAL: backend tidak menjawab dalam 60 s" >&2
journalctl -u river-guard -n 40 --no-pager >&2 || true
exit 1
