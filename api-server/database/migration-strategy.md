# Migration Strategy

> **Status: MIXED — Full strategy PROPOSED.** `SB-07` (Alembic-only authority) is human-approved and only **M0 (empty local baseline `0000_baseline`)** is authorized (`011` `APP-01`), independently verified (`019`), and owner-approved (`020`) against a **disposable local database** at `api-server` `d0db14d` (PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), merged to `main` at `a79432e`; creates `alembic_version` only with zero domain tables). **M1–M6 domain migrations, hosted Supabase migrations, and database roles are NOT authorized** (see [`../APPROVALS.md`](../APPROVALS.md)).
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); owner decisions recorded in [`026`](../plans/026-m1-owner-decision-record.md) (Package L); not implementation-authorized.
> Sources: [`plans/002`](../plans/002-database-schema-plan.md) (revision 3, `8a012f2`) §16, [`plans/009`](../plans/009-backend-implementation-readiness.md) §3, [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03) §8–§9; M1 reconciled by [`plans/022`](../plans/022-m1-identity-design-reconciliation.md#64-upgrade-and-downgrade). Table counts below are recalculated after the Supabase Auth change (`user_sessions` removed) and M1 Package L/P reconciliation (`022` §7.5).

## Plain-English summary

The schema is built in small numbered steps. Each step only references tables from earlier steps and creates its own protection triggers, so no table ever exists unprotected. Alembic in the `api-server` repository is the **only** history; this repository holds the design, never executable migrations.

## Rules (SB-07, approved)

1. Alembic in `api-server` is the only way GrainVision tables change, on every database (SQLite, Docker PostgreSQL, Supabase).
2. Forbidden: DDL in the Supabase SQL Editor, schema edits in the Table Editor, Supabase CLI migrations, a hand-kept `schema.sql`. A generated, read-only schema dump labelled with its Alembic revision may be published.
3. PostgreSQL enables `include_schemas` and allowlists owned `gv` before reflection. SQLite compares schema-free metadata against main. Both exclude version/internal tables and compare only application objects in scope. See [022 §6.4](../plans/022-m1-identity-design-reconciliation.md#64-upgrade-and-downgrade) for no-diff and injected-drift checks.
4. On the shared Supabase database, only the Backend Developer runs `alembic upgrade head`, from `main`, after CI passes. Feature-branch migrations run only on local Docker PostgreSQL. A merged migration is never edited; fixes are new revisions.
5. After every shared upgrade: `alembic check` plus a schema-dump comparison; any difference is a defect.
6. Each revision is tested `upgrade`/`downgrade` on empty and populated SQLite (foreign keys on) and PostgreSQL, and the trigger/index catalog is compared with an expected list.
7. Seed/reference data (e.g. cultivars) is an Alembic data migration or an idempotent script in `api-server`.
8. Once real research data exists: no destructive downgrade; recovery is restore plus roll-forward.

## Steps

| Step | Proposed Alembic revision | Tables (count) | Also creates | Needs approval of | Status |
|---|---|---|---|---|---|
| **M0** | `0000_baseline` | none (0) | Alembic version table only | Category A (`plans/008` §3) | **Authorized for WG-1 (local only)** |
| **M1** | `0001_identity` | 2 (`users`, `audit_events`) or 3 (+ `account_provisioning` if D4 selects P) | [022 §6.4](../plans/022-m1-identity-design-reconciliation.md#64-upgrade-and-downgrade): verify pre-provisioned `gv_runtime`, create `gv`, grant target-database ACL/RLS and health read, add triggers on both engines. Cluster operator provisions roles outside Alembic | M1-D1–D9 | Proposed |
| **M2** | `0002_capture` | `devices`, `cultivars`, `samples`, `assets`, `capture_sessions`, `image_pairs` (6) | Append-only/transition triggers; revoke + RLS | PD-03, OD-08, OD-15 (PCH-15/16) | Proposed |
| **M3** | `0003_analysis` | `calibration_profiles`, `model_artifacts` (provisional columns), `job_queue`, `job_attempts` (4) | PD-04 triggers both engines; lease/attempt `CHECK`s; revoke + least-privilege grants | D1–D7 on api-server#13 ([`030`](../plans/030-be-m3-02-durable-job-queue-implementation-plan.md)): OD-B06, OD-13, PD-04/OD-15 (PCH-14/16) M3 portions; L1 agreement on `model_artifacts` outstanding | **Implemented and merged** (api-server #46); not applied to hosted |
| **M3** (results) | assigned when #15 is dispatched | `analysis_runs`, `predicted_instances`, `kernel_measurements`, `run_seals` (4) | Scientific `CHECK`s, seal triggers | OD-03, OD-04, OD-05, OD-14, OD-15 (PCH-13); `gv-kernel-v1.0` frozen (`GV-ARCH-02`); owned by BE-M3-04 (#15) | Proposed (moved out of `0003` by D1) |
| **M4** | device sync (number follows the M3 results migration, D1; api-server#17 is blocked by #15 because `sync_inbox.run_id` references `analysis_runs`) | `device_credentials`, `sync_inbox`, `sync_conflicts` (3) | Triggers; revoke + RLS | OD-16, OD-17 | Proposed |
| M5 | `0101_evaluation` | `evaluators`, `evaluator_assignments`, `reference_kernels`, `evaluator_submissions`, `adjudications`, `adjudication_inputs`, `instance_reference_matches` (7) | Blinding-related constraints | OD-09, OD-18, OD-B05 (adviser) | Proposed, Gate 3A |
| M6 | `0102_benchmarks` | `dataset_versions`, `evaluation_reports`, `evaluation_metrics` (3) | — | Report format from `ai-model` | Proposed, Gate 3A |

**Totals (proposed, [`022` §7.5](../plans/022-m1-identity-design-reconciliation.md#75-table-counts)):** Gate 1 = **19** (Package L) or **20** (Package P); Gate 3A = **10**; overall **29** or **30**.

**Supersession note.** The former `gv_app` role is replaced by pre-provisioned `gv_runtime` and separate `gv_api` login. [022 §6.4](../plans/022-m1-identity-design-reconciliation.md#64-upgrade-and-downgrade).

**Downgrade and cluster-role rule (proposed).** Remove application M1 objects and revoke grants introduced in the target database. Retain cluster roles and inherited platform defaults. Per-run login/database cleanup is isolated. A cluster operator may remove the group only during quiescent maintenance after cluster-wide dependency checks. [022 §6.4](../plans/022-m1-identity-design-reconciliation.md#64-upgrade-and-downgrade).

```mermaid
flowchart LR
    M0["M0 baseline\n(no tables)"] --> M1["M1 identity (proposed)\n2 or 3 tables in schema gv\n+ gv_runtime role, RLS policies, revokes"]
    M1 --> M2["M2 capture\n6 tables"]
    M2 --> M3["M3 analysis\n0003: 4 queue tables + results migration: 4 tables"]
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

## Applying to the hosted Supabase project (future, not authorized; proposed [`022` §12](../plans/022-m1-identity-design-reconciliation.md#12-m1-dispatch-candidate-and-hosted-path-gv-c06))

1. Separate written owner authorization for the exact hosted deployment operation (not part of M1).
2. Confirm hosted dashboard prerequisites: Data API off, public sign-up and anonymous sign-in off, and asymmetric JWT signing key active.
3. Connect via the **session pooler** (port 5432) using `sslmode=verify-full` + Supabase root certificate; verify the operator has pre-provisioned `gv_runtime`, then run approved Alembic revisions from `main` as the platform migration owner (`postgres`).
4. Provision the `gv_api.<project-ref>` `LOGIN` role (`IN ROLE gv_runtime`) via `scripts/provision_db_login.py --hosted --authorization-ref <ref>` (password stored directly in the secret store, never in argv, env echo, or logs).
5. Run `alembic check` + schema-dump drift check and capture sanitized hosted verification evidence (`014` items 1–4: catalog owners, effective ACLs via `aclexplode`, default privileges, RLS/policies, role attributes, issuer/JWKS smoke test, and synthetic append-only audit smoke test) in [`../updates/`](../updates/README.md).
