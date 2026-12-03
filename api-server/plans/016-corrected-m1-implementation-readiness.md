# 016 — Corrected M1 Identity Design and Implementation Readiness

> **Status: PROPOSED. Planner self-checked only. Not independently verified, not human-approved and not implementation-authorized.** It corrects the M1 design defects in Codex report [`014`](014-supabase-and-m1-readiness-audit.md) (GV-C01–C06) and the M1-relevant part of [`012`](012-wg1-independent-audit.md) (GV-A04). The finding-by-finding register is [`015`](015-foundational-audit-reconciliation.md). M1 needs a focused Codex re-verification of this file **and** separate owner approval of the decisions in §12. Gate 0 and Gate 1 remain **not passed**.

| Field | Value |
|---|---|
| Author | Claude (Planner) |
| Date | 2026-12-03 |
| Requirements baseline | `project-blueprint` `4cc303d8baee68ce56d3505f91c78cf3b560929d` |
| Documentation base | `documentation-and-architecture` `main` `33e6e46390d20383307d7727cf00c0cbd68ddf35` (PR #1 merged; tree identical to `d50cb94` reviewed by Codex) |
| Backend reference | `api-server` `main` `5ec198db24d1dd245147d02e2e2bd4f93b223edc` (WG-1 candidate; contains no identity code) |
| Approved platform direction (unchanged) | SB-01–04, SB-07, SB-08, PD-01, PD-05, PD-06, OD-B07 ([`011`](011-platform-and-wg1-approval-record.md)) |
| Hosted project | `rorrrqisjaaskztsdcdx`, PostgreSQL 17.12 (owner-confirmed). **Not accessed** for this design |
| External facts | Supabase docs read 2026-12-03: JWTs, signing keys, JWT fields, sessions, Auth admin API (create/delete/update/list/invite users), managing user data, Postgres roles, connecting. Facts the docs do not state are marked *unverified* below |

## 1. What M1 is (and is not)

**M1 = the local-only identity slice:** Alembic revision `0001_identity`, the database principals and policies it needs, the token verifier, the `users` lookup, admin-managed accounts, bootstrap and recovery CLIs, and the audit trail. It is the human-identity half of WG-4 ("WG-4a"). Device registration and device credentials stay in WG-4b with M4 (OD-17).

**Not in M1:** any hosted Supabase operation (migration, role creation, Auth settings, key creation, users), Storage, device auth, capture or analysis tables, frontend code, OpenAPI freeze of non-identity routes.

**M1 runs against:** migrated SQLite, per-run disposable Docker PostgreSQL 17 (after the WG-1 fixture correction, GV-A01), a local signing key and JWKS fixture, and a fake Auth admin adapter with fault injection.

## 2. Corrected identity tables

M1 creates **two** tables if decision M1-D4 is declined and **three** if it is approved. All three live in the PostgreSQL schema `gv` (M1-D3). On SQLite, `gv` maps to the main database through SQLAlchemy `schema_translate_map`. Timestamps follow the existing convention: `DateTime(timezone=True)`, always UTC. A shared `UtcDateTime` type rejects naive datetimes on write and returns aware UTC values on both engines. On SQLite it stores fixed-width ISO-8601 text with microseconds and `+00:00`, so text comparison orders correctly. Tests round-trip the type on both engines.

### 2.1 `users` (revised): authorization and provenance anchor

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK. Every evidence table references this, never the Supabase UID |
| `auth_user_id` | Uuid | No | UK. Supabase Auth `sub`. **Immutable** after insert. No FK to `auth.users` |
| `display_name` | Text | No | 1–120 chars after trim |
| `role` | Text | No | `CHECK IN ('admin','researcher','operator','evaluator')` |
| `is_active` | Boolean | No | Checked on every request |
| `bootstrap_slot` | SmallInteger | Yes | **New.** `CHECK (bootstrap_slot = 1)`, UK. Only the bootstrap admin row holds `1`, so at most one creator-less row can exist on either engine |
| `created_by_user_id` | Uuid | Yes | FK `users` `ON DELETE RESTRICT`. `CHECK ((created_by_user_id IS NULL) = (bootstrap_slot IS NOT NULL))`, `CHECK (created_by_user_id <> id)` |
| `created_at` | UtcDateTime | No | Immutable |
| `updated_at` | UtcDateTime | No | **New** |
| `deactivated_at` | UtcDateTime | Yes | `CHECK (is_active = (deactivated_at IS NULL))` |
| `deactivated_by_user_id` | Uuid | Yes | **New.** FK `users`. NULL when a system procedure deactivated the row. `CHECK (NOT is_active OR deactivated_by_user_id IS NULL)` |
| `version` | Integer | No | **New.** Starts at 1, +1 on every update. Optimistic concurrency for `PATCH` |

Invariants:

- Rows are never deleted. A trigger rejects `DELETE` on both engines, and the runtime has no `DELETE` grant.
- A trigger rejects any change to `id`, `auth_user_id`, `created_at`, `created_by_user_id` or `bootstrap_slot`. The runtime's PostgreSQL `UPDATE` grant is column-limited as well (§3.3).
- Re-linking is not allowed. If a person needs a new Supabase identity, they get a new `users` row and the old row stays deactivated. This preserves "who did what" for evidence written under the old row.

### 2.2 `audit_events` (revised): append-only

Columns are unchanged from the data dictionary: `id`, `occurred_at`, `actor_type ∈ {user, device, system}`, `actor_id`, `action`, `entity_type`, `entity_id`, `outcome ∈ {success, denied, error}`, `request_id`, `detail_json`. Added rules:

- **Indexes:** `occurred_at` and `(entity_type, entity_id)`.
- **Action allowlist** (M1): `user.provisioning_requested`, `user.created`, `user.provisioning_failed`, `user.provisioning_needs_attention`, `user.provisioning_abandoned`, `user.auth_identity_deleted`, `user.updated`, `user.role_changed`, `user.deactivated`, `user.reactivated`, `system.bootstrap_admin`, `system.admin_recovered`, `auth.account_not_provisioned`, `auth.account_inactive`, `authz.forbidden`. The application rejects any other action string. Later milestones extend the list.
- **Detail allowlist:** each action declares the keys it may write. M1 allows UUIDs, role names, state names, error *classes*, `version` and, for denied requests, `auth_subject`, method and route template. Serialized `detail_json` ≤ 4 KiB. Details **never** contain tokens, passwords, secret keys, email addresses, provider error text, request bodies or Pydantic input values.
- **Attribution:**
  - Authenticated user: `actor_type = user`, `actor_id = users.id`.
  - Valid token without an active row: `actor_type = user`, `actor_id = NULL`, `auth_subject` in detail.
  - CLI procedures: `actor_type = system`, with the operator-supplied authorization reference in detail.
  - Invalid, expired or malformed tokens: structured log only, never `audit_events`. An unauthenticated caller must not be able to write rows. *This changes the earlier text, which said rejected tokens are audited.*
  - `request_id` is server-generated. A client-supplied request ID is kept only in logs.
- **Transactions:**
  - A successful mutation and its audit row commit in the **same** transaction. If the audit insert fails, the mutation rolls back (`500`).
  - Denials and failed provisioning are written in a **separate short transaction** after the request's own transaction has ended.
  - If that write fails, the response is unchanged (still `403`/`409`/`202`), an `error` log is emitted, and a counter is incremented. Access control never waits on audit success for a denial.
- **Protection:** see §8 (PD-04).
- **Limit stated honestly:** triggers and grants stop ordinary mutation, deletion, truncation and SQLite `REPLACE`. They cannot prove that a row inserted by a compromised runtime was genuine.

### 2.3 `account_provisioning` (**new table, proposed: needs M1-D4**)

Durable record of each admin request to create an account, so a crash or lost response between Supabase Auth and the database can always be resolved.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK = operation ID returned to the client |
| `requested_by_user_id` | Uuid | No | FK `users` |
| `idempotency_key` | Text | No | From the `Idempotency-Key` header (UUID). UK `(requested_by_user_id, idempotency_key)` |
| `request_sha256` | Text | No | Hash of the canonical normalized body `{email, display_name, role}`. Same key with a different body returns `409 idempotency_key_reuse` |
| `email_normalized` | Text | No | Trimmed, lower-cased. Personal data, retained under OD-10 |
| `display_name`, `requested_role` | Text | No | As validated. `requested_role` has the same CHECK as `users.role` |
| `state` | Text | No | `CHECK IN ('requested','auth_created','completed','failed','needs_attention','abandoned')` |
| `auth_user_id` | Uuid | Yes | Set once, when the Auth identity is known and verified as created by this operation |
| `user_id` | Uuid | Yes | FK `users`. Set at completion |
| `attempt_count` | Integer | No | ≥ 0 |
| `last_error_class` | Text | Yes | Enumerated class only, e.g. `provider_timeout`, `provider_rejected`, `identity_conflict`, `db_error`, `compensation_failed` |
| `created_at`, `updated_at` | UtcDateTime | No | |
| `completed_at` | UtcDateTime | Yes | Set on a terminal state |
| `version` | Integer | No | Optimistic concurrency |

Constraints:

- Partial UK `email_normalized WHERE state IN ('requested','auth_created','needs_attention')`. This allows one open operation per email on both engines.
- `CHECK (state <> 'completed' OR (auth_user_id IS NOT NULL AND user_id IS NOT NULL))`.
- A transition trigger allows only the arrows in §5.2. `auth_user_id`, `user_id` and identity columns are set-once.
- No `DELETE` (trigger and grant).

Rows are mutable workflow state, **not** scientific evidence. Its audit trail lives in `audit_events`.

**Count impact if approved:** M1 = 3 tables. Gate 1 = **20**, Gate 3A = 10, overall **30**. If M1-D4 is declined, the counts stay 19/10/29 and the narrower workflow in §5.6 applies.

## 3. Database principals, privileges and RLS (corrects GV-C01)

### 3.1 Principals

| Principal | Kind | Created by | Used by | Attributes |
|---|---|---|---|---|
| Migration owner | Existing login | Platform (`postgres` on Supabase; the Compose superuser locally) | Alembic only | Owns schema `gv`, every `gv` table, function and trigger, and `public.alembic_version` |
| `gv_runtime` | **NOLOGIN group role** | Alembic `0001_identity` (idempotent; see §3.5) | Holds all runtime grants; policies name it | `NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT` |
| `gv_api` | **LOGIN role**, member of `gv_runtime` | **Not Alembic.** An explicit provisioning step (§3.4) | FastAPI, worker (later) and identity CLIs | `LOGIN INHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS`, `CONNECTION LIMIT 20`. Owns nothing. No direct grants |
| `anon`, `authenticated`, `service_role`, `PUBLIC` | Supabase/PostgreSQL roles | Platform | Browser, Data API, secret key | **No** privilege on schema `gv` or its objects. No policy names them |

This separates the stable grant holder (`gv_runtime`) from the credential-bearing login (`gv_api`). Rotation can create `gv_api_2`, grant `gv_runtime` to it, switch the configuration and drop the old login, without touching migrations or policies. The earlier "create `gv_app NOLOGIN` in M1, then set a password" step is withdrawn: a password alone does not enable `LOGIN` (Codex GV-C01).

### 3.2 Why a dedicated schema `gv` (M1-D3)

Tables in `public` are what the Supabase Data API exposes, and the platform's default privileges for `public` are not under GrainVision's control (*unverified which defaults the project applies; the docs read do not state them*). A dedicated schema that is never added to the exposed-schemas list and grants nothing to `anon`/`authenticated`/`service_role` is a second, independent barrier besides disabling the Data API. `public.alembic_version` stays where WG-1 put it, with the explicit revokes and grants in §3.3.

**Fallback if M1-D3 is declined:** keep tables in `public`. Then every migration must `REVOKE ALL` from `PUBLIC`, `anon`, `authenticated` and `service_role` on each new table, and the catalog test in §3.6 must also check default privileges. That protects equally, but the protection depends on discipline in every revision.

### 3.3 Permission matrix (PostgreSQL)

✔ = granted. — = not granted. Policy = the RLS policy that makes the grant usable.

| Object | Privilege | Migration owner | `gv_runtime` (via `gv_api`) | anon / authenticated / service_role / PUBLIC |
|---|---|---|---|---|
| Database | `CONNECT` | ✔ | ✔ (explicit grant) | not changed by GrainVision (platform-managed) |
| Database | `CREATE` | ✔ | — | — |
| Database | `TEMP` | ✔ | Not granted to `gv_runtime`. PostgreSQL grants `TEMP` to `PUBLIC` by default; that platform default is left unchanged and is not relied on | — |
| Schema `gv` | `USAGE` | owner | ✔ | — (`REVOKE ALL ON SCHEMA gv FROM PUBLIC, anon, authenticated, service_role`) |
| Schema `gv` | `CREATE` | owner | — | — |
| `gv.users` | `SELECT` | owner | ✔. Policy `users_runtime_select` `FOR SELECT TO gv_runtime USING (true)` | — |
| `gv.users` | `INSERT` | owner | ✔. Policy `users_runtime_insert` `FOR INSERT TO gv_runtime WITH CHECK (true)` | — |
| `gv.users` | `UPDATE` | owner | ✔ **columns** `display_name, role, is_active, updated_at, deactivated_at, deactivated_by_user_id, version` only. Policy `users_runtime_update` `FOR UPDATE TO gv_runtime USING (true) WITH CHECK (true)` | — |
| `gv.users` | `DELETE`, `TRUNCATE`, `REFERENCES`, `TRIGGER` | owner | — | — |
| `gv.audit_events` | `SELECT` | owner | ✔. Policy `audit_runtime_select` `USING (true)` | — |
| `gv.audit_events` | `INSERT` | owner | ✔. Policy `audit_runtime_insert` `WITH CHECK (true)` | — |
| `gv.audit_events` | `UPDATE`, `DELETE`, `TRUNCATE` | owner (blocked by triggers, §8) | — (no grant, no policy, and triggers) | — |
| `gv.account_provisioning` | `SELECT`, `INSERT` | owner | ✔. Policies `prov_runtime_select`, `prov_runtime_insert` | — |
| `gv.account_provisioning` | `UPDATE` | owner | ✔ **columns** `state, auth_user_id, user_id, attempt_count, last_error_class, updated_at, completed_at, version`. Policy `prov_runtime_update` | — |
| `gv.account_provisioning` | `DELETE`, `TRUNCATE` | owner | — | — |
| `public.alembic_version` | `SELECT` | owner | ✔ (health check reads the head). No RLS; not a `gv` table | `REVOKE ALL FROM PUBLIC, anon, authenticated, service_role` |
| `public.alembic_version` | write | owner | — | — |
| Sequences | any | — | **None exist.** All keys are application UUIDs (PD-05). Any future sequence needs `USAGE` granted in the revision that creates it | — |
| Functions in `gv` (trigger functions) | `EXECUTE` | owner | Not needed: triggers run without an `EXECUTE` grant to the caller. `REVOKE EXECUTE … FROM PUBLIC` | — |

RLS is `ENABLE`d on every `gv` table. `FORCE` is not set: the owner is the migration role, which must run DDL and data migrations. **The runtime is never the owner**, so RLS always applies to it.

**What RLS does here, stated plainly.** The policies use `USING (true)` because per-user authorization is enforced by FastAPI (the approved SB-02 design). RLS is not a per-user filter in M1. It provides:

1. Default deny for every role that has no policy, including `anon`, `authenticated` and `service_role` if a grant ever leaked.
2. A guarantee that a table added later without a policy is unreachable even by the runtime until a reviewed policy is written.
3. Operation-specific policies, so for example no `UPDATE` policy exists on `audit_events`.

Per-user row predicates (session variables carrying the user ID) are out of scope until a later decision needs them.

### 3.4 Login provisioning (explicit, not Alembic)

Passwords are credentials, not schema (SB-07 exception already approved for "setting role passwords").

- **Local and CI.** The test fixture creates `gv_api_test_<run-token>` with a random password `IN ROLE gv_runtime` inside the disposable cluster and drops it at teardown. `scripts/provision_db_login.py --role gv_api` does the same for a developer's local Docker database. It reads the password from an interactive prompt or a file descriptor, never from argv or logs.
- **Hosted (future, separate written authorization required).** The owner runs the same script against the session pooler as the migration owner, after `0001_identity`. The password goes straight to the secret store. Evidence is the catalog output (§3.6), sanitized.
- **FastAPI configuration.**
  - `GV_DATABASE_URL` holds the runtime login (`gv_api.<project-ref>` on the session pooler). `GV_DATABASE_MIGRATION_URL` is used only by Alembic and is **not** loaded by the application process.
  - Both are `SecretStr`. The app refuses to start in `shared` environments if the runtime URL's user equals the migration user.
  - TLS: `sslmode=verify-full` with `sslrootcert` pointing to the Supabase root certificate. Supabase docs: `require` "encrypts the connection but doesn't verify the server" (GV-C06).

### 3.5 Migration mechanics

- `0001_identity` creates `gv_runtime` only if it does not exist (roles are cluster-wide). It verifies the existing role's attributes match §3.1 and fails otherwise.
- It creates schema `gv`, tables, triggers, grants, revokes and policies.
- Revokes on `anon`/`authenticated`/`service_role` run only if those roles exist. They do not exist on plain Docker PostgreSQL; the test fixture creates stand-ins to exercise the checks.
- **Downgrade** drops the `gv` objects and revokes `gv_runtime`'s grants. It does **not** drop the cluster-level role, which other databases in the same cluster may use. This is documented, and the test asserts the database itself is back to `alembic_version` only.

### 3.6 Verification cases (PostgreSQL, connected as the real principals)

Positive, as `gv_api`:

- `SELECT` the user by `auth_user_id`.
- `INSERT` `users` and `audit_events`.
- `UPDATE` permitted `users` columns.
- `INSERT` and `UPDATE` `account_provisioning` state.
- `SELECT version_num FROM public.alembic_version`.
- Run the health check.

Negative, as `gv_api`:

- `UPDATE`/`DELETE`/`TRUNCATE` `audit_events`.
- `DELETE`/`TRUNCATE` `users`.
- `UPDATE users SET auth_user_id = …`, and the same for `created_by_user_id` and `bootstrap_slot`.
- `CREATE TABLE gv.x`, `CREATE TABLE public.x`, `ALTER TABLE`, `DROP`.
- `GRANT`, `SET ROLE` to the owner.
- `ALTER TABLE … DISABLE TRIGGER`.
- Write `alembic_version`.
Each of these is expected to fail.

Negative, as stand-in `anon`/`authenticated`/`service_role` (local roles with the same names):

- `USAGE` on `gv` is false, `SELECT` fails, and `has_table_privilege` is false for every privilege.

Catalog assertions after `upgrade head`:

- `gv_api`: `rolsuper`, `rolbypassrls`, `rolcreaterole` and `rolcreatedb` are false, and it owns no object.
- `relrowsecurity` is true for every `gv` table, and the policy list exactly matches the expected list.
- The effective ACL of every `gv` object matches §3.3. This is checked with `aclexplode`, not just a grants read.

Migration owner: `upgrade head` → `downgrade base` → `upgrade head` succeeds.

## 4. Supabase Auth admin port and fake adapter

All Supabase Auth admin calls go through one port, `AuthAdmin`, in `app/integrations/`, using the server-only secret key. Operations:

- `create_user(email, app_metadata)`
- `get_user(uid)`
- `find_users_by_email(email)` (paged `list_users` scan; Supabase documents no email filter; acceptable at project scale, capped and logged)
- `delete_user(uid)`

Rules:

- **The design never branches on a specific provider error code.** Supabase does not document the duplicate-email error. Any non-success is followed by a re-read.
- `app_metadata` is the only provider field GrainVision writes (`{"gv_provisioning_id": "<operation id>"}`). Supabase documents that users "can't change it themselves". It is used **only to correlate** a provider identity with an operation, **never for authorization**.
- *Unverified:* whether `create_user` accepts `app_metadata` directly in the pinned SDK version. If it does not, AGY sets it with `update_user_by_id` immediately after creation, and an identity without the marker resolves to `needs_attention`, never to automatic adoption.
- The fake adapter can fail before sending, fail after the provider state has changed (lost response), time out, return a duplicate, and fail deletion. Tests inject each at every boundary in §5.

## 5. Account provisioning and failure recovery (corrects GV-C02)

### 5.1 Principle

The Supabase Auth call and the database transaction are **two separate systems**. GrainVision never treats them as atomic and never treats a failed or timed-out request as proof that nothing happened.

- Recovery **rolls forward** by re-reading definitive state.
- Compensation (deleting an Auth user) happens only after positive proof that the identity was created by this operation and is not linked to any `users` row.
- **Access is granted only when an active `users` row with `auth_user_id = sub` exists.** Provisioning state never grants access.

### 5.2 State machine

```mermaid
stateDiagram-v2
    [*] --> requested: Txn A (row + audit)
    requested --> auth_created: provider identity verified ours
    requested --> completed: adopt + Txn B in one step
    auth_created --> completed: Txn B (users + audit + state)
    requested --> failed: provider definitively rejected input
    requested --> needs_attention: email held by a foreign identity
    auth_created --> needs_attention: users insert cannot succeed
    needs_attention --> requested: admin resumes after fixing cause
    needs_attention --> abandoned: admin abandons (compensation verified)
    requested --> abandoned: admin abandons, no identity found
    completed --> [*]
    failed --> [*]
    abandoned --> [*]
```

**Text equivalent.**

- An operation starts as `requested`.
- When the server has proof that a Supabase identity carrying this operation's marker exists, it records `auth_created`. If it can also commit the `users` row immediately, it goes straight to `completed`.
- A definitive input rejection by the provider ends in `failed`.
- An email already owned by an unrelated identity, or a `users` insert that cannot succeed, goes to `needs_attention`.
- An admin can resume `needs_attention` back to `requested`, or abandon it, deleting the identity only if it is proven to be ours and unlinked.
- `completed`, `failed` and `abandoned` are terminal.

### 5.3 Request flow for `POST /v1/users`

1. Authenticate (§7), then require an active `admin`.
2. **Txn A** (serializable on SQLite via `BEGIN IMMEDIATE`; `SELECT … FOR UPDATE` on PostgreSQL):
   - Look up `(admin, Idempotency-Key)`.
     - If found and the hash differs: `409 idempotency_key_reuse`.
     - If found and the hash matches: **resume** from its state (step 3).
   - Otherwise insert `requested` plus audit `user.provisioning_requested`.
   - If the partial unique index rejects the insert (another open operation for this email): `409 provisioning_in_progress` with that operation's ID.
   - Commit.
3. **Resolve the provider identity** (`attempt_count += 1`):
   1. `find_users_by_email`. If an identity is found:
      - Its marker equals this operation's ID: it is **ours**. Go to step 4.
      - A `users` row already links it: `failed`, `409 account_already_exists`. Nothing in the provider is changed.
      - Otherwise it is a foreign identity, for example created in the dashboard: `needs_attention`, `409 auth_identity_exists_unlinked`. **Never auto-linked, never deleted.**
   2. If none is found: `create_user`.
      - Success with a UID: verify the marker with `get_user`. Go to step 4.
      - Definitive validation rejection (a provider `4xx` stating invalid input) **and** a re-read showing no identity: `failed`, `422`.
      - Anything else (timeout, connection error, `5xx`, unexpected `4xx`): leave `requested`, set `last_error_class`, and return `202 provisioning_pending`. The next attempt's re-read finds an identity that was created despite the error.
4. **Txn B** (one transaction):
   - Lock the operation row.
   - Set `auth_user_id`.
   - Insert `users`.
   - Insert audit `user.created`.
   - Set `completed`, `user_id`, `completed_at`.
   - Commit, then return `201` with the user.

   If Txn B fails, a short separate transaction records `auth_created` with the UID, so the identity is known even if the process dies next. If even that fails, the marker still allows re-resolution. Return `202`.
5. **Replay:** a repeated request for a `completed` operation returns `200` with the same body.

### 5.4 Required behaviour by failure case

| Case | Behaviour | Never |
|---|---|---|
| Auth succeeds, `users` insert fails | State `auth_created` (or still `requested`). `202`. Retry or reconciler runs Txn B. The identity has no `users` row, so it has **no access** meanwhile | Delete the Auth identity automatically |
| Txn B commits but its acknowledgement is lost | Retry with the same key reads `completed` → `200` replay. If the state read itself is uncertain, the `users.auth_user_id` UK prevents a duplicate row; a UK hit whose row matches this operation is treated as completed | Create a second `users` row, or compensate |
| Provider response lost after creating the identity | Next attempt's email lookup finds the marked identity and adopts it | Assume nothing was created |
| Compensation (abandon) fails | `needs_attention`, `last_error_class = compensation_failed`, audit row. The reconciler retries. The identity remains without access | Report success |
| Admin retries the same request | Same key and body resumes the same operation. Same key with a different body → `409` | Start a second operation |
| Two admins submit the same email concurrently | The partial UK admits one open operation. The other gets `409 provisioning_in_progress` with its ID | Create two identities |
| Duplicate: email already provisioned | `409 account_already_exists`. No provider change | Re-link |
| Duplicate: foreign Auth identity holds the email | `needs_attention`. Admin resolves via the reconciler: verify the person, then either `--link-existing` (explicit, audited, after checking the UID belongs to this project, §6.4) or ask the user to use a different email | Auto-link or delete |
| Process dies mid-operation | Rows in `requested`/`auth_created` survive. Resumed by the client's retry or by `reconcile_accounts.py` | Lose the operation |
| Supabase temporarily unavailable | `202 provisioning_pending`, `last_error_class = provider_unavailable`. Retry later. Txn A has already recorded the intent | Fail the operation permanently |
| Database unavailable at Txn A | `503 database_unavailable`. Nothing was sent to the provider | Call the provider first |

### 5.5 Recovery ownership and orphan detection

`scripts/reconcile_accounts.py` is run by an admin on the server, using the runtime login and the secret key. It is **report-only by default**.

**Report:**

- Open operations older than 5 minutes.
- Provider identities with no `users` row, split into marked as ours versus foreign.
- Active `users` rows whose provider identity is missing, banned or soft-deleted.
- `needs_attention` operations.

**Actions** (each requires `--operation <id>`, an interactive confirmation and an `--authorization-ref`):

- `--resume`
- `--abandon` (compensation only if the identity is marked ours and is not linked, re-verified inside a locked transaction)
- `--link-existing --auth-user-id <uid> --expected-email <email>`

Every action writes an audit row.

There is **no background daemon in M1**. This scale does not need one: admins act on the report, and the dashboard shows `202` operations. A later milestone may schedule the report.

### 5.6 Narrower alternative (if M1-D4 or M1-D5 is declined)

"Link-only" administration: an admin creates the person in the Supabase dashboard (Auth → Add user), then calls `POST /v1/users` with `{auth_user_id, expected_email, display_name, role}`. FastAPI verifies the identity with `get_user`: the UID exists, the email matches, the account is confirmed and not banned. It then inserts `users` and audit in one transaction.

- **Advantages:** no cross-system write, no provisioning table, no compensation.
- **Costs:** admins need Supabase dashboard access, invitations happen outside GrainVision, and the dashboard cannot create accounts.

## 6. Account lifecycle (corrects GV-C03)

Identity and authorization are separate:

- **Supabase Auth** answers "is this the person who owns this login?"
- **`users`** answers "may this person use GrainVision, with which role?" and is the permanent provenance anchor.

### 6.1 Creation and activation

- An account is created by §5 (or §5.6), or by bootstrap (§6.4).
- Initial credential delivery: GrainVision **never sees or sets a password**. The identity is created with a confirmed email and no password. The person sets one through the Supabase password-recovery email that the admin triggers from the dashboard UI (supabase-js `resetPasswordForEmail`) or the Supabase dashboard.
- Hosted delivery needs custom SMTP (owner configuration; outside M1). Local tests use the fake adapter.
- The account is usable as soon as the `users` row is active. Activation is immediate at Txn B.

### 6.2 Deactivation and reactivation

- **Deactivation** is `PATCH /v1/users/{id}` `{is_active: false, expected_version}`. In one transaction it sets `deactivated_at` and `deactivated_by_user_id` and writes audit `user.deactivated`.
  - **Effective on the next request** (per-request lookup). Revocation latency for GrainVision data is effectively zero.
  - Existing Supabase sessions may still refresh. Supabase docs: a JWT "will remain 'valid' until it has expired", and a ban "does not revoke existing sessions". However, every API call is refused with `403 account_inactive`.
- **Reactivation** is `{is_active: true}`. It clears the deactivation columns and writes audit `user.reactivated`.
- **Last-admin guard.** Any role change or deactivation that would leave zero active admins → `409 last_admin`. Serialization:
  - PostgreSQL: `SELECT id FROM gv.users WHERE role='admin' AND is_active FOR UPDATE` before the change.
  - SQLite: `BEGIN IMMEDIATE`.
- **Provider side, optional and manual.** After local deactivation, an admin may ban the identity in the Supabase dashboard (`ban_duration`) to stop new sign-ins. M1 performs **no** automatic provider changes on deactivation, which keeps the operation single-system.

### 6.3 Provider deletion and record retention

- `users` rows are **never deleted**, and `auth_user_id` is kept as a historical identifier after the provider identity is gone.
- Deleting the Supabase identity is an admin procedure, allowed only **after** local deactivation. Soft delete is preferred. Supabase hard delete cascades `auth.sessions` and invalidates refresh tokens, but not issued access tokens.
- Provider-only changes made by someone in the dashboard are not visible to FastAPI until the reconciler's report shows them, for example an identity deleted or banned while the local row is active. Data access is still governed by the local row; the reconciler is how admins notice drift. **Policy:** local deactivation first, then the provider change.
- Display names stay on retained rows. Any pseudonymization or purge is OD-10 and does not edit audit or evidence rows (§8).
- **Logout** is supabase-js `signOut()` in the browser. It discards and revokes the refresh session. Already-issued access tokens remain valid until `exp` (default 1 hour). This is acceptable because authorization is re-checked on every request.

### 6.4 Administrator bootstrap and recovery (corrects GV-C03)

**Who authorizes:** the project owner, in writing (an approval-record entry), naming the person and the Supabase UID. Nobody can assign themselves a privileged role: no API path creates an admin without an existing active admin, and the CLI needs server secrets plus a written authorization reference.

**`scripts/bootstrap_admin.py --auth-user-id <uid> --expected-email <email> --display-name <name> --authorization-ref <ref>`**

1. Loads configuration and refuses unless the configured Supabase URL matches the configured JWT issuer, so the secret key and the issuer belong to the same project.
2. Calls `get_user(uid)` with the secret key and requires: the identity exists in **this** project, the email equals `--expected-email`, the email is confirmed, the identity is not banned and not deleted, and the marker is absent or irrelevant. Role metadata is ignored.
3. In one transaction (PostgreSQL `pg_advisory_xact_lock(<constant>)`; SQLite `BEGIN IMMEDIATE`): refuse if a row with `bootstrap_slot = 1` exists (**ever**, whether or not that admin is still active), or if `auth_user_id` is already linked. Then insert `users` (`role = admin`, `bootstrap_slot = 1`, `created_by_user_id = NULL`) and audit `system.bootstrap_admin` with the authorization reference.
4. The UK on `bootstrap_slot` makes a concurrent second bootstrap fail at the database even if the lock were bypassed.
5. Prints the new `users.id`. Exit codes distinguish refused, verification failed and success.

**Repeat attempts** are refused permanently. A second admin is created by the first through `POST /v1/users`.

**`scripts/recover_admin.py`** (break-glass) is for when no active admin can sign in.

- Requires `--authorization-ref` and interactive confirmation.
- Refuses if any active admin exists.
- **Reactivates and/or promotes an existing `users` row**, after `get_user` verification as in bootstrap step 2.
- If the only admin's Supabase identity is irrecoverable, it may insert a new admin row for a verified UID with `created_by_user_id` = the bootstrap row's ID, recording `system.admin_recovered` with the reason.
- **Limit stated honestly:** anyone holding the server's secrets can run it. The control is procedural (owner authorization) plus a permanent audit row.

**Password loss** for an existing admin is ordinary Supabase password recovery, not a GrainVision procedure.

## 7. FastAPI token validation contract (corrects GV-C05)

Verification uses PyJWT with an explicit configuration, never library defaults alone.

| Item | Rule |
|---|---|
| Transport | `Authorization: Bearer <jwt>` only. Missing or malformed header → `401 not_authenticated` (`details.reason = missing`) |
| Trusted issuer | `iss` must equal exactly `GV_AUTH_ISSUER`. Outside `GV_ENV=test`, startup refuses unless `GV_AUTH_ISSUER == GV_SUPABASE_URL + "/auth/v1"` (the documented pattern), it is `https://`, `GV_AUTH_JWKS_URL == GV_AUTH_ISSUER + "/.well-known/jwks.json"` and `GV_AUTH_AUDIENCE == "authenticated"`. This binds the verifier and the Auth admin secret key to the same project. Tests use a local issuer |
| Key discovery | `{issuer}/.well-known/jwks.json` only. Never `jku`, `x5u`, `jwk` or any URL from the token. HTTPS, 3 s timeout, 64 KiB response cap |
| Header | `kid` required. `alg` ∈ **{`ES256`, `RS256`}** (the documented Supabase asymmetric algorithms; `EdDSA` is "coming soon" and is added only by a reviewed configuration change). `HS256`, `none` and anything else → `401`. Key selected **only by `kid`**. The key's `kty`/`crv` must match `alg` (EC P-256 for ES256, RSA ≥ 2048 for RS256). Keys with `use` other than `sig` are ignored |
| Signature | Verified with the selected key before any claim is trusted |
| Required claims | `iss`, `aud`, `exp`, `iat`, `sub`, `role`, `session_id`, `is_anonymous` (all listed as required by Supabase). Missing → `401` |
| Audience | `aud` must contain `authenticated` (string or list) |
| Expiry / not-before | `exp` > now − leeway. `nbf`, if present, ≤ now + leeway. `iat` ≤ now + leeway. Leeway **30 s** |
| Subject | Canonical UUID string. Otherwise `401` |
| Role claim | Must equal `authenticated`. Tokens for `anon`/`service_role` (which carry `iss = "supabase"` anyway) fail |
| Anonymous users | `is_anonymous` must be `false`. Anonymous sign-in is also disabled in project settings |
| Ignored for authorization | `app_metadata`, `user_metadata`, `email`, `phone`, `amr`, `aal` (`aal` may be used later for MFA policy) |
| JWKS cache | In-process. **Fresh TTL 10 min.** Unknown `kid` → at most one single-flight refetch per **60 s**; still unknown → `401`. If a refresh fails, cached keys may be used for **at most 30 min** past their fresh TTL; after that, or with no cache → `503 auth_keys_unavailable` (fail closed) |
| Revocation latency (documented) | Supabase edge and client caches up to 20 min (docs: wait "at least 20 minutes"), plus local TTL 10 min, plus up to 30 min stale grace during a JWKS outage. Worst case ≈ 60 min for a revoked signing key. Account deactivation is immediate (per-request lookup) |
| After verification | Look up `users` by `auth_user_id = sub`. None → `403 account_not_provisioned`. `is_active = false` → `403 account_inactive`. The role comes **only** from this row. Denials are audited (§2.2) |
| Authorization | Per-route role dependency, deny by default. The route inventory test (WG-4) covers identity routes |
| Error body | Standard envelope. `details.reason ∈ {missing, malformed, expired, invalid}` for `401`. No token echo. Logs carry a reason class and `kid`, never the token |

**A valid Supabase token proves only that Supabase authenticated someone. Permission to use GrainVision requires the active `users` row.**

**Required tests (local issuer, no network):** wrong issuer, token from another project (different issuer and key), wrong audience, each required claim missing, `HS256`, `none`, unlisted algorithm, `alg`/key-type mismatch, expired, `nbf` in future, malformed and non-UUID `sub`, `is_anonymous = true`, `role = anon`, unknown `kid` (refetch then 401), key rotation (new `kid` accepted after refetch), revoked key (removed from JWKS → 401 after TTL), JWKS outage with fresh, stale-within-grace and expired cache, `jku` header ignored, unprovisioned `sub`, inactive user.

## 8. Audit evidence protection — PD-04, M1 portion (recommendation; **owner decision**)

**Recommendation: adopt PD-04 option (a) for M1: triggers on both engines plus PostgreSQL grants, shipped in `0001_identity`.**

| Table | Immutable | Editable by runtime | Enforcement |
|---|---|---|---|
| `audit_events` | Every row, every column | Nothing (insert only) | PostgreSQL: `BEFORE UPDATE OR DELETE` row trigger and `BEFORE TRUNCATE` statement trigger raise; no `UPDATE`/`DELETE`/`TRUNCATE` grant or policy. SQLite: `BEFORE UPDATE` / `BEFORE DELETE` triggers `RAISE(ABORT)`. `INSERT OR REPLACE` is blocked because WG-1 enables `recursive_triggers`, so the implicit delete fires the delete trigger (tested) |
| `users` | `id`, `auth_user_id`, `created_at`, `created_by_user_id`, `bootstrap_slot`; rows are never deleted | `display_name`, `role`, `is_active`, `deactivated_*`, `updated_at`, `version` | Column-limited trigger on both engines. PostgreSQL column-level `UPDATE` grant. Delete trigger. No `DELETE`/`TRUNCATE` grant |
| `account_provisioning` | Identity columns; set-once `auth_user_id`/`user_id`; transitions per §5.2 | `state` and workflow columns | Transition trigger on both engines; no `DELETE` |

**Deactivation versus deletion:** accounts are deactivated, never deleted. This is what keeps legitimate administration (role changes, deactivation, reactivation) possible while evidence stays intact.

**Privileged maintenance exception:** only the migration owner can disable a trigger (it requires table ownership). Any such change must be an Alembic data revision, or a written owner-authorized procedure, that writes its own `audit_events` row describing the change. Runtime credentials can never do it.

**Future retention and purge (OD-10):** audit details contain no personal data beyond UUIDs and role names (§2.2). A rights-withdrawal purge therefore does not need to edit audit rows. If a purge of audit history were ever legally required, it would use the maintenance exception above and leave a tombstone event. Policy is owner + data custodian under OD-10, not M1.

**Scope:** this decision covers M1 tables only. Applying PD-04 to M2–M6 evidence tables stays part of PD-04's later approval with those milestones.

## 9. Frontend identity contract (corrects GV-C04)

Provisional until M1 approval and the WG-3 freeze. To be agreed with `web-dashboard` and QA as fixtures labelled *provisional*.

### 9.1 Flows

1. **Login:** supabase-js `signInWithPassword` with the **publishable** key. Public sign-up is off.
2. **Calls:** every FastAPI request sends `Authorization: Bearer <session.access_token>`. No cookies.
3. **Identity:** after login and on app load, `GET /v1/auth/me`. The UI derives role-based navigation from its `role`, which is display only; the server enforces.
4. **`401`:** call `supabase.auth.refreshSession()` once, retry once, then return to login.
5. **`403 account_not_provisioned`:** "Your login works, but no GrainVision account is set up. Contact an administrator." Do not retry.
6. **`403 account_inactive`:** "This account has been deactivated." Sign out locally.
7. **`403 forbidden`:** generic access denied. Do not reveal whether the resource exists.
8. **`503 auth_keys_unavailable`:** a temporary service message with retry.
9. **Logout:** `supabase.auth.signOut()`. No FastAPI call.
10. **Admin user creation:** the form generates an `Idempotency-Key` UUID **once per form submission** and reuses it for retries. A `202` shows "pending" with the operation ID and allows "retry" with the same key.

### 9.2 Endpoints (OD-B01 M1 portion; **owner decision M1-D6**)

| Route | Status vs earlier proposal | Role | Request | Responses |
|---|---|---|---|---|
| `GET /v1/auth/me` | Unchanged (proposed in 7.3) | any active user | — | `200 {id, display_name, role, is_active}` |
| `GET /v1/users` | **New** | admin | `?after&limit&role&is_active` | `200 {items:[User], next}` |
| `GET /v1/users/{id}` | **New** | admin | — | `200 User`, `404` |
| `POST /v1/users` | Changed: idempotency, `202` pending, provisioning semantics | admin | Header `Idempotency-Key` (UUID, required). Body `{email, display_name, role}`, `extra = forbid` | `201 {user, operation_id}`; `200` replay; `202 {operation_id, state, retry_after_seconds}`; `409 idempotency_key_reuse` / `provisioning_in_progress` / `account_already_exists` / `auth_identity_exists_unlinked`; `422` |
| `PATCH /v1/users/{id}` | Changed: explicit fields and concurrency | admin | `{expected_version, display_name?, role?, is_active?}`, `extra = forbid` (no `auth_user_id`, no metadata) | `200 User`; `409 version_conflict` / `last_admin`; `404`; `422` |
| Login/logout routes | **Removed** from the OD-B01 Gate 1 list (Supabase Auth handles them) | — | — | — |

`User` = `{id, display_name, role, is_active, created_at, created_by_user_id, deactivated_at, version}`. No email (held by Supabase; shown to admins only during provisioning) and no `auth_user_id` in responses to the browser.

New error codes for the envelope: `account_inactive`, `provisioning_pending` (202 body `state`), `provisioning_in_progress`, `account_already_exists`, `auth_identity_exists_unlinked`, `version_conflict`, `last_admin`.

## 10. Configuration and secret handling (includes GV-A04)

Settings (all secrets typed `SecretStr`):

- Existing WG-1 placeholders become live: `GV_SUPABASE_URL`, `GV_SUPABASE_SECRET_KEY` (server only; used only by the `AuthAdmin` port), `GV_AUTH_ISSUER`, `GV_AUTH_JWKS_URL`, `GV_AUTH_AUDIENCE`, with the consistency checks in §7.
- `GV_DATABASE_URL` is the runtime login; `GV_DATABASE_MIGRATION_URL` is Alembic only.
- **New:** `GV_AUTH_ALLOWED_ALGORITHMS` (default `["ES256","RS256"]`, values restricted to that set).

Rules:

- Tests use a local issuer and are never configured with a real project URL.
- **Settings validation errors** are reported with field names and error types only. Raw input values from Pydantic `errors()` are never printed or serialized (GV-A04). Tests check startup stderr and any structured diagnostics with synthetic secrets.

## 11. M1 implementation acceptance criteria

M1 may be dispatched only after WG-1's corrections (GV-A01, GV-A02) are verified and the decisions in §12 are approved. Acceptance requires real command output in a development update:

1. `0001_identity` `upgrade` → `downgrade` → `upgrade` on SQLite (foreign keys on) and disposable PostgreSQL 17, on empty **and** populated databases. Only the expected tables, triggers, policies and grants exist (catalog comparison).
2. Every verification case in §3.6, connected as the **real** runtime login, plus SQLite trigger equivalents including `INSERT OR REPLACE`.
3. JWT test matrix in §7, with no network access.
4. Provisioning fault injection at every boundary in §5.4: lost provider response, Txn B failure, lost Txn B acknowledgement, compensation failure, same-key retry, different-body reuse, concurrent same-email requests, process restart (operation resumed from the database), provider outage. Each asserts the final state, provider identities, `users` rows, audit rows and **that no access is granted before completion**.
5. Lifecycle: deactivate (next request `403`), reactivate, last-admin guard under concurrent requests, immutable columns rejected, `PATCH` with stale `expected_version` → `409`.
6. Bootstrap: success; repeat refused; concurrent bootstraps → exactly one row; wrong email, unknown UID or banned identity refused; recovery CLI refuses while an active admin exists.
7. Audit: success rows in the same transaction (forced audit failure rolls back the mutation); denial rows written separately (forced failure leaves the response unchanged); no email, token or secret in any audit row or log (synthetic-secret scan).
8. Route inventory: every identity route has declared roles; evaluator and non-admin `403` on admin routes.
9. CI green on both engines at the exact commit; no hosted Supabase connection anywhere in CI.

## 12. Decisions the owner must make before M1 dispatch

Plain-English cards for these decisions are presented in the final report of this correction cycle and recorded in [`015`](015-foundational-audit-reconciliation.md) §5. Summary:

| ID | Question | Recommendation |
|---|---|---|
| M1-D1 | Approve the corrected M1 table design (`users` revised, `audit_events` rules)? | Approve |
| M1-D2 | PD-04 for M1: database-enforced append-only audit and column-limited `users`? | Approve option (a) as in §8 |
| M1-D3 | Restricted runtime login, `gv_runtime`/`gv_api` split, explicit RLS policies, dedicated `gv` schema? | Approve |
| M1-D4 | Add `account_provisioning` (M1 → 3 tables; Gate 1 → 20; overall 30)? | Approve |
| M1-D5 | Server-side account creation via Supabase Auth admin API (vs link-only, §5.6)? | Approve server-side creation |
| M1-D6 | Accept the five identity routes in §9.2 as the M1 part of OD-B01? | Approve |
| M1-D7 | Split WG-4 into WG-4a (human identity, M1) and WG-4b (devices, M4 with OD-17)? | Approve |
| M1-D8 | Bootstrap and break-glass procedure in §6.4? | Approve |
| M1-D9 | M1 scope is local-only; hosted initialization is a later, separate authorization? | Approve |

Nothing in M2–M6 or the research stage needs to be decided for M1.
