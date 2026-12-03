# 010 — Supabase Integration Plan

> **Status: PROPOSED — AWAITING HUMAN APPROVAL AND FOCUSED INDEPENDENT REVIEW.**
> This plan revises the platform, authentication and storage parts of plans `002`–`004` and `008`–`009` (revision 3, `8a012f2`), following the project owner's direction to adopt a Supabase-first platform (2026-12-03). Where this document conflicts with earlier plans, **this document is the proposal**; the earlier text stays unchanged as history until the owner approves.
>
> Codex has not reviewed this document or revision 3 (`007` is still pending). Nothing has been created in Supabase, and no migration has been run.

## Metadata

| Field | Value |
|---|---|
| Date | 2026-12-03 |
| Author | Claude (Planner) |
| Planning base | `documentation-and-architecture` `3c37700` (plans `001`–`009`) |
| Requirements baseline | `project-blueprint` `4cc303d8baee68ce56d3505f91c78cf3b560929d` (fetched 2026-12-03; no newer remote commits) |
| Predecessor sources | Read-only forks in `PhilRice-CITU-Group-N`: `docs-and-architecture` `1b41ef4`, `api-server` `46f647c`, `web-dashboard`, `edge-client` (local clones; remotes verified) |

**Source note.** The owner's request linked the original `PhilRice-CITU` repositories. Under the standing rule that the original organization is not accessed, the identical forks in `PhilRice-CITU-Group-N` were read instead. Whether the upstream has commits newer than the forks was **not** checked.

---

## 1. Plain-English Summary

**What changes.**
- The team's **shared development database** becomes a hosted **Supabase PostgreSQL** project instead of a local Docker PostgreSQL.
- **People log in with Supabase Auth.** FastAPI checks the login token on every request, then looks up the person's role in **our own** `users` table. Roles never come from the browser or from Supabase sign-up data.
- **Images, model files and exports** on the central server are stored in a **private Supabase Storage bucket**, still named by their SHA-256 fingerprint. Only FastAPI can read or write them.

**What does not change.**
- FastAPI, SQLAlchemy 2.0 and Alembic.
- One migration history, kept in `api-server`.
- The table design, except two identity tables.
- Immutable results, the exact `2 * chalky_pixels >= grain_pixels` rule, and invalid-is-not-zero.
- Device authentication by FastAPI.
- SQLite offline edge operation.
- Docker PostgreSQL for tests.

**What the browser may do with Supabase.**
- **Allowed:** log in and refresh its token.
- **Not allowed:**
  - read or write any GrainVision table;
  - touch any stored file;
  - choose a role.

  All of that goes through FastAPI, which is what keeps blinding and authorization in one place.

**How this differs from the seniors' setup:**

| Seniors' setup | GrainVision proposal |
|---|---|
| Schema pasted into the SQL Editor | Schema created only by Alembic migrations |
| Roles copied from sign-up data | Roles assigned only by an admin through the API |
| Cloud required to start | Cloud required only for the central deployment |

---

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

---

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

---

## 4. Decisions Revised by This Plan

| New ID | Decision (proposed) | Supersedes / affects |
|---|---|---|
| **SB-01** | Use a **hosted Supabase project** as the shared central development database for Gates 0–2. Docker PostgreSQL stays for tests, CI and optional independent development. | Revises **PD-02** ("Supabase not required"); answers **OD-01** for Gates 0–2; narrows **OD-B07** (Compose for tests and local work, not the shared environment) |
| **SB-02** | **Supabase Auth** for people. FastAPI verifies tokens locally against Supabase's published signing keys. Roles live only in GrainVision's `users` table. Public sign-up is off. | Replaces **OD-02** recommendation (local accounts) |
| **SB-03** | **Supabase Storage** (one private bucket) as the central backend of the SHA-256 `BlobStore`. Local filesystem remains for edge, tests and offline stations. | Extends `002` `assets.storage_backend`; `003` §3 storage row |
| **SB-04** | **Browser never accesses data directly:** Data API disabled, `anon`/`authenticated` grants revoked, RLS enabled with no policies, no Storage policies. | New safeguard (keeps `001` P-07 and blinding fixed) |
| **SB-05** | **Plan tier and data rights:** Free plan for Gate 0–1 synthetic and pilot data only. Before real research imagery is uploaded, confirm the dataset rights for third-party cloud storage and move to a plan whose limits and backups fit. | Links **OD-10** and the blueprint "archival dataset rights" item |
| **SB-06** | **Human login on an offline lab host** (for example the Gate 2 Hybrid Bridge laptop) | New open decision |
| **SB-07** | **Migration discipline on the shared database:** only Alembic, run only from `main`, by the backend developer | Reinforces `002` §16 |
| **SB-08** | Use Supabase's **new API keys** (publishable/secret) and **asymmetric JWT signing keys**, not the legacy `anon`/`service_role` keys or the shared JWT secret | New |

Full option cards for each are in [`008`](008-gate-0-decision-guide.md) §9.

---

## 5. Authentication with Supabase Auth (SB-02, SB-08)

### 5.1 Flow
1. The dashboard signs in with `supabase-js` (email and password), using the **publishable** key.
2. It sends `Authorization: Bearer <access token>` to FastAPI.
3. FastAPI verifies the token **locally** with PyJWT, against the project's public keys from `https://<project-ref>.supabase.co/auth/v1/.well-known/jwks.json`. It checks:
   - the signature;
   - `exp`;
   - `iss = https://<project-ref>.supabase.co/auth/v1`;
   - `aud = authenticated`.

   Keys are cached for **at most 10 minutes**, as Supabase advises, so rotations and revocations take effect.
4. FastAPI looks up `users` by `auth_user_id = sub`. Four outcomes:

   | Lookup result | Response |
   |---|---|
   | No row | **403** "account not provisioned" |
   | `is_active = false` | **403** |
   | Active row | Role taken **only** from this row |
   | Token invalid or expired | **401** |

   Supabase `user_metadata` and `app_metadata` are ignored for authorization.

This replaces the seniors' per-request `auth.get_user()` network call. It is faster, and it keeps working briefly through Supabase blips.

### 5.2 Account provisioning (prevents privilege escalation)
- **Public sign-up is disabled** in Supabase.
- An admin creates people through **`POST /v1/users`** (already in the `OD-B01` set). FastAPI:
  1. creates the Supabase user with the Auth admin API, using the **secret** key, server-side;
  2. inserts the `users` row with the admin-chosen role, both in one request;
  3. records the action in `audit_events`.

  If the second step fails, the Supabase user is deleted again: no orphan login without a role.
- **The first admin:** the owner creates one Supabase user in the dashboard. Then `scripts/bootstrap_admin.py --auth-user-id <uuid>` links it as `admin`. The script refuses if any admin already exists.
- **No database trigger on `auth.users`.** That was the seniors' escalation path, and it would tie the schema to Supabase-only tables.
- **Passwords:** the admin sets an initial password, and the user changes it from the dashboard. Email invites and password-reset emails need **custom SMTP**; Supabase's built-in email service is meant for testing only. Custom SMTP can be added later.

### 5.3 Effect on identity tables and M1

| Table | Change |
|---|---|
| `users` | **Remove** `username` and `password_hash`. **Add** `auth_user_id Uuid NOT NULL UNIQUE` (the Supabase `sub`). **Keep** `display_name`, `role` (`CHECK IN ('admin','researcher','operator','evaluator')`), `is_active`, `created_by_user_id`, `created_at`, `deactivated_at`. No FK to `auth.users`: that schema does not exist in SQLite or Docker PostgreSQL. |
| `user_sessions` | **Dropped.** Supabase holds the refresh tokens. FastAPI is stateless per request. |
| `audit_events` | Unchanged. It records token rejections, role denials, provisioning, exports and blinding denials. Supabase keeps its own login log. |

**Gate 1 table count: 20 → 19.** The revised M1 contains `users` and `audit_events`.

**Tests and offline development:**
- The test suite generates its own key pair and JWKS file and mints tokens with chosen `sub` values.
- No Supabase project is touched by CI.
- The same verifier code runs against either issuer (`AUTH_ISSUER`, `AUTH_JWKS_URL` settings).

**Deactivating a user** (`is_active = false`) blocks them on their next request. A still-valid token does not help, because the role check runs on every request.

**Logging out** only discards the browser's tokens; the access token stays valid until it expires, up to the Supabase default of 1 hour. Deactivating the user (above) is the real "remove access" control.

### 5.4 Effect on `003` (backend)
- `003` §6 human-auth row: cookie session → bearer token from Supabase. With no cookies, there is no CSRF risk from them, but the CORS allowlist stays strict.
- New module `app/integrations/supabase_auth.py`: JWKS verifier plus Auth admin calls.
- The `argon2-cffi` dependency is dropped.
- Routes `POST /v1/auth/login` and `POST /v1/auth/logout` are dropped from the `OD-B01` additions. `GET /v1/auth/me` stays.

---

## 6. Storage with Supabase Storage (SB-03)

### 6.1 Design
- **The `BlobStore` interface (`003`) gains a second implementation.**

  | Implementation | Used for |
  |---|---|
  | `LocalFsBlobStore` | Edge, tests, offline stations |
  | `SupabaseBlobStore` | The central server |

  Only FastAPI and its worker hold the secret key.
- **One private bucket**, `gv-assets`.
  - Object key = `sha256/<aa>/<bb>/<sha256>`, the same derived path as today; no client-supplied names.
  - Content is verified by re-hashing after upload and before use.
  - Model weights, manifests and sealed exports use the same bucket; roles come from the referencing column (PCH-15).
- **`assets.storage_backend`:** `CHECK IN ('local_fs','supabase_storage')`. No other table changes.
- **Masks stay inline RLE in the database** (`OD-03`, unchanged). Hundreds of tiny objects per run would be slow over HTTPS, and they could not be written atomically with the run.
- **Bytes reach the browser only through FastAPI**, after the role and blinding checks: `GET /v1/assets/{sha256}` streams them. A short-lived signed URL may be added later for large originals, issued only after the same checks, and never for prediction artifacts on evaluator routes.
- **The worker** downloads inputs to a local cache keyed by hash and re-verifies them. Each model artifact is downloaded once per version and checked against its manifest hash before ONNX Runtime loads it.
- **Write order is unchanged:**
  1. upload the blobs;
  2. commit the run;
  3. write the seal last.

  If a crash leaves blobs with no rows, the offline GC procedure (`002` §11) removes them; it is extended to list the bucket.
- **Backups:** Supabase database backups do **not** include Storage objects. The existing procedure (database dump, then blob copy, then re-hash) runs against the bucket.

### 6.2 Limits to check (Free plan, as published by Supabase; confirm in the dashboard)

| Limit | Free plan | Impact |
|---|---|---|
| Database size | 500 MB | Inline RLE masks: estimate rows per run before Gate 1 (`OD-03` measurement) |
| Storage | 1 GB | Enough for synthetic and pilot pairs, not for a research dataset |
| Maximum upload | 50 MB per file | Matches `OD-07`'s proposed 50 MB limit; a model file larger than this would not fit |
| Inactivity | Paused after 1 week idle | Shared dev database can go to sleep; unpause in the dashboard |
| Backups | Not included on Free | Our own dump plus blob copy is mandatory |

---

## 7. Database Access and Security (SB-04, SB-08)

| Control | How |
|---|---|
| Browser cannot query tables | Disable the **Data API** in project settings. Migrations also `REVOKE ALL` on GrainVision tables from `anon` and `authenticated`, and `ENABLE ROW LEVEL SECURITY` with **no policies** (PostgreSQL only; skipped on SQLite). Three independent locks. |
| Browser cannot reach files | Bucket private; **no** `storage.objects` policies; all access through FastAPI. |
| Least-privilege runtime | Migrations create role `gv_app` (`NOLOGIN`) with DML grants only, and `INSERT`/`SELECT` only on append-only tables (PD-04). The owner sets its login password once (§10, step 4). FastAPI connects as `gv_app`; migrations run as `postgres`. |
| Keys | **Publishable key:** browser (login only). **Secret key:** FastAPI server only (Auth admin, Storage). **Database passwords:** FastAPI (`gv_app`) and the migration runner (`postgres`). Legacy `anon`/`service_role` keys and the legacy JWT secret: not used. |
| Secret storage | `.env` files (git-ignored), with `.env.example` holding names only, and CI secrets. Never in the repository, the frontend bundle, edge devices or chat logs. Any key pasted in a public place is rotated in the dashboard. |
| Edge devices | Never get a Supabase key; they use `X-Device-ID` + `X-Device-Token` with FastAPI. |

### 7.1 Connecting SQLAlchemy to Supabase
- **Runtime:** psycopg 3 to the **shared pooler in session mode** (port 5432), user `gv_app.<project-ref>`. This works on IPv4 networks, where the direct connection is IPv6-only unless the IPv4 add-on is bought.
- **Transaction mode** (port 6543) is not used. If it ever is, psycopg needs `prepare_threshold=None`.
- **Migrations:** session pooler as `postgres`.
- `sslmode=require`.
- The worker's `clock_timestamp()` lease clock and the triggers work unchanged: it is ordinary PostgreSQL.

---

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

The one allowed manual SQL action is setting role passwords (§10, step 4). That is a credential, not schema.

---

## 9. Changes to Tables and Migration Steps

| Item | Before (r3 / `009`) | After (this plan) |
|---|---|---|
| Gate 1 tables | 20 | **19** (`user_sessions` removed) |
| `users` | username + Argon2id hash | `auth_user_id` (Supabase `sub`), no password |
| `assets.storage_backend` | `'local_fs'` | `'local_fs'`, `'supabase_storage'` |
| M0 | empty baseline | empty baseline **plus** (PostgreSQL only) role `gv_app` `NOLOGIN` and the default-privilege/revoke settings |
| M1 | `users`, `user_sessions`, `audit_events` | `users`, `audit_events` |
| M2–M4, Gate 3A tables (R6, R7) | — | **unchanged**; each PostgreSQL step adds RLS-enable and revoke statements for its tables |

Scientific tables, constraints, immutability triggers, provenance columns and the chalkiness rules are **not changed**.

---

## 10. Implementation Order (after approval)

| # | Step | Who | Can proceed independently? |
|---|---|---|---|
| 1 | **Create the Supabase project** and apply the settings in §11 | Project Owner | Yes, now (no code needed) |
| 2 | **Scaffold `api-server`** (WG-1): FastAPI, config, Alembic empty baseline, health, CI with SQLite + Docker PostgreSQL | AGY + Backend | **Yes**, in parallel with 1; needs no Supabase |
| 3 | **Environment configuration:** `.env.example` names; real values in each developer's `.env` and CI secrets | Backend + Owner | After 1 (values) and 2 (names) |
| 4 | **Database roles:** run M0 on Supabase; the owner sets the `gv_app` password once in the SQL Editor | Backend + Owner | After 2 and 3 |
| 5 | **Develop migrations M1–M3** and test them on Docker PostgreSQL and SQLite (upgrade/downgrade, triggers, revokes) | Backend (+ AGY) | **Yes**, locally; M3 also needs `gv-kernel-v1.0` types |
| 6 | **Initialize the Supabase dev database:** `alembic upgrade head` from `main`; drift check | Backend | After 4 and 5 |
| 7 | **FastAPI connectivity:** pooler session mode as `gv_app`; health check shows database, migration head and bucket | Backend | After 6 |
| 8 | **Auth integration:** JWKS verifier, `users` lookup, `bootstrap_admin.py`, `POST /v1/users`; tests use the local test issuer | Backend | Code and tests: **yes**, in parallel with 5; live check after 7 |
| 9 | **Storage integration:** `SupabaseBlobStore`, upload/verify/stream, GC listing; tests use `LocalFsBlobStore` plus a fake | Backend | Code: **yes**; live check after 7 |
| 10 | **Frontend integration:** `supabase-js` login with the publishable key, bearer token to FastAPI, generated OpenAPI client | Frontend | Login screen: yes; data screens after the OpenAPI freeze (WG-3) |
| 11 | **Edge integration:** device provisioning and `/v1/edge/sync`; no Supabase on devices | Shared Edge + Backend | After M4 and the WG-9 decisions (`OD-16`, `OD-17`) |

**Independent from day one:** steps 1, 2, 5, 8 and 9 (as code), and 10 (login screen).
**Must wait:** live connection (step 7) and anything touching the shared database.

---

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
| 11 | **Database connection details** | Connect → "Session pooler": note host, port 5432 and the user format `<role>.<project-ref>`. Do **not** create the `gv_app` role yourself; migration M0 creates it, then you set its password (step 4 of §10). |
| 12 | **SQL Editor and Table Editor** | Use them for **reading only**. Any schema change must come from Alembic (`SB-07`). |
| 13 | **Hand-off** | Give the backend developer, privately (for example a password manager share): project URL, publishable key, secret key, database password. Nothing goes into the repository. |

Not needed yet: custom SMTP (needed later for invite and password-reset emails), paid add-ons, Edge Functions, Realtime, Supabase CLI.

---

## 12. Risks and Open Points

| Risk | Mitigation / owner |
|---|---|
| Research imagery in a third-party cloud (Singapore) may exceed dataset permissions | `SB-05`: owner + adviser confirm rights before uploading non-synthetic data |
| Free-plan pause and quota during development | Monitor; upgrade before Gate 3A; local Docker remains usable |
| Offline lab host cannot log humans in via Supabase | `SB-06` (decide before Gate 2) |
| Supabase or network outage blocks the shared dev environment | Every developer can run the full stack locally on Docker PostgreSQL and the local test issuer |
| Supabase changes key or pooler behaviour | All Supabase calls isolated in `app/integrations/supabase_*`; settings-driven |
| Someone edits the schema in the dashboard | `SB-07` drift check fails CI; dashboard used read-only |

---

## 13. Scope for the Focused Independent Review

When Codex can run safely (see `007`), a focused review of **this document and the notices it adds** should check:
1. No conflict with the blueprint at `4cc303d` (ADR-2, contracts §2, backend guide §2) beyond what §3 records.
2. Role escalation is impossible: no path from Supabase metadata, sign-up or the browser to a `users.role` value.
3. Blinding: no direct browser route to tables or files.
4. Token verification is correct (issuer, audience, expiry, key caching, deactivation).
5. The `users` / `user_sessions` change and the 19-table Gate 1 set are consistent across `002`, `003`, `008`, `009` and this document.
6. Storage write order, re-hashing, GC and backups remain correct with a remote bucket.
7. The migration discipline prevents the predecessor's schema/migration drift.
8. Free-plan limits and the offline requirements are classified correctly.

This review is **in addition to** the pending revision-3 verification in `007`. Neither has been performed.

---

## References
- Supabase, *JSON Web Token (JWT)* (JWKS verification, caching) — https://supabase.com/docs/guides/auth/jwts
- Supabase, *API keys* (publishable and secret keys) — https://supabase.com/docs/guides/getting-started/api-keys
- Supabase, *Connect to your database* (pooler modes, IPv4) — https://supabase.com/docs/guides/database/connecting-to-postgres
- Supabase, *Disabling prepared statements* — https://supabase.com/kb/troubleshooting/disabling-prepared-statements-qL8lEL
- Supabase, *Storage upload limits* — https://supabase.com/docs/guides/storage/uploads/file-limits
- Supabase, *Database size* — https://supabase.com/docs/guides/platform/database-size
- Supabase, *Pricing* — https://supabase.com/pricing

Supabase settings names and plan limits were taken from these pages on 2026-12-03 and should be confirmed in the dashboard during setup.
