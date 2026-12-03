# Quality Assurance (QA) Documentation

Cross-repository test plans, test execution reports, and bug investigation records for GrainVision.

- **Scope:** Cross-repository (`web-dashboard`, `api-server`, `ai-model`, `edge-client`)
- **Primary Contributor:** QA Tester (independent verification; does not own feature or hardware implementation)
- **Related Blueprint Objectives:** `GO-04` (`DO-4.1`–`DO-4.4`), `QA-OBJ-01`–`QA-OBJ-07`, `GV-TEST-01`, Gates 0–4

## Subdirectories

| Directory | Purpose | Template |
|---|---|---|
| [`test-plans/`](test-plans/README.md) | Gate-aligned test plans, test case matrices, and verification checklists | [`implementation-plan.md`](../templates/implementation-plan.md) |
| [`test-reports/`](test-reports/README.md) | Actual test execution evidence, scientific verification, and gate packets | [`test-report.md`](../templates/test-report.md) |
| [`bug-reports/`](bug-reports/README.md) | Reproducible defect investigation records linked to GitHub Issues | [`bug-report.md`](../templates/bug-report.md) |

## Verification Rules

- Reuse canonical QA test IDs (`QA-SCI-*`, `QA-API-*`, `QA-UI-*`, `QA-INT-*`, `QA-EDGE-*`, `QA-HW-*`, `QA-RES-*`) and acceptance gates from `project-blueprint`.
- Keep the four evidence classes strictly separate:
  1. **Software Fixtures**
  2. **Genuine AI Integration Runs**
  3. **Offline Research & Blinded Human Evaluation**
  4. **Physical Hardware Qualification**
- Never mark unexecuted tests as passed. Every passed test must cite exact commit SHAs, inputs, and observed outputs.
- QA verifies implementation and evidence; hardware build and edge implementation remain shared team responsibilities.
