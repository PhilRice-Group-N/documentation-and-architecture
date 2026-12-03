# 022 — M1 Identity Design Reconciliation and Decision Packet (BE-M1-01)

> **Status: PROPOSED — design version `m1-identity/0.2.0-proposed`.** Author: Claude (Planner). Self-checked by the planner only. **Not independently reviewed, not owner-approved, not implementation-authorized.** It does not close any finding, decide any `M1-D*` item, freeze any route or authorize issues [#4](https://github.com/PhilRice-Group-N/api-server/issues/4), [#5](https://github.com/PhilRice-Group-N/api-server/issues/5), [#6](https://github.com/PhilRice-Group-N/api-server/issues/6) or [#7](https://github.com/PhilRice-Group-N/api-server/issues/7). M1 is **NOT authorized**. Hosted Supabase is **NOT authorized**. Gate 0 and Gate 1 are **NOT passed**.

| Field | Value |
|---|---|
| Backend issue | [`PhilRice-Group-N/api-server#2`](https://github.com/PhilRice-Group-N/api-server/issues/2) — BE-M1-01 (GV-ARCH-03, GV-API-01; DO-3.1 / BE-OBJ-01) |
| Requirements baseline (reviewed) | `project-blueprint` `main` `4cc303d8baee68ce56d3505f91c78cf3b560929d` |
| Documentation base (reviewed) | `documentation-and-architecture` `main` `4b89e0840cc814f2bf482467bf075bf16ecadbd6` |
| Recovered design | [`016`](016-corrected-m1-implementation-readiness.md), byte-identical to `docs/foundational-audit-reconciliation` @ `f588089c595004cca6b171b81f24f8ea6c51f6d8` (open PR [#2](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/2), `mergeable: CONFLICTING`, not merged by this work) |
| Backend reference (reviewed) | `api-server` `main` `a79432e7a680da297793b37fd967c46793bbfd98` (WG-1/M0; no identity code) |
| Audit inputs | Codex [`014`](014-supabase-and-m1-readiness-audit.md) GV-C01–C06; register [`015`](015-foundational-audit-reconciliation.md); WG-1 closures [`019`](019-wg1-independently-verified-closures.md); owner records [`011`](011-platform-and-wg1-approval-record.md), [`020`](020-wg1-final-human-approval-record.md), [`021`](021-wg1-local-postgres-fallback-clarification.md) |
| External facts | Supabase docs re-read 2026-12-03 (JWTs, JWT fields, signing keys, `admin.createUser`, `admin.listUsers`, sign-out, connecting, SSL enforcement). Items the docs do not state are marked *unverified* |
| Provisional contract | [`../../shared/contracts/m1-identity/`](../../shared/contracts/m1-identity/README.md) (fixtures `0.2.0-proposed`) |

## 0. How to read this document

`016` is the recovered M1 design and is kept **verbatim** as history. This document (`022`) is the reconciliation layer on top of it:

- Where `022` is silent, `016` is the current proposal.
- Where `022` amends `016`, the amendment is listed in §3 (implementation reality) or §4 (contradiction register) with its reason. `022` is then the current proposal.
- The consolidated specifications (`../architecture/`, `../database/`) are updated to match `022` and say so in a status banner.
- Nothing here is approved. The owner decides through §13.

## 1. Authority of sources

| Class | Sources | Treatment |
|---|---|---|
| **Approved requirements** | Blueprint `4cc303d` (GV-ARCH-03, GV-API-01, DO-3.1, DO-3.2, BE-OBJ-01; contracts §2; backend guide §2 "Authentication, Scopes & Server-Enforced Blinding" and error responses). Owner decisions SB-01–04, SB-07, SB-08, PD-01, PD-05, PD-06, OD-B07 (`011`); WG-1 approval (`020`); fallback clarification (`021`) | Binding. Not changed here |
| **Implemented functionality** | `api-server` `a79432e`: app factory, settings, error envelope, request-ID middleware, CORS, SQLAlchemy engine/UoW, Alembic `0000_baseline`, `/v1/health`, layering tests | The design must fit it (§3) |
| **Proposed designs** | `016`; consolidated specs in `../architecture/` and `../database/`; `010` §5 | Proposed. `022` reconciles them |
| **Historical records** | Plans `001`–`009`, `010` where superseded, Codex reports `012`–`014`, `017`–`019` | Never rewritten |

**Authoritative identity requirements from the blueprint** (the only binding ones):

1. Every route declares allowed roles; role/assignment denials return `403` with zero disclosure (backend guide §2; QA-API-08).
2. Structured, deterministic errors (`400/422`, `401/403`, `404`, `409`, `503`) without leaking paths or secrets (backend guide §2).
3. Strict CORS (GV-API-01 P0 row).
4. OpenAPI `/v1` is frozen and owned by `api-server` (GV-ARCH-03, BE-OBJ-01).
5. The blueprint does **not** specify human login. SB-02 (approved) fixes it: Supabase Auth for people, FastAPI-owned roles, bearer tokens. Everything in §5–§12 below is therefore *proposed* detail under SB-02/SB-04/SB-08.

## 2. Recovered M1 work

| Item | State verified 2026-12-03 |
|---|---|
| PR #2 | Open, not draft, `CONFLICTING` / `DIRTY` against `main` `4b89e08`. Head `f588089`. Its Codex reports `012`–`014`, `017`–`019` and register `015` already reached `main` through PR #6 |
| `016` | Present only on the PR #2 branch. Recovered here verbatim (no edits) so the design has a stable in-tree reference. If PR #2 is later merged, the identical file does not conflict |
| PR #2 spec edits (README, api-design, auth, configuration, supabase-integration, testing-strategy, database README, data dictionary, migration strategy, security) | **Not on `main`.** `main` still contains the uncorrected text (`gv_app NOLOGIN`, "RLS with no policies", delete-on-failure provisioning, `sslmode=require`, rejected tokens audited). This branch re-applies the intent of those edits against current `main` and adds the `022` amendments. PR #2 is left untouched for the owner to close or rebase |
| Recovered substance kept | `016` §§2–12: table design, principal split, permission matrix, durable provisioning state machine, fault table, lifecycle, bootstrap, JWT contract, PD-04 M1 portion, routes, acceptance list, decision list M1-D1–D9 |

## 3. Implementation reality at `a79432e` (amendments to `016`)

Each row is something `016` assumed that the merged WG-1 code does not do, or a gap found while mapping `016` onto the code.

| ID | Finding in code | Consequence for M1 | Amendment | Owner issue |
|---|---|---|---|---|
| **R-01** | `app/db/migrations.py` `include_object` returns `False` for any schema other than `public` | With `016`'s dedicated schema `gv`, Alembic autogenerate and drift checks would silently ignore every GrainVision table | `include_object` accepts schema `None`, `public` and `gv`, and still rejects every name in `IGNORED_SCHEMAS`. `env.py` sets `target_metadata` and, on SQLite, `schema_translate_map={"gv": None}`. `alembic_version` stays in `public` | #4 |
| **R-02** | `app/main.py` copies a client `X-Request-ID` into `request.state.request_id` and echoes it | Clients could choose the correlation ID stored in `audit_events` (014 GV-C04 "trusted client/request identifiers") | Server always generates `request_id = "req_" + uuid4().hex` (36 chars). A client value matching `^[A-Za-z0-9._-]{1,64}$` is logged as `client_request_id` only, never stored in the database and never echoed. Response header `X-Request-ID` = envelope `request_id` = `audit_events.request_id` | #5 |
| **R-03** | `CORSMiddleware` has no `expose_headers`, `max_age` default, methods include `PUT`/`DELETE` | Browser code cannot read `X-Request-ID`/`Retry-After`/`Location` | Add `expose_headers=["X-Request-ID","Retry-After","Location"]`, `max_age=600`. Browser-relevant methods for M1: `GET, POST, PATCH`. `allow_credentials=False` stays (bearer, no cookies). Wildcard stays forbidden in `prod` | #5 |
| **R-04** | `RequestValidationError` handler returns `exc.errors()` verbatim (includes `input`, `ctx`, `url`) | An invalid `POST /v1/users` would echo the submitted email/UID in `422` | Items are exactly `{type, loc, msg}`; `input`, `ctx`, `url` removed; custom validator messages never interpolate input. **Aligned with the issue #3 plan** (BE-M1-02), which owns `app/errors.py` validation handling | #3 |
| **R-05** | Ruff `TID251` and `tests/test_layering.py` ban `jwt` and `supabase` everywhere | `016` §4 assumed "the pinned SDK" for Auth admin | `supabase` stays banned. The Auth admin adapter calls the Supabase Auth admin REST interface with `httpx` from `app/integrations/`. `jwt` (PyJWT) is allowed **only** under `app/security/` (Ruff per-file-ignore plus layering-test allowlist). REST paths are *unverified* against the pinned Auth version and are confirmed at implementation | #5 (ban change), #6 (adapter) |
| **R-06** | Runtime `requirements.in` lacks `httpx`, `pyjwt[crypto]` | Lockfile conflicts if two branches edit it | Issue #5 is the **sole** owner of `requirements.in`/`requirements.lock` changes for M1 and adds both packages; #6 rebases on it | #5 |
| **R-07** | Layering test has no rules for `app/security/` and `app/integrations/` | Verifier or adapter could reach the database directly | New rules: `security` → may import `schemas`, `services`, `errors`, `integrations`, `jwt`; never `sqlalchemy`, `app.db`, `app.repositories`, `app.models`. `integrations` → may import `httpx`; never `fastapi`, `starlette`, `app.routers`, `app.services`, `app.db`, `app.repositories`, `app.models` | #5 |
| **R-08** | `GV_ENV ∈ {dev, test, prod}`; `016` §3.4 says "refuses in `shared` environments" | No such environment | In `prod`: refuse to start if `GV_DATABASE_MIGRATION_URL` is set in the application process, or if the runtime URL's user is `postgres`, `supabase_admin` or starts with `postgres.` (Alembic runs as a separate process with its own environment) | **Pending TP-5.** Not part of #3 (a new runtime policy, not a diagnostics fix). If approved, dispatched separately, proposed under #5 |
| **R-09** | Health reads `alembic_version` through `MigrationContext` | `016` §3.3 grants `SELECT` on `public.alembic_version` but not `USAGE ON SCHEMA public` | Explicit `GRANT USAGE ON SCHEMA public TO gv_runtime` (no `CREATE`). Catalog test asserts it | #4 |
| **R-10** | SQLite engine already issues `BEGIN IMMEDIATE` on every transaction and sets `recursive_triggers=ON` | Matches `016` serialization and `INSERT OR REPLACE` protection | No change; tests must still prove it for `users` and `audit_events` | #4 |

## 4. Contradiction register (every conflicting passage has a disposition)

| # | Passage(s) | Conflict | Disposition |
|---|---|---|---|
| X-01 | `database/security-and-asset-storage.md` "RLS on … with **no policies**"; `migration-strategy.md` M1 row `gv_app NOLOGIN`; auth spec §10 "role `gv_app`"; `supabase-integration.md` §7.1, §10 step 4, §11 step 11 | Runtime would be denied by RLS; a password does not enable `LOGIN` (GV-C01) | Superseded by §6: `gv_runtime` (NOLOGIN group, policies) + `gv_api` (LOGIN member). Text replaced in all five places |
| X-02 | Auth spec §6.1b "if the database insert fails, the Supabase user is deleted again" | Compensation after ambiguity can delete a linked identity (GV-C02) | Withdrawn. §8 governs (Package L or P) |
| X-03 | Auth spec §6.1b "bootstrap refuses if an admin already exists"; `016` §6.4 "refuses if a `bootstrap_slot` row exists" | Two different rules | `016` rule kept (one-time, ever). §9.3 |
| X-04 | `016` §6.4 `recover_admin.py` "Refuses if any active admin exists" vs. "for when no active admin can sign in" | **Deadlock:** a locally active admin whose provider identity is banned/deleted still counts as active, so recovery is refused while nobody can sign in | §9.4: refuses only if an active admin exists **whose provider identity verifies as usable**; may deactivate stranded admin rows in the same transaction |
| X-05 | `016` §6.4: recovery inserts a new admin with `created_by_user_id` = the bootstrap row | Records an action the bootstrap admin never took | §7.1: new column `creation_source ∈ {bootstrap, admin, recovery}`; system-created rows have `created_by_user_id = NULL` and an audit row with the authorization reference |
| X-06 | Auth spec §6.1a step 3 "no **fresh** cache → `503`"; `016` §7 "cached keys usable ≤ 30 min past TTL" | Fresh-only vs bounded-stale | §10: one rule. Stale keys are usable only when a refresh **fails**, for at most `GV_AUTH_JWKS_STALE_GRACE_SECONDS` (default 1800, allowed 0–1800; `0` = fresh-only). A successful refresh replaces the key set at once. Owner acknowledges via TP-1 |
| X-07 | Auth spec §10 "records rejected tokens … in `audit_events`"; `016` §2.2 "logs only" | Unauthenticated callers could write rows | `016` kept: invalid/expired/malformed tokens → structured log only. Valid-token denials → `audit_events` |
| X-08 | `api-design.md` §7.4 example `Cookie: gv_session=<…>` | SB-02 and auth spec §6.1: bearer, no cookies | Example replaced with `Authorization: Bearer <synthetic-access-token>`; a note records the supersession |
| X-09 | OD-B01 card (`008`) Gate 1 additions "auth login/logout/me" | Login/logout are Supabase Auth (SB-02) | `login`/`logout` dropped from the OD-B01 M1 portion; `GET /v1/auth/me` kept. Decided by M1-D6 |
| X-10 | `016` §9.2 `Idempotency-Key` **header** for `POST /v1/users`; `api-design.md` §7.1 "`POST /v1/runs` and `POST /v1/edge/sync` require `idempotency_key`" (body); OD-13 | Two idempotency conventions in one API | Body field `idempotency_key` (UUID) for Package P, matching `/v1` convention and OD-13 `409`. No extra CORS request header. Package L needs no key (§8.2). Recorded as TP-3 |
| X-11 | `016` §9.2 `201 {user, operation_id}` (P) vs. a plain `User` | Shape would differ by package | One DTO `UserCreated {user, operation_id}` for both; `operation_id` is `null` in Package L |
| X-12 | `016` §3.4 "refuses in `shared` environments" | No such `GV_ENV` value | R-08 |
| X-13 | `016` §4 "pinned SDK version" | `supabase` package banned (R-05) | REST via `httpx` |
| X-14 | `016` §2.1 `deactivated_by_user_id` "NULL when a system procedure deactivated the row" + `CHECK (NOT is_active OR deactivated_by_user_id IS NULL)` | Fine, but no way to tell system from admin deactivation except audit | Kept; audit row is the source (`actor_type = system`) |
| X-15 | Data dictionary §7.K `action` examples `user.login_failed`, `role.changed`, `evaluator.access_denied` | Login failures are Supabase's; names differ from `016` allowlist | Replaced by the M1 allowlist (§7.2). Later milestones extend it; `evaluator.access_denied` becomes `authz.forbidden` with `detail.route_template` |
| X-16 | `migration-strategy.md` / database README "Gate 1 = 19" | Depends on M1-D4 | "M1 = 2 tables (Package L) or 3 (Package P); Gate 1 = 19 or 20; Gate 3A = 10; overall 29 or 30" everywhere |
| X-17 | `api-design.md` §11 `403 account_not_provisioned` "(valid Supabase token, no **active** `users` row)" | Overlaps `account_inactive` | `account_not_provisioned` = no row; `account_inactive` = row with `is_active = false` |
| X-18 | `supabase-integration.md` §7.1 `sslmode=require` | Does not verify the server (Supabase docs) | `verify-full` + root certificate (GV-C06) |
| X-19 | `configuration-and-environments.md` "secret values … never appear in logs, error messages" | Overclaims (GV-A04) | Scoped to tested paths (as in PR #2) |
| X-20 | Blueprint contracts §4.3 `409` body is flat (`error`, `idempotency_key`, …); `api-design.md` §11 envelope nests in `details` | Out of M1 scope | Not changed. Proposed blueprint revision BP-R4 (§15) |

## 5. GV-C01 – GV-C06 dispositions

"Drafted" means a correction is written. Closure requires independent review of this PR, then owner approval. **No finding is closed by this document.**

| Finding | Original problem (014) | Correction in `016` | Remaining weakness found now | Corrected design (`022`) | Acceptance evidence required | Open human decision | Status |
|---|---|---|---|---|---|---|---|
| **GV-C01** BLOCKER | Runtime denied by no-policy RLS; `gv_app NOLOGIN` + password cannot log in | §3 split `gv_runtime`/`gv_api`, per-operation policies, column grants, catalog tests | R-01 Alembic filter; R-09 `public` USAGE; per-object revoke against platform default privileges; local cluster-role cleanup undefined; concurrent role creation race | §6 matrix (final), §6.4 upgrade/downgrade, §6.5 local provisioning and test cleanup | `016` §3.6 cases + §6.6 additions, run as the real login on disposable PG17 | M1-D3, TP-4 | Correction drafted |
| **GV-C02** BLOCKER | No durable recovery across Auth and DB | §5 durable `account_provisioning` state machine | Relies on unverified `app_metadata` support and email scan without filter; heavy for current scale | §8: two coherent packages. **L** (link-only, single-system, no new table) and **P** (`016` §5 amended). Owner chooses | Package-specific fault matrix (§8.4) | **M1-D4, M1-D5, M1-D6 (joint)** | Correction drafted; awaiting decision |
| **GV-C03** MAJOR | Lifecycle, drift, bootstrap, last-admin undefined | §6 | X-04 deadlock; X-05 false attribution; drift of a locally active admin | §9 | §14 lifecycle and recovery tests | M1-D8 | Correction drafted |
| **GV-C04** MAJOR | No M1 mutation contract, replay, failure-audit semantics | §§2.2, 9 | R-02 client request IDs; R-03 CORS; R-04 `422` echo; X-08 cookie example; X-10/X-11 shape | §11 contract + fixture set `0.2.0-proposed` | FE and QA fixture review (§11.9); contract tests at #7 | M1-D6 | Correction drafted; **FE/QA agreement not obtained** |
| **GV-C05** MAJOR | Claims, `kid`, cache, revocation underspecified | §7 | X-06 cache contradiction; required-claim list vs. Supabase "always present" list | §10 | `016` §7 test matrix + stale-grace cases | TP-1, TP-2 | Correction drafted |
| **GV-C06** MINOR (part 1) | Mixed M0/M1 roles, `sslmode=require`, no exact dispatch baseline | §3.4, §11 | Dispatch baseline not pinned to current revisions | §12: exact-revision dispatch candidate; hosted path separated | Owner dispatch record naming exact SHAs | M1-D9 | Correction drafted |
| GV-C06 part 2 | Hosted evidence | — | — | Unchanged: later, separate written authorization (`014` items 1–4) | Sanitized hosted evidence | Hosted authorization | Open (not M1) |

**Diagnostics (issue #3 / GV-A04).** Issue [#3](https://github.com/PhilRice-Group-N/api-server/issues/3) (BE-M1-02) has an open implementation PR ([api-server PR #27](https://github.com/PhilRice-Group-N/api-server/pull/27), head `b732e42cb159abd1dbd853002fc46d68a9692c25` at review). The proposed R-04 shape matches that patch. The engine-URL caveat remains open on the referenced backend main revision. See the [OpenAPI notes](../../shared/contracts/m1-identity/openapi-compatibility-notes.md#2-shared-errorenvelope-and-safe-validationerroritem) for the outstanding diagnostic review.

## 6. Database principals, privileges and RLS (GV-C01, final proposal)

### 6.1 Principals

| Principal | Kind | Created by | Used by | Attributes |
|---|---|---|---|---|
| Migration owner | Existing login | Platform (`postgres` on Supabase; Compose superuser `gv_dev` locally; the disposable-DB owner in tests) | Alembic only | Owns schema `gv`, every `gv` object and `public.alembic_version` |
| `gv_runtime` | `NOLOGIN` group role | `0001_identity`, if absent (§6.4) | Grant holder; named in every policy | `NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS` |
| `gv_api` (hosted/dev) / `gv_api_test_<run>` (tests) | `LOGIN`, member of `gv_runtime` | Provisioning step, **not** Alembic (§6.5) | FastAPI and identity CLIs | `INHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS`, `CONNECTION LIMIT 20`. Owns nothing. No direct grants |
| `anon`, `authenticated`, `service_role`, `PUBLIC` | Platform | Supabase / PostgreSQL | Browser, Data API, secret key | No privilege on schema `gv` or any `gv` object. No policy names them |

### 6.2 Permission matrix (PostgreSQL)

✔ granted · — not granted.

| Object | Privilege | Owner | `gv_runtime` | `PUBLIC`/`anon`/`authenticated`/`service_role` |
|---|---|---|---|---|
| Database | `CONNECT` | ✔ | ✔ explicit | platform default, unchanged |
| Database | `CREATE`, `TEMP` | ✔ | — (`TEMP` via platform `PUBLIC` default only; not relied on) | — |
| Schema `public` | `USAGE` | ✔ | ✔ explicit (R-09) | platform default, unchanged |
| Schema `public` | `CREATE` | ✔ | — | — |
| `public.alembic_version` | `SELECT` | ✔ | ✔ | `REVOKE ALL` |
| `public.alembic_version` | `INSERT/UPDATE/DELETE/TRUNCATE` | ✔ | — | — |
| Schema `gv` | `USAGE` | ✔ | ✔ | `REVOKE ALL` |
| Schema `gv` | `CREATE` | ✔ | — | — |
| `gv.users` | `SELECT`, `INSERT` | ✔ | ✔ policies `users_rt_select USING (true)`, `users_rt_insert WITH CHECK (true)` | `REVOKE ALL` |
| `gv.users` | `UPDATE` | ✔ | ✔ **columns** `display_name, role, is_active, updated_at, deactivated_at, deactivated_by_user_id, version` only; policy `users_rt_update USING (true) WITH CHECK (true)` | `REVOKE ALL` |
| `gv.users` | `DELETE, TRUNCATE, REFERENCES, TRIGGER` | ✔ (blocked by trigger) | — | — |
| `gv.audit_events` | `SELECT`, `INSERT` | ✔ | ✔ policies `audit_rt_select`, `audit_rt_insert` | `REVOKE ALL` |
| `gv.audit_events` | `UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER` | ✔ (blocked by triggers) | — (no grant, no policy) | — |
| `gv.account_provisioning` *(Package P only)* | `SELECT`, `INSERT` | ✔ | ✔ policies `prov_rt_select`, `prov_rt_insert` | `REVOKE ALL` |
| `gv.account_provisioning` *(P)* | `UPDATE` | ✔ | ✔ **columns** `state, auth_user_id, user_id, attempt_count, last_error_class, updated_at, completed_at, version`; policy `prov_rt_update` | `REVOKE ALL` |
| `gv.account_provisioning` *(P)* | `DELETE, TRUNCATE` | ✔ (trigger) | — | — |
| Sequences | any | — | None exist (application UUIDs, PD-05). A future sequence needs `USAGE, SELECT` in the revision that creates it | — |
| Trigger functions `gv.*` | `EXECUTE` | ✔ | Not needed (triggers run regardless). `REVOKE EXECUTE … FROM PUBLIC` | — |

RLS is `ENABLE`d (not `FORCE`d) on every `gv` table. The runtime is never an owner, so RLS always applies to it. Policies are permissive `USING (true)` for `gv_runtime`: per-user authorization stays in FastAPI (SB-02). RLS here gives default-deny for every other role, makes a table added without a policy unreachable even for the runtime, and keeps operation-specific denial (no `UPDATE` policy on `audit_events`).

**Platform default privileges.** Supabase may hold default privileges that grant new objects to `anon`/`authenticated`/`service_role` (*unverified which apply to the migration owner*). Two independent controls: (1) the `gv` schema itself grants them nothing, and (2) every revision runs an explicit `REVOKE ALL` on each new `gv` object for those roles **after** creating it, through one helper `revoke_platform_roles(op, qualified_name)` in `alembic/helpers.py`. The catalog test checks effective ACLs with `aclexplode`, plus `pg_default_acl` for schema `gv`.

**Browser and anonymous access.** No path: Data API disabled (SB-04), `gv` never exposed, no grants, no policies. Effective authorization boundary: FastAPI route roles (§11) → service rules → `gv_runtime` grants/RLS → triggers.

### 6.3 SQLite equivalents

No roles. Same triggers as PostgreSQL (`BEFORE UPDATE`/`BEFORE DELETE` raising `ABORT`), column-immutability triggers, `INSERT OR REPLACE` blocked through `recursive_triggers=ON` (already set by WG-1), file permissions.

### 6.4 Upgrade and downgrade

**Upgrade `0001_identity` (PostgreSQL):**

1. `SELECT pg_advisory_xact_lock(hashtext('grainvision:gv_runtime'))` (serializes concurrent test sessions on one cluster).
2. Create `gv_runtime` if absent. If present, verify attributes match §6.1, else fail.
3. `CREATE SCHEMA gv`; tables, checks, indexes; trigger functions and triggers; `REVOKE EXECUTE` on functions.
4. Grants of §6.2, `revoke_platform_roles` on each object; revokes on `anon`/`authenticated`/`service_role` only when those roles exist.
5. `ENABLE ROW LEVEL SECURITY`; create policies.
6. `GRANT CONNECT ON DATABASE <current_database()>`, `GRANT USAGE ON SCHEMA public`, `GRANT SELECT ON public.alembic_version`, `REVOKE ALL ON public.alembic_version FROM PUBLIC (+ platform roles if present)`.

**Downgrade:** drop policies, tables, functions and schema `gv`; revoke `gv_runtime`'s database, `public` and `alembic_version` privileges. It **does not drop `gv_runtime`** (cluster-wide; other databases on the same cluster may use it). Test asserts the database holds `alembic_version` only and that `gv_runtime` has no privileges left in it.

### 6.5 Login provisioning and local role lifecycle

- `scripts/provision_db_login.py --role <name> --database-url-env GV_DATABASE_MIGRATION_URL` creates or rotates a `LOGIN … IN ROLE gv_runtime` role. Password from an interactive prompt or a file descriptor, never argv, env echo or logs. Refuses non-loopback hosts unless `--hosted --authorization-ref <ref>` is given (hosted use still needs separate written authorization).
- **Tests:** the PostgreSQL fixture creates `gv_api_test_<run-token>` with a random password, drops it at teardown, and drops `gv_runtime` **only if this run created it** and `pg_shdepend` shows no remaining dependants (TP-4). This keeps GV-A01's rule: teardown affects only what the run created.
- **Configuration:** `GV_DATABASE_URL` = runtime login (hosted: `gv_api.<project-ref>` on the session pooler, port 5432). `GV_DATABASE_MIGRATION_URL` is used by Alembic only (R-08). Hosted TLS: `sslmode=verify-full` + `sslrootcert` (GV-C06).

### 6.6 Verification additions to `016` §3.6

Positive as the runtime login: health check reads the Alembic head. Negative: `CREATE` in `public` and `gv`; `SET ROLE` to the owner; `ALTER TABLE … DISABLE TRIGGER`; any write to `alembic_version`; `UPDATE users SET creation_source = …`. Catalog: `gv_runtime` and the login own nothing, `rolbypassrls = false`, `has_schema_privilege('gv_api_test_…','public','CREATE') = false`, no `pg_default_acl` grant in schema `gv` to platform roles, exact policy list. Concurrency: two migrations against two disposable databases on one cluster both succeed (advisory lock).

## 7. Proposed M1 schema

Rules common to every M1 table:

- **Location:** PostgreSQL schema `gv` (M1-D3); SQLite main database via `schema_translate_map`.
- **Keys:** `Uuid` primary keys generated in the application with `uuid.uuid4()` (PD-05). No database default for IDs. No sequences.
- **Time:** `UtcDateTime` type: `timestamptz` on PostgreSQL; fixed-width `YYYY-MM-DDTHH:MM:SS.ffffff+00:00` text on SQLite. Naive datetimes rejected on write. Values come from one application clock function `utc_now()`; no database `now()` defaults, so both engines store identical values.
- **API serialization:** RFC 3339 UTC with `Z`, e.g. `2026-12-03T08:15:30.123456Z`. Clients must accept 0–6 fractional digits.
- **Deletion:** none. `DELETE` and `TRUNCATE` are refused by triggers and absent from runtime grants.

### 7.1 `users` — authorization and provenance anchor (M1-D1)

| Column | Type | Null | Default | Constraints / notes |
|---|---|---|---|---|
| `id` | Uuid | No | app `uuid4` | PK. Referenced by evidence tables; never the Supabase UID |
| `auth_user_id` | Uuid | No | — | UK `uq_users_auth_user_id`. Supabase `sub`. Immutable. No FK to `auth.users` |
| `display_name` | Text | No | — | `CHECK (length(display_name) BETWEEN 1 AND 120 AND display_name = trim(display_name))` |
| `role` | Text | No | — | `CHECK (role IN ('admin','researcher','operator','evaluator'))` |
| `is_active` | Boolean | No | `true` | `CHECK (is_active = (deactivated_at IS NULL))` |
| `creation_source` | Text | No | — | **New (X-05).** `CHECK (creation_source IN ('bootstrap','admin','recovery'))`. Immutable |
| `bootstrap_slot` | SmallInteger | Yes | — | UK. `CHECK (bootstrap_slot = 1)`. `CHECK ((bootstrap_slot IS NOT NULL) = (creation_source = 'bootstrap'))`. Immutable |
| `created_by_user_id` | Uuid | Yes | — | FK `users(id)` `ON DELETE RESTRICT`. `CHECK ((created_by_user_id IS NULL) = (creation_source IN ('bootstrap','recovery')))`. `CHECK (created_by_user_id IS NULL OR created_by_user_id <> id)`. Immutable |
| `created_at` | UtcDateTime | No | app | Immutable |
| `updated_at` | UtcDateTime | No | app | `CHECK (updated_at >= created_at)` |
| `deactivated_at` | UtcDateTime | Yes | — | Set on deactivation, cleared on reactivation |
| `deactivated_by_user_id` | Uuid | Yes | — | FK `users(id)` `ON DELETE RESTRICT`. `CHECK (is_active = false OR deactivated_by_user_id IS NULL)`. NULL for system deactivation (audit says which) |
| `version` | Integer | No | `1` | `CHECK (version >= 1)`. Incremented by exactly 1 on every update (trigger on both engines rejects any other change) |

- **Indexes:** UK `auth_user_id`; UK `bootstrap_slot`; `ix_users_role_active (role, is_active)` (last-admin count, list filter); `ix_users_created_at_id (created_at, id)` (cursor pagination).
- **Mutation:** runtime may change only `display_name`, `role`, `is_active`, `updated_at`, `deactivated_at`, `deactivated_by_user_id`, `version` (trigger + PostgreSQL column grant). Re-linking is not allowed: a new provider identity gets a new row.
- **Retention:** rows kept for ever (OD-10 decides any later pseudonymization; audit and evidence rows are not edited).
- **RLS:** §6.2. **Audit:** every insert/update has a same-transaction `audit_events` row (§7.2).
- **Personal data held:** `display_name` only. No email, password or token.

### 7.2 `audit_events` — append-only (M1-D1, M1-D2)

| Column | Type | Null | Default | Constraints / notes |
|---|---|---|---|---|
| `id` | Uuid | No | app `uuid4` | PK |
| `occurred_at` | UtcDateTime | No | app | |
| `actor_type` | Text | No | — | `CHECK (actor_type IN ('user','device','system'))` |
| `actor_id` | Uuid | Yes | — | `users.id` for `user`; NULL for `system`; NULL for a valid token without a row. `CHECK (actor_type <> 'system' OR actor_id IS NULL)`. No FK (polymorphic) |
| `action` | Text | No | — | `CHECK (length(action) BETWEEN 3 AND 64)`. Application allowlist below |
| `entity_type` | Text | Yes | — | `CHECK ((entity_type IS NULL) = (entity_id IS NULL))` |
| `entity_id` | Text | Yes | — | Text, because later entities include non-UUID keys (`kernel_id`) |
| `outcome` | Text | No | — | `CHECK (outcome IN ('success','denied','error'))` |
| `request_id` | Text | Yes | — | Server-generated `req_<32 hex>` (R-02); NULL for CLI events |
| `detail_json` | JSON (JSONB on PostgreSQL) | Yes | — | Per-action key allowlist, ≤ 4 KiB serialized (application check) |

- **Indexes:** `ix_audit_occurred_at (occurred_at)`; `ix_audit_entity (entity_type, entity_id)`; `ix_audit_actor (actor_type, actor_id)`.
- **M1 action allowlist:** `user.created`, `user.updated`, `user.role_changed`, `user.deactivated`, `user.reactivated`, `user.link_failed` (L), `user.provisioning_requested`, `user.provisioning_failed`, `user.provisioning_needs_attention`, `user.provisioning_abandoned`, `user.auth_identity_deleted` (P), `system.bootstrap_admin`, `system.admin_recovered`, `system.admin_deactivated_by_recovery`, `auth.account_not_provisioned`, `auth.account_inactive`, `authz.forbidden`.
- **Detail allowlist:** UUIDs, role names, state names, error *classes*, `version` numbers, `authorization_ref` (CLI), and for denials `auth_subject`, `method`, `route_template`. Never tokens, passwords, keys, emails, provider error text, request bodies or validation inputs.
- **Transactions:** success mutation + audit in one transaction (audit failure rolls back → `500`). Denials and provider/link failures: separate short transaction after the request transaction, best-effort (failure → `error` log + counter; response unchanged).
- **Protection (PD-04 M1 portion):** row triggers refuse `UPDATE`/`DELETE` (both engines); statement trigger refuses `TRUNCATE` (PostgreSQL); no grant or policy for those operations. Stated limit: a compromised runtime can still insert false rows.
- **Retention:** never deleted in M1; OD-10 governs any future purge via the owner-only maintenance exception (`016` §8).

### 7.3 `account_provisioning` — **only if M1-D4 = approve (Package P)**

As `016` §2.3, with these amendments:

- `idempotency_key` is a `Uuid` taken from the request **body** (X-10). UK `(requested_by_user_id, idempotency_key)`.
- `request_sha256` = SHA-256 of canonical JSON `{"display_name","email","role"}` (keys sorted, email trimmed and lower-cased, display name trimmed), excluding `idempotency_key`.
- `email_normalized` is personal data. Retention: OD-10; proposed default for owner review is to keep it while the row is open and for 30 days after a terminal state, then null it through an owner-run maintenance revision (needs a later decision; not M1).
- Partial UK `uq_prov_open_email (email_normalized) WHERE state IN ('requested','auth_created','needs_attention')` (supported by PostgreSQL and SQLite ≥ 3.8).
- Mutation: transition trigger (arrows of `016` §5.2), set-once `auth_user_id`/`user_id`, column-limited `UPDATE` grant, no `DELETE`.
- Not scientific evidence. Its audit trail is `audit_events`.

### 7.4 ERD (M1)

```mermaid
erDiagram
    USERS ||--o{ USERS : "created_by_user_id (admin-created rows)"
    USERS ||--o{ USERS : "deactivated_by_user_id"
    USERS ||--o{ ACCOUNT_PROVISIONING : "requested_by_user_id (Package P only)"
    USERS |o--o| ACCOUNT_PROVISIONING : "user_id set at completion (Package P only)"
    USERS {
        uuid id PK
        uuid auth_user_id UK "Supabase sub, immutable"
        text display_name
        text role "admin|researcher|operator|evaluator"
        bool is_active
        text creation_source "bootstrap|admin|recovery"
        smallint bootstrap_slot UK "1 or null"
        uuid created_by_user_id FK
        timestamptz created_at
        timestamptz updated_at
        timestamptz deactivated_at
        uuid deactivated_by_user_id FK
        int version
    }
    AUDIT_EVENTS {
        uuid id PK
        timestamptz occurred_at
        text actor_type "user|device|system"
        uuid actor_id "no FK (polymorphic)"
        text action
        text entity_type
        text entity_id
        text outcome "success|denied|error"
        text request_id "server-generated"
        json detail_json
    }
    ACCOUNT_PROVISIONING {
        uuid id PK "operation_id"
        uuid requested_by_user_id FK
        uuid idempotency_key
        text request_sha256
        text email_normalized
        text display_name
        text requested_role
        text state
        uuid auth_user_id
        uuid user_id FK
        int attempt_count
        text last_error_class
        timestamptz created_at
        timestamptz updated_at
        timestamptz completed_at
        int version
    }
```

**Text equivalent.** `users` references itself twice (creator, deactivator). `audit_events` has no foreign keys: it names its actor and entity by type and ID. `account_provisioning` exists only in Package P; it references the requesting admin and, once complete, the created user.

### 7.5 Table counts

| Scope | Package L (M1-D4 declined) | Package P (M1-D4 approved) |
|---|---|---|
| Domain M1 | **2** (`users`, `audit_events`) | **3** (+ `account_provisioning`) |
| Gate 1 (M1–M4) | **19** | **20** |
| Gate 3A (M5–M6) | **10** | **10** |
| Overall proposed | **29** | **30** |

Alembic `alembic_version` and PostgreSQL roles are outside these counts. M2–M6 tables stay **proposed** and unchanged by this document.

## 8. Account creation (GV-C02): two coherent packages

M1-D4 (table), M1-D5 (strategy) and M1-D6 (routes) must be decided **together**. Only two combinations are coherent:

| Package | M1-D5 | M1-D4 | `POST /v1/users` means | New table |
|---|---|---|---|---|
| **L — link-only** | Admin creates the person in the Supabase dashboard; GrainVision links | Decline | Link a verified, existing provider identity | None |
| **P — server-side provisioning** | GrainVision creates the provider identity through the Auth admin interface | Approve | Create provider identity + link, durably | `account_provisioning` |

Rejected combinations: server-side creation **without** a durable table (reopens GV-C02), link-only **with** the table (no purpose).

### 8.1 Common rules

- Access is granted **only** by an active `users` row with `auth_user_id = sub`. Nothing else (no provider metadata, no provisioning state) grants access.
- The provider identity is verified with `AuthAdminPort.get_user(uid)` using the server-only secret key: it exists, `email_confirmed = true`, not banned, not deleted, not anonymous.
- Public sign-up stays disabled in project settings. Role metadata on the provider is ignored.

### 8.2 Package L — link-only (narrower alternative from `016` §5.6, completed)

Request `POST /v1/users` `{auth_user_id, expected_email, display_name, role}` (`extra = forbid`). `expected_email` is compared, never stored.

1. Authenticate; require active `admin`.
2. `get_user(auth_user_id)` **outside** any database transaction. Provider error/timeout → `503 auth_provider_unavailable`, best-effort audit `user.link_failed` (`error_class = provider_unavailable`), nothing written. Verification failure → `422 identity_verification_failed` with `details.reason ∈ {not_found, email_mismatch, email_unconfirmed, banned, anonymous}` (admin-only route; reasons are not secret to an admin), best-effort audit.
3. One transaction: insert `users` (`creation_source = 'admin'`, `created_by_user_id = caller`) + audit `user.created`. Commit → `201 UserCreated {user, operation_id: null}` with `Location`.
4. **Unique violation on `auth_user_id`** (retry, lost acknowledgement or concurrent request): re-read the row. If `created_by_user_id = caller` and `display_name`, `role` equal the request → `200 UserCreated` (**replay**, same body as the original apart from current `version`/`updated_at`). Otherwise → `409 account_already_exists` with `details.user_id`.

| Case | Result | Never |
|---|---|---|
| Lost `201` acknowledgement, admin retries | `200` replay | Second row |
| Two admins link the same UID at once | One `201`; the other `409 account_already_exists` | Two rows |
| Provider outage | `503`, nothing written; retry later | Partial row |
| Provider identity deleted after verification, before insert | Row exists but no token can be issued; reconciler report shows drift | Automatic deletion |
| DB unavailable | `503 database_unavailable` | — |

Costs: the admin needs Supabase dashboard access to create identities and must copy the UID; invitations happen outside GrainVision. Benefits: no cross-system write, no compensation, no email stored, no dependency on unverified `app_metadata` support, 19-table Gate 1.

### 8.3 Package P — durable server-side provisioning (`016` §§4–5, amended)

`016` §5 applies with these amendments:

- Request `POST /v1/users` `{idempotency_key, email, display_name, role}`; key in the body (X-10).
- Responses: `201 UserCreated {user, operation_id}`; `200` replay of a completed operation (same body); `202 ProvisioningPending {operation_id, state, retry_after_seconds}` with header `Retry-After`, where `state ∈ {requested, auth_created}`; a replay of a still-pending operation returns `202` again; `409 idempotency_key_reuse` (same key, different body; OD-13); `409 provisioning_in_progress` (`details.operation_id`); `409 account_already_exists` (`details.user_id`); `409 auth_identity_exists_unlinked` (`details.operation_id`, state `needs_attention`); `422 provisioning_rejected` (provider definitively rejected the input, state `failed`); `503 database_unavailable` at Txn A.
- Provider correlation marker in `app_metadata.gv_provisioning_id`. *Unverified:* the `admin.createUser` reference does not document `app_metadata`. If the REST call does not accept it, the adapter sets it with an admin update immediately after creation; an identity without the marker is **never** adopted automatically (→ `needs_attention`).
- Email lookup is a paged `list_users` scan (Supabase documents only `page`/`perPage`, no email filter). Capped at 50 pages × 1000; exceeding the cap → `needs_attention` with `last_error_class = lookup_cap_exceeded`.
- Reconciler `scripts/reconcile_accounts.py` and fault matrix: `016` §§5.4–5.5 unchanged.

### 8.4 Fault-injection acceptance (by package)

- **L:** provider timeout/5xx; each `reason`; lost `201` then retry; concurrent same-UID links by same and different admins; forced audit-insert failure rolls back the link; forced denial-audit failure leaves the response unchanged; no access before commit.
- **P:** `016` §11.4 in full, plus marker-absent identity → `needs_attention`, lookup cap, `202` replay while pending.

## 9. Account lifecycle, bootstrap and recovery (GV-C03)

### 9.1 Activation, deactivation, reactivation

`016` §§6.1–6.2 apply. `PATCH /v1/users/{id}` `{expected_version, display_name?, role?, is_active?}`:

- `UPDATE … WHERE id = :id AND version = :expected_version` → zero rows and the row exists → `409 version_conflict` with `details {expected_version, current_version}`; missing → `404 not_found`.
- Deactivation sets `deactivated_at`, `deactivated_by_user_id = caller`; reactivation clears both. Audit `user.deactivated` / `user.reactivated` / `user.role_changed` / `user.updated` in the same transaction.
- An empty patch (no changed field) → `422 validation_error`.
- Effective on the next request (per-request lookup). Already-issued access tokens stay cryptographically valid until `exp`, but every API call is refused with `403 account_inactive`.

### 9.2 Last-admin invariant and concurrency

Invariant: **at least one row with `role = 'admin' AND is_active` exists after every committed change**, once bootstrap has run.

- Any change that removes admin power from a row (role change away from admin, or deactivation of an admin, including self) first locks all active admin rows (`SELECT id FROM gv.users WHERE role='admin' AND is_active ORDER BY id FOR UPDATE`; SQLite: the transaction is already `BEGIN IMMEDIATE`) and refuses with `409 last_admin` if it would leave zero.
- Concurrent removals of two different admins serialize on those locks; the second sees one remaining admin and is refused. Required verification uses two real connections on each engine.
- The invariant is local. It cannot know whether that admin can still sign in; §9.4 handles the case where nobody can.

### 9.3 Bootstrap

`016` §6.4 steps 1–5, with `creation_source = 'bootstrap'`, `bootstrap_slot = 1`. Refused for ever once any `bootstrap_slot = 1` row exists. Authorized by the owner in writing (approval-record entry naming the person and UID). Concurrent bootstraps: PostgreSQL advisory lock + UK on `bootstrap_slot`; exactly one row.

### 9.4 Break-glass recovery (corrects X-04, X-05)

`scripts/recover_admin.py --authorization-ref <ref> (--promote <users.id> | --reactivate <users.id> | --link-new --auth-user-id <uid> --expected-email <email> --display-name <name>) [--deactivate-stranded]`

1. Loads configuration and checks the Supabase URL/issuer binding (`016` §6.4 step 1).
2. Lists active admins. For each, calls `get_user`. An admin is **usable** if the provider identity exists, is confirmed, not banned, not deleted.
3. **Refuses** if any usable active admin exists (they must act through the API). Provider unreachable → refuses (cannot prove the condition).
4. Verifies the target identity with `get_user` (as bootstrap step 2).
5. One transaction (advisory lock on PostgreSQL; `BEGIN IMMEDIATE` on SQLite): re-checks that no active admin row changed since step 2 (compares the set of IDs and versions), then promotes, reactivates, or inserts a new admin row with `creation_source = 'recovery'`, `created_by_user_id = NULL`. With `--deactivate-stranded`, stranded admin rows are deactivated (`deactivated_by_user_id = NULL`). Audit `system.admin_recovered` (and `system.admin_deactivated_by_recovery` per stranded row) with the authorization reference and reason class.
6. Interactive confirmation; exit codes distinguish refused, verification failed, provider unavailable and success.

Limit stated honestly: anyone with the server's secrets can run it; the controls are owner authorization and a permanent audit row.

### 9.5 Provider drift

| Drift | Effect | Detection | Policy |
|---|---|---|---|
| Provider identity deleted/banned, local row active | No new tokens; existing access token works until `exp` (≤ 1 h default; *access-token lifetime is a project setting, not stated in the docs read*) | `reconcile_accounts.py --report` (both packages; read-only by default) | Local deactivation first, then provider change |
| Provider identity exists, no local row | Valid token → `403 account_not_provisioned` (audited) | Report | Link (L) or provision (P), or delete in the dashboard |
| Locally active admin cannot sign in | That admin is locked out | Report; other admins | Other admin acts; if none can, §9.4 |
| Signing key revoked | Tokens signed by it rejected after cache expiry (§10) | — | §10 latency |
| Sign-out | Refresh tokens destroyed; access tokens valid until `exp` (Supabase docs) | — | Per-request role/active check limits impact |

## 10. JWT verification (GV-C05, final proposal)

`016` §7 applies, with these amendments:

| Item | Rule |
|---|---|
| Required claims | `iss`, `aud`, `exp`, `iat`, `sub`, `role`, `session_id`, `is_anonymous` must be present (Supabase documents these among the claims "always present"; `aal`, `email`, `phone` are present but not required or used) |
| Algorithms | `GV_AUTH_ALLOWED_ALGORITHMS` ⊆ {`ES256`, `RS256`}, default both. Supabase recommends ES256; EdDSA is "coming soon" and needs a reviewed change |
| Leeway | 30 s on `exp`, `nbf`, `iat` (TP-2) |
| JWKS freshness | Fresh TTL 600 s. Supabase's edge caches the JWKS for 10 min and recommends waiting ≥ 20 min after key changes |
| Unknown `kid` | One single-flight refetch, at most once per 60 s; still unknown → `401 not_authenticated` (`reason = invalid`) |
| Refresh failure (X-06) | Cached keys stay usable for at most `GV_AUTH_JWKS_STALE_GRACE_SECONDS` past their fresh TTL (default 1800, range 0–1800; `0` = fresh-only). After that, or with no cache → `503 auth_keys_unavailable`, `Retry-After: 30`. A **successful** refresh replaces the set immediately, so a key removed from the JWKS stops working at the next successful refresh |
| Revocation latency (documented) | Normal: ≤ 20 min (Supabase layers) + ≤ 10 min (local TTL) ≈ 30 min. During a JWKS outage, + stale grace (≤ 30 min) ≈ 60 min worst case. Account deactivation: next request |
| Diagnostics | `401` body: `details.reason ∈ {missing, malformed, expired, invalid}` only. `WWW-Authenticate: Bearer`. Logs carry reason class, `kid`, issuer-match boolean and `request_id`, never the token or claims beyond `sub` hash. Invalid tokens are never written to `audit_events` |
| After verification | `users` lookup: none → `403 account_not_provisioned`; inactive → `403 account_inactive`; role only from the row |

The fixed test matrix of `016` §7 applies, plus: stale-within-grace accepted, stale-beyond-grace `503`, grace `0` behaves fresh-only, successful refresh without the old `kid` → `401`.

## 11. Frontend identity contract (GV-C04, proposed for M1-D6)

Fixtures: [`../../shared/contracts/m1-identity/`](../../shared/contracts/m1-identity/README.md). Contract version `m1-identity/0.2.0-proposed`. **Provisional**: not frozen until M1-D6 approval, FE/QA review and the WG-3 OpenAPI freeze.

### 11.1 Flows (browser)

`016` §9.1 applies, amended: item 10 → Package P forms generate `idempotency_key` (UUID v4) once per form submission and reuse it for every retry of that submission; Package L sends no key. On `202`, show "pending" with `operation_id` and retry after `Retry-After`. Always display `request_id` in error UIs ("quote this ID to an administrator").

### 11.2 Routes

| Route | Role | Request | Success | Errors |
|---|---|---|---|---|
| `GET /v1/auth/me` | any active user (incl. evaluator) | — | `200 Me` | `401`, `403 account_not_provisioned`, `403 account_inactive`, `503 auth_keys_unavailable`, `503 database_unavailable` |
| `GET /v1/users` | admin | `?after=<cursor>&limit=<1–1000, default 100>&role=<role>&is_active=<bool>` | `200 UserPage` | `401`, `403 forbidden`, `422 validation_error` (bad cursor/limit) |
| `GET /v1/users/{user_id}` | admin | — | `200 User` | `401`, `403 forbidden`, `404 not_found`, `422` (non-UUID) |
| `POST /v1/users` | admin | L: `LinkUserRequest`; P: `CreateUserRequest` | L: `201`/`200`; P: `201`/`200`/`202` | §8.2 / §8.3 codes, `422 validation_error` |
| `PATCH /v1/users/{user_id}` | admin | `UpdateUserRequest` | `200 User` | `404`, `409 version_conflict`, `409 last_admin`, `422` |

Removed from the OD-B01 M1 portion: login and logout routes (X-09).

Authorization order: authentication → active account → role → validation → resource lookup. A non-admin therefore gets the same `403 forbidden` body for any `/v1/users*` request whether or not the target exists (zero disclosure).

### 11.3 DTOs (`snake_case`, `extra = forbid` on requests)

| DTO | Fields |
|---|---|
| `Me` | `id` (uuid), `display_name`, `role`, `is_active` (always `true` in a `200`) |
| `User` | `id`, `display_name`, `role`, `is_active`, `created_at`, `updated_at`, `created_by_user_id` (uuid \| null), `deactivated_at` (\| null), `version` (int) |
| `UserPage` | `items: User[]`, `next_after: string \| null` (opaque cursor; ordering `created_at, id`) |
| `UserCreated` | `user: User`, `operation_id: uuid \| null` (null in Package L) |
| `ProvisioningPending` *(P)* | `operation_id`, `state ∈ {requested, auth_created}`, `retry_after_seconds` (int) |
| `LinkUserRequest` *(L)* | `auth_user_id` (uuid), `expected_email` (email, ≤ 254), `display_name` (1–120 after trim), `role` |
| `CreateUserRequest` *(P)* | `idempotency_key` (uuid), `email`, `display_name`, `role` |
| `UpdateUserRequest` | `expected_version` (int ≥ 1, required), `display_name?`, `role?`, `is_active?` (at least one) |
| `ErrorEnvelope` | `error`, `message`, `request_id`, `details` (unchanged WG-1 envelope) |
| `ValidationErrorItem` | `type`, `loc`, `msg` (R-04; aligned with issue #3) |

Never in any browser DTO: `auth_user_id`, email, `creation_source`, `bootstrap_slot`, `deactivated_by_user_id`, provider data, audit rows.

### 11.4 Error catalogue (M1 additions in **bold**)

| HTTP | `error` | `details` |
|---|---|---|
| 401 | `not_authenticated` | `{reason}` ∈ `missing`, `malformed`, `expired`, `invalid` |
| 403 | `forbidden` | `{}` |
| 403 | `account_not_provisioned` | `{}` |
| 403 | **`account_inactive`** | `{}` |
| 404 | `not_found` | `{}` |
| 409 | **`version_conflict`** | `{expected_version, current_version}` |
| 409 | **`last_admin`** | `{}` |
| 409 | **`account_already_exists`** | `{user_id}` |
| 409 | **`idempotency_key_reuse`** *(P)* | `{}` |
| 409 | **`provisioning_in_progress`** *(P)* | `{operation_id}` |
| 409 | **`auth_identity_exists_unlinked`** *(P)* | `{operation_id}` |
| 422 | `validation_error` | `{errors: ValidationErrorItem[]}` |
| 422 | **`identity_verification_failed`** *(L)* | `{reason}` |
| 422 | **`provisioning_rejected`** *(P)* | `{operation_id}` |
| 503 | `auth_keys_unavailable` | `{}` + `Retry-After` |
| 503 | **`auth_provider_unavailable`** | `{}` + `Retry-After` |
| 503 | `database_unavailable` | `{}` |

`202 ProvisioningPending` is a success body, not an error envelope.

### 11.5 Headers, CORS and correlation

- Request: `Authorization: Bearer <access_token>`, `Content-Type: application/json`. No cookies, no `Idempotency-Key` header.
- Response: `X-Request-ID` (server-generated, equals `request_id` in error bodies and in `audit_events`), `Location` on `201`, `Retry-After` on `202`/`503`, `WWW-Authenticate: Bearer` on `401`.
- CORS: allowlist from `GV_CORS_ALLOWED_ORIGINS`; `allow_credentials = false`; methods `GET, POST, PATCH`; request headers `Authorization, Content-Type`; exposed `X-Request-ID, Retry-After, Location`; `max_age 600`. A preflight from an allowed origin → `200` with `Access-Control-Allow-Origin: <origin>`; from a disallowed origin → `400` without `Access-Control-Allow-Origin` (Starlette behaviour). Preferred production deployment serves dashboard and API from one origin.

### 11.6 Inactive and unknown identities

A valid token for a subject without a row → `403 account_not_provisioned` ("Your login works, but no GrainVision account is set up"). An inactive row → `403 account_inactive` (sign out locally). Neither retries automatically. Both are audited best-effort.

### 11.7 Pagination

Cursor-based per `api-design.md` §7.1. `next_after = null` on the last page. Cursors are opaque base64url strings; a malformed cursor → `422 validation_error`.

### 11.8 OpenAPI compatibility notes

See [`../../shared/contracts/m1-identity/openapi-compatibility-notes.md`](../../shared/contracts/m1-identity/openapi-compatibility-notes.md): security scheme `bearerAuth` (HTTP bearer, JWT), `ErrorEnvelope` reuse, status-specific schemas for `POST /v1/users` responses, package-dependent request schema, `202` documented only in Package P, `Retry-After`/`X-Request-ID` response headers, `nullable` vs `null` union in OpenAPI 3.1 (FastAPI default), and generated `openapi-fetch` client expectations.

### 11.9 FE and QA review handoff

FE and QA have **not** reviewed this contract. Requested review (to be recorded on the documentation PR or the issue, not assumed):

1. FE: can `web-dashboard` implement flows §11.1 against the fixtures without backend code? Which of Package L / P fits the admin screen?
2. FE: is `UserPage` / `next_after` acceptable for the admin list?
3. QA: are the fixtures sufficient as oracles for valid, expired, invalid, unprovisioned, inactive, wrong role, generic denial, create/pending/replay, version conflict, validation and preflight?
4. QA: is the server audit correlation (`X-Request-ID` = `audit_events.request_id`) testable as specified?

## 12. M1 dispatch candidate and hosted path (GV-C06)

**Exact-revision local dispatch candidate** (to be named in the owner's dispatch record):

| Item | Revision |
|---|---|
| Requirements | `project-blueprint` `4cc303d8baee68ce56d3505f91c78cf3b560929d` |
| Design | this PR's head SHA after independent review (to be recorded) |
| Backend base | `api-server` `main` `a79432e7a680da297793b37fd967c46793bbfd98` |
| Scope | Local only: SQLite WAL + disposable Docker PostgreSQL 17 (`021` guards), local test issuer/JWKS, fake Auth admin adapter. No hosted connection anywhere, including CI |

**Local prerequisites:** owner decisions §13; issue #3 merged before any credential-bearing integration (#7); interface stub (§14.2) merged first.

**Runtime-role tests:** §6.6 and `016` §3.6 as the real login.

**Health requirements:** `/v1/health` keeps its WG-1 contract; as the runtime login it must read the Alembic head (R-09). No identity data in the health body.

**Later hosted deployment (separate written authorization, not M1):** session pooler port 5432; `sslmode=verify-full` + Supabase root certificate; migrations as the platform owner; `gv_api.<project-ref>` login provisioned by script; Data API off; public sign-up and anonymous sign-in off; asymmetric signing key active; sanitized catalog evidence (owners, effective ACLs, default privileges, RLS, role attributes), issuer/JWKS smoke test, append-only audit smoke test with synthetic data (`014` evidence items 1–4).

## 13. Owner decision packet

Nothing below is approved. Required approver for every item: **Project Owner**. Additional reviewers are listed per item. "Recommended" is the planner's recommendation only.

### M1-D1 — Corrected M1 tables

| Field | Content |
|---|---|
| Existing proposal | `016` §2.1–2.2 |
| Problem | GV-C03/C04 gaps; X-05 attribution |
| Options | (a) Approve §7.1–7.2 as amended. (b) Approve `016` §2 unamended. (c) Keep the data-dictionary original |
| Recommended | **(a)** |
| Justification | Adds `creation_source`; keeps provenance honest; all invariants enforceable on both engines |
| Security | Immutable linkage; no email held |
| Failure recovery | Enables §9.4 without false attribution |
| Frontend | `User` DTO §11.3 |
| Schema | 2 tables, columns §7 |
| Acceptance tests | `016` §11.1, §11.5; constraint tests for every CHECK on both engines |
| Approvers | Owner; Backend lead (L3) review |

### M1-D2 — PD-04 (M1 portion)

| Field | Content |
|---|---|
| Existing proposal | `016` §8 |
| Problem | Audit must survive bugs and manual edits |
| Options | (a) Triggers both engines + PostgreSQL grants in `0001`. (b) Application discipline only |
| Recommended | **(a)** |
| Justification | PD-04 card (`008`); QA can test directly |
| Security | Blocks update/delete/truncate/replace by the runtime |
| Failure recovery | Maintenance exception only via owner-run revision with its own audit row |
| Frontend | None |
| Schema | Triggers on `users`, `audit_events` (+ `account_provisioning` in P) |
| Acceptance tests | `016` §11.2, §11.7 |
| Approvers | Owner; L1 consulted (PD-04 is shared with later evidence tables) |

**PD-03 (M1 portion):** PCH-06 as revised by `010`: `users` and `audit_events` only (no `user_sessions`). Recommended: approve the M1 portion now; the rest of PD-03 stays with M2–M3.

### M1-D3 — Principals, RLS, `gv` schema

| Field | Content |
|---|---|
| Existing proposal | `016` §3 |
| Problem | GV-C01 BLOCKER |
| Options | (a) `gv_runtime`/`gv_api` split, explicit policies, schema `gv` (§6). (b) Same principals, tables in `public` with per-object revokes only (`016` §3.2 fallback) |
| Recommended | **(a)** |
| Justification | Two independent barriers against Data API exposure and platform default privileges |
| Security | Runtime cannot own, bypass RLS, run DDL or mutate audit |
| Failure recovery | Login rotation without migrations; downgrade leaves the cluster role |
| Frontend | None |
| Schema | `gv` schema; R-01 Alembic filter change |
| Acceptance tests | §6.6, `016` §3.6 |
| Approvers | Owner; Backend lead |

### M1-D4, M1-D5, M1-D6 — reviewed together

| Field | Package L | Package P |
|---|---|---|
| Existing proposal | `016` §5.6 (alternative) | `016` §§2.3, 4, 5 (recommended in `016`) |
| Problem addressed | GV-C02 | GV-C02 |
| D4 `account_provisioning` | Decline | Approve |
| D5 strategy | Link existing provider identity | Server-side creation |
| D6 routes | Five routes; `POST` = link | Five routes; `POST` = create, `202` pending |
| Security | No cross-system write; admin needs dashboard access (project-wide power) | Dashboard access limited to owner; secret key used on the request path; marker in provider metadata (*unverified* API support) |
| Failure recovery | Single transaction; replay by natural key; nothing to compensate | State machine, reconciler, compensation only after proof |
| Frontend | Form needs Supabase UID + email; no pending state | Form needs email; must handle `202`, replay, five `409` codes |
| Schema | 19 / 29 tables; no email stored | 20 / 30 tables; email stored (OD-10) |
| Acceptance tests | §8.4 L | §8.4 P + `016` §11.4 |
| Effort / risk | Low | High (largest M1 work package) |

**Recommendation (planner): Package L for M1**, keeping Package P fully specified for a later additive revision (`0005_*` or later) if self-service creation becomes necessary. This **changes `016`'s recommendation**. Reasons that were not known when `016` was written: `app_metadata` on `createUser` is undocumented; the `supabase` client is banned in `api-server`, so P needs a hand-written REST adapter; the email lookup is an unfiltered paged scan; and `web-dashboard` has no code yet, so the simpler contract unblocks FE sooner. The owner may equally choose P; both are complete.

**M1-D6 also freezes (proposed):** `Me`, `User`, `UserPage`, `UserCreated`, error codes §11.4, CORS §11.5, server request IDs. Approvers: Owner; **Frontend Developer and QA Tester** (consumer agreement required, OD-B01 card); Backend lead.

### M1-D7 — WG-4 split

| Field | Content |
|---|---|
| Existing proposal | `016` §1, §12 |
| Options | (a) WG-4a human identity in M1; WG-4b devices with M4/OD-17. (b) Keep WG-4 whole |
| Recommended | **(a)** |
| Justification | Device auth depends on OD-17; human identity does not |
| Security / recovery / FE / schema | None beyond scope separation; no device tables in M1 |
| Acceptance tests | Route inventory excludes device routes in M1 |
| Approvers | Owner; Shared Edge contact informed |

### M1-D8 — Bootstrap and recovery

| Field | Content |
|---|---|
| Existing proposal | `016` §6.4 |
| Problem | GV-C03; X-04 deadlock; X-05 attribution |
| Options | (a) §9.3–9.4 as amended. (b) `016` §6.4 unamended. (c) Manual SQL by the owner |
| Recommended | **(a)** |
| Justification | Removes the deadlock; honest attribution; serialized |
| Security | Needs server secrets + written owner reference; permanent audit |
| Failure recovery | Covers lost, banned and deleted admin identities |
| Frontend | None (CLI only) |
| Schema | `creation_source` |
| Acceptance tests | `016` §11.6 + stranded-admin recovery, refusal while a usable admin exists, provider-unreachable refusal, concurrent recovery |
| Approvers | Owner |

### M1-D9 — Local-only scope

| Field | Content |
|---|---|
| Existing proposal | `016` §1, §12 |
| Options | (a) M1 local only; hosted initialization separately authorized. (b) Include hosted initialization |
| Recommended | **(a)** |
| Justification | `AGENTS.md` rule 2; `014` approval boundary |
| Security | No hosted credentials in M1 |
| Acceptance tests | CI has no hosted connection; `021` guards |
| Approvers | Owner |

### Technical parameters for owner acknowledgement

| ID | Parameter | Recommended | Alternatives |
|---|---|---|---|
| TP-1 | JWKS stale grace on refresh failure | 1800 s | 0 (fresh-only, more outages) … 1800 |
| TP-2 | Clock leeway | 30 s | 0–60 s |
| TP-3 | Idempotency key location (Package P) | Body `idempotency_key` | `Idempotency-Key` header (`016`) |
| TP-4 | Test cleanup of `gv_runtime` | Drop only if created by the run and no dependants | Never drop |
| TP-5 | `prod` refuses a migration URL in the app process | Yes | Warn only |
| TP-6 | Request ID | Server-generated only | Accept client IDs (not recommended) |

## 14. Parallel implementation handoff (not dispatched)

### 14.1 Ownership

| Issue | Owns (create/modify) | Must not touch |
|---|---|---|
| **#4 BE-M1-03** schema | `alembic/versions/0001_identity.py` (**sole owner of the M1 revision chain**), `alembic/helpers.py`, `alembic/env.py`, `app/db/migrations.py` (R-01), `app/db/types.py` (`UtcDateTime`, `utc_now`), `app/models/identity.py`, `app/repositories/identity.py`, `app/services/audit_catalog.py` (action/detail allowlist data from §7.2), `scripts/provision_db_login.py`, `tests/pg_isolation.py` role helpers, `tests/migrations/`, `tests/db_privileges/`, `tests/fakes/identity_repos.py` (in-memory) | Routers, security, Auth adapter |
| **#5 BE-M1-04** verifier | `app/security/{jwt_verifier.py, jwks_cache.py, dependencies.py}`, `app/integrations/jwks_client.py`, `app/services/identity.py`, `app/services/audit.py` (writer), `app/schemas/identity.py`, `app/routers/v1/auth.py`, `app/main.py` (R-02, R-03), auth settings in `app/config.py` (R-08 only if TP-5 is approved and separately dispatched), **all M1 error classes** in `app/errors.py` (§11.4), `requirements.in`/`.lock` (R-06), Ruff/layering rule changes (R-05, R-07), `tests/security/`, `tests/fixtures/test_issuer/`, route-inventory test | Migrations, models, user routes |
| **#6 BE-M1-05** lifecycle | `app/routers/v1/users.py`, `app/services/users.py` (+ `provisioning.py` in P), `app/schemas/users.py`, `app/integrations/supabase_auth_admin.py`, `tests/fakes/auth_admin.py`, `scripts/{bootstrap_admin,recover_admin,reconcile_accounts}.py`, `tests/users/`, `tests/recovery/` | Migrations (asks #4), error classes (asks #5), lockfile (asks #5) |
| **#3 BE-M1-02** diagnostics | `app/config.py` URL/validation diagnostics, `app/db/engine.py`, validation handler in `app/errors.py` | Identity code |
| **#7 BE-M1-06** integration | Cross-slice acceptance tests, fixture contract tests (`tests/contract/m1_identity/` with a SHA-256 manifest of the copied fixtures), evidence | — |

`app/errors.py` is touched by #3 (validation handler) and #5 (new classes): #3 merges first or #5 rebases; the two changes are in different functions.

### 14.2 Interfaces (development prerequisite: one small "interface stub" PR by the #4 owner, no SQL, merged first)

```python
# app/repositories/identity.py  (Protocols + frozen dataclasses only in the stub)
Role = Literal["admin", "researcher", "operator", "evaluator"]

@dataclass(frozen=True)
class UserRecord:
    id: UUID; auth_user_id: UUID; display_name: str; role: Role; is_active: bool
    creation_source: Literal["bootstrap", "admin", "recovery"]
    created_by_user_id: UUID | None; created_at: datetime; updated_at: datetime
    deactivated_at: datetime | None; deactivated_by_user_id: UUID | None; version: int

class UserRepository(Protocol):
    def get(self, user_id: UUID) -> UserRecord | None: ...
    def get_by_auth_user_id(self, auth_user_id: UUID) -> UserRecord | None: ...
    def list_page(self, *, after: tuple[datetime, UUID] | None, limit: int,
                  role: Role | None, is_active: bool | None) -> list[UserRecord]: ...
    def insert(self, record: UserRecord) -> None: ...          # raises DuplicateAuthUser
    def update_if_version(self, user_id: UUID, expected_version: int,
                          changes: Mapping[str, object], now: datetime) -> UserRecord | None: ...
    def lock_active_admin_ids(self) -> list[UUID]: ...          # FOR UPDATE on PG

class AuditRepository(Protocol):
    def append(self, event: AuditEventRecord) -> None: ...
```

```python
# app/integrations/auth_admin.py  (#6; Protocol in the stub)
@dataclass(frozen=True)
class ProviderIdentity:
    auth_user_id: UUID; email_normalized: str; email_confirmed: bool
    banned: bool; deleted: bool; is_anonymous: bool; provisioning_marker: UUID | None

class AuthAdminPort(Protocol):
    def get_user(self, auth_user_id: UUID) -> ProviderIdentity | None: ...  # raises ProviderUnavailable
    # Package P only:
    def create_user(self, email: str, marker: UUID) -> UUID: ...
    def find_users_by_email(self, email_normalized: str) -> list[ProviderIdentity]: ...
    def delete_user(self, auth_user_id: UUID) -> None: ...
```

```python
# app/security (#5)
@dataclass(frozen=True)
class VerifiedToken: sub: UUID; session_id: str; expires_at: datetime; kid: str
class TokenVerifier(Protocol):
    def verify(self, token: str) -> VerifiedToken: ...   # raises TokenRejected(reason) | KeysUnavailable

@dataclass(frozen=True)
class Principal: user_id: UUID; role: Role; display_name: str
def current_principal(request) -> Principal: ...         # FastAPI dependency
def require_roles(*roles: Role) -> Callable[..., Principal]: ...
# app/services/identity.py
def resolve_principal(uow, sub: UUID) -> Principal: ...  # raises AccountNotProvisioned | AccountInactive
```

### 14.3 Mocking boundaries and fixtures

- #5 tests use the local test issuer (generated ES256/RS256 keys, JWKS served by a stub transport) and the in-memory `UserRepository` fake; no database needed for verifier unit tests.
- #6 tests use the deterministic `AuthAdminPort` fake (fault injection before/after state change, timeout, banned, deleted, unconfirmed) and the in-memory repositories; database-backed tests run once #4 lands.
- #4 needs no fakes; it tests against SQLite and disposable PG17.
- All three validate their DTOs against the JSON fixtures (§11), copied into `api-server` by #7.

### 14.4 Prerequisites

| Type | #4 | #5 | #6 |
|---|---|---|---|
| Development (start) | Owner approval of D1–D4, D9; dispatch | D6, D9; dispatch; interface stub | D4–D6, D8, D9; dispatch; interface stub |
| Final integration (#7) | — | #3 merged; #4 merged | #4 and #5 merged |

## 14A. Acceptance mapping

`016` §11 items 1–9 apply, with the Package-dependent item 4 replaced by §8.4, plus: R-01 autogenerate sees `gv` tables and still ignores Supabase schemas; R-02 client `X-Request-ID` never reaches `audit_events`; R-03 preflight fixtures; R-04 `422` items `{type, loc, msg}` with synthetic sensitive inputs; R-09 runtime health; §9.4 recovery cases; contract tests against every fixture.

## 15. Proposed blueprint revisions (for human review; **not made**)

| ID | Location | Proposal |
|---|---|---|
| BP-R1 | `docs/reference/contracts.md` §2 | After M1-D6: list `GET /v1/auth/me` and admin `/v1/users*` as approved additions; note human auth = Supabase bearer (SB-02) |
| BP-R2 | `docs/backend/index.md` §2 | Add human bearer-token authentication alongside device authentication |
| BP-R3 | ADR-2 | One-line hosting note "central PostgreSQL may be Supabase-hosted" (already recommended in `supabase-integration.md`) |
| BP-R4 | `docs/reference/contracts.md` §4.3 | Align the `409` example with the `{error, message, request_id, details}` envelope |
| BP-R5 | `docs/reference/contracts.md` ERD | Note that the 17 logical entities map to 19 or 20 Gate 1 physical tables |

## 16. Approval boundary

| State | This document |
|---|---|
| Proposed design | **Yes** |
| Independently reviewed design | **No** — pending independent review of this PR |
| Owner decisions | **Pending:** M1-D1–D9, PD-03/PD-04 M1 portions, TP-1–TP-6 |
| Consumer agreement | **Pending:** FE and QA (§11.9) |
| Implementation authorization | **Pending:** written owner dispatch for #4, #5, #6 (and #3) |
| Hosted deployment | **Not authorized**; separate written authorization |
