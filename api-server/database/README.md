# API Server — Database Documentation

Consolidated, human-readable database specification for `api-server`. Executable SQLAlchemy models and Alembic migrations will live **only** in the [`api-server`](https://github.com/PhilRice-Group-N/api-server) repository.

> **Do NOT place operational `schema.sql`, `seed.sql`, or executable Alembic migration scripts in this repository** (ADR-2, SB-07).

## Status (2026-12-03)

See [`../APPROVALS.md`](../APPROVALS.md) for the central approval and verification index. **M1 and all domain tables are NOT authorized.**

| Item | Status |
|---|---|
| GrainVision domain tables implemented | **Zero domain tables** in the WG-1 migration chain (`0000_baseline` creates `alembic_version` only on tested SQLite and disposable PostgreSQL) |
| M0 empty local baseline (`APP-01`, `SB-07`; [`011`](../plans/011-platform-and-wg1-approval-record.md) `0fed6d1`, [`020`](../plans/020-wg1-final-human-approval-record.md)) | **Independently verified (PASS WITH NON-BLOCKING FINDINGS)** by Codex [`019`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/7365285b32b3cef012831d0a50aa900e0fd719d5/api-server/plans/019-wg1-independently-verified-closures.md) and **Human-approved** in [`020`](../plans/020-wg1-final-human-approval-record.md) at `d0db14d` (PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), manual merge pending) |
| Platform: PostgreSQL central + SQLite edge (PD-01); producer-generated UUIDs (PD-05); science only in `grainvision_core` (PD-06) | **Human-approved** |
| Supabase as shared dev database (SB-01); Supabase Auth (SB-02); private Supabase Storage (SB-03); no direct browser access (SB-04); Alembic-only migrations (SB-07); new keys + asymmetric JWT (SB-08) | **Human-approved** |
| Docker PostgreSQL for local development and tests (OD-B07) | **Human-approved** |
| M0 empty Alembic baseline, local disposable database only (WG-1) | **Implemented and self-validated** (`api-server` `5ec198d`); Codex [`012`](../plans/012-wg1-independent-audit.md) requires test-isolation corrections before approval |
| M1 identity design | **PROPOSED, corrected** after Codex [`014`](../plans/014-supabase-and-m1-readiness-audit.md) NOT READY: see [`016`](../plans/016-corrected-m1-implementation-readiness.md). Adds a proposed third M1 table `account_provisioning` **only if decision M1-D4 is approved** |
| The 19 Gate 1 tables (20 if M1-D4 is approved), the 10 Gate 3A tables, all columns and constraints | **PROPOSED**, awaiting approval. Codex [`013`](../plans/013-database-final-verification.md): VIABLE WITH REQUIRED REVISIONS (GV-B01 before M2, GV-B02 before M3, GV-B03 before Gate 3A) |
| Hosted Supabase migrations, role creation, research-data upload | **Not authorized** |

Status vocabulary: **Proposed** → **Human-approved** → **Implementation-authorized** → **Implemented** → **Self-validated** → **Independently verified**. A proposed specification is **not** permission to implement it.

## Documents

| Document | Contents |
|---|---|
| [`database-design.md`](database-design.md) | Purpose, platform, traceability, design changes (PCH), domains, conventions, defect extensibility, count/area/weight, edge implications, ownership, scope |
| [`entity-relationship-diagram.md`](entity-relationship-diagram.md) | MVP ERD, complete logical ERD, relationship summary |
| [`data-dictionary.md`](data-dictionary.md) | Every proposed table and column |
| [`constraints-and-scientific-integrity.md`](constraints-and-scientific-integrity.md) | Chalkiness storage and `CHECK`s, kernel truth table, enforcement layers, lease timing, deletion and immutability rules |
| [`migration-strategy.md`](migration-strategy.md) | Migration rules, steps M0–M6 with recalculated counts, milestones |
| [`security-and-asset-storage.md`](security-and-asset-storage.md) | Blob storage, database access control, backups |

## Table counts (proposed)

| Scope | Count | Tables |
|---|---|---|
| Gate 1 | **19** | `users`, `audit_events`, `devices`, `cultivars`, `samples`, `assets`, `capture_sessions`, `image_pairs`, `calibration_profiles`, `model_artifacts`, `job_queue`, `job_attempts`, `analysis_runs`, `predicted_instances`, `kernel_measurements`, `run_seals`, `device_credentials`, `sync_inbox`, `sync_conflicts` |
| Gate 3A | **10** | `evaluators`, `evaluator_assignments`, `reference_kernels`, `evaluator_submissions`, `adjudications`, `adjudication_inputs`, `instance_reference_matches`, `dataset_versions`, `evaluation_reports`, `evaluation_metrics` |
| Not created without approval | — | `defect_definitions`, `defect_measurements`, `gravimetric_measurements`, `mass_estimates`, `device_telemetry`, `sample_aggregates` |

## Source revisions

- Requirements: `project-blueprint` `4cc303d`.
- Planning: `documentation-and-architecture` `ee34107` (plans [`002`](../plans/002-database-schema-plan.md) r3, [`009`](../plans/009-backend-implementation-readiness.md), [`010`](../plans/010-supabase-integration-plan.md)); approvals in [`../plans/011-platform-and-wg1-approval-record.md`](../plans/011-platform-and-wg1-approval-record.md).
- History, reviews and rationale stay in [`../plans/`](../plans/README.md). When a consolidated page and a plan disagree, the consolidated page is the current proposal; report the conflict rather than guessing.
