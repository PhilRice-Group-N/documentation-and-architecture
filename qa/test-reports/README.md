# QA — Test Reports

Recorded evidence from executed test runs, integration verifications, scientific checks, and hardware qualification runs.

- **Scope:** Cross-repository (`web-dashboard`, `api-server`, `ai-model`, `edge-client`)
- **Responsible Contributors:** QA Tester
- **Template to Use:** [`../../templates/test-report.md`](../../templates/test-report.md)
- **Recommended Filenames:** `TR-NNN-short-name.md` or `gate-<id>-<YYYY-MM-DD>-report.md` (e.g., `TR-001-gate-0-scientific-fixtures.md`, `TR-002-gate-1-e2e-integration.md`)

## What Belongs Here

- Actual executed test reports referencing exact commit SHAs across tested repositories
- Scientific calculation verification results (`QA-SCI-*`)
- API contract, auth, and crash-recovery test evidence (`QA-API-*`)
- Dashboard UI and genuine end-to-end integration test findings (`QA-UI-*`, `QA-INT-*`)
- Standalone edge and physical hardware qualification evidence (`QA-EDGE-*`, `QA-HW-*`)
- Gate readiness evidence packets

## Rules

- **Never mark unexecuted tests as passed.**
- Always declare the **Evidence Class** (`Software Fixtures`, `Genuine AI Integration`, `Offline Research & Blinded Human Evaluation`, or `Physical Hardware Qualification`).
- Record exact commit SHAs, wheel hashes (when testing `grainvision_core`), inputs, and observed outputs.
