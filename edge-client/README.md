# Edge Client Documentation

Technical documentation, hardware documentation, feature plans, and development updates for the GrainVision Raspberry Pi edge software and hardware integration.

- **Source Repository:** [`PhilRice-Group-N/edge-client`](https://github.com/PhilRice-Group-N/edge-client)
- **Primary Contributor:** Shared Edge & Hardware Integration (shared team responsibility unless a dedicated owner is explicitly assigned; QA Tester verifies independently)
- **Related Blueprint Objectives:** `GO-01` (`DO-1.1`, `DO-1.2`), `GO-03` (`DO-3.4`), `GO-04` (`DO-4.4`), `EDGE-OBJ-01`–`EDGE-OBJ-05`, `GV-EDGE-01`–`GV-EDGE-04`

## Subdirectories

| Directory | Purpose | Template |
|---|---|---|
| [`architecture/`](architecture/README.md) | Edge daemon, HAL, capture/QC, local inference, offline sync, and kiosk serving | [`architecture-document.md`](../templates/architecture-document.md) |
| [`hardware/`](hardware/README.md) | Camera, illumination, Raspberry Pi configuration, conveyor, and calibration docs | [`architecture-document.md`](../templates/architecture-document.md) |
| [`plans/`](plans/README.md) | Edge software and hardware integration implementation plans | [`implementation-plan.md`](../templates/implementation-plan.md) |
| [`updates/`](updates/README.md) | Commit-linked development updates for meaningful edge changes | [`development-update.md`](../templates/development-update.md) |

## Cross-Repository Links

- Edge sync and API contracts: [`../shared/contracts/`](../shared/contracts/README.md)
- `grainvision_core` updates from `ai-model` (the operator kiosk UI is built in `edge-client/kiosk-ui/` per ADR-1 Amendment A1): [`../shared/integration/`](../shared/integration/README.md)
- Hardware qualification test plans and reports: [`../qa/`](../qa/README.md)
