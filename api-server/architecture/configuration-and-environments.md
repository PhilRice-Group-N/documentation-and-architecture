# Configuration, Environments and Secrets

> **Status: MIXED — Full specification PROPOSED.** The WG-1 local settings subset (`Settings`, `.env.example` with placeholders, local SQLite/Docker PostgreSQL configuration, and sanitized Pydantic startup diagnostics) is authorized (`011` `APP-01`), independently verified (`019`), and owner-approved (`020`). It merged through backend PR [#1](https://github.com/PhilRice-Group-N/api-server/pull/1). The subsequent GV-A04 diagnostics correction is recorded in [update 003](../updates/003-gv-a04-diagnostic-closure.md). Live Supabase/Auth/Storage settings, the local test token issuer, and live blob backends remain **reserved placeholders / PROPOSED**. See the [approval index](../APPROVALS.md).
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); owner decisions recorded in [`026`](../plans/026-m1-owner-decision-record.md) (Package L); not implementation-authorized.
> Sources: [`plans/003`](../plans/003-backend-architecture-plan.md) (revision 3, `8a012f2`) §12; [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03) §7, §11; M1 settings reconciled by [`plans/022`](../plans/022-m1-identity-design-reconciliation.md#3-implementation-reality-at-a79432e-amendments-to-016) and [`§10`](../plans/022-m1-identity-design-reconciliation.md#10-jwt-verification-gv-c05-final-proposal).

## Plain-English summary

The same code runs in three places, chosen only by configuration:

| Environment | Database | Files | People log in via | Used by |
|---|---|---|---|---|
| **Local / test** | Docker PostgreSQL or SQLite | Local folder | Local test token issuer (tests) | Every developer, CI |
| **Shared development** | Supabase Postgres (session pooler) | Supabase bucket `gv-assets` | Supabase Auth | Team, after hosted initialization is authorized |
| **Edge / offline station** | SQLite WAL | Local folder | (edge: device credentials; offline human login SB-06 pending) | `edge-client`, lab host |

## Settings (names proposed; `GV_` prefix)

| Variable | Purpose | Secret? | WG-1 |
|---|---|---|---|
| `GV_ENV` | `dev`, `test`, `prod` (prod forbids debug, wildcard CORS, SQLite-as-central) | No | ✔ |
| `GV_DATABASE_URL` | `postgresql+psycopg://…` or `sqlite:///…` | Yes (contains password) | ✔ |
| `GV_DATABASE_MIGRATION_URL` | Optional separate URL for Alembic (`postgres` role on Supabase) | Yes | ✔ (optional) |
| `GV_BLOB_BACKEND` | `local_fs` or `supabase_storage` | No | ✔ (`local_fs` only) |
| `GV_BLOB_ROOT` | Local content-addressed store root. Used since api-server#39: the root must exist; the store creates `staging/` and `sha256/`; compose mounts the named volume `gv-api-blobs` at `/app/var/blobs`; readiness is reported as `blob_store_ready` in `/v1/health` ([`028`](../plans/028-be-m2-02-blob-storage-implementation-plan.md)) | No | ✔ |
| `GV_SUPABASE_URL` | `https://<project-ref>.supabase.co` | No | placeholder |
| `GV_SUPABASE_SECRET_KEY` | Server-only secret key (Auth admin, Storage) | **Yes** | placeholder |
| `GV_SUPABASE_STORAGE_BUCKET` | `gv-assets` | No | placeholder |
| `GV_AUTH_ISSUER` | `https://<project-ref>.supabase.co/auth/v1` (or the test issuer) | No | placeholder (live in M1, proposed) |
| `GV_AUTH_JWKS_URL` | `https://<project-ref>.supabase.co/auth/v1/.well-known/jwks.json` | No | placeholder (live in M1, proposed) |
| `GV_AUTH_AUDIENCE` | `authenticated` | No | placeholder (live in M1, proposed) |
| `GV_AUTH_ALLOWED_ALGORITHMS` | **Proposed (M1, [`022` §10](../plans/022-m1-identity-design-reconciliation.md#10-jwt-verification-gv-c05-final-proposal)):** subset of `["ES256","RS256"]`, default both | No | proposed (M1) |
| `GV_AUTH_JWKS_STALE_GRACE_SECONDS` | **Proposed (M1, [`022` §10](../plans/022-m1-identity-design-reconciliation.md#10-jwt-verification-gv-c05-final-proposal), TP-1):** max seconds cached JWKS stays usable when refresh fails; default `1800`, range `0–1800` (`0` = fresh-only) | No | proposed (M1) |
| `GV_DEVICE_SECRET_PEPPER` | HMAC key for device secrets | **Yes** | placeholder |
| `GV_CORS_ALLOWED_ORIGINS` | Explicit list | No | ✔ |
| `GV_MAX_UPLOAD_BYTES` (52,428,800), `GV_MAX_IMAGE_PIXELS` (40,000,000) | Upload limits (OD-07 approved on api-server#11; implemented in #45, [`029`](../plans/029-be-m2-03-pair-ingestion-implementation-plan.md)). Accepted formats are fixed in code per OD-07; `GV_ACCEPTED_MEDIA_TYPES` was not added | No | M2 |
| `GV_CAPTURE_QC_ENGINE` (`fixture` by default, `grainvision_core` for genuine QC) | Selects the QC adapter. Production refuses `fixture`; a configured but unavailable core fails startup. [Update 012](../updates/012-be-m2-03-genuine-capture-qc.md) | No | M2 (#47) |
| `GV_CAPTURE_QC_MAX_CONCURRENCY` (default 2, minimum 1) | Bounds concurrent genuine core evaluations with a semaphore; 40 MP synthetic pair peak RSS measured at 985,428 KiB. [Update 012](../updates/012-be-m2-03-genuine-capture-qc.md) | No | M2 (#47) |
| `GV_LEASE_TTL_SECONDS` (120), `GV_HEARTBEAT_SECONDS` (40; ≤ TTL/3), `GV_POLL_SECONDS` (2), `GV_MAX_ATTEMPTS` (3), `GV_RETRY_BACKOFF_SECONDS` (10; × 2^(attempt−1)) | Job queue / worker (OD-B06 approved as configurable defaults, re-measured at Gate 1; api-server#13, [`030`](../plans/030-be-m3-02-durable-job-queue-implementation-plan.md)) | No | M3 (#46) |
| `GV_EXECUTION_HARDWARE_PROFILE` | Hardware profile written to runs by this worker (`inference_location` is fixed on the job, not here) | No | later |
| `GV_LOG_LEVEL` | Logging | No | ✔ |

The **publishable** key is a `web-dashboard` setting, not an `api-server` one. The removed revision-3 settings `GV_SESSION_TTL_SECONDS` and `GV_COOKIE_SECURE` no longer apply (no server sessions).

Settings validation rejects invalid or unsafe production configuration. `SecretStr` masks secrets in representations, and the sanitized startup diagnostic exposes field names and error types. Raw Pydantic errors with inputs enabled still hold submitted values and must be treated as sensitive.

Shared URL validation checks PostgreSQL option names and documented mode values in `Settings` validation, the engine factory and both Alembic modes. Offline SQL generation can still accept settings that libpq checks only when connecting. Online Alembic sanitizes PostgreSQL driver errors during connection acquisition. [Verified scope and limits](../updates/003-gv-a04-diagnostic-closure.md#known-limitations)

**Proposed M1 startup consistency and `prod` rules (not approved, not implemented):**

- **Issuer / JWKS / audience consistency ([`016` §7](../plans/016-corrected-m1-implementation-readiness.md#7-fastapi-token-validation-contract-corrects-gv-c05), [`022` §10](../plans/022-m1-identity-design-reconciliation.md#10-jwt-verification-gv-c05-final-proposal)):** outside `GV_ENV=test`, startup refuses unless `GV_AUTH_ISSUER == GV_SUPABASE_URL + "/auth/v1"` (`https://`), `GV_AUTH_JWKS_URL == GV_AUTH_ISSUER + "/.well-known/jwks.json"`, and `GV_AUTH_AUDIENCE == "authenticated"`.
- **Production migration-role guard ([`022` R-08](../plans/022-m1-identity-design-reconciliation.md#3-implementation-reality-at-a79432e-amendments-to-016), pending `TP-5`):** in `GV_ENV=prod` (replacing `016`'s non-existent `shared` environment name, X-12), the application process refuses to start if `GV_DATABASE_MIGRATION_URL` is set in its environment or if `GV_DATABASE_URL`'s user is `postgres`, `supabase_admin`, or starts with `postgres.` (Alembic runs as a separate process).

## Connection notes for Supabase

- Runtime (proposed, [`022` §6.5](../plans/022-m1-identity-design-reconciliation.md#65-login-provisioning-and-local-role-lifecycle)): psycopg 3 to the **shared pooler in session mode** (port 5432, IPv4), user `gv_api.<project-ref>`, `sslmode=verify-full` with `sslrootcert` (superseding `sslmode=require` per `022` X-18 / GV-C06). Transaction mode (6543) is not used; if it ever is, set `prepare_threshold=None`.
- The direct connection is IPv6-only unless the IPv4 add-on is purchased; it is not required.
- CI never connects to the hosted project.

## Secret management

| Rule | How |
|---|---|
| Never in Git | `.env` and `.env.*` (except `.env.example`) in `.gitignore`; `.env.example` holds placeholders such as `<project-ref>` and `change-me` |
| Where real values live | Each developer's local `.env`; CI secrets only if a future job needs them; a password manager for sharing |
| Never in chat, issues, docs or logs | Agents must not request, print or copy credentials; a key exposed anywhere public is rotated in the Supabase dashboard |
| Browser | Publishable key only |
| Edge devices | Their own device secret only; no Supabase or database credentials |
| Agents (AGY, Codex) | Work with placeholders and local Docker; they never need the hosted secrets for WG-1 |

## Local development (WG-1)

`compose.yaml` starts PostgreSQL 17 for development and tests (`postgres:17-alpine`), the same major version as the hosted Supabase project (17.12, confirmed 2026-12-03). If Supabase upgrades the project to a new major version, update `compose.yaml` and CI to match. SQLite tests need no container.
