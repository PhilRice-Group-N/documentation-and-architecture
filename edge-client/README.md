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

## Records

| ID | Plan | Development update | Status |
|---|---|---|---|
| `EDGE-UI-01` (#1) | [001 — kiosk UI first plan](plans/001-edge-ui-01-kiosk-ui-first-plan.md) | [001 — kiosk UI Phase 1](updates/001-edge-ui-01-kiosk-ui-phase-1.md) | Merged (PR #2) |
| `EDGE-M1-01` (#4) | [002 — local service scaffold](plans/002-edge-m1-01-local-service-scaffold.md) | [002 — local service scaffold and `/local` v0.1.0](updates/002-edge-m1-01-local-service-scaffold.md) | Merged (PR #21); `/local` v0.1.0 accepted |
| `EDGE-UI-02` (#3) | [003 — kiosk visual refinement](plans/003-edge-ui-02-kiosk-visual-refinement.md) | [003 — kiosk UI Phase 2 visual refinement](updates/003-edge-ui-02-kiosk-visual-refinement.md) | Merged (PR #22) |

## Cross-Repository Links

- Edge sync and API contracts: [`../shared/contracts/`](../shared/contracts/README.md)
- `grainvision_core` updates from `ai-model` (the operator kiosk UI is built in `edge-client/kiosk-ui/` per ADR-1 Amendment A1): [`../shared/integration/`](../shared/integration/README.md)
- Hardware qualification test plans and reports: [`../qa/`](../qa/README.md)
