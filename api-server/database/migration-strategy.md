# Migration Strategy

> **Status: MIXED — Full strategy PROPOSED.** `SB-07` (Alembic-only authority) is human-approved and only **M0 (empty local baseline `0000_baseline`)** is authorized (`011` `APP-01`), independently verified (`019`), and owner-approved (`020`) against a **disposable local database** at `api-server` `d0db14d` (PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), merged to `main` at `a79432e`; creates `alembic_version` only with zero domain tables). **M1–M6 domain migrations, hosted Supabase migrations, and database roles are NOT authorized** (see [`../APPROVALS.md`](../APPROVALS.md)).
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); not approved, not implementation-authorized.
> Sources: [`plans/002`](../plans/002-database-schema-plan.md) (revision 3, `8a012f2`) §16, [`plans/009`](../plans/009-backend-implementation-readiness.md) §3, [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03) §8–§9; M1 reconciled by [`plans/022`](../plans/022-m1-identity-design-reconciliation.md#64-upgrade-and-downgrade). Table counts below are recalculated after the Supabase Auth change (`user_sessions` removed) and M1 Package L/P reconciliation (`022` §7.5).

## Plain-English summary

The schema is built in small numbered steps. Each step only references tables from earlier steps and creates its own protection triggers, so no table ever exists unprotected. Alembic in the `api-server` repository is the **only** history; this repository holds the design, never executable migrations.

## Rules (SB-07, approved)

1. Alembic in `api-server` is the only way GrainVision tables change, on every database (SQLite, Docker PostgreSQL, Supabase).
2. Forbidden: DDL in the Supabase SQL Editor, schema edits in the Table Editor, Supabase CLI migrations, a hand-kept `schema.sql`. A generated, read-only schema dump labelled with its Alembic revision may be published.
3. Alembic's `include_object` filter ignores Supabase-managed schemas (`022` R-01 proposes accepting schemas `None`, `public`, and `gv` while rejecting every name in `IGNORED_SCHEMAS`); no FK into Supabase schemas.
4. On the shared Supabase database, only the Backend Developer runs `alembic upgrade head`, from `main`, after CI passes. Feature-branch migrations run only on local Docker PostgreSQL. A merged migration is never edited; fixes are new revisions.
5. After every shared upgrade: `alembic check` plus a schema-dump comparison; any difference is a defect.
6. Each revision is tested `upgrade`/`downgrade` on empty and populated SQLite (foreign keys on) and PostgreSQL, and the trigger/index catalog is compared with an expected list.
7. Seed/reference data (e.g. cultivars) is an Alembic data migration or an idempotent script in `api-server`.
8. Once real research data exists: no destructive downgrade; recovery is restore plus roll-forward.

## Steps

| Step | Proposed Alembic revision | Tables (count) | Also creates | Needs approval of | Status |
|---|---|---|---|---|---|
| **M0** | `0000_baseline` | none (0) | Alembic version table only (`public.alembic_version`). Role `gv_runtime` and revoke/RLS defaults are **added in M1**, not M0, because creating roles on the hosted project is not yet authorized | Category A (`plans/008` §3) | **Authorized for WG-1 (local only)** |
| **M1** | `0001_identity` | 2 (`users`, `audit_events`) — or 3 with `account_provisioning` if M1-D4 is approved | **Proposed ([`022` §6.4](../plans/022-m1-identity-design-reconciliation.md#64-upgrade-and-downgrade)):** PostgreSQL schema `gv`; `gv_runtime` `NOLOGIN` group role (serialized via advisory lock if absent); column-limited `UPDATE` grants; explicit `REVOKE ALL` on `gv` and `public.alembic_version` (incl. `PUBLIC`, `anon`, `authenticated`, `service_role`); `ENABLE ROW LEVEL SECURITY` with explicit permissive `gv_runtime` policies; immutability/append-only/transition triggers on both engines; `GRANT USAGE ON SCHEMA public` and `SELECT ON public.alembic_version` to `gv_runtime`; login `gv_api` provisioned outside Alembic (`022` §6.5) | M1-D1–D9 ([`022` §13](../plans/022-m1-identity-design-reconciliation.md#13-owner-decision-packet)) | Proposed |
| **M2** | `0002_capture` | `devices`, `cultivars`, `samples`, `assets`, `capture_sessions`, `image_pairs` (6) | Append-only/transition triggers; revoke + RLS | PD-03, OD-08, OD-15 (PCH-15/16) | Proposed |
| **M3** | `0003_analysis` | `calibration_profiles`, `model_artifacts`, `job_queue`, `job_attempts`, `analysis_runs`, `predicted_instances`, `kernel_measurements`, `run_seals` (8) | Scientific `CHECK`s, seal triggers, lease columns | OD-03, OD-04, OD-05, OD-14, OD-15 (PCH-13/14); `gv-kernel-v1.0` frozen (`GV-ARCH-02`) | Proposed |
| **M4** | `0004_device_sync` | `device_credentials`, `sync_inbox`, `sync_conflicts` (3) | Triggers; revoke + RLS | OD-16, OD-17 | Proposed |
| M5 | `0101_evaluation` | `evaluators`, `evaluator_assignments`, `reference_kernels`, `evaluator_submissions`, `adjudications`, `adjudication_inputs`, `instance_reference_matches` (7) | Blinding-related constraints | OD-09, OD-18, OD-B05 (adviser) | Proposed, Gate 3A |
| M6 | `0102_benchmarks` | `dataset_versions`, `evaluation_reports`, `evaluation_metrics` (3) | — | Report format from `ai-model` | Proposed, Gate 3A |

**Totals (proposed, [`022` §7.5](../plans/022-m1-identity-design-reconciliation.md#75-table-counts)):** Gate 1 = **19** (Package L) or **20** (Package P); Gate 3A = **10**; overall **29** or **30**.

**Supersession note (`plans/010` §9 and [`022` X-01](../plans/022-m1-identity-design-reconciliation.md#4-contradiction-register-every-conflicting-passage-has-a-disposition)):** `010` placed a single `gv_app` role in M0. Moving role creation to M1 keeps M0 a truly empty baseline without cloud roles (owner instruction 2026-12-03), and `022` §6 supersedes `gv_app NOLOGIN` with the proposed `gv_runtime` (`NOLOGIN` group role in `0001_identity`) + `gv_api` (`LOGIN` member provisioned outside Alembic).

**Downgrade and cluster-role rule — PROPOSED ([`022` §6.4](../plans/022-m1-identity-design-reconciliation.md#64-upgrade-and-downgrade), [`TP-4`](../plans/022-m1-identity-design-reconciliation.md#technical-parameters-for-owner-acknowledgement)):** `0001_identity` downgrade drops policies, tables, functions, and schema `gv`, and revokes `gv_runtime`'s database, `public`, and `alembic_version` privileges, leaving `alembic_version` only in the database with zero privileges remaining for `gv_runtime`. Downgrade **does not drop `gv_runtime`** because PostgreSQL roles are cluster-wide and other databases on the same cluster may depend on it. In automated tests, teardown drops `gv_api_test_<run>` and drops `gv_runtime` only if that run created it and `pg_shdepend` shows no remaining dependants (`TP-4`).

```mermaid
flowchart LR
    M0["M0 baseline\n(no tables)"] --> M1["M1 identity (proposed)\n2 or 3 tables in schema gv\n+ gv_runtime role, RLS policies, revokes"]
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

## Applying to the hosted Supabase project (future, not authorized; proposed [`022` §12](../plans/022-m1-identity-design-reconciliation.md#12-m1-dispatch-candidate-and-hosted-path-gv-c06))

1. Separate written owner authorization for the exact hosted deployment operation (not part of M1).
2. Confirm hosted dashboard prerequisites: Data API off, public sign-up and anonymous sign-in off, and asymmetric JWT signing key active.
3. Connect via the **session pooler** (port 5432) using `sslmode=verify-full` + Supabase root certificate; run approved Alembic revisions from `main` as the platform migration owner (`postgres`).
4. Provision the `gv_api.<project-ref>` `LOGIN` role (`IN ROLE gv_runtime`) via `scripts/provision_db_login.py --hosted --authorization-ref <ref>` (password stored directly in the secret store, never in argv, env echo, or logs).
5. Run `alembic check` + schema-dump drift check and capture sanitized hosted verification evidence (`014` items 1–4: catalog owners, effective ACLs via `aclexplode`, default privileges, RLS/policies, role attributes, issuer/JWKS smoke test, and synthetic append-only audit smoke test) in [`../updates/`](../updates/README.md).
