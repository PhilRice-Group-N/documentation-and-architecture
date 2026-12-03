# Security and Asset Storage

> **Status: PROPOSED — not approved for implementation unless listed as authorized in the README status table. Nothing described here is implemented. The direction (private Supabase Storage, no direct browser access, least-privilege roles) is approved as SB-03 and SB-04; the details below are proposed.**
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); not approved, not implementation-authorized.
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/002`](../plans/002-database-schema-plan.md) (revision 3, `8a012f2`) §11.3; [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03) §6–§7; database access control reconciled by [`plans/022`](../plans/022-m1-identity-design-reconciliation.md#6-database-principals-privileges-and-rls-gv-c01-final-proposal). Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

Where the bytes live, who may touch the database, and how backups work.

## Asset storage

- **One content-addressed store, two backends** behind the `BlobStore` interface: `supabase_storage` (central, private bucket `gv-assets`) and `local_fs` (edge, tests, offline stations). The backend is recorded per asset in `assets.storage_backend`.
- **Object key = path derived from the hash**: `sha256/<first 2 hex>/<next 2 hex>/<sha256>`. Clients never choose names; bytes are re-hashed after upload and before use.
- **Stored in the bucket:** original RGB and NIR images, registered/derived images, model weight files and manifests, frozen export and manifest bytes, sync payloads kept for quarantine. **Not stored as files:** kernel and chalk masks (inline RLE in `predicted_instances` and `kernel_measurements`, pending OD-03), scientific numbers.
- **Write order:** upload blobs → commit rows → seal last. A crash can leave only unreferenced blobs, removed by the offline GC command (which lists the bucket) after a grace period.
- **Access:** only FastAPI holds the server-side secret key. Bytes reach browsers only through authorized `/v1` routes (staff assets; assignment-scoped evaluator assets), never from a public or signed URL handed out before authorization.
- **Limits:** Free plan 1 GB storage and 50 MB per file. Real research imagery requires SB-05 (data rights and plan) first.
- **Backups:** Supabase database backups do not include Storage objects; the GrainVision backup copies the database first, then the bucket, then re-hashes (below).

## Database access control (PostgreSQL / Supabase — PROPOSED, [`022` §6](../plans/022-m1-identity-design-reconciliation.md#6-database-principals-privileges-and-rls-gv-c01-final-proposal))

| Layer | Proposed control (`022` §6, M1-D3) |
|---|---|
| Supabase Data API (PostgREST/GraphQL) | **Required disabled** in project settings (SB-04; pending hosted verification) |
| Schema `gv` | Dedicated PostgreSQL schema `gv` (never exposed to the Data API); `public` holds `alembic_version` only (`gv_runtime` receives `USAGE ON SCHEMA public` and `SELECT ON public.alembic_version` for health checks, with zero `CREATE` privilege; `022` R-09) |
| Grants & platform revokes | `gv_runtime` holds `USAGE` on `gv`, `SELECT`/`INSERT` on M1 tables, and column-limited `UPDATE` on `users` (and `account_provisioning` in Package P); `DELETE`/`TRUNCATE` are never granted. Every revision runs `revoke_platform_roles` (`REVOKE ALL` from `PUBLIC`, `anon`, `authenticated`, `service_role`) on `gv`, every `gv` object, and `public.alembic_version`, plus `REVOKE EXECUTE` from `PUBLIC` on `gv` trigger functions (`022` §6.2) |
| Row Level Security | `ENABLE ROW LEVEL SECURITY` (not `FORCE`d) on every `gv` table, with **explicit permissive `gv_runtime` policies** per allowed operation (`users_rt_select`, `users_rt_insert`, `users_rt_update`; `audit_rt_select`, `audit_rt_insert`; plus `prov_rt_*` in Package P). Runtime never owns objects, so RLS always applies: non-`gv_runtime` roles and unpolicied operations (such as `UPDATE` on `audit_events`) are denied by default while per-user authorization stays in FastAPI (SB-02) |
| Principals | `gv_runtime` (`NOLOGIN` group role, `NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS`, created by `0001_identity`) + `gv_api` (`LOGIN INHERIT`, `CONNECTION LIMIT 20`, member of `gv_runtime`, provisioned outside Alembic by `scripts/provision_db_login.py`; `gv_api_test_<run>` in tests; `022` §6.1, §6.5) |
| Migration role | Platform migration owner (`postgres` on Supabase; Compose superuser locally; disposable-DB owner in tests), used **only** by Alembic (`GV_DATABASE_MIGRATION_URL`) and never by the FastAPI runtime (`022` R-08) |
| Verification | Positive/negative queries connected as the real `gv_api` login, plus catalog assertions over `aclexplode`, `pg_default_acl`, `relrowsecurity`, policy lists, role attributes, and concurrent advisory-locked migrations on disposable PostgreSQL 17 ([`016` §3.6](../plans/016-corrected-m1-implementation-readiness.md#36-verification-cases-postgresql-connected-as-the-real-principals), [`022` §6.6](../plans/022-m1-identity-design-reconciliation.md#66-verification-additions-to-016-36)) |
| Storage | Private bucket `gv-assets`, **no** `storage.objects` policies |
| SQLite | No roles; identical immutability/append-only/transition triggers, `recursive_triggers=ON` blocking `INSERT OR REPLACE` (`022` R-10), plus file permissions (`022` §6.3) |

**Supersession note ([`022` X-01](../plans/022-m1-identity-design-reconciliation.md#4-contradiction-register-every-conflicting-passage-has-a-disposition), Codex [`014`](../plans/014-supabase-and-m1-readiness-audit.md) GV-C01):** The earlier proposal ("RLS on with **no policies**" and a single `gv_app NOLOGIN` role enabled by setting a password) is superseded. In PostgreSQL, RLS with zero policies denies the non-owner runtime role as well, and setting a password does not grant `LOGIN`; `022` §6 replaces both with explicit `gv_runtime` policies and the `gv_runtime` (`NOLOGIN`) / `gv_api` (`LOGIN`) split.

Supabase-managed schemas (`auth`, `storage`, `extensions`, …) are never altered by GrainVision migrations.

### 11.3 Security considerations

- Only `api-server` connects to the central database. No browser or edge device holds database credentials, and the Supabase Data API is disabled (SB-04). (Edge devices hold only their own device secret and their local SQLite file.)
- Secrets stored as hashes only: device secrets (HMAC-SHA256 with a pepper held in configuration). User passwords and sessions are held by Supabase Auth, never by GrainVision tables.
- Prediction-bearing tables (`analysis_runs`, `predicted_instances`, `kernel_measurements`, `instance_reference_matches`, `evaluation_metrics`) are never returned to the `evaluator` role; enforcement is in the API (Section 6 of `003`).
- JSON columns never contain credentials, local file paths or personal data beyond display names.
- Backups `[CX-14]`: take the **database snapshot first** (PostgreSQL `pg_dump`; SQLite the online backup API, `sqlite3` `.backup` / Python `Connection.backup` — never a raw file copy of a live WAL database), **then** copy the content-addressed store. Because the store is append-only, a store copy taken after the snapshot contains every blob the snapshot references; restore is verified by re-hashing every referenced file. **Purge coordination `[CX-R09]`:** the guarantee holds only if no purge deletes a file between the snapshot and the store copy, so the backup job and the purge procedure take the same exclusive maintenance lock. On restore, a referenced file that is missing is expected only when the snapshot shows `assets.purged_at` set; any other missing file is an integrity failure. Backup scope and retention: OD-10.
- Store durability `[CX-14]`: write to a staging file in the same filesystem, `fsync` the file, `rename` into place, then `fsync` the **containing directory** before the database row is committed or any acknowledgement is sent ([fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html)). Garbage collection deletes only staged or placed files that have **no `assets` row** and are older than a grace period (proposed 24 h). It is an **offline maintenance command run with the API and worker stopped** (and holding the maintenance lock), so an upload cannot reuse an old orphan between GC's check and the database commit `[CX-14]`.
