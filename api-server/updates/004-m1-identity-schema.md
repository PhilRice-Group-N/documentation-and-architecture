# 004 — M1 identity and audit schema (Package L)

## Metadata

| Field | Value |
|---|---|
| Date | 2026-12-05 (Manila) |
| Source repository and branches | `PhilRice-Group-N/api-server`: `feat/4-m1-identity-interface-stub` → `main` (shared interface), `feat/4-m1-identity-schema` → `main` (schema) |
| Issue and PRs | [Issue #4](https://github.com/PhilRice-Group-N/api-server/issues/4) (`BE-M1-03`). [PR #28](https://github.com/PhilRice-Group-N/api-server/pull/28) shared interface. [PR #29](https://github.com/PhilRice-Group-N/api-server/pull/29) schema implementation |
| Implementation commits | Interface: `d30a1d1`, `e0a32dd` (merged at [`8e671ff3eb35fd24c866d6417b8cdd2d8df7ce38`](https://github.com/PhilRice-Group-N/api-server/commit/8e671ff3eb35fd24c866d6417b8cdd2d8df7ce38)). Schema: `d00c58f`, [`7eea889c75b14699b5914dd426e3304079252d73`](https://github.com/PhilRice-Group-N/api-server/commit/7eea889c75b14699b5914dd426e3304079252d73) (merged at [`40e2e43f9d1afdd05683c2d6ec3048a35807c48b`](https://github.com/PhilRice-Group-N/api-server/commit/40e2e43f9d1afdd05683c2d6ec3048a35807c48b), 2026-12-05 07:11:36 UTC) |
| Specification | Requirements `project-blueprint@4cc303d8baee68ce56d3505f91c78cf3b560929d`. Design `documentation-and-architecture@a3d35296c88ce0b5d6b3471f06e1d413f702316e`: [022](../plans/022-m1-identity-design-reconciliation.md), [024](../plans/024-m1-identity-implementation-interface.md), [025](../plans/025-m1-identity-finalization-record.md), [026](../plans/026-m1-owner-decision-record.md) (Package L), [data dictionary §7.A/§7.K](../database/data-dictionary.md) |
| Authorization | [Owner written authorization for #4](https://github.com/PhilRice-Group-N/api-server/issues/4#issuecomment-7416479843). [Backend leader interface decision](https://github.com/PhilRice-Group-N/api-server/pull/28#issuecomment-7416805059). [`detail_json` responsibility clarification](https://github.com/PhilRice-Group-N/api-server/issues/4#issuecomment-7417032494) |
| Status | **Independently verified (Codex) and merged.** No GitHub approval review exists for PR #28 or PR #29. Both were merged manually by the owner account `jones21312321313213`. |

## Summary of changes

- **Shared interface (PR #28).** `app/domain/identity_contract.py` adds the Package L types and the repository and unit-of-work ports from 024. The backend leader approved a correction for 022 §9.1: `UserRepository.update_if_version(..., *, actor_user_id: UUID | None)`. Deactivation records the authenticated caller's `users.id`. Authorized system recovery may pass `None`. Reactivation clears both deactivation fields. The ID never comes from the request body.
- **Alembic revision `0001_identity`** (down revision `0000_baseline`) creates `gv.users` and `gv.audit_events` as specified in data dictionary §7.A/§7.K. It also adds:
  - application-generated UUIDs and UTC timestamps;
  - user triggers that block immutable-field changes and deletes and require each version increment to be exactly 1;
  - append-only audit triggers that block update and delete, plus truncate on PostgreSQL, and block SQLite `REPLACE`.

  On PostgreSQL the migration also:
  - checks that the pre-provisioned `gv_runtime` group exists and is configured correctly, and fails closed if it is missing, misconfigured or has effective `CREATE` on `public`;
  - grants column-limited table privileges;
  - enables RLS with the named `gv_runtime` policies;
  - gives the runtime read access to `public.alembic_version`.

  SQLite uses `schema_translate_map={"gv": None}`. Alembic discovery allows only `gv`, keeps the version table in `public`, and continues to ignore Supabase-managed schemas. The #3 URL validation in `alembic/env.py` is preserved.
- **Persistence:** ORM models in `app/models/identity.py`, repositories in `app/repositories/identity.py`, and the database unit of work in `app/db/identity.py`. The administrator guard takes a fixed advisory lock under READ COMMITTED on PostgreSQL and uses `BEGIN IMMEDIATE` on SQLite. `tests/fakes/` holds the transaction-faithful storage fake for #5 and #6.
- **Local operator scripts:** `scripts/provision_runtime_group.py` and `scripts/provision_db_login.py`, protected by loopback guards. Compose and CI run them before `alembic upgrade`.
- **`audit_events.detail_json`:** #4 stores this column. The per-action key allowlist, the 4 KiB limit and the sensitive-data rules stay required and are owned by #5 (shared validator, `auth.*`/`authz.*`) and #6 (`user.*`/`system.*`), as the clarification above records.
- **Not included:** `account_provisioning` (Package P is deferred), routes, JWT verification, the provider adapter and the lifecycle CLIs. No new dependencies were added. No hosted Supabase operation was performed.

## Review findings and disposition

A separate Codex reviewer session, which did not write the implementation, reviewed PR #29 ([review at `d00c58f`](https://github.com/PhilRice-Group-N/api-server/pull/29#pullrequestreview-6192735477)). Commit `7eea889` addressed all four findings, and a targeted re-review confirmed them resolved ([verdict](https://github.com/PhilRice-Group-N/api-server/pull/29#pullrequestreview-6192855658)).

| Finding | Correction |
|---|---|
| [Major: effective `CREATE` on `public`](https://github.com/PhilRice-Group-N/api-server/pull/29#discussion_r4802663339) | The upgrade refuses to run, with a clear diagnostic, when `gv_runtime` has effective `CREATE` on `public`. Platform ACLs are preserved. |
| [Major: fake audit entity pair](https://github.com/PhilRice-Group-N/api-server/pull/29#discussion_r4802663356) | The fake enforces `ck_audit_entity` and rolls back like SQL. The same case is tested on the fake and on both engines. |
| [Minor: fail-closed migration tests](https://github.com/PhilRice-Group-N/api-server/pull/29#discussion_r4802663372) | New PostgreSQL tests use a missing and a mismatched `gv_runtime`. They assert that the upgrade fails and that no `gv` objects remain (022 §6.4). |
| [Minor: platform-role ACLs](https://github.com/PhilRice-Group-N/api-server/pull/29#discussion_r4802663385) | The test seeds synthetic platform defaults, then asserts that platform principals get no access to the schema, tables or trigger functions (022 §6.2). |

These were AI technical reviews, published through the owner's GitHub account. They are not independent human peer approval.

## Testing results

**Evidence class:** Software Fixtures. Only synthetic data, local SQLite and disposable loopback PostgreSQL 17 were used. Python 3.12, SQLAlchemy 2.0.58, psycopg 3.3.9.

| Evidence | Result |
|---|---|
| Migration round trip on SQLite WAL and PostgreSQL 17 | `0000_baseline → 0001_identity`, no-diff autogenerate, downgrade, re-upgrade, no diff. Injected drift was detected. Unrelated `public` and Supabase-schema objects were ignored. |
| Implementer run at `d00c58f` | Ruff lint and format passed. `pytest -v`: **207 passed**, 0 skipped. |
| Implementer run at `7eea889` | Ruff passed. `pytest -v`: **214 passed**, 0 skipped, including 11 SQLite and 19 PostgreSQL 17 database cases. |
| Independent Codex review at `d00c58f`, then targeted re-review at `7eea889` | 207 passed, then 32 affected tests passed, on SQLite WAL and PostgreSQL 17. |
| Restricted `gv_runtime` login | Allowed reads and writes, CAS and savepoints succeeded. Refused: `CREATE`, `SET ROLE`, `DISABLE TRIGGER`, immutable-field updates, writes to `alembic_version`, and audit update, delete and truncate. The named RLS policies and exact column grants were verified. Health read `0001_identity`. |
| Concurrency and role lifecycle | Both engines passed the two-connection admin-guard race. Two-database setup and cleanup kept the shared group role. Login rotation was verified. |
| Disposable Compose startup | Both provisioners ran before Alembic. Health returned `alembic_current_revision: 0001_identity`, `alembic_up_to_date: true`. |
| [Pre-merge PR CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/47378166339) at `7eea889` | `lint-and-test` and `docker-build` passed. |
| [Post-merge `main` CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/47492786255) at `40e2e43` | `lint-and-test` passed (Ruff; **214 passed**, 10 warnings, on SQLite and PostgreSQL 17.12) and `docker-build` passed. |

The merge commit `40e2e43` has parents `8e671ff` and `7eea889`. Its tree, `aca0274faa8cd7d981eec5b368df598ad6c83c42`, is identical to the reviewed head's tree, so the merge introduced no unreviewed changes.

## Integration impact

- Issues #5 and #6 consume `app/domain/identity_contract.py`, the repositories and unit of work, and the storage fake. Shared interface changes need agreement from all three owners. Schema changes go through #4.
- Local and CI PostgreSQL now need `gv_runtime` provisioned before `alembic upgrade`. Compose and CI do this automatically.

## Known limitations

- The per-action `detail_json` validation is not implemented yet. #5 and #6 own it. Until then, only validated callers may append audit events.
- Hosted Supabase migration and role provisioning were not executed. They need separate written authorization.
- No human peer approval review exists for PR #28 or PR #29.
