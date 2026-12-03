# Security and Asset Storage

> **Status: PROPOSED — not approved for implementation unless listed as authorized in the README status table. Nothing described here is implemented. The direction (private Supabase Storage, no direct browser access, least-privilege roles) is approved as SB-03 and SB-04; the details below are proposed.**
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/002`](../plans/002-database-schema-plan.md) (revision 3, `8a012f2`) §11.3; [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03) §6–§7. Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

Where the bytes live, who may touch the database, and how backups work.

## Asset storage

- **One content-addressed store, two backends** behind the `BlobStore` interface: `supabase_storage` (central, private bucket `gv-assets`) and `local_fs` (edge, tests, offline stations). The backend is recorded per asset in `assets.storage_backend`.
- **Object key = path derived from the hash**: `sha256/<first 2 hex>/<next 2 hex>/<sha256>`. Clients never choose names; bytes are re-hashed after upload and before use.
- **Stored in the bucket:** original RGB and NIR images, registered/derived images, model weight files and manifests, frozen export and manifest bytes, sync payloads kept for quarantine. **Not stored as files:** kernel and chalk masks (inline RLE in `predicted_instances` and `kernel_measurements`, pending OD-03), scientific numbers.
- **Write order:** upload blobs → commit rows → seal last. A crash can leave only unreferenced blobs, removed by the offline GC command (which lists the bucket) after a grace period.
- **Access:** only FastAPI holds the server-side secret key. Bytes reach browsers only through authorized `/v1` routes (staff assets; assignment-scoped evaluator assets), never from a public or signed URL handed out before authorization.
- **Limits:** Free plan 1 GB storage and 50 MB per file. Real research imagery requires SB-05 (data rights and plan) first.
- **Backups:** Supabase database backups do not include Storage objects; the GrainVision backup copies the database first, then the bucket, then re-hashes (below).

## Database access control (PostgreSQL / Supabase)

| Layer | Control |
|---|---|
| Supabase Data API (PostgREST/GraphQL) | **Disabled** in project settings (SB-04) |
| Schema | GrainVision tables in a dedicated schema `gv`, never exposed by the Data API; no privilege for `PUBLIC`, `anon`, `authenticated`, `service_role` (proposed, M1-D3) |
| Grants | Migrations `REVOKE ALL` on every GrainVision object from `PUBLIC`, `anon`, `authenticated`, `service_role`; the runtime group role gets only the operation- and column-specific grants in [`016`](../plans/016-corrected-m1-implementation-readiness.md) §3.3 |
| Row Level Security | Enabled on every GrainVision table, with **explicit per-operation policies for `gv_runtime` only** (e.g. `audit_events`: `SELECT`, `INSERT`; no `UPDATE`/`DELETE` policy). Every other role has no policy and is denied. Per-user authorization stays in FastAPI. PostgreSQL only |
| Runtime principals | `gv_runtime` (`NOLOGIN` group role, created by M1, holds grants, named in policies) and `gv_api` (`LOGIN`, member of `gv_runtime`, no ownership, `NOBYPASSRLS`; created by an explicit provisioning step, not Alembic). See `016` §3 |
| Migration role | Table and schema owner; `postgres` on Supabase; used only by Alembic, never by the application process |
| Verification | Tests connect as the real runtime login, the migration owner and stand-in browser roles (`016` §3.6) |
| Storage | Private bucket, **no** `storage.objects` policies |
| SQLite | No roles; triggers plus file permissions |

> The earlier wording, "RLS on with **no policies**" plus "`gv_app` created `NOLOGIN`, password set later", was unusable: the runtime role would be denied by RLS, and a password does not enable `LOGIN` (Codex [`014`](../plans/014-supabase-and-m1-readiness-audit.md) GV-C01). It is superseded by the rows above.

Supabase-managed schemas (`auth`, `storage`, `extensions`, …) are never altered by GrainVision migrations.

### 11.3 Security considerations

- Only `api-server` connects to the central database. No browser or edge device holds database credentials, and the Supabase Data API is disabled (SB-04). (Edge devices hold only their own device secret and their local SQLite file.)
- Secrets stored as hashes only: device secrets (HMAC-SHA256 with a pepper held in configuration). User passwords and sessions are held by Supabase Auth, never by GrainVision tables.
- Prediction-bearing tables (`analysis_runs`, `predicted_instances`, `kernel_measurements`, `instance_reference_matches`, `evaluation_metrics`) are never returned to the `evaluator` role; enforcement is in the API (Section 6 of `003`).
- JSON columns never contain credentials, local file paths or personal data beyond display names.
- Backups `[CX-14]`: take the **database snapshot first** (PostgreSQL `pg_dump`; SQLite the online backup API, `sqlite3` `.backup` / Python `Connection.backup` — never a raw file copy of a live WAL database), **then** copy the content-addressed store. Because the store is append-only, a store copy taken after the snapshot contains every blob the snapshot references; restore is verified by re-hashing every referenced file. **Purge coordination `[CX-R09]`:** the guarantee holds only if no purge deletes a file between the snapshot and the store copy, so the backup job and the purge procedure take the same exclusive maintenance lock. On restore, a referenced file that is missing is expected only when the snapshot shows `assets.purged_at` set; any other missing file is an integrity failure. Backup scope and retention: OD-10.
- Store durability `[CX-14]`: write to a staging file in the same filesystem, `fsync` the file, `rename` into place, then `fsync` the **containing directory** before the database row is committed or any acknowledgement is sent ([fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html)). Garbage collection deletes only staged or placed files that have **no `assets` row** and are older than a grace period (proposed 24 h). It is an **offline maintenance command run with the API and worker stopped** (and holding the maintenance lock), so an upload cannot reuse an old orphan between GC's check and the database commit `[CX-14]`.
