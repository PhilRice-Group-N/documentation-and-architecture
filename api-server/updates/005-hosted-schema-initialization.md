# 005 — Hosted Supabase schema-only initialization through `0001_identity`

## Metadata

| Field | Value |
|---|---|
| Date | 2026-12-05 (Manila) |
| Source repository and release | `PhilRice-Group-N/api-server@85ac4b9` (`main`) |
| Issue and PRs | [Issue #8](https://github.com/PhilRice-Group-N/api-server/issues/8) (`BE-M1-07`, **remains open**). [PR #30](https://github.com/PhilRice-Group-N/api-server/pull/30): hosted opt-in for the provisioning scripts, merged at `1c98b81`. [PR #31](https://github.com/PhilRice-Group-N/api-server/pull/31): Supabase membership and logging compatibility, merged at `85ac4b9` |
| Target | Supabase development project `rorrrqisjaaskztsdcdx`, PostgreSQL 17.12, shared session pooler (port 5432) |
| Specification | `project-blueprint@4cc303d`. `documentation-and-architecture@7db4c22`: [022 §6](../plans/022-m1-identity-design-reconciliation.md#6-database-principals-privileges-and-rls-gv-c01-final-proposal), including the 2026-12-05 owner amendments in §6.4; [migration strategy](../database/migration-strategy.md); [Supabase integration](../architecture/supabase-integration.md) |
| Authorization | [Owner written authorization, schema-only through `0001_identity`](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7434042353). It covers the #7 dependency for this step only. This is **not** M1 hosted acceptance. |
| Operator | The backend leader's workstation, running Claude Code with the owner's credentials. Credentials were held only in git-ignored local files with mode `0600`. |
| Status | **Implemented and verified.** The schema is initialized at `0001_identity`. Issue #8's remaining integration requirements are open. |

## Summary

`alembic upgrade 0001_identity` ran from `api-server@85ac4b9` and created the following on the hosted development database:
- schema `gv`, with `gv.users` and `gv.audit_events`;
- their constraints, indexes, append-only and immutability triggers, grants and RLS policies;
- `public.alembic_version`.

The cluster-operator step created the `gv_runtime` group, and the restricted login `gv_api` was provisioned, both through the reviewed scripts in hosted mode. No SQL Editor, Table Editor, Supabase CLI, Storage, research data or later-milestone table was used. Supabase-managed schemas were not touched.

## Sequence and findings

1. **Read-only preflight (passed).**
   - PostgreSQL was 17.12.
   - There was no `gv` schema, no `public.alembic_version`, no table in `public` and no `gv_*` role, so nothing could be overwritten.
   - The pooler connection used client TLS with `sslmode=verify-full` and the project root certificate. A negative control with a different CA was refused.
   - The JWKS endpoint publishes an ES256/P-256 key.
   - The owner confirmed in the dashboard that the Data API is off, sign-ups and anonymous sign-ins are off, and only email is enabled. The agent did not verify these.
2. **`gv_runtime`.** Created with `scripts.provision_runtime_group --hosted --authorization-ref <Issue #8 authorization>`. Attributes: `NOLOGIN`, no superuser, createdb, createrole, replication or bypassrls.
3. **First `alembic upgrade` (refused, fail-closed).** On PostgreSQL 16+, the non-superuser migration owner `postgres` automatically receives `ADMIN` on the role it creates: grantor OID 10 (`supabase_admin`), `INHERIT FALSE`, `SET FALSE`. The approved preflight rejected that membership, and the transaction rolled back with no objects created. The owner approved a narrow amendment to 022 §6.4 (docs PR #12). The amendment allows exactly that membership. Docs PR #13 added a fail-closed logging-parameter rule for non-superuser login provisioning: `log_min_duration_sample` and `log_transaction_sample_rate` cannot be set by `postgres` on Supabase but are already at their safe values. PR #31 implemented both.
4. **Second `alembic upgrade 0001_identity` (passed).** The `gv_runtime` state was re-verified unchanged first. Alembic ran `0000_baseline` and then `0001_identity`.
5. **`gv_api`.** Provisioned with `scripts.provision_db_login --role gv_api --hosted --authorization-ref <same> --password-fd`. The password was randomly generated and written only to the local git-ignored secret file. It was never placed in argv, output or logs.

## Verification results

| Check | Result |
|---|---|
| Alembic revision | `alembic current`: `0001_identity (head)` |
| Drift | `alembic check`: `No new upgrade operations detected.` |
| Tables | `gv.audit_events` and `gv.users`, owner `postgres`, RLS enabled (not forced), 0 rows |
| Constraints | `gv.users`: 1 PK, 2 unique, 2 FK, 11 CHECK. `gv.audit_events`: 1 PK, 5 CHECK |
| Indexes | `users` 5, `audit_events` 4 |
| Triggers | `users_protect_update`, `users_protect_rows`, `users_no_truncate`, `audit_events_protect_rows`, `audit_events_no_truncate` |
| RLS policies (all `TO gv_runtime`) | `users_rt_select`, `users_rt_insert`, `users_rt_update`, `audit_rt_select`, `audit_rt_insert` |
| `gv_runtime` grants | `users`: `SELECT, INSERT`, plus column `UPDATE` on `display_name, role, is_active, updated_at, deactivated_at, deactivated_by_user_id, version`. `audit_events`: `SELECT, INSERT`. `public.alembic_version`: `SELECT` |
| Platform roles | `PUBLIC`, `anon`, `authenticated` and `service_role` hold **0** privileges on the `gv` schema, its tables and its functions (`aclexplode`) |
| `gv_api` | `LOGIN INHERIT`, no superuser, createdb, createrole, replication or bypassrls, `CONNECTION LIMIT 20`. Its only membership is `gv_runtime` (no admin, inherit on). It owns nothing |
| Runtime behavior as `gv_api` over verified TLS | Allowed and succeeded: insert and select users, a permitted column update with version +1, audit insert. Refused: immutable `auth_user_id` update (42501), version skip (P0001 trigger), user delete, audit update, delete and truncate, `CREATE` in `gv` and `public`, `SET ROLE postgres`, `DISABLE TRIGGER`, and writes to `alembic_version` (all 42501) |
| Synthetic data | One synthetic user and one synthetic audit event were inserted inside a transaction that was **rolled back**. Both tables were confirmed at 0 rows afterwards |
| FastAPI connectivity | `uvicorn app.main:create_app` from `85ac4b9`, with only `GV_DATABASE_URL` (`gv_api`) set and no migration URL in the process: `GET /v1/health` returned HTTP 200 with `database_reachable: true`, `alembic_current_revision` and `alembic_head_revision` both `0001_identity`, and `alembic_up_to_date: true`. The server log contained no credential material |
| CI | Post-merge `main` CI passed for [`1c98b81`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47496430925) and [`85ac4b9`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47500176979) |

## Review status

- PR #30: a separate Codex session reviewed it and found [2 findings](https://github.com/PhilRice-Group-N/api-server/pull/30#pullrequestreview-6201376264), which were [resolved](https://github.com/PhilRice-Group-N/api-server/pull/30#pullrequestreview-6201406480).
- PR #31: **no AI review verdict was posted before the owner merged it manually.** Before the hosted run, Claude, the coordinating agent, read the merged `0001_identity` predicate and the logging fallback. Each matches the approved amendment. This is not an independent review.
- No GitHub human peer approval exists for PR #30 or PR #31. AI technical review is not human approval.

## Security note

During the first preflight attempt, the earlier database password was exposed in the local agent session transcript, because of an unquoted env-file line. It was not exposed in Git, GitHub or logs. The owner reset it before any hosted connection, and the previous credential is revoked. Credential files are now read only by a non-executing parser.

## Known limitations and remaining work

- This is a schema-only initialization. It is not M1 hosted acceptance. Issue #8 stays open for its remaining integration requirements, including issuer and JWKS verification with a real token, bootstrap, and the #7 local M1 acceptance.
- The dashboard settings were confirmed by the owner and not verified by the agent.
- The local `gv_api` credential must be rotated with `provision_db_login --hosted` if the workstation or file is ever exposed.
