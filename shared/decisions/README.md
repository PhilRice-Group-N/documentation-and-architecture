# Shared — Architecture Decision Records (ADRs)

Cross-repository Architecture Decision Records documenting significant technical choices, trade-offs, and revisit triggers.

- **Scope:** Cross-repository (`web-dashboard`, `api-server`, `ai-model`, `edge-client`)
- **Responsible Contributors:** All developers (approved by Human Project Owner / team)
- **Template to Use:** [`../../templates/architecture-decision.md`](../../templates/architecture-decision.md)
- **Recommended Filenames:** `ADR-NNN-short-decision-title.md` (e.g., `ADR-007-api-pagination-strategy.md`)

## Preserving Baseline Decision Identifiers

`project-blueprint` already defines baseline decisions `ADR-1` through `ADR-6` (plus `REC-1`–`REC-4` and `DEC-*` identifiers such as `DEC-REPO-01`):

- `ADR-1` — Electron Replacement (Amendment A1: dedicated operator UI source tree in `edge-client/kiosk-ui/`)
- `ADR-2` — Database and Offline Persistence
- `ADR-3` — Shared AI Core Ownership (`grainvision_core` in `ai-model`)
- `ADR-4` — Supplementary Architecture Selection (`RF-DETR-Seg-Nano`)
- `ADR-5` — Four-Channel and Nested-Mask Methodology
- `ADR-6` — Legacy Raspberry Pi Deployment (Hybrid Bridge default)

## Rules

- **Do not renumber or overwrite existing baseline ADR IDs.** Start new cross-repository ADRs at `ADR-007` (or record formal amendments referencing the original ADR ID).
- Scientific or baseline requirement changes require formal human/team approval through the project decision process.
- Do not create speculative or unapproved ADRs as `Accepted`.
