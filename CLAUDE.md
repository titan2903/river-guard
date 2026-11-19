# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

RIVER-GUARD (Kelompok 15, SUCOFINDO NextGen): a fully virtual compliance gate for coal-mine wastewater (KP1–KP3 → KP4 → measuring point S → gate → river). There is no hardware. Code, comments, docs and identifiers are in Bahasa Indonesia; keep that convention, and answer the user in Indonesian.

## Working rules (from the project owner)

- Do not commit or push; the user makes commits and PRs.
- No invented claims: every number in docs must come from code, simulator output, or a cited source. Assumptions are marked as `ASUMSI`/`shortcut:` in code and docs.
- Proposal: edit only `docs/proposal/Proposal Proyek AIoT - RIVER-GUARD.md`; `.tex/.pdf/.docx` are build outputs. No Google Docs proposal and no presentation script.

## Commands

```bash
./scripts/test.sh                         # all pytest: sim, edge, backend (starts Mosquitto via Docker if needed)
NO_BROKER=1 ./scripts/test.sh             # skip broker; MQTT/backend tests are skipped
cd src/sim  && .venv/bin/python -m pytest -q tests/test_x.py::test_name   # single test
cd src/edge && .venv/bin/python -m pytest -q tests
cd src/backend && ../sim/.venv/bin/python -m pytest -q test_backend.py
cd src/sim && .venv/bin/python -m riverguard_sim.evaluasi <kunci>         # offline eval (keys in src/sim/README.md)

./scripts/demo.sh / ./scripts/stop-demo.sh  # full demo → http://localhost:8000/scene/
cd src/scene3d && npm run dev               # scene with recorded mock (?mock=demo-s1)
cd src/scene3d && npm run build             # dist/ is served by the backend at /scene/
python scripts/rekam-demo.py                # re-record public/mock/*.json from live simulator
./scripts/build-tex.sh && ./scripts/build-docx.sh   # proposal → .tex/.pdf/.docx
```

Venvs: `src/sim/.venv` (simulator + backend) and `src/edge/.venv`. After proposal builds, check for zero overfull boxes and that links survive in PDF/DOCX.

## Architecture

Data flows only through MQTT (contract: `docs/skema-mqtt.md`):

1. **Simulator** `src/sim/riverguard_sim/` — physics/chemistry (`kimia.py` charge-balance pH, `pengendapan.py`, `olah.py` two-stage lime treatment, `dosing.py` jar-test, `verifikasi.py` lab Fe/Mn), scenarios S1–S11 in `skenario.py`, driven by `sim_mqtt.py`. It publishes ground truth on `sim/v1/...` (display only) and raw sensor values.
2. **Virtual sensor node** `node_mqtt.py` + `interlock.py` — L0 fail-safe and L1 fixed thresholds; publishes `riverguard/v1/...`. Gate defaults to closed.
3. **Edge AI L2** `src/edge/riverguard_edge/` — camera CV (`cv.py`: turbidity, orange index, water level), ONNX anomaly, drift/stuck/fouling, ML lime dose; runs in a resource-limited container (`node_l2.py`).
4. **Backend** `src/backend/app.py` (FastAPI) — subscribes to MQTT, logs events to SQLite, serves the 2D dashboard, `WS /ws/lokasi/{lokasi}` and `/ws/s11` scene frames, `POST /api/demo` (simulator control), and `/scene/`. Decisions must come from `riverguard/v1` device topics; `sim/v1` truth is only for scene colours and labelled simulator metrics.
5. **Scene 3D** `src/scene3d/` (React Three Fiber, see its README for the state contract) — `useSimState.js` picks live WS vs recorded mock; `lengkapi()` fills defaults so partial frames render.

Scene3d invariant: the same `Scene` is also rendered by the virtual CV camera (`Kamera.jsx`, `Citra.jsx`) with `LabelCtx=false`. Presentation-only layers (flow pulses `Aliran.jsx`, markers `Penanda.jsx`, hover/focus `Interaksi.jsx`, technical style) must be gated by `LabelCtx` and/or `LAPIS_PRESENTASI` so they never change pixels the Edge AI reads.

Results of every evaluation live in `docs/hasil-evaluasi.md`; when simulator behaviour changes, update it and the proposal together.
