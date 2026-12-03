# Migration Strategy

> **Status: MIXED — Full strategy PROPOSED.** `SB-07` (Alembic-only authority) is human-approved and only **M0 (empty local baseline `0000_baseline`)** is authorized (`011` `APP-01`), independently verified (`019`), and owner-approved (`020`) against a **disposable local database** at `api-server` `d0db14d` (PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), manual merge pending; creates `alembic_version` only with zero domain tables). **M1–M6 domain migrations, hosted Supabase migrations, and database roles are NOT authorized** (see [`../APPROVALS.md`](../APPROVALS.md)).
> Sources: [`plans/002`](../plans/002-database-schema-plan.md) (revision 3, `8a012f2`) §16, [`plans/009`](../plans/009-backend-implementation-readiness.md) §3, [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03) §8–§9. Table counts below are recalculated after the Supabase Auth change (`user_sessions` removed).

## Plain-English summary

The schema is built in small numbered steps. Each step only references tables from earlier steps and creates its own protection triggers, so no table ever exists unprotected. Alembic in the `api-server` repository is the **only** history; this repository holds the design, never executable migrations.

## Rules (SB-07, approved)

1. Alembic in `api-server` is the only way GrainVision tables change, on every database (SQLite, Docker PostgreSQL, Supabase).
2. Forbidden: DDL in the Supabase SQL Editor, schema edits in the Table Editor, Supabase CLI migrations, a hand-kept `schema.sql`. A generated, read-only schema dump labelled with its Alembic revision may be published.
3. Alembic's `include_object` filter ignores Supabase-managed schemas; no FK into them.
4. On the shared Supabase database, only the Backend Developer runs `alembic upgrade head`, from `main`, after CI passes. Feature-branch migrations run only on local Docker PostgreSQL. A merged migration is never edited; fixes are new revisions.
5. After every shared upgrade: `alembic check` plus a schema-dump comparison; any difference is a defect.
6. Each revision is tested `upgrade`/`downgrade` on empty and populated SQLite (foreign keys on) and PostgreSQL, and the trigger/index catalog is compared with an expected list.
7. Seed/reference data (e.g. cultivars) is an Alembic data migration or an idempotent script in `api-server`.
8. Once real research data exists: no destructive downgrade; recovery is restore plus roll-forward.

## Steps

| Step | Proposed Alembic revision | Tables (count) | Also creates | Needs approval of | Status |
|---|---|---|---|---|---|
| **M0** | `0000_baseline` | none (0) | Alembic version table only. Role `gv_app` and revoke/RLS defaults are **added in M1**, not M0, because creating roles on the hosted project is not yet authorized | Category A (`plans/008` §3) | **Authorized for WG-1 (local only)** |
| **M1** | `0001_identity` | `users`, `audit_events` (2), **plus `account_provisioning` if M1-D4 is approved (3)** | PostgreSQL: schema `gv`; group role `gv_runtime NOLOGIN` (idempotent); column-limited grants; `REVOKE` from `PUBLIC`/`anon`/`authenticated`/`service_role`; RLS with explicit `gv_runtime` policies; append-only/column-limited/transition triggers (both engines). The `gv_api` login is provisioned outside Alembic. See [`016`](../plans/016-corrected-m1-implementation-readiness.md) | M1-D1 – M1-D9 (`016` §12); SB-02 (approved) | Proposed (corrected after Codex `014`) |
| **M2** | `0002_capture` | `devices`, `cultivars`, `samples`, `assets`, `capture_sessions`, `image_pairs` (6) | Append-only/transition triggers; revoke + RLS | PD-03, OD-08, OD-15 (PCH-15/16) | Proposed |
| **M3** | `0003_analysis` | `calibration_profiles`, `model_artifacts`, `job_queue`, `job_attempts`, `analysis_runs`, `predicted_instances`, `kernel_measurements`, `run_seals` (8) | Scientific `CHECK`s, seal triggers, lease columns | OD-03, OD-04, OD-05, OD-14, OD-15 (PCH-13/14); `gv-kernel-v1.0` frozen (`GV-ARCH-02`) | Proposed |
| **M4** | `0004_device_sync` | `device_credentials`, `sync_inbox`, `sync_conflicts` (3) | Triggers; revoke + RLS | OD-16, OD-17 | Proposed |
| M5 | `0101_evaluation` | `evaluators`, `evaluator_assignments`, `reference_kernels`, `evaluator_submissions`, `adjudications`, `adjudication_inputs`, `instance_reference_matches` (7) | Blinding-related constraints | OD-09, OD-18, OD-B05 (adviser) | Proposed, Gate 3A |
| M6 | `0102_benchmarks` | `dataset_versions`, `evaluation_reports`, `evaluation_metrics` (3) | — | Report format from `ai-model` | Proposed, Gate 3A |

**Totals:** Gate 1 = 2 + 6 + 8 + 3 = **19 tables**; Gate 3A = 7 + 3 = **10 tables**; overall **29** proposed tables. The 30 in revision 3 included `user_sessions`. **If M1-D4 is approved**, M1 has 3 tables: Gate 1 = **20**, overall **30**.

**Change from `plans/010` §9:** `010` placed role `gv_app` in M0. This specification moves it to M1 so that M0 stays a truly empty baseline that WG-1 can build without creating cloud roles (owner instruction 2026-12-03: "Do not create cloud database roles without explicit authorization").

```mermaid
flowchart LR
    M0["M0 baseline\n(no tables)"] --> M1["M1 identity\nusers, audit_events\n+ gv_app role, RLS, revokes"]
    M1 --> M2["M2 capture\n6 tables"]
    M2 --> M3["M3 analysis\n8 tables"]
    M2 --> M4["M4 device and sync\n3 tables"]
    M3 --> M4
    M3 --> M5["M5 evaluation\n7 tables (Gate 3A)"]
    M3 --> M6["M6 benchmarks\n3 tables (Gate 3A)"]
```

**Text equivalent.** Identity comes first; capture references users and devices; analysis references captures; device credentials and sync receipts come after analysis because a receipt can reference an imported run; evaluation and benchmarks are Gate 3A.

## Milestones

| Milestone | Steps | What works | Gate |
|---|---|---|---|
| Initial backend foundation (WG-1) | M0 | App starts; health check; Alembic runs empty baseline on SQLite and Docker PostgreSQL; CI | Gate 0 |
| First functional analysis workflow | M0–M3 | Staff log in, create a sample, upload a pair, queue analysis, view kernels, sweep, export | Gate 0 → 1 |
| Complete Gate 1 MVP | M0–M4 | Plus device auth, edge sync and quarantine, frontend integration, recovery evidence | Gate 1 |
| Research extensions | M5–M6 | Blinded evaluation, adjudication, agreement, benchmarks | Gate 3A |

## Applying to the hosted Supabase project (future, not authorized)

1. Owner authorizes hosted initialization in writing.
2. Backend Developer runs the approved revisions from `main` through the **session pooler** as `postgres`, with `sslmode=verify-full` and the Supabase root certificate.
3. Owner provisions the `gv_api` login (`LOGIN`, member of `gv_runtime`) with the provisioning script after M1 (credential, not schema; [`016`](../plans/016-corrected-m1-implementation-readiness.md) §3.4).
4. Drift check, plus catalog evidence of ownership, effective grants, default privileges, RLS policies and role attributes; result recorded in [`../updates/`](../updates/README.md).
