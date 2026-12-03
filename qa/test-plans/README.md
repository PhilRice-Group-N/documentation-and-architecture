# QA — Test Plans

Test plans and verification checklists aligned with `project-blueprint` acceptance gates and QA test IDs.

- **Scope:** Cross-repository (`web-dashboard`, `api-server`, `ai-model`, `edge-client`)
- **Responsible Contributors:** QA Tester (reviewed by relevant component developers)
- **Template to Use:** [`../../templates/implementation-plan.md`](../../templates/implementation-plan.md) (adapt sections for test scope, prerequisites, and pass/fail oracles)
- **Recommended Filenames:** `gate-<id>-test-plan.md` or `TP-NNN-short-name.md` (e.g., `gate-0-contract-test-plan.md`, `gate-1-mvp-integration-plan.md`, `gate-2-legacy-pi-plan.md`)

## What Belongs Here

- Gate-specific test plans (Gate 0, Standalone Edge MVP, Gate 1, Gate 2, Gate 3A, Gate 3B, Gate 4)
- Requirement-to-test traceability updates mapping `DO-*`, `GV-*`, and `QA-*` IDs
- Scientific calculation verification plans (`QA-SCI-*`)
- Security, failure-recovery, and offline sync verification plans (`QA-API-*`, `QA-EDGE-*`)
- Hardware qualification test protocols (`QA-HW-*`)

## Notes

- Plans define *how* a gate or feature will be verified before execution. Record actual execution results in [`../test-reports/`](../test-reports/README.md).
