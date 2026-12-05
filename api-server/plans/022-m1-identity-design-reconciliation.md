# 022 — M1 Identity Design Reconciliation and Decision Packet (BE-M1-01)

> **Status: PROPOSED — design version `m1-identity/0.3.0-proposed`.** Original plan: Claude. Targeted proposal corrections: Codex. Planner draft reconciled after review [6172957755](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#pullrequestreview-6172957755). Corrections are implementer self-checked. [Disposition register](023-m1-identity-review-corrections.md). **Not independently reviewed, not owner-approved, not implementation-authorized.** It does not close any finding, decide any `M1-D*` item, freeze any route or authorize issues [#4](https://github.com/PhilRice-Group-N/api-server/issues/4), [#5](https://github.com/PhilRice-Group-N/api-server/issues/5), [#6](https://github.com/PhilRice-Group-N/api-server/issues/6) or [#7](https://github.com/PhilRice-Group-N/api-server/issues/7). M1 is **NOT authorized**. Hosted Supabase is **NOT authorized**. Gate 0 and Gate 1 are **NOT passed**.
>
> **Owner decisions (2026-12-04):** recorded verbatim in [`026`](026-m1-owner-decision-record.md). Package L is selected and Package P is deferred. The statements above about undecided `M1-D*` items are superseded by `026`; implementation, route freeze and hosted work remain pending as `026` states.

| Field | Value |
|---|---|
| Backend issue | [`PhilRice-Group-N/api-server#2`](https://github.com/PhilRice-Group-N/api-server/issues/2) — BE-M1-01 (GV-ARCH-03, GV-API-01; DO-3.1 / BE-OBJ-01) |
| Requirements baseline (reviewed) | `project-blueprint` `main` `4cc303d8baee68ce56d3505f91c78cf3b560929d` |
| Documentation base (reviewed) | `documentation-and-architecture` `main` `4b89e0840cc814f2bf482467bf075bf16ecadbd6` |
| Recovered design | [`016`](016-corrected-m1-implementation-readiness.md), byte-identical to `docs/foundational-audit-reconciliation` @ `f588089c595004cca6b171b81f24f8ea6c51f6d8` (open PR [#2](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/2), `mergeable: CONFLICTING`, not merged by this work) |
| Backend reference (reviewed) | `api-server` `main` `a79432e7a680da297793b37fd967c46793bbfd98` (WG-1/M0; no identity code) |
| Audit inputs | Codex [`014`](014-supabase-and-m1-readiness-audit.md) GV-C01–C06; register [`015`](015-foundational-audit-reconciliation.md); WG-1 closures [`019`](019-wg1-independently-verified-closures.md); owner records [`011`](011-platform-and-wg1-approval-record.md), [`020`](020-wg1-final-human-approval-record.md), [`021`](021-wg1-local-postgres-fallback-clarification.md) |
| External facts | Supabase docs re-read 2026-12-03 (JWTs, JWT fields, signing keys, `admin.createUser`, `admin.listUsers`, sign-out, connecting, SSL enforcement). Items the docs do not state are marked *unverified* |
| Provisional contract | [`../../shared/contracts/m1-identity/`](../../shared/contracts/m1-identity/README.md) (fixtures `0.3.0-proposed`) |

## 0. How to read this document

`016` is the recovered M1 design and is kept **verbatim** as history. This document (`022`) is the reconciliation layer on top of it:

- Where `022` is silent, `016` is the current proposal.
- Where `022` amends `016`, see §3 (implementation reality), §4 (contradiction register) and the linked review dispositions. `022` is then the current proposal.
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
| **R-01** | `app/db/migrations.py` `include_object` returns `False` for any schema other than `public` | With `016`'s dedicated schema `gv`, Alembic autogenerate and drift checks would silently ignore every GrainVision table | Use engine-specific metadata and discovery filters in §6.4. PostgreSQL enables `include_schemas`; SQLite compares normalized default-schema metadata. Exclude Alembic version metadata | #4 |
| **R-02** | `app/main.py` copies a client `X-Request-ID` into `request.state.request_id` and echoes it | Clients could choose the correlation ID stored in `audit_events` (014 GV-C04 "trusted client/request identifiers") | Server always generates `request_id = "req_" + uuid4().hex` (36 chars). A client value matching `^[A-Za-z0-9._-]{1,64}$` is logged as `client_request_id` only, never stored in the database and never echoed. Response header `X-Request-ID` = envelope `request_id` = `audit_events.request_id` | #5 |
| **R-03** | `CORSMiddleware` has no `expose_headers`, `max_age` default, methods include `PUT`/`DELETE` | Browser code cannot read `X-Request-ID`/`Retry-After`/`Location` | Add `expose_headers=["X-Request-ID","Retry-After","Location"]`, `max_age=600`. Browser-relevant methods for M1: `GET, POST, PATCH`. `allow_credentials=False` stays (bearer, no cookies). Wildcard stays forbidden in `prod` | #5 |
| **R-04** | `RequestValidationError` handler returns `exc.errors()` verbatim (includes `input`, `ctx`, `url`) | An invalid `POST /v1/users` would echo the submitted email/UID in `422` | Items are exactly `{type, loc, msg}`; `input`, `ctx`, `url` removed; extra-property locations drop their final segment; M1 messages and locations follow §11.3. **Provisional alignment with the issue #3 correction** (BE-M1-02), which owns `app/errors.py` validation handling | #3 |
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
| **GV-C04** MAJOR | No M1 mutation contract, replay, failure-audit semantics | §§2.2, 9 | R-02 client request IDs; R-03 CORS; R-04 `422` echo; X-08 cookie example; X-10/X-11 shape | §11 contract + fixture set `0.3.0-proposed` | FE and QA fixture review (§11.9); contract tests at #7 | M1-D6 | Correction drafted; **FE/QA agreement not obtained** |
| **GV-C05** MAJOR | Claims, `kid`, cache, revocation underspecified | §7 | X-06 cache contradiction; required-claim list vs. Supabase "always present" list | §10 | `016` §7 test matrix + stale-grace cases | TP-1, TP-2 | Correction drafted |
| **GV-C06** MINOR (part 1) | Mixed M0/M1 roles, `sslmode=require`, no exact dispatch baseline | §3.4, §11 | Dispatch baseline not pinned to current revisions | §12: exact-revision dispatch candidate; hosted path separated | Owner dispatch record naming exact SHAs | M1-D9 | Correction drafted |
| GV-C06 part 2 | Hosted evidence | — | — | Unchanged: later, separate written authorization (`014` items 1–4) | Sanitized hosted evidence | Hosted authorization | Open (not M1) |

**Diagnostics (issue #3 / GV-A04).** [PR #27](https://github.com/PhilRice-Group-N/api-server/pull/27) at `b5950dc8e943bbc64387df61b5c6c1fb775d62c6` drops the final untrusted segment of `extra_forbidden` and adds whole-response regressions. The top-level fixture uses `["body"]`. Re-review and merge remain prerequisites. This is a source comparison, and the backend baseline lacks the patch. See [the contract notes](../../shared/contracts/m1-identity/openapi-compatibility-notes.md#2-shared-errorenvelope-and-safe-validationerroritem).

## 6. Database principals, privileges and RLS (GV-C01, final proposal)

### 6.1 Principals

| Principal | Kind | Created by | Used by | Attributes |
|---|---|---|---|---|
| Migration owner | Existing login | Platform (`postgres` on Supabase; Compose superuser `gv_dev` locally; the disposable-DB owner in tests) | Alembic only | Owns schema `gv`, every `gv` object and `public.alembic_version` |
| `gv_runtime` | `NOLOGIN` group role | Cluster operator, before migration (§6.4) | Grant holder; named in every policy | `NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS` |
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
| `gv.account_provisioning` *(P)* | `UPDATE` | ✔ | ✔ **columns** `state, auth_user_id, user_id, attempt_count, last_error_class, updated_at, completed_at, version, lease_expires_at, create_dispatched`; policy `prov_rt_update` | `REVOKE ALL` |
| `gv.account_provisioning` *(P)* | `DELETE, TRUNCATE` | ✔ (trigger) | — | — |
| Sequences | any | — | None exist (application UUIDs, PD-05). A future sequence needs `USAGE, SELECT` in the revision that creates it | — |
| Trigger functions `gv.*` | `EXECUTE` | ✔ | Not needed (triggers run regardless). `REVOKE EXECUTE … FROM PUBLIC` | — |

RLS is `ENABLE`d (not `FORCE`d) on every `gv` table. The runtime is never an owner, so RLS always applies to it. Policies are permissive `USING (true)` for `gv_runtime`: per-user authorization stays in FastAPI (SB-02). RLS here gives default-deny for every other role, makes a table added without a policy unreachable even for the runtime, and keeps operation-specific denial (no `UPDATE` policy on `audit_events`).

**Platform default privileges.** Supabase may hold default privileges that grant new objects to `anon`/`authenticated`/`service_role` (*unverified which apply to the migration owner*). Two independent controls: (1) the `gv` schema itself grants them nothing, and (2) every revision runs an explicit `REVOKE ALL` on each new `gv` object for those roles **after** creating it, through one helper `revoke_platform_roles(op, qualified_name)` in `alembic/helpers.py`. The catalog test checks effective ACLs with `aclexplode`, plus `pg_default_acl` for schema `gv`.

**Browser and anonymous access.** No path: Data API disabled (SB-04), `gv` never exposed, no grants, no policies. Effective authorization boundary: FastAPI route roles (§11) → service rules → `gv_runtime` grants/RLS → triggers.

### 6.3 SQLite equivalents

No roles. Same triggers as PostgreSQL (`BEFORE UPDATE`/`BEFORE DELETE` raising `ABORT`), column-immutability triggers, `INSERT OR REPLACE` blocked through `recursive_triggers=ON` (already set by WG-1), file permissions.

### 6.4 Upgrade and downgrade

**Recommended cluster lifecycle (D3, TP-4).** Pre-provision `gv_runtime` once
through a cluster operator before granting migration access. The group owns
nothing, has no direct grants in the target database before M1, has the exact attributes in §6.1 and no parent memberships, and has
only reviewed login members with inheritance enabled and no admin option.

> **Owner amendment (2026-12-05, Supabase compatibility, [api-server#8](https://github.com/PhilRice-Group-N/api-server/issues/8)).** On PostgreSQL 16+, a `NOSUPERUSER CREATEROLE` creator automatically gets an admin membership in the role it creates. The verifier also allows exactly that one membership. Its member must be the migrating owner (`current_user`), its grantor must be the bootstrap superuser (OID 10), and it must have `ADMIN = TRUE`, `INHERIT = FALSE` and `SET = FALSE`. Every other admin membership is still rejected. The `gv_api` login policy is unchanged. This was verified on the hosted project: member `postgres`, grantor `supabase_admin` (OID 10).

> **Owner amendment (2026-12-05, login provisioning).** As a non-superuser, the operator may be refused `SET LOCAL` on some logging parameters (Supabase: `log_min_duration_sample`, `log_transaction_sample_rate`). Each `SET LOCAL` runs in its own savepoint. A permission-denied attempt rolls back only that savepoint. Before any password-bearing SQL, in the same transaction, all five logging parameters must already have their safe values, or provisioning refuses. No privileges are granted.

Each migration verifies the role and fails closed on absence or mismatch.
Migrations grant and revoke only target-database privileges. The operator
controls login creation and rotation separately from grant ownership. A
database-local advisory lock cannot serialize a cluster-wide role change
across databases. A possible alternative is one operator-controlled
maintenance connection and shared lock for all role changes, including
dependency checks and removal. Defer that mechanism for the MVP.
[PostgreSQL lock scope](https://www.postgresql.org/docs/17/view-pg-locks.html).

**Setup and teardown.** The disposable cluster harness creates the group once
before parallel database setup. Each run owns its target database and unique
login. A run removes only its own login and disposable database. Downgrade
drops M1 objects and revokes grants introduced by that revision in that
database. It retains both cluster roles and inherited platform defaults.
Production downgrade of populated identity data requires separate written
maintenance authorization. The shared group stays until isolated cluster
disposal or an operator-controlled maintenance window. For explicit removal,
quiesce role writers and new migrations, check cluster-wide dependencies
(`pg_shdepend`, memberships, and effective ACLs), and honor PostgreSQL's
dependency refusal. Never cascade through other databases. Test simultaneous
migration setup in two databases, overlapping cleanup in one and live runtime
access in the other, missing/mismatched role refusal, and re-upgrade after a
downgrade. Track effective privileges separately from explicitly added grants.

**Reflection and drift (R-01).** PostgreSQL uses explicit `gv` on all M1
metadata tables, with application ownership via the migration role. Set
`include_schemas=True` for PostgreSQL. Filter schema names early via
`include_name` to default (`None` representing `public`) and `gv`; reflect
only `gv` domain tables in M1. Pin the comparison connection default to
`public` and set `version_table_schema="public"` on PostgreSQL. Exclude version metadata
in both comparison directions and use `include_object` as a second guard.
Include unexpected tables inside owned `gv` so drift is detectable; exclude
all unrelated schemas and public tables. Normalize default-schema names once
so equivalent tables are compared once. On SQLite use `include_schemas=False`,
schema-free metadata for comparison (including foreign keys), and reflect main
only. Keep runtime schema translation for SQL execution only. Exclude
`alembic_version` and SQLite internal tables. Candidate autogeneration is
reviewed, never applied automatically. [Alembic filtering](https://alembic.sqlalchemy.org/en/latest/autogenerate.html).

**Acceptance on both engines.** Upgrade → no diff → downgrade → compare to M0
→ re-upgrade → no diff for each approved package. Add or alter an owned
column/table and assert drift, then add an unrelated object and assert no
candidate change. Inspect CHECKs, triggers, policies, effective ACLs and indexes
separately where the comparer cannot detect differences.

### 6.5 Login provisioning and local role lifecycle

- `scripts/provision_db_login.py --role <name> --database-url-env GV_DATABASE_MIGRATION_URL` creates or rotates a `LOGIN … IN ROLE gv_runtime` role. Password from an interactive prompt or a file descriptor, never argv, env echo or logs. Refuses non-loopback hosts unless `--hosted --authorization-ref <ref>` is given (hosted use still needs separate written authorization).
- **Tests:** the PostgreSQL fixture creates `gv_api_test_<run-token>` with a random password, drops it at teardown, and leaves the pre-provisioned group to the cluster harness (§6.4, TP-4).
- **Configuration:** `GV_DATABASE_URL` = runtime login (hosted: `gv_api.<project-ref>` on the session pooler, port 5432). `GV_DATABASE_MIGRATION_URL` is used by Alembic only (R-08). Hosted TLS: `sslmode=verify-full` + `sslrootcert` (GV-C06).

### 6.6 Verification additions to `016` §3.6

Positive as the runtime login: health check reads the Alembic head. Negative: `CREATE` in `public` and `gv`; `SET ROLE` to the owner; `ALTER TABLE … DISABLE TRIGGER`; any write to `alembic_version`; `UPDATE users SET creation_source = …`. Catalog: `gv_runtime` and the login own nothing, `rolbypassrls = false`, `has_schema_privilege('gv_api_test_…','public','CREATE') = false`, no `pg_default_acl` grant in schema `gv` to platform roles, exact policy list. Concurrency: two migrations against two disposable databases on one cluster both succeed with the same pre-provisioned group, including overlapped cleanup.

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
- **M1 action allowlist:** `user.created`, `user.updated`, `user.role_changed`, `user.deactivated`, `user.reactivated`, `user.link_failed` (L), `user.provisioning_requested`, `user.provisioning_failed`, `user.provisioning_needs_attention`, `user.provisioning_abandoned` (P), `system.bootstrap_admin`, `system.admin_recovered`, `system.admin_deactivated_by_recovery`, `auth.account_not_provisioned`, `auth.account_inactive`, `authz.forbidden`.
- **Detail allowlist:** UUIDs, role names, state names, error *classes*, `version` numbers, `authorization_ref` (CLI), and for denials `auth_subject`, `method`, `route_template`. Never tokens, passwords, keys, emails, provider error text, request bodies or validation inputs.
- **Transactions:** success mutation + audit in one transaction (audit failure rolls back → `500`). Denials and provider/link diagnostics without a persisted change use a separate best-effort transaction. Required P intent and terminal disposition events commit with the state change. Diagnostic audit failure logs a fixed class and leaves the response unchanged.
- **Protection (PD-04 M1 portion):** row triggers refuse `UPDATE`/`DELETE` (both engines); statement trigger refuses `TRUNCATE` (PostgreSQL); no grant or policy for those operations. Stated limit: a compromised runtime can still insert false rows.
- **Retention:** never deleted in M1; OD-10 governs any future purge via the owner-only maintenance exception (`016` §8).

### 7.3 `account_provisioning` — **only if M1-D4 = approve (Package P)**

As `016` §2.3, with these amendments:

- `idempotency_key` is a `Uuid` taken from the request **body** (X-10). UK `(requested_by_user_id, idempotency_key)`.
- `request_sha256` = SHA-256 of canonical JSON `{"display_name","email","role"}` (keys sorted, email trimmed and lower-cased, display name trimmed), excluding `idempotency_key`.
- **M1 retention:** email and display name remain NOT NULL and immutable; retain the row, normalized request digest, operation key and outcome for replay. These fields and their derivatives can be personal data. OD-10 must decide later retention, anonymization and replay expiry. Any future nulling or removal requires explicit schema and maintenance approval, with a separately audited operation. PD-04 protection remains in force.
- Partial UK `uq_prov_open_email (email_normalized) WHERE state IN ('requested','auth_created','needs_attention')` (supported by PostgreSQL and SQLite ≥ 3.8).
- **Attempt fencing:** add `lease_expires_at` (nullable UtcDateTime), and use existing `version` as the fencing generation. Every claim and every transition increments `version`; a claim sets its expiry. Finalization checks the generation and expiry before changing any rows. Add immutable-once `create_dispatched` (Boolean NOT NULL, default false) to record one permission to send a create. Terminal records have no lease.
- **Terminal reason:** `last_error_class` stores a stable class for terminal failure or attention. `user_id` is set once on completion or on a failed already-linked outcome, and the latter persists the existing user reference for replay. Both use the existing restricted FK. Follow the transition rules in §8.3, set-once IDs, column-limited updates, and no delete.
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
        timestamptz lease_expires_at
        boolean create_dispatched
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
- *Owner supersession, 2026-12-05 ([ADR-007](../../shared/decisions/ADR-007-frontend-backend-alignment.md) §2):* the onboarding direction is public registration followed by administrator approval, and the approval step is the Package L link in §8.2. Public sign-up and Google sign-in stay **disabled** on hosted Supabase until every ADR7-5 (Gate C) condition is met and the owner gives separate written authorization. Until then the rule above applies unchanged.

### 8.2 Package L — conditional link

An authorized provider operator invites or prepares the account outside
GrainVision. The recipient proves mailbox ownership through the provider. An
active GrainVision admin submits `{auth_user_id, expected_email, display_name,
role}`. Provider and GrainVision admin responsibilities may be assigned to
different people. Each submission verifies provider eligibility and current
email outside the database transaction, including duplicates. A timeout
returns `503 auth_provider_unavailable` with `Retry-After`; a definitive
verification failure returns `422 identity_verification_failed` with a
classified reason (missing, mismatched, unconfirmed, banned or anonymous;
use the wire values in §11.4). These attempts never change the local user.

In the mutation transaction take the §9.2 lock and recheck actor authority.
Insert the verified UID and success audit atomically; return `201 UserCreated`
plus `Location`. A unique UID collision rolls back the insert savepoint
before rereading (PostgreSQL requires rollback following a constraint error).
Classify only the named UID uniqueness violation; propagate other database
failures. If the current row is active and creator, normalized display name
and role match, return `200 UserCreated` with the **current** user and null
operation ID. Otherwise return `409 account_already_exists` with `user_id`.
This conditional link never overwrites a row, silently reactivates a user, or
duplicates a success audit. It has no replay record.

| Repeat scenario | Result after provider verification |
|---|---|
| Lost 201, unchanged active row, same creator | 200 current representation |
| Role or name changed, or row inactive | 409 even on identical original submission |
| Another admin created the same UID | 409 with the existing row ID |
| Provider temporarily unreachable | 503 even if an existing row matches |
| Provider identity now ineligible | 422 even if an existing row matches |

### 8.3 Package P — fenced provisioning and first sign-in

**Intent and ownership.** Validate and authorize the request, then commit
`requested` plus its audit in transaction A. Use the actor/key uniqueness and
normalized body digest for replay, and the partial open-email uniqueness for
different operations. On a constraint race roll back a savepoint, reread and
classify key/hash before classifying an email collision. Claim the operation
under row lock (SQLite immediate write transaction) and issue a `version` fence
and bounded lease. The API and reconciler use the same claim. While held,
an identical retry returns the existing pending result without a second
provider attempt. Takeover after expiry may observe/reconcile; it may never
repeat a dispatched create. Normal transitions consume the fence. Use the DB
decision clock after acquiring the relevant lock, and check both generation
and live lease for finalization. A stale response cannot finalize or regress a
newer state.

**Provider write.** Search once under the lease before adopting or sending
anything, with a bounded paginated lookup. Ambiguous or incomplete results
cannot prove absence. Commit a fenced, one-way `create_dispatched=true`
before making one provider create request. No adapter retries for that
write. A crash between setting the flag and sending is indistinguishable
from a lost response. Re-read for a matching marker, and if unavailable stay
pending for the bounded observation window, then move to `needs_attention`.
A missing marker or uncertain write is never handled by another create or
by auto-deletion. Require verified atomic marker support on the eventual
pinned Auth adapter. A follow-up marker write is not a supported fallback.
If atomic marking cannot be verified, Package P is unavailable under this
proposal. A marked candidate must match the expected normalized email and
provider eligibility before linking. A known foreign unlinked identity is
`needs_attention`, distinct from an already-linked identity (terminal conflict).
A definitive provider rejection records terminal failure only when it rules
out a write and a complete reread finds no created identity. A timeout,
unexpected rejection, incomplete lookup or disappearing marker is uncertain.

**First sign-in.** Provider creation uses the requested email and correlation
marker without auto-confirming email or transmitting a password. The
authorized operator tells the recipient to use the approved dashboard
email-sign-in flow for the existing account. The candidate flow uses
Supabase's email OTP/magic link with existing-account-only configuration.
The adapter records the marked identity as `auth_created`; admin sees
`202` with `pending_reason: email_verification` until mailbox proof and
provider confirmation are observed on reread. Supabase owns delivery and
session issuance. Invitations are a separate provider action, used for L;
GrainVision POST does not send an invitation. Verify the unconfirmed-existing
account flow with the pinned provider in a later authorized environment.
If it fails, defer P or review a distinct onboarding design. Until the
local link commits, an issued token still gets `403 account_not_provisioned`.
`201` means a confirmed identity was linked and audited. It conveys neither
delivery nor a guaranteed usable session. UI says “Account linked” and may
direct the user to sign in separately. [Create user](https://supabase.com/docs/reference/javascript/auth-admin-createuser) ·
[Invitations](https://supabase.com/docs/guides/auth/users) ·
[Passwordless email sign-in](https://supabase.com/docs/guides/auth/auth-email-passwordless).

**Finalize and reconcile.** After bounded provider verification, take the
§9.2 lock, then the operation row lock. Recheck lease, fence, eligible
state, and initiating admin authority before link. Commit user, audit and
completion atomically. On conflict or ambiguity, the new owner rereads
local and provider facts; a link committed by this operation resolves to
completed. A revoked initiating admin leaves the operation in attention and
requires an authorized reconciliation disposition. The report-only reconciler
may resume observation or finalize after a fresh claim. An authorized CLI may
abandon an undispatched operation under the same lock and when no live owner
exists. A dispatched unresolved attempt remains open until its outcome is
established, including any late success; the CLI may abandon a settled
unlinked case with explicit disposition after provider and local recheck.
Abandonment is local and audited. This package never deletes provider users.
Provider action remains a separate authorized administrative workflow.

| State on same actor/key/body replay | Response |
|---|---|
| requested or auth_created | 202 with operation ID, state, `pending_reason` (`provider_outcome` or `email_verification`), and retry delay |
| completed | 200 current linked `User` plus original operation ID, including any later edits or deactivation |
| failed, definitive rejection | 422 `provisioning_rejected` with operation ID |
| failed, already linked by another operation | 409 `account_already_exists` with stored user ID |
| abandoned | 409 `provisioning_abandoned` with operation ID |
| needs_attention | 409 `auth_identity_exists_unlinked` for confirmed foreign identity, otherwise `provisioning_needs_attention`, each with operation ID |

A different body under the same key always returns `409 idempotency_key_reuse`.
A different operation for an email with open work returns
`409 provisioning_in_progress`. The terminal result class is stable; a
completed representation is live. This avoids a second PII-bearing success
snapshot and does not promise identical serialized responses.

Allowed transitions are requested → auth_created, completed, failed,
needs_attention or abandoned, and auth_created → completed, failed,
needs_attention or abandoned. An authorized CLI may resume needs_attention
to requested or auth_created for observation, preserving the dispatch flag;
it may abandon only a settled case. Completed, failed and abandoned cannot
be reopened. A lease exists only in requested or auth_created. Claims and
updates bump version exactly once. The lease budget exceeds the bounded
provider call budget; test the exact expiry and stale completion.
Elapsed time or an empty paged lookup alone cannot settle a dispatched write.
For retained attention, clear the lease and keep the open-email uniqueness
constraint in force. Before abandoning a dispatched-but-settled operation,
confirm there is no live claimant, no still-uncertain provider call or
pending writer, and no local link. An operator cannot waive those checks.
Terminal results and their replay fields stay immutable.

### 8.4 Fault-injection acceptance (by package)

- L: same/different actor collisions, savepoint rollback, lost acknowledgment,
  later role/name/deactivation, provider outage on retry, forced success-audit
  failure (rollback) and best-effort diagnostic audit.
- P: concurrent HTTP retry/reconciler/abandon, expiry and stale completion,
  crash before send and lost create response, late marked identity, incomplete
  lookup, denied adoption without marker, provider outage, email proof wait
  and confirmation, demoted initiating admin, terminal replay, and current
  completed representation after patch. Verify provider create is attempted
  at most once per persisted dispatch permission and no automatic delete.

## 9. Account lifecycle, bootstrap and recovery (GV-C03)

### 9.1 Activation, deactivation, reactivation

`016` §§6.1–6.2 apply. `PATCH /v1/users/{id}` `{expected_version, display_name?, role?, is_active?}`:

- `UPDATE … WHERE id = :id AND version = :expected_version` → zero rows and the row exists → `409 version_conflict` with `details {expected_version, current_version}`; missing → `404 not_found`.
- Deactivation sets `deactivated_at`, `deactivated_by_user_id = caller`; reactivation clears both. Audit `user.deactivated` / `user.reactivated` / `user.role_changed` / `user.updated` in the same transaction.
- An empty patch (no changed field) → `422 validation_error`.
- Effective on the next request (per-request lookup). Already-issued access tokens stay cryptographically valid until `exp`, but every API call is refused with `403 account_inactive`.

### 9.2 Last-admin invariant and concurrency

Once bootstrap completes, each committed mutation preserves at least one
locally active admin. **Every `users` mutation** uses the same write
transaction guard, including create/link, all PATCH variants, bootstrap,
recovery and CLI reconciliation. Taking the guard for every mutation avoids a
race while deciding whether the target currently counts as an admin.
PostgreSQL uses one fixed transaction advisory key in the application database
at READ COMMITTED, acquired **before** row locks and before reading actor,
target, or admin membership. SQLite uses the existing `BEGIN IMMEDIATE`
before reads. If Package P also needs an operation row lock, order is admin
guard then operation row. Provider calls occur outside the write transaction.

Under the guard, recheck the caller is still an eligible admin, expected
target version, and current active-admin count. A stale version gives
`409 version_conflict`; last-admin loss gives `409 last_admin`. Lock/DB
failure rolls back and returns a retryable infrastructure failure. Never
report success before commit; audit rows share the transaction. Bootstrap
also checks the immutable slot under the guard. Recovery follows §9.4.

### 9.3 Bootstrap

`016` §6.4 steps 1–5, with `creation_source = 'bootstrap'`, `bootstrap_slot = 1`. Refused for ever once any `bootstrap_slot = 1` row exists. Authorized by the owner in writing (approval-record entry naming the person and UID). Concurrent bootstraps: the §9.2 guard + UK on `bootstrap_slot`; exactly one row.

### 9.4 Break-glass recovery (corrects X-04, X-05)

The proposed CLI requires `--authorization-ref` and one of
`--promote`, `--reactivate`, or `--link-new`, with optional
`--deactivate-stranded`. The authorized CLI presents the target and confirms the operation before
starting its bounded verification. It snapshots active-admin IDs and
versions plus target ID/version (or intended new UID) in a short read,
verifies the issuer binding, then checks each provider identity and target
outside the write lock. “Usable” here means provider eligibility, not proof
of an actual sign-in. Refuse on any usable active admin or inconclusive
provider result. Use an elapsed monotonic age limit of 60 seconds from the
start of verification to the final under-lock recheck (proposed test value
under D8); a timeout or changed snapshot causes no writes and requires a
fresh attempt and confirmation.

Acquire the §9.2 guard, reread the active set, compare every version and
recheck the target version or new UID uniqueness, then promote, reactivate,
or link a new recovery row with `creation_source='recovery'` and null creator.
Optional deactivation of verified stranded admins and all audit entries
commit atomically. Keep an owner authorization reference, reject a
stale target, and preserve an active admin after the transaction. This
coordinates local changes; out-of-band provider changes after verification
remain possible and must be reconciled. No automatic provider mutations.

Test both engines with two connections for demote/demote, recovery/API
promotion, recovery/API deactivation, recovery versus new link/bootstrap,
two recovery attempts, target version drift, expired provider verification,
lock failure and rollback on audit error. No case may grant access based on
an obsolete recovery snapshot.

### 9.5 Provider drift

| Drift | Effect | Detection | Policy |
|---|---|---|---|
| Provider identity deleted/banned, local row active | No new tokens; existing access token works until `exp` (≤ 1 h default; *access-token lifetime is a project setting, not stated in the docs read*) | `reconcile_accounts.py --report` (both packages; read-only by default) | Local deactivation first, then provider change |
| Provider identity exists, no local row | Valid token → `403 account_not_provisioned` (audited) | Report | Link (L) or provision (P), or delete in the dashboard |
| Locally active admin cannot sign in | That admin is locked out | Report; other admins | Other admin acts; if none can, §9.4 |
| Signing key revoked | Tokens signed by it rejected after cache expiry (§10) | — | §10 latency |
| Sign-out | Refresh tokens destroyed; access tokens valid until `exp` (Supabase docs) | — | Per-request role/active check limits impact |

## 10. JWT verification (GV-C05, final proposal)

Keep the issuer/JWKS binding and signature-first checks of `016` §7.
Require asymmetric ES256 or RS256 and `iss`, `aud`, `exp`, `iat`, UUID
`sub`, `role=authenticated`, `session_id`, `is_anonymous=false`. Proposed
clock leeway is 30 seconds on `iat`, `nbf` and `exp` (TP-2). Local role
and active status are checked on each authorized request.

Use a monotonic cache clock. Record `last_success_at` after validation of
a whole usable JWKS response. Record attempt start and outcome separately.
A validated success replaces the key set atomically, including removals.
Fresh means age < 600 seconds; stale may be used for a known cached key
after a failed refresh only, when age < 600 + grace (TP-1, default 1800).
A failure never advances `last_success_at`. Single-flight refresh is
per issuer/process. Concurrent callers await the same bounded attempt.
Attempts start at least 60 seconds apart, including on unknown keys.
An absent, malformed or structurally invalid token still gets its
ordinary 401 before a lookup when that can be determined safely.

| Key/cache case | Outcome |
|---|---|
| Known fresh key | Verify locally; verified claims proceed; invalid signature or claims → 401 |
| Known usable stale key after failed refresh or during its cooldown | Verify as above; at stale boundary → 503 |
| Unknown key after successful refresh; still absent | 401 invalid |
| Unknown key, throttle suppresses refresh, latest attempt succeeded and cache remains fresh | 401 invalid based on the recent successful set |
| Unknown key with refresh failure or cooldown after failure | 503 even if other stale or fresh keys exist |
| Missing cache, expired cache or stale with grace zero, no successful refresh | 503 |
| Successful rotation/revocation response | Replace set immediately; newly present key can verify and removed key is rejected |

503 uses `auth_keys_unavailable` and `Retry-After: 30`; a client can see
another 503 during cooldown. Diagnose with fixed reason classes and server
request ID. Omit the unverified `kid`, receipt token, provider response and
unverified claim values from logs and error bodies. Invalid tokens never
create audit rows. Provider propagation and local cache settings affect
signing-key revocation timing; no end-to-end bound is assumed.
[Supabase signing keys](https://supabase.com/docs/guides/auth/signing-keys).

Run controlled-clock cases starting with successful fetch at t=0: known at
599; failed refresh at 600 then stale-accepted at 601; unknown at 601 under
failed cooldown → 503; unknown at 10 after successful fetch → 401; stale
at 2399 after refresh failure still verifies, at 2400 cannot; grace zero
rejects at 600 on outage. Exercise cold failure and recovery, malformed
key sets, single-flight concurrent misses, a rotation success replacing the
set, and success followed by throttled absent key. Use UTC for JWT claim
checks independently of the monotonic cache clock.

## 11. Frontend identity contract (GV-C04, proposed for M1-D6)

Fixtures: [`../../shared/contracts/m1-identity/`](../../shared/contracts/m1-identity/README.md). Contract version `m1-identity/0.3.0-proposed`. **Provisional**: not frozen until M1-D6 approval, FE/QA review and the WG-3 OpenAPI freeze.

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
| `GET /v1/pending-accounts` *(proposed, ADR7-3; §11.10)* | admin | `?after=<cursor>&limit=<1–100, default 50>` | `200 PendingAccountPage` | `401`, `403 forbidden`, `422 validation_error` (bad cursor/limit), `503 auth_keys_unavailable`, `503 auth_provider_unavailable`, `503 database_unavailable` |

Removed from the OD-B01 M1 portion: login and logout routes (X-09).

**Authorization and validation order (GV-D07).** JSON syntax decoding on
body-taking operations is the sole early validation exception. FastAPI can
decode before route dependencies. Malformed JSON returns a fixed
`422 validation_error` item `{type: "json_invalid", loc: ["body"], msg:
"Malformed JSON."}`, irrespective of credentials; omit parse context,
offset and input. This path performs no resource lookup or audit write.
For syntactically valid requests, the order is bearer verification → active
account → required role → schema/path/query validation → resource lookup.
Missing/invalid auth gives 401; authenticated wrong role gives the same
generic 403 on valid or invalid UUID/query/schema inputs; authorized callers
get 422 on invalid inputs. Invalid path and query parameters must be
validated only after the gate (e.g. dependency-independent raw routing, then
validation). Authorization also precedes any application resource read.
Test the matrix for POST/PATCH malformed and valid JSON and GET invalid UUID
or query, with missing, invalid, wrong-role and authorized callers, plus
existing/nonexistent target parity. A pre-body authorization boundary is
an alternative if uniform precedence becomes an approved requirement.

### 11.3 DTOs (`snake_case`, `extra = forbid` on requests)

| DTO | Fields |
|---|---|
| `Me` | `id` (uuid), `display_name`, `role`, `is_active` (always `true` in a `200`) |
| `User` | `id`, `display_name`, `role`, `is_active`, `created_at`, `updated_at`, `created_by_user_id` (uuid \| null), `deactivated_at` (\| null), `version` (int) |
| `UserPage` | `items: User[]`, `next_after: string \| null` (opaque cursor; ordering `created_at, id`) |
| `UserCreated` | `user: User`, `operation_id: uuid \| null` (null in Package L) |
| `PendingAccount` *(proposed, §11.10)* | `auth_user_id` (uuid), `email` (≤ 254), `provider ∈ {email, google}`, `created_at` (provider creation time, UTC) |
| `PendingAccountPage` *(proposed, §11.10)* | `items: PendingAccount[]`, `next_after: string \| null` (opaque cursor; ordering `created_at, auth_user_id`) |
| `ProvisioningPending` *(P)* | `operation_id`, `state ∈ {requested, auth_created}`, `pending_reason ∈ {provider_outcome, email_verification}`, `retry_after_seconds` (int) |
| `LinkUserRequest` *(L)* | `auth_user_id` (uuid), `expected_email` (email, ≤ 254), `display_name` (1–120 after trim), `role` |
| `CreateUserRequest` *(P)* | `idempotency_key` (UUID v4), `email` (≤ 254), `display_name` (1–120 after trim), `role` |
| `UpdateUserRequest` | `expected_version` (int ≥ 1, required), `display_name?`, `role?`, `is_active?` (at least one) |
| `ErrorEnvelope` | `error`, `message`, `request_id`, `details` (unchanged WG-1 envelope) |
| `ValidationErrorItem` | `type`, `loc`, `msg` (R-04; aligned with issue #3) |

Browser responses omit `auth_user_id`, email, `creation_source`, `bootstrap_slot`, `deactivated_by_user_id`, provider data, audit rows.

**Explicit exception (proposed, ADR7-3).** `PendingAccount` items in `GET /v1/pending-accounts` carry `auth_user_id` and `email`, and only to an active admin. The admin needs both to submit `LinkUserRequest`. No other response carries them, and no response carries any other provider field (§11.10).

Validation locations contain only known schema segments and structural
indexes. For `extra_forbidden`, keep the containing location, e.g. `["body"]`
for a top-level unknown key. For unsafe built-in messages (including parsing
of UUIDs) and JSON decoding, use fixed M1 texts. Preserve safe static or
schema-derived texts. Prohibit raw input, context and unknown property names
anywhere in the serialized response. #3 implements the extra-property rule
at its provisional head; the M1 boundary still owns safe malformed-body and
primitive-error projection and the integrated regression tests.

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
| 409 | **`provisioning_needs_attention`** *(P)* | `{operation_id}` |
| 409 | **`provisioning_abandoned`** *(P)* | `{operation_id}` |
| 422 | `validation_error` | `{errors: ValidationErrorItem[]}` |
| 422 | **`identity_verification_failed`** *(L)* | `{reason}`: `not_found`, `email_mismatch`, `email_unconfirmed`, `banned`, `anonymous` |
| 422 | **`provisioning_rejected`** *(P)* | `{operation_id}` |
| 503 | `auth_keys_unavailable` | `{}` + `Retry-After` |
| 503 | **`auth_provider_unavailable`** | `{}` + `Retry-After` |
| 503 | `database_unavailable` | `{}` |

`202 ProvisioningPending` is a success body, not an error envelope.

### 11.5 Headers, CORS and correlation

- Request: `Authorization: Bearer <access_token>`, `Content-Type: application/json`. No cookies, no `Idempotency-Key` header.
- Response: `X-Request-ID` (server-generated, equals `request_id` in error bodies and in `audit_events`), `Location` on `201`, `Retry-After` on `202` and identity `503` (database delay is illustrative; retry duration remains subject to FE/QA agreement), `WWW-Authenticate: Bearer` on `401`.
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

### 11.10 Pending accounts (proposed under ADR-007 ADR7-3; not approved)

A pending account is a provider identity that may become a GrainVision user
once an admin links it (§8.2). This route only lists. It grants nothing and
changes nothing.

**Route.** `GET /v1/pending-accounts?after=<cursor>&limit=<n>`, admin only.
`limit` is 1–100 and defaults to 50. The §11.2 order applies: bearer
verification → active account → `admin` role → query validation. A
non-admin gets the generic `403 forbidden` whatever the query. The provider
is not called before the role gate.

**Membership.** An identity is listed when all of these hold: email
confirmed; not anonymous; not banned; not deleted; sign-in provider `email`
or `google`; and no `users` row has `auth_user_id` equal to its ID, whether
active or inactive. A deactivated user is therefore never pending.

**Ordering and continuation.** Items are ordered by `created_at`, then
`auth_user_id`, ascending. `next_after` follows §11.7. It is an opaque
base64url key for the last item returned, and the next page returns only
items strictly after that key. `next_after = null` on the last page. Each
request recomputes the set, so an identity linked, banned or deleted between
pages drops out. A new registration appears after earlier items, and no
identity is returned twice in one traversal.

**Maximum.** Each request reads at most **1,000** provider identities
(`AuthAdminPort.list_users`, ten pages of 100). That bound is part of this
contract. Raising it is a contract change.

**Failure (fail closed, never a partial page).** Each of these returns
`503 auth_provider_unavailable` with `Retry-After: 30` and `details: {}`:

- provider timeout, transport error or non-success status;
- an unparseable response, or a listed identity missing a field needed for
  the membership test;
- the provider still reports more identities after 1,000 have been read.
  The listing is then incomplete. The server logs diagnostic class
  `pending_scan_bound_exceeded`, and an operator must act; a retry does not
  help.

A failed linked-ID lookup returns `503 database_unavailable`. Key failures
return `503 auth_keys_unavailable`. A malformed cursor or out-of-range limit
returns `422 validation_error` (§11.4) to an admin.

**Privacy and logging.**

- A `200` response carries `Cache-Control: no-store`.
- Only the four `PendingAccount` fields leave the server. Provider metadata,
  role metadata, provider error text, status bodies and the server-only
  secret key never do.
- Logs and diagnostics record the request ID, error class and counts (read,
  listed). They never record emails, provider IDs, provider response bodies
  or the key.
- A successful list writes no audit event, like other admin reads. Denials
  follow §7.2.

**Interfaces.** `AuthAdminPort.list_users(page, per_page)` is read-only. It
uses the same server-only key and timeout as `get_user`, and it returns
identity summaries plus "more pages exist", or a typed unavailable outcome.
`UserRepository.linked_auth_uids(uids)` returns the subset of IDs that
already have a row, in one query. Neither needs a table or a migration.

**Fixtures:** `pending-accounts-200-admin`, `pending-accounts-403-operator`
and `pending-accounts-503-provider-unavailable` in
[`m1-identity`](../../shared/contracts/m1-identity/README.md).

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

**Later hosted deployment (separate written authorization, not M1):** session pooler port 5432; `sslmode=verify-full` + Supabase root certificate; migrations as the platform owner; cluster owner pre-provisions `gv_runtime` under §6.4 and later provisions `gv_api.<project-ref>`; Data API off; public sign-up and anonymous sign-in off; asymmetric signing key active; sanitized catalog evidence (owners, effective ACLs, default privileges, RLS, role attributes), issuer/JWKS smoke test, append-only audit smoke test with synthetic data (`014` evidence items 1–4).

## 13. Owner decision packet

D7 and D9 are ready as scope decisions. Other choices need the evidence
below before exact-head approval. [Review dispositions](023-m1-identity-review-corrections.md).

| Decision and question | Options and recommendation | Impact, effort and evidence |
|---|---|---|
| D1 / M1 PD-03. Which identity records belong in M1? | Corrected users and audit tables, or historical alternatives. Recommend corrected §7 for honest attribution and versioned lifecycle. P is conditional on D4–D6. Defer later PD-03 work | Two base tables, moderate two-engine work. FE User/version; security stable provenance and local roles. Require FK, timestamp, CHECK and recovery tests |
| D2 / M1 PD-04. Where should audit protection live? | Recommend triggers plus restricted grants over application-only discipline | DB migration work, no FE change. Protects writes/deletes, with false inserts possible under compromised runtime. Require rollback, replace, truncate and actual-login tests |
| D3 / TP-4. Who manages runtime roles? | Recommend dedicated gv with pre-provisioned retained shared role. Alternatives are public with revokes or a separate cluster-wide role coordination mechanism | Moderate DB bootstrap/reflection work, no FE change. Reduces role race and ownership risk. Require two-database setup/cleanup and drift proof |
| D4–D6 / TP-3. Who provisions accounts and which contract freezes? | Decide L together (no P table, conditional link, UID/email UI) or P (durable table, server provisioning and pending confirmation). Recommend L. For P prefer body idempotency key over header for consistency and simpler CORS | L 2 M1/19 Gate 1, low app effort, authorized provider operator required. P 3/20, retains email, adds provider workflow and pending UI. Both add 10 at Gate 3A. Require replay, privacy/422, FE/QA and independent review. P also needs atomic marker and first-sign-in proof |
| D7. Separate human and device auth? | Recommend human M1/device M4. Combined WG-4 binds human access to OD-17 | Low scope effort. Keep device DB/FE surface outside M1; verify routes and notify Edge |
| D8. How should a stranded admin recover? | Recommend audited CLI with shared guard and proposed 60-second verification window. Historical refusal or manual SQL risks lockout or weak attribution | DB version recheck and serialization, moderate QA, no FE change. Require API/CLI race and provider-uncertain refusal tests |
| D9. Is dispatch local-only? | Recommend isolated SQLite/PostgreSQL and fake provider/issuer. Hosted initialization is separately authorized | No hosted DB or real FE accounts, low scope overhead. Require 021 guards and separate SHA-specific dispatch |
| TP-1. How long may cached keys survive outage? | Recommend 1800 seconds within proposed 0–1800. Shorter grace trades availability for reduced stale-key acceptance | No DB change; FE handles 503. Require controlled-clock and rotation scenarios |
| TP-2. How much JWT clock skew? | Recommend 30 seconds within 0–60. Wider leeway accepts wider time windows | No DB change; FE sees expiry 401. Require claim-time boundary tests |
| TP-5. Should prod app refuse migration credentials? | Recommend refusal over warning and separate credential/process ownership | Low configuration effort, no FE change, reduced privilege exposure. Require #3 safety evidence and scoped dispatch |
| TP-6. Which request ID correlates HTTP and audit? | Recommend server-generated over client-provided IDs for integrity | DB audit ID and FE error display. Require middleware/error/preflight correlation evidence |

L suffices when an authorized operator can invite the initial team and
hand verified UIDs to GrainVision admins through an approved channel. It
supports active local roles, blinded-evaluator gating, audit and recovery.
The blueprint does not require backend-managed onboarding for the
software-first research MVP. P improves operator independence and pending
UI but adds provider fencing, personal data retention and operational
reconciliation. Defer it to an approved additive revision if operator
access or account volume later makes application-managed onboarding
necessary. FE/QA and the owner still decide D4–D6 together.

## 14. Parallel implementation handoff (not dispatched)

### 14.1 Ownership

The [shared interface](024-m1-identity-implementation-interface.md) assigns
single owners for migrations, lockfile, shared errors and the reviewed stub.

### 14.2 Interfaces

Review the neutral records, UoW, provider ports and package-specific
operations before merging the interface stub.

### 14.3 Mocking boundaries and fixtures

Use the selected package's examples, transactional fake repositories, local
issuer, fake provider and controlled clocks. Actual two-engine and provider
evidence follows dispatch and any required separate authorization.

### 14.4 Prerequisites

The [per-issue delivery matrix](024-m1-identity-implementation-interface.md#ownership-and-concurrent-delivery)
separates development start, merge dependencies and final integration.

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
