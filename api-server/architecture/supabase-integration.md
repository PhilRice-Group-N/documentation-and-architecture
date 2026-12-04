# Supabase Integration

> **Status: Direction HUMAN-APPROVED (`SB-01`, `SB-02`, `SB-03`, `SB-04`, `SB-07`, `SB-08` in [`011`](../plans/011-platform-and-wg1-approval-record.md) at `0fed6d1`); `SB-05` and `SB-06` pending. All hosted implementation, initialization, role, RLS, Auth, and Storage details remain PROPOSED and NOT authorized.** Under `011` (`APP-01`), WG-1 is confined to local disposable DBs and inactive configuration placeholders only (`§10` hosted steps are subordinate to `011`'s local-only grant; see [`../APPROVALS.md`](../APPROVALS.md)). **Hosted project configuration has not been verified, and nothing has been created, migrated, or uploaded in it.**
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); owner decisions recorded in [`026`](../plans/026-m1-owner-decision-record.md) (Package L); not implementation-authorized.
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03); M1 principals and TLS reconciled by [`plans/022`](../plans/022-m1-identity-design-reconciliation.md#6-database-principals-privileges-and-rls-gv-c01-final-proposal). Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

## Plain-English summary

Supabase gives the team three things: a hosted PostgreSQL for **shared development** (project `rorrrqisjaaskztsdcdx`, API URL `https://rorrrqisjaaskztsdcdx.supabase.co`), **login for people** (Auth), and a **private file bucket** (Storage). GrainVision uses each only **through FastAPI**. The browser uses Supabase for one thing: logging in. Edge devices do not use Supabase at all. Tests use Docker PostgreSQL and a local token issuer, so CI never touches the hosted project.

| Supabase service | Used? | By whom | Details |
|---|---|---|---|
| Postgres database | Yes (shared dev) | `api-server` only, via the session pooler | [`../database/`](../database/README.md) |
| Auth | Yes (people) | Dashboard (login, publishable key); FastAPI (JWKS verification; admin API with secret key) | [`authentication-and-authorization.md`](authentication-and-authorization.md) |
| Storage | Yes (central files) | FastAPI and worker only (secret key) | [`../database/security-and-asset-storage.md`](../database/security-and-asset-storage.md) |
| Data API (PostgREST/GraphQL) | **No — required disabled (pending hosted verification)** | — | SB-04 |
| Realtime, Edge Functions, CLI migrations | No | — | — |


## Project verification status (2026-12-03)

| Check | Status |
|---|---|
| Project exists, ref `rorrrqisjaaskztsdcdx` | Reported by owner; **not verified** by an agent (no authenticated access) |
| PostgreSQL version | **17.12**: the owner ran `SHOW server_version;` on 2026-12-03. Local Docker and CI use `postgres:17-alpine`, measured locally at 17.12, so the major version matches |
| Name, region, plan | **Unknown**: record here when verified |
| Settings in "What to Configure" below | **Unknown** — to be confirmed by the owner in the dashboard |
| Supabase CLI / MCP | Not installed or connected. Not needed for WG-1. Read-only metadata inspection could use the Supabase MCP server or CLI with a personal access token **only after** the owner authorizes it; never for migrations (SB-07) |

## 2. How the Seniors Initialize and Use Supabase

### 2.1 Documented setup order
Source: fork `docs-and-architecture` `api-server/database-schema.md`, "Supabase Dashboard Setup Guide"; `README.md`.

1. Create a Supabase project: free account, name, database password, Singapore region.
2. Copy the Project URL, the `anon` key, the `service_role` key and the JWT secret into `web-dashboard/.env` and `api-server/.env`.
3. Paste `schema.sql` into the **SQL Editor** and run it. This creates the tables, triggers, an `auth.users` sign-up trigger, RLS, and policies on `users`.
4. Run `seed.sql`, which inserts the 17 Philippine regions.
5. Create a private Storage bucket, `result-images`.
6. Apply anything newer from `migrations/` by hand, in date order.

The guide states: "No CLI, no Docker, nothing installed locally."

### 2.2 How the code uses Supabase
| Concern | Seniors' implementation | Evidence |
|---|---|---|
| Database access | Through the `supabase` Python client (PostgREST over HTTPS) with the `service_role` key, which bypasses RLS. Only `repositories/` may import it. No SQL driver, no ORM, no migration tool. | `api-server` `app/repositories/*`, `pyproject.toml` (`supabase>=2.5.0`), `architecture.md` layering rules |
| Human login | The React app signs in with `supabase-js` and sends `Authorization: Bearer <access token>` to FastAPI. | `architecture.md` |
| Token check | **The code** calls `supabase.auth.get_user(token)`, a network call to Supabase on every request, then reads `role` from `users`. **The README** says the token is verified with `SUPABASE_JWT_SECRET`. The two disagree. | `app/dependencies.py` vs `api-server/README.md` |
| Roles | The sign-up trigger copies `role` from client-supplied `raw_user_meta_data`, defaulting to `admin`. The documented sign-up passes `role: "admin"`. | `schema.sql`; `001` P-07 |
| Files | Private bucket `result-images`, fixed paths `results/<result_id>/raw.jpg`. Model weights come from a `models` bucket with fixed names. Signed URLs are sent to the browser. | `storage_repo.py`, `config.py`; `001` §C.2 |
| Devices | `X-Device-ID` header; secret verification was later removed ("auth by device ID only"). | `001` P-06; commit `b124740` |

### 2.3 Actual historical order (from local Git history)

| Date (2026) | Repository | Event | Commit |
|---|---|---|---|
| 03-13 | all | Initial commits | `fe9ee60`, `c042b5b`, `d429fd4` |
| 03-20 | web-dashboard | UI, login and register **screens** | `91019db` |
| 03-27 | web-dashboard | "init logic for auth and added supabase integration" | `0a219fd` |
| 03-30 | api-server | First FastAPI setup, **already using** `create_client` and `auth.get_user` | `613f0b2` |
| 04-14 → 04-19 | api-server | Devices, events, MQTT; ad-hoc SQL scripts under `tools/` | `55174a9`, `6f002c5`, `8148492` |
| 05-08 | api-server | Device secret requirement removed | `b124740` |
| 05-09 → 05-12 | docs | Dated migration files | `migrations/2026-05-*.sql` |
| 05-10 | api-server | `repositories/` layer introduced | `8adfc34` |
| 05-22 | docs-and-architecture | **Only commit** in the fork: consolidated `schema.sql`, `seed.sql`, setup guide | `1b41ef4` |

The fork of `docs-and-architecture` has a single commit, so any earlier history it may have had elsewhere is not visible.

### 2.4 Documented order vs actual order

The guide reads as "schema first, then code". The history shows the reverse:
1. **Supabase Auth and the hosted project** came first, through the dashboard.
2. **Tables** were created interactively, with no versioned DDL in `api-server` for two months.
3. `schema.sql` was **written afterwards as a snapshot**.

This explains the inconsistencies already recorded in `001`:
- M-1/M-2: migrations drop a table the code still uses;
- M-3: `CREATE POLICY IF NOT EXISTS` is invalid PostgreSQL;
- the README and code disagree on token verification.

**Lesson for GrainVision:** use the hosted platform, but let **one tool (Alembic) own the schema from the first table**.

## 3. Fit with the Blueprint (`4cc303d`)

| Requirement | Source | Supabase-first fit |
|---|---|---|
| SQLAlchemy 2.0 + Alembic; SQLite WAL (edge/local) **and** PostgreSQL (central) | ADR-2; backend guide | ✅ Supabase is PostgreSQL. SQLite unchanged. |
| Operate "without … always-online cloud databases" | ADR-2 context | ✅ for edge and tests, which never touch Supabase. ⚠️ An offline **lab host** running the API cannot log humans in through Supabase; see `SB-06`. |
| SHA-256 content-addressed store for originals, derived images, RLE | ADR-2; architecture Tier 3 | ✅ Supabase Storage becomes one backend of the existing `BlobStore`, keyed by hash. |
| Device auth: `X-Device-ID` + `X-Device-Token`, hashed rotatable secrets | contracts §2; backend guide §2 | ✅ Unchanged; devices never receive Supabase keys. |
| Blinding enforced server-side | backend guide §2; `QA-API-08` | ✅ Only if the browser cannot reach tables or files directly (`SB-04`). |
| "Never expose … storage internals to browser clients" | backend guide §2 | ✅ Files are streamed by FastAPI; no bucket keys in the browser. |
| Human authentication method | not specified | Free to choose; Supabase Auth proposed (`SB-02`). |
| `api-server` owns "auth/scope middleware" | backend guide | ✅ Supabase issues tokens; FastAPI decides access. |

**No blueprint requirement is overridden.** ADR-2 could gain a one-line hosting note, "central PostgreSQL may be Supabase-hosted". That would be a blueprint change, so it is listed as a recommendation for the owner and not made here.

### 7.1 Connecting SQLAlchemy to Supabase (proposed, [`022` §6.5](../plans/022-m1-identity-design-reconciliation.md#65-login-provisioning-and-local-role-lifecycle))

- **Runtime:** psycopg 3 to the **shared pooler in session mode** (port 5432), user `gv_api.<project-ref>` (Supabase: custom roles through the shared pooler use `[ROLE].[PROJECT-REF]`). `gv_api` is a proposed `LOGIN` member of `gv_runtime` ([`022` §6.1](../plans/022-m1-identity-design-reconciliation.md#61-principals), superseding `gv_app` per `022` X-01). This works on IPv4 networks, where the direct connection is IPv6-only unless the IPv4 add-on is bought.
- **Transaction mode** (port 6543) is not used. If it ever is, psycopg needs `prepare_threshold=None`.
- **Migrations:** session pooler as `postgres` (migration owner only; never loaded by the application process).
- `sslmode=verify-full` with `sslrootcert` set to the root certificate downloaded from Database settings (superseding `sslmode=require`, which Supabase notes "encrypts the connection but doesn't verify the server"; Codex [`014`](../plans/014-supabase-and-m1-readiness-audit.md) GV-C06, [`022` X-18](../plans/022-m1-identity-design-reconciliation.md#4-contradiction-register-every-conflicting-passage-has-a-disposition)).
- The worker's `clock_timestamp()` lease clock and the triggers work unchanged: it is ordinary PostgreSQL.

## 8. Single Migration History (SB-07)

1. **Alembic in `api-server` is the only way the GrainVision schema changes**, on every database: Docker, SQLite, Supabase.
2. **Forbidden:**
   - DDL in the Supabase SQL Editor;
   - the Table Editor's schema changes;
   - Supabase CLI migrations;
   - a hand-kept `schema.sql`.

   A **generated** schema dump may be published for reading, labelled "generated from Alembic head `<rev>`".
3. **Alembic ignores Supabase-managed schemas** (`auth`, `storage`, `extensions`, …) through an `include_object` filter, and never creates FKs into them.
4. **Shared dev database:**
   - only the Backend Developer runs `alembic upgrade head`, from `main`, after CI passes;
   - feature-branch migrations are tried on local Docker PostgreSQL;
   - a merged migration is never edited: fixes are new revisions.
5. **Drift check:** `alembic check`, plus a schema-dump comparison, run against the dev database after each upgrade. Any difference is a defect.
6. **Docker PostgreSQL** runs the same major version as the Supabase project, so tests match.
7. **Seed data** (cultivar list) is an Alembic data migration or an idempotent script in `api-server`, not a pasted SQL file.

The one non-Alembic database action is provisioning/rotating the `gv_api` login credential (§10, step 4; [`022` §6.5](../plans/022-m1-identity-design-reconciliation.md#65-login-provisioning-and-local-role-lifecycle)). That is a credential step, not schema.

## 10. Implementation Order (after approval)

| # | Step | Who | Can proceed independently? |
|---|---|---|---|
| 1 | **Create the Supabase project** and apply the settings in §11 | Project Owner | Yes, now (no code needed) |
| 2 | **Scaffold `api-server`** (WG-1): FastAPI, config, Alembic empty baseline, health, CI with SQLite + Docker PostgreSQL | AGY + Backend | **Yes**, in parallel with 1; needs no Supabase |
| 3 | **Environment configuration:** `.env.example` names; real values in each developer's `.env` and CI secrets | Backend + Owner | After 1 (values) and 2 (names) |
| 4 | **Database roles (proposed):** after hosted initialization is authorized, run M0–M1 on Supabase (`gv_runtime` is pre-provisioned by the cluster operator and verified in M1 `0001_identity`, see [`../database/migration-strategy.md`](../database/migration-strategy.md)); the owner then provisions the `gv_api` login with the provisioning script (`022` §6.5) | Backend + Owner | After 2, 3 and owner authorization |
| 5 | **Develop migrations M1–M3** and test them on Docker PostgreSQL and SQLite (upgrade/downgrade, triggers, revokes) | Backend (+ AGY) | After separate written local dispatch; M3 also needs `gv-kernel-v1.0` types |
| 6 | **Initialize the Supabase dev database:** `alembic upgrade head` from `main`; drift check | Backend | After 4 and 5 |
| 7 | **FastAPI connectivity:** pooler session mode as `gv_api`; WG-1 health covers the database and migration head. Bucket readiness is deferred (`020` #2) | Backend | After 6 |
| 8 | **Auth integration:** JWKS verifier, `users` lookup, `bootstrap_admin.py`, `POST /v1/users`; tests use the local test issuer | Backend | Code and tests: **yes**, in parallel with 5; live check after 7 |
| 9 | **Storage integration:** `SupabaseBlobStore`, upload/verify/stream, GC listing; tests use `LocalFsBlobStore` plus a fake | Backend | Code: **yes**; live check after 7 |
| 10 | **Frontend integration:** `supabase-js` login with the publishable key, bearer token to FastAPI, generated OpenAPI client | Frontend | Login screen: yes; data screens after the OpenAPI freeze (WG-3) |
| 11 | **Edge integration:** device provisioning and `/v1/edge/sync`; no Supabase on devices | Shared Edge + Backend | After M4 and the WG-9 decisions (`OD-16`, `OD-17`) |

**Independent from day one:** steps 1, 2, 5, 8 and 9 (as code), and 10 (login screen).
**Must wait:** live connection (step 7) and anything touching the shared database.

## 11. What to Configure in Supabase Before Backend Implementation

Do these in the Supabase dashboard. **Do not paste any key or password into chat, Git, documents or issues.**

| # | Setting | Value |
|---|---|---|
| 1 | **Organization and project** | Create an organization for the team (owner = you; add the backend developer as a member). New project, for example `grainvision-dev`. Region **Southeast Asia (Singapore)**. Generate a strong database password and store it in a password manager. Free plan is fine for Gate 0–1 with synthetic or pilot data (`SB-05`). |
| 2 | **Postgres version** | Note the major version shown (Settings → Infrastructure). The backend pins Docker PostgreSQL to it. |
| 3 | **API keys** | Settings → API Keys: use the new **publishable** key (dashboard login) and create a **secret** key named `api-server`. Do not use the legacy `anon`/`service_role` keys. |
| 4 | **JWT signing keys** | Settings → JWT Keys: make sure an **asymmetric** signing key (ECC P-256 or RSA) is the **current** key. Note the JWKS URL `https://<project-ref>.supabase.co/auth/v1/.well-known/jwks.json`. If the project still shows "Legacy JWT secret" as current, migrate it now, before any user logs in. |
| 5 | **Auth → Sign In / Providers** | **Email** enabled. **"Allow new users to sign up": OFF.** All other providers (Google, GitHub, phone, anonymous sign-ins) OFF. Leave email confirmation on. |
| 6 | **Auth → URL configuration** | Site URL = the dashboard's development URL (for example `http://localhost:5173`); add any deployed dashboard URL later. |
| 7 | **Auth → Attack protection / passwords** | Minimum password length ≥ 12; enable leaked-password protection if your plan offers it. |
| 8 | **First admin user** | Auth → Users → Add user → "Create new user" with your email and a strong password, "Auto confirm" on. Note its **User UID**; the backend will link it with `bootstrap_admin.py`. **Do not** add a role in user metadata, since GrainVision ignores it. |
| 9 | **Data API** | Settings → Data API: **turn the Data API off** (GrainVision does not use PostgREST or GraphQL). |
| 10 | **Storage** | Create bucket **`gv-assets`**, **Private**, file size limit **50 MB**, allowed MIME types left empty for now (FastAPI validates content; `OD-07` will set formats). **Add no policies.** |
| 11 | **Database connection details** | Connect → "Session pooler": note host, port 5432 and the user format `<role>.<project-ref>`. Do **not** create database roles yourself; the cluster operator pre-provisions the `gv_runtime` group before migration M1 (`0001_identity`) verifies it and the provisioning script creates the `gv_api` login, both only after hosted initialization is authorized ([`016` §3.4](../plans/016-corrected-m1-implementation-readiness.md#34-login-provisioning-explicit-not-alembic), [`022` §6.5](../plans/022-m1-identity-design-reconciliation.md#65-login-provisioning-and-local-role-lifecycle)). |
| 12 | **SQL Editor and Table Editor** | Use them for **reading only**. Any schema change must come from Alembic (`SB-07`). |
| 13 | **Hand-off** | Give the backend developer, privately (for example a password manager share): project URL, publishable key, secret key, database password. Nothing goes into the repository. |

Not needed yet: custom SMTP (needed later for invite and password-reset emails), paid add-ons, Edge Functions, Realtime, Supabase CLI.

## 12. Risks and Open Points

| Risk | Mitigation / owner |
|---|---|
| Research imagery in a third-party cloud (Singapore) may exceed dataset permissions | `SB-05`: owner + adviser confirm rights before uploading non-synthetic data |
| Free-plan pause and quota during development | Monitor; upgrade before Gate 3A; local Docker remains usable |
| Offline lab host cannot log humans in via Supabase | `SB-06` (decide before Gate 2) |
| Supabase or network outage blocks the shared dev environment | Every developer can run the full stack locally on Docker PostgreSQL and the local test issuer |
| Supabase changes key or pooler behaviour | All Supabase calls isolated in `app/integrations/supabase_*`; settings-driven |
| Someone edits the schema in the dashboard | `SB-07` drift check fails CI; dashboard used read-only |

## References
- Supabase, *JSON Web Token (JWT)* (JWKS verification, caching) — https://supabase.com/docs/guides/auth/jwts
- Supabase, *API keys* (publishable and secret keys) — https://supabase.com/docs/guides/getting-started/api-keys
- Supabase, *Connect to your database* (pooler modes, IPv4) — https://supabase.com/docs/guides/database/connecting-to-postgres
- Supabase, *Disabling prepared statements* — https://supabase.com/kb/troubleshooting/disabling-prepared-statements-qL8lEL
- Supabase, *Storage upload limits* — https://supabase.com/docs/guides/storage/uploads/file-limits
- Supabase, *Database size* — https://supabase.com/docs/guides/platform/database-size
- Supabase, *Pricing* — https://supabase.com/pricing

Supabase settings names and plan limits were taken from these pages on 2026-12-03 and should be confirmed in the dashboard during setup.
