# API Server — Implementation Plans

Lightweight technical plans supplementing GitHub Issues for `api-server`.

> **M1 identity: PROPOSED** — see [`022`](022-m1-identity-design-reconciliation.md) (reconciles [`016`](016-corrected-m1-implementation-readiness.md)). Owner decisions in [`026`](026-m1-owner-decision-record.md); not implementation-authorized.

- **Source Repository:** `PhilRice-Group-N/api-server`
- **Responsible Contributors:** Backend Developer (and AI planning/implementation agents)
- **Template to Use:** [`../../templates/implementation-plan.md`](../../templates/implementation-plan.md)
- **Recommended Filenames:** `NNN-short-feature-name.md` or `issue-<number>-short-name.md` (e.g., `001-fastapi-scaffold-and-alembic.md`, `002-durable-inference-job-queue.md`)

## What Belongs Here

- Feature implementation plans (e.g., `GV-ARCH-03`, `GV-API-01`, `GV-API-02`, `GV-API-03`)
- Database schema and migration change plans
- API endpoint and security design proposals
- Backend bug-fix and failure-recovery plans
- Integration plans for `grainvision_core` updates or `edge-client` sync

## Notes

- GitHub Issues in `api-server` remain the primary task tracker. Link every plan to its GitHub issue, `project-blueprint` objective, and `GV-*` task ID.

## Plan Index

| Plan | Status |
|---|---|
| [`001-predecessor-schema-analysis.md`](001-predecessor-schema-analysis.md) — predecessor Supabase schema inventory and GrainVision gap analysis | PROPOSED — REVIEWED, RE-VERIFIED AND REVISED (r3); AWAITING HUMAN APPROVAL |
| [`002-database-schema-plan.md`](002-database-schema-plan.md) — proposed GrainVision database schema, ERDs and migration roadmap | PROPOSED — REVIEWED, RE-VERIFIED AND REVISED (r3); AWAITING HUMAN APPROVAL |
| [`003-backend-architecture-plan.md`](003-backend-architecture-plan.md) — proposed `api-server` architecture, API design, durable jobs, edge sync and security | PROPOSED — REVIEWED, RE-VERIFIED AND REVISED (r3); AWAITING HUMAN APPROVAL |
| [`004-backend-implementation-roadmap.md`](004-backend-implementation-roadmap.md) — dependency-ordered work groups mapped to existing `GV-*` tasks | PROPOSED — REVIEWED, RE-VERIFIED AND REVISED (r3); AWAITING HUMAN APPROVAL |
| [`005-codex-viability-review.md`](005-codex-viability-review.md) — independent Codex planning-viability review of `d00cd60` and focused re-verification of `8ca7b63` (verdict both times: VIABLE WITH REQUIRED REVISIONS) | INDEPENDENT REVIEW |
| [`006-planning-reconciliation.md`](006-planning-reconciliation.md) — finding-by-finding resolution (revisions 2 and 3) | PROPOSED — AWAITING HUMAN APPROVAL |
| [`007-codex-final-verification.md`](007-codex-final-verification.md) — final targeted Codex verification of revision `8a012f2` (**pending**; prompt and launch instructions recorded) | PENDING |
| [`008-gate-0-decision-guide.md`](008-gate-0-decision-guide.md) — plain-English guide to every open decision, with recommendations and a response sheet | PROPOSED — DECISIONS AWAITING HUMAN APPROVAL |
| [`009-backend-implementation-readiness.md`](009-backend-implementation-readiness.md) — table justification, incremental migration steps, work-group dependencies and first AGY handoff scope | PROPOSED — AWAITING HUMAN APPROVAL |
| [`010-supabase-integration-plan.md`](010-supabase-integration-plan.md) — Supabase-first platform: predecessor setup and history, Auth, Storage, access control, migration discipline, implementation order, Supabase settings | PROPOSED — AWAITING HUMAN APPROVAL AND FOCUSED REVIEW |
| [`011-platform-and-wg1-approval-record.md`](011-platform-and-wg1-approval-record.md) — owner approvals of 2026-12-03 (SB-01–04, 07, 08; PD-01, 05, 06; OD-B07; APP-01 = WG-1 only) | RECORD OF HUMAN DECISIONS |
| [`012-wg1-independent-audit.md`](012-wg1-independent-audit.md) — independent Codex audit of initial WG-1 candidate `5ec198d` (verdict: REQUIRED CORRECTIONS BEFORE APPROVAL; preserved verbatim) | INDEPENDENT AUDIT (SUPERSEDED BY `019`) |
| [`013-database-final-verification.md`](013-database-final-verification.md) — independent Codex final verification of database schema revision 3 (verdict: VIABLE WITH REQUIRED REVISIONS; preserved verbatim) | INDEPENDENT AUDIT |
| [`014-supabase-and-m1-readiness-audit.md`](014-supabase-and-m1-readiness-audit.md) — independent Codex Supabase design and M1 readiness audit (verdict: NOT READY; preserved verbatim) | INDEPENDENT AUDIT |
| [`015-foundational-audit-reconciliation.md`](015-foundational-audit-reconciliation.md) — reconciliation register tracking findings from Codex reports `012`, `013`, and `014` (`016` remains on open PR #2 / `docs/foundational-audit-reconciliation`) | RECONCILIATION REGISTER |
| [`016-corrected-m1-implementation-readiness.md`](016-corrected-m1-implementation-readiness.md) — recovered verbatim from PR [`#2`](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/2) @ `f588089`; reconciled by [`022`](022-m1-identity-design-reconciliation.md) | PROPOSED |
| [`017-wg1-audit-corrections-reverification.md`](017-wg1-audit-corrections-reverification.md) — independent Codex re-verification of Pass 1 (`86fe43a`; verdict: REQUIRED CORRECTIONS BEFORE APPROVAL; preserved verbatim) | INDEPENDENT AUDIT (SUPERSEDED BY `019`) |
| [`017-codex-focused-reverification.md`](017-codex-focused-reverification.md) — independent Codex focused re-verification and approval traceability assessment (preserved verbatim) | INDEPENDENT AUDIT |
| [`017-wg1-audit-corrections-reverification-addendum.md`](017-wg1-audit-corrections-reverification-addendum.md) — independent Codex isolated rerun addendum for `86fe43a` (preserved verbatim) | INDEPENDENT AUDIT |
| [`018-wg1-final-targeted-reverification.md`](018-wg1-final-targeted-reverification.md) — independent Codex targeted re-verification of Pass 2 (`17afe36`; verdict: REQUIRED CORRECTIONS BEFORE APPROVAL; preserved verbatim) | INDEPENDENT AUDIT (SUPERSEDED BY `019`) |
| [`019-wg1-independently-verified-closures.md`](019-wg1-independently-verified-closures.md) — independent Codex closure of GV-A01 and GV-A03 at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` (verdict: PASS WITH NON-BLOCKING FINDINGS; preserved verbatim) | INDEPENDENT AUDIT — FINAL WG-1 PASS |
| [`020-wg1-final-human-approval-record.md`](020-wg1-final-human-approval-record.md) — verbatim owner final approval of WG-1 / M0 at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` (merged to `api-server` `main` at `a79432e`) | RECORD OF HUMAN DECISIONS |
| [`021-wg1-local-postgres-fallback-clarification.md`](021-wg1-local-postgres-fallback-clarification.md) — verbatim owner clarification approving the audited non-CI local Compose loopback fallback (`127.0.0.1:55432/postgres`) under mandatory GV-A01 guards | RECORD OF HUMAN DECISIONS (ADDENDUM TO `020`) |
| [`022-m1-identity-design-reconciliation.md`](022-m1-identity-design-reconciliation.md) — M1 identity reconciliation and decision packet (`BE-M1-01`, [`api-server#2`](https://github.com/PhilRice-Group-N/api-server/issues/2)) | PROPOSED — AWAITING INDEPENDENT REVIEW AND OWNER DECISIONS |
| [`023-m1-identity-review-corrections.md`](023-m1-identity-review-corrections.md) | Proposed GV-D01–D11 dispositions |
| [`024-m1-identity-implementation-interface.md`](024-m1-identity-implementation-interface.md) | Proposed #4–#6 shared interface and delivery sequence |
| [`025-m1-identity-finalization-record.md`](025-m1-identity-finalization-record.md) | Proposed GV-D06/D12 dispositions, frontend alignment, owner decision packet and PR #7 merge prerequisites |
| [`026-m1-owner-decision-record.md`](026-m1-owner-decision-record.md) | RECORD OF HUMAN DECISION — M1-D1–D9 (Package L), PD-03/04 M1 portions, TP-1–TP-6, Q-FE-1–3 |
| [`027-m2-capture-decision-record.md`](027-m2-capture-decision-record.md) | RECORD OF OWNER DECISIONS — M2 capture (api-server#9): PD-03/PD-04/OD-15 M2 portions, OD-08, GV-B01, pilot rule, OD-B01 M2 subset (provisional); L1 and frontend agreement pending |
| [`028-be-m2-02-blob-storage-implementation-plan.md`](028-be-m2-02-blob-storage-implementation-plan.md) | IMPLEMENTED AND MERGED — BE-M2-02 (api-server#10): S1–S4, A1 (provisional; frontend agreement owner-reported), A2, delivery D, review corrections D14–D18; PRs #39, #40 |
| [`029-be-m2-03-pair-ingestion-implementation-plan.md`](029-be-m2-03-pair-ingestion-implementation-plan.md) | IMPLEMENTED AND MERGED; ISSUE OPEN — BE-M2-03 (api-server#11): OD-07, OD-B03, provisional pair routes, fixture-only Capture QC port; PR #45. Genuine GV-AI-01 QC and frontend agreement pending |
| [`030-be-m3-02-durable-job-queue-implementation-plan.md`](030-be-m3-02-durable-job-queue-implementation-plan.md) | IMPLEMENTED AND MERGED; ACCEPTED WITHIN D8 — BE-M3-02 (api-server#13): D1–D8 (M3 migration split, OD-B06, OD-13, PD-04/OD-15 M3 portions), four-table `0003_analysis`, lease-fenced queue; PR #46. QA-API-03 not passed: integrated `analysis_runs` checks transferred to #15; `model_artifacts` provisional (L1 → #14) |

Consolidated specifications derived from these plans: [`../architecture/`](../architecture/README.md) and [`../database/`](../database/README.md). Plans remain the historical record and are not rewritten.
