# Development Update — BE-DEPLOY-02 Hosted Supabase Migration to `0102_benchmarks`

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-13` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213` (owner and release operator). Planner and executor: Claude (Opus 5.5, low) |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#66` (closed after owner acceptance). No code PR: hosted operation only |
| **Release SHA** | `c00a3687d5441d0f2ae91f3bc7d6c5b002328fed` (`main`); post-merge CI `48993213747` passed |
| **Authorization** | Authorization D on [#66](https://github.com/PhilRice-Group-N/api-server/issues/66), approved by the owner with manual-backup conditions |
| **Hosted target** | Supabase development project, PostgreSQL 17.12 |
| **Revision** | `0001_identity` → `0102_benchmarks` |
| **Status** | `Executed and accepted by the owner`. Hosted schema only. No Auth, Storage, key, grant-outside-migrations or RLS changes |

---

## Summary

The hosted development database now carries the full current backend schema.

The upgrade ran 7 migrations in one transaction: `0002_capture`, `0003_analysis`, `0004_results`, `0005_device_sync`, `0101_evaluation`, `0103_edge_import`, `0102_benchmarks`. Existing identity and audit records were preserved.

## Steps

1. **Preflight (read-only):**
   - Hosted was at `0001_identity` with no drift. The `#8` end state held: 2 users, 56 audit rows, grants, RLS, triggers, runtime denials, TLS `verify-full`, wrong CA refused, one ES256 key.
2. **Local rehearsal:** on a disposable PostgreSQL 17 with a non-superuser owner and `gv_runtime` pre-provisioned, the same as hosted.
   - Steps: `0001_identity`, then seeded identity rows, then head.
   - Identity rows were byte-identical afterwards.
   - RLS on all tables; no public function EXECUTE; no SECURITY DEFINER functions.
   - SQL review: no destructive PostgreSQL operations; no roles or extensions.
3. **D0 backup:** the Free plan has no scheduled backups or point-in-time recovery, so the backup was manual and logical.
   - Two `pg_dump` 17 dumps: the `gv` schema with data, and `public.alembic_version`.
   - Stored privately with SHA-256 checksums.
   - Restored into an isolated PostgreSQL 17 database. Counts and md5 matched hosted.
   - Note: combining `-n gv` with `-t public.alembic_version` makes `pg_dump` dump only the `-t` table. The listing check caught this, and the backup was retaken as two dumps.
   - **Scope:** an application-schema backup only, not a full Supabase project backup.
4. **D1:** the preflight re-run was identical, and no application writer was connected.
5. **D2:** `alembic upgrade 0102_benchmarks` ran as the migration login over `verify-full`. It succeeded.
6. **D3 (read-only):**
   - `alembic current` = head; full `alembic check` is clean.
   - 29 `gv` tables, all with RLS on.
   - 223 constraints, 75 indexes, 15 functions (0 SECURITY DEFINER).
   - Platform roles hold no privileges on `gv`.
   - Runtime denials hold (audit and results are append-only; no CREATE).
   - Identity md5 and counts are unchanged; wrong CA refused; JWKS unchanged.

## Follow-ups

- Hosted Docker runtime mode (api-server PR #67): runs as `gv_api` only and never auto-migrates. Its read-only smoke test passed.
- Hosted writes (devices, samples, models, jobs) need a separate authorization, after PR #67 merges.
