# Configuration, Environments and Secrets

> **Status: MIXED — Full specification PROPOSED.** Only the WG-1 local settings subset (`Settings`, `.env.example` with placeholders, local SQLite/Docker PostgreSQL config, and sanitized Pydantic startup validation diagnostics) is authorized (`011` `APP-01`), independently verified (`019`, GV-A04 closed for tested settings-validation paths), and owner-approved (`020`) at `api-server` `d0db14d` (PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), merged to `main` at `a79432e`). Live Supabase/Auth/Storage settings, local test token issuer, and live blob backends are **reserved placeholders / PROPOSED** only (see [`../APPROVALS.md`](../APPROVALS.md)).
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); not approved, not implementation-authorized.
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
| `GV_BLOB_ROOT` | Local content-addressed store root | No | ✔ |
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
| `GV_MAX_UPLOAD_BYTES`, `GV_MAX_IMAGE_PIXELS`, `GV_ACCEPTED_MEDIA_TYPES` | Upload limits (OD-07 pending) | No | later |
| `GV_LEASE_TTL_SECONDS`, `GV_HEARTBEAT_SECONDS`, `GV_POLL_SECONDS`, `GV_MAX_ATTEMPTS` | Worker (OD-B06 pending) | No | later |
| `GV_EXECUTION_HARDWARE_PROFILE` | Hardware profile written to runs by this worker (`inference_location` is fixed on the job, not here) | No | later |
| `GV_LOG_LEVEL` | Logging | No | ✔ |

The **publishable** key is a `web-dashboard` setting, not an `api-server` one. The removed revision-3 settings `GV_SESSION_TTL_SECONDS` and `GV_COOKIE_SECURE` no longer apply (no server sessions).

Settings are validated at start-up; the process refuses to start on invalid or unsafe production values. Secret values are typed as secrets (`SecretStr`) so their `str()`/`repr()` is masked. **Scope of the redaction guarantee (Codex [`012`](../plans/012-wg1-independent-audit.md) GV-A04; [`022` X-19](../plans/022-m1-identity-design-reconciliation.md#4-contradiction-register-every-conflicting-passage-has-a-disposition)):** redaction holds only for the output paths that are tested. Pydantic's structured validation errors (`errors()`) include raw inputs by default, and malformed URLs with accepted schemes can still reach SQLAlchemy engine parsing outside tested Pydantic settings paths (`APPROVALS.md` §3.2; [`api-server#3`](https://github.com/PhilRice-Group-N/api-server/issues/3) has a corrected but independently unverified [implementation PR](https://github.com/PhilRice-Group-N/api-server/pull/27)).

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
