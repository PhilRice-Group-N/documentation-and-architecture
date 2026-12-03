# API Server — Implementation Plans

Lightweight technical plans supplementing GitHub Issues for `api-server`.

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
| [`012-wg1-independent-audit.md`](012-wg1-independent-audit.md) — **Codex** independent WG-1 implementation audit of `api-server` `5ec198d` (verbatim) | INDEPENDENT REVIEW: REQUIRED CORRECTIONS BEFORE APPROVAL |
| [`013-database-final-verification.md`](013-database-final-verification.md) — **Codex** final verification of database revision 3 (verbatim) | INDEPENDENT REVIEW: VIABLE WITH REQUIRED REVISIONS |
| [`014-supabase-and-m1-readiness-audit.md`](014-supabase-and-m1-readiness-audit.md) — **Codex** Supabase design and M1 readiness audit (verbatim) | INDEPENDENT REVIEW: NOT READY |
| [`015-foundational-audit-reconciliation.md`](015-foundational-audit-reconciliation.md) — finding-by-finding register for 012–014, classified by blocking milestone | RECONCILIATION REGISTER (open) |
| [`016-corrected-m1-implementation-readiness.md`](016-corrected-m1-implementation-readiness.md) — corrected M1 identity design: tables, roles/RLS matrix, provisioning recovery, lifecycle, bootstrap, JWT, frontend contract, PD-04, acceptance criteria, decisions | PROPOSED: AWAITING FOCUSED CODEX RE-VERIFICATION AND HUMAN APPROVAL |

Consolidated specifications derived from these plans: [`../architecture/`](../architecture/README.md) and [`../database/`](../database/README.md). Plans remain the historical record and are not rewritten.
