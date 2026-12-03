# Edge Client — Architecture

Software architecture documentation for the GrainVision edge daemon and operator station.

- **Source Repository:** [`PhilRice-Group-N/edge-client`](https://github.com/PhilRice-Group-N/edge-client)
- **Responsible Contributors:** Shared Edge & Hardware Integration
- **Template to Use:** [`../../templates/architecture-document.md`](../../templates/architecture-document.md)
- **Recommended Filenames:** Lowercase kebab-case topic names (e.g., `overview.md`, `hardware-abstraction-layer.md`, `capture-and-qc-pipeline.md`, `offline-persistence-and-sync.md`, `operator-kiosk-serving.md`)

## What Belongs Here

- Raspberry Pi FastAPI edge daemon software architecture (`systemd`, Electron-free per `ADR-1`)
- Hardware Abstraction Layer (HAL) across Mode A (Dataset Replay), Mode B (Legacy Pi), and Mode C (Pi 5 Conveyor)
- Sequential RGB-NIR image acquisition and Capture QC pipeline
- Local inference vs. Hybrid Bridge (`remote_bridge` / `hybrid_host_api` per `ADR-6`) execution and provenance
- Offline persistence (SQLite WAL, SHA-256 media store) and idempotent `SYNC_OUTBOX` synchronization
- Same-origin static operator kiosk serving (`http://127.0.0.1:8000` in Chromium `--kiosk` or authorized LAN access)
- Conveyor control and fault-stop software integration
