# 006 — M1 integration verification, pending accounts and contract conformance (BE-M1-06)

## Metadata

| Field | Value |
|---|---|
| Date | 2026-12-06 (Manila) |
| Source repository and branches | `PhilRice-Group-N/api-server`: `jones21312321313213/Issue-7` → `main` (PR #35); `jones21312321313213/Issue-7-pending-accounts` → `main` (PR #37) |
| Issue and PRs | [Issue #7](https://github.com/PhilRice-Group-N/api-server/issues/7) (`BE-M1-06`). [PR #35](https://github.com/PhilRice-Group-N/api-server/pull/35): local M1 integration verification and minimal fixes. [PR #37](https://github.com/PhilRice-Group-N/api-server/pull/37): pending accounts and `m1-identity` contract conformance |
| Implementation commits | PR #35: `22c9ce4`, `867413dc532865347b04a7cfa9445f7c9088ee15` (final head), merged at [`11521dbbe40d7042f25b98e895ddbc2117633124`](https://github.com/PhilRice-Group-N/api-server/commit/11521dbbe40d7042f25b98e895ddbc2117633124). PR #37: `91cb5e9`, `f7b936b`, `4d441e282b46eec5d38aee8e3f662752dbbf1589` (final head), merged at [`279a1344e0af53f85ca9ed13ed1297e79a16cde5`](https://github.com/PhilRice-Group-N/api-server/commit/279a1344e0af53f85ca9ed13ed1297e79a16cde5) |
| Specification | Requirements `project-blueprint@4cc303d8baee68ce56d3505f91c78cf3b560929d`. Design `documentation-and-architecture@7976e1274e283d8eb84b1996187aee7d02ceac10`: [016 §11](../plans/016-corrected-m1-implementation-readiness.md#11-m1-implementation-acceptance-criteria) (AC1–AC9), [022](../plans/022-m1-identity-design-reconciliation.md) §7.2 and §11 (§11.10 pending accounts), [026](../plans/026-m1-owner-decision-record.md) (Package L), [ADR-007](../../shared/decisions/ADR-007-frontend-backend-alignment.md) ADR7-3 and ADR7-4 Option A. Fixtures: `shared/contracts/m1-identity` `0.3.0-proposed`, vendored from `7b428af490c287fd38f2d9f22d0a2a5c6281bf8d` (byte-identical to `7976e12`) |
| Authorization | [Owner dispatch for local M1 integration](https://github.com/PhilRice-Group-N/api-server/issues/7#issuecomment-7450856260). [Owner implementation exception](https://github.com/PhilRice-Group-N/api-server/issues/7#issuecomment-7455209566): the remaining local M1 work started before the ADR-007 frontend and QA reviews. The exception is **not** approval on their behalf. Owner-revised Issue #7 acceptance boundary: see [Acceptance boundary](#acceptance-boundary) |
| Review evidence | PR #35: AI technical reviews [6208295240](https://github.com/PhilRice-Group-N/api-server/pull/35#pullrequestreview-6208295240) (changes required: 2 × P2) and [6208471995](https://github.com/PhilRice-Group-N/api-server/pull/35#pullrequestreview-6208471995); human approval by `curlyliii` [6208475215](https://github.com/PhilRice-Group-N/api-server/pull/35#pullrequestreview-6208475215) on `867413d`. PR #37: Codex AI review [6210132340](https://github.com/PhilRice-Group-N/api-server/pull/37#pullrequestreview-6210132340) (changes required: 3 blocking); focused AI re-review [6210201848](https://github.com/PhilRice-Group-N/api-server/pull/37#pullrequestreview-6210201848) (LGTM); human approval by `everything73211` [6210227254](https://github.com/PhilRice-Group-N/api-server/pull/37#pullrequestreview-6210227254) on `4d441e2`. AI reviews are not human approvals. Both PRs were merged by their author account `jones21312321313213` after one other teammate's approval |
| Post-merge verification | `main` CI [run 47609632991](https://github.com/PhilRice-Group-N/api-server/actions/runs/47609632991) at `11521db`: 381 passed. `main` CI [run 47642008123](https://github.com/PhilRice-Group-N/api-server/actions/runs/47642008123) at `279a134`: **516 passed** (SQLite WAL + PostgreSQL 17), Ruff clean, Docker build, `container_uid=999`, `torch_absent=ok` |
| Related objectives and tasks | DO-3.1, DO-3.2, DO-4.1 / BE-OBJ-01; GV-ARCH-03, GV-API-01, GV-TEST-01 |
| Status | **Independently verified (AI) and merged, with human peer approval.** Local backend M1 accepted by the owner under the revised Issue #7 boundary. FE/QA verification and ADR-007 approvals are deferred (see below) |

## Summary of changes

PR #35 checked the merged M1 Package L implementation (#2–#6) against Proposal 016 §11 AC1–AC9 on SQLite and local PostgreSQL 17, using the real runtime login. It added a cross-slice integration suite and fixed five integration defects. PR #37 added the admin-only `GET /v1/pending-accounts` route from 022 §11.10 and the provider and repository ports it needs. It also vendored the `m1-identity` fixtures and replays every applicable fixture against the real app. Replaying them exposed three more defects, which PR #37 fixed. No migration, table, dependency or hosted operation was added.

## Technical implementation changes

**PR #35: integration fixes**
- A `PATCH` stale-version denial audit used action `user.updated` with `detail.reason`, which the allowlist rejects, so the audit row was silently lost. It is now `authz.forbidden` with `reason=version_conflict`.
- `PATCH` and `POST /v1/users` (link) now validate the display name's 1–120 character bound *after* NFC normalization. The NFC expansion case returned 500 and now returns `422 validation_error`.
- Malformed JSON returns `422` with `loc: ["body"]` and `msg: "Malformed JSON."` (022 §11.2 / 025 §2 N-02).
- `/v1/users*` declare HTTPBearer security in OpenAPI and expose `allowed_roles` for the route-inventory test.

**PR #37: pending accounts and conformance**
- `GET /v1/pending-accounts?after=&limit=`, admin only. **ADR7-3 still needs frontend and QA approval; see Deferred.**
  - Checks run in this order: bearer → active → `admin` → query validation. The provider is not called before the role gate.
  - Membership: email confirmed, not anonymous, banned or deleted, provider `email` or `google`, and no `users` row, active or inactive.
  - Ordering is `(created_at, auth_user_id)`. The cursor is opaque base64url and strictly-after, and `limit` is 1–100 with a default of 50.
  - At most **1,000 provider identities are read** per request. Every returned item counts, duplicates included.
  - It fails closed with `503 auth_provider_unavailable`, `Retry-After: 30` and `details: {}` on any of these:
    - a provider error or timeout;
    - an unparseable or invalid page or identity;
    - an oversized page;
    - more than 1,000 identities (diagnostic `pending_scan_bound_exceeded`).
  - A linked-ID lookup failure returns `503 database_unavailable`. It never returns a partial page.
  - A `200` carries `Cache-Control: no-store` and only the four `PendingAccount` fields. Logs carry counts only, and a successful list writes no audit event.
- `AuthAdminPort.list_users(page, per_page)`, read-only, implemented in `FakeAuthAdmin`. `UserRepository.linked_auth_uids(uids)` runs one query.
- **ADR7-4 Option A:** there is no deny endpoint, migration or new audit action.
- **Fixes from the fixture replay:**
  - A syntactically malformed bearer token now gets `401` with `details.reason = "malformed"` (022 §11). It used to get `invalid`.
  - `PATCH` success audit rows (`user.updated`, `user.role_changed`, `user.deactivated`, `user.reactivated`) now record `detail_json = {"version": N}` (022 §7.2; `audit-correlation` fixture).
  - `alembic/env.py` uses `fileConfig(..., disable_existing_loggers=False)`. Before, running migrations in tests disabled application loggers, so the `caplog`-based privacy checks could pass without capturing anything. They now capture real records and fail on a planted leak.
- `tests/contracts/m1-identity/`: the vendored manifest, fixtures, `SOURCE_COMMIT` and `CONFORMANCE.md` (the comparison rules).

## Contract conformance

- All 63 manifest SHA-256 entries match the vendored files.
- The 61 fixtures split into **48 replayed** and **13 excluded**:
  - **Replayed:** all 36 `common` fixtures and all 12 Package L fixtures, including the 6 JWKS cooldown and grace-period fixtures (on a controlled clock). Database-backed fixtures run on both engines.
  - **Excluded:** the 13 Package P fixtures, because Package P is deferred by 026.
- Status, `error`, `details`, the request-ID format and contract headers are compared exactly.
- A validation `msg` that the contract spells out is compared exactly (`json_invalid` → `"Malformed JSON."`).

### Required fixture clarifications (follow-up in `shared/contracts/m1-identity`; not changed here)

| Item | Fixture text | Normative source | Implementation |
|---|---|---|---|
| Outer error `message` wording | Specific sentences (e.g. "You do not have permission to perform this action.") | `api-design.md`: `message` is "safe human text"; ADR7-7: the frontend owns the wording | Different safe text. The README should mark outer messages as illustrative, apart from explicitly specified texts |
| Timestamp precision | Always six fractional digits (`.000000Z`) | 022: RFC 3339 UTC `Z`; "clients must accept 0–6 fractional digits" | Trailing zero microseconds are omitted. The README should say that values, not the digit count, are normative |
| `/v1/users` cursor encoding | `users-list-200-last-page` embeds a `v1|ts|uuid` cursor | 022 §11.7: cursors are opaque base64url | A different valid encoding. The fixture should be read as an opaque example |

These are clarifications to a proposed contract. They are not contract changes and need no backend change. They are published together with the final contract version.

## Testing results

- **Suites:** `ruff check .`, `ruff format --check .`, and `pytest -rs` against SQLite WAL and local Docker PostgreSQL 17 (`postgres:17-alpine`) through the restricted `gv_api_test_*` runtime login. Docker image build with non-root and torch checks.
- **Observed:**
  - PR #35: 368 passed at the `86f7f21` baseline; 381 passed at `867413d`.
  - PR #37: 516 passed, 0 failed, 0 skipped at `4d441e2`.
  - Post-merge `main`: 381 at `11521db` and 516 at `279a134`. Ruff is clean, `container_uid=999` and `torch_absent=ok`.
  - Independent local checks:
    - Codex re-ran the full suite at `f7b936b` (511 passed).
    - The focused re-review re-ran the affected suites at `4d441e2` (202 passed).
- **Acceptance criteria (016 §11, Package L):**
  - AC1–AC9 pass. AC4 is the Package L equivalent; the Package P provisioning-operation cases are N/A.
  - The local pending → link → access → deactivated flow passes on both engines.
- **Evidence class:** Software fixtures. Environment: Python 3.12, FastAPI 0.165.0, SQLAlchemy 2.0.58, Alembic 1.20.1, Pydantic 2.14.4, psycopg 3.3.9, PostgreSQL 17.

## Acceptance boundary

The project owner revised Issue #7's acceptance boundary to **local backend M1 only**. The cross-team requirements below are deferred, not satisfied. Backend acceptance covers the merged implementation at `279a1344e0af53f85ca9ed13ed1297e79a16cde5`. It does **not** constitute or imply any of the following:
- ADR-007 frontend, QA or owner approvals;
- the D6 route freeze;
- a final `m1-identity` contract version;
- FE/QA integration verification;
- hosted integration (#8, Gate C);
- Gate 0 or Gate 1.

`GET /v1/pending-accounts` is implemented against a **proposed** contract (ADR7-3). Consumers must treat it as provisional until it is approved and frozen.

## Deferred cross-team requirements and tracking

| Requirement | Tracked in |
|---|---|
| ADR-007 GitHub confirmations: frontend (ADR7-7, -1, -2, -3, -4), QA (ADR7-1, -2, -3; the team must first confirm the QA GitHub login, as 025's `@sphynxxx` matches no member), owner §2 confirmation; sign-off table corrections | [api-server#12](https://github.com/PhilRice-Group-N/api-server/issues/12) (contract freeze prerequisite) |
| D6 route freeze and final `m1-identity` version publication, including the fixture clarifications above | [api-server#12](https://github.com/PhilRice-Group-N/api-server/issues/12) |
| Frontend pending-account list and approval UI against local api-server | [web-dashboard#5](https://github.com/PhilRice-Group-N/web-dashboard/issues/5) |
| FE/QA integration verification (fixtures and the local sign-up → pending → approve → access flow), QA report in `qa/` | [web-dashboard#5](https://github.com/PhilRice-Group-N/web-dashboard/issues/5), and a precondition in [api-server#8](https://github.com/PhilRice-Group-N/api-server/issues/8) (ADR7-5 Gate C condition 2) |
| ADR-007 §8 documentation updates (025, 026, `APPROVALS.md`, `api-design.md` §7.3, `authentication-and-authorization.md`) | With the approvals above (api-server#12) |

## Known issues and limitations

- **No real Supabase Auth Admin HTTP adapter.** Only `FakeAuthAdmin` exists, for both `get_user` and `list_users`. The real adapter belongs to hosted integration (#8 / Gate C) and needs separate written authorization.
- **Package P is deferred**, so its 13 fixtures are not exercised.
- **Pending-account sign-up is simulated** locally through provider fixtures. There is no local Supabase Auth stack.
- **`pending-accounts-200-admin` replay compares the cursor byte for byte.** Cursors are opaque, so this is stricter than needed. Non-blocking.
- **Test warnings rose to 30.** They are the same three deprecation warnings (Starlette, httpx test client, punycode), repeated across more tests.
- **`APPROVALS.md` still has stale statements** ("route freeze final", "M1 is NOT authorized"). They are corrected with the ADR-007 §8 updates.

## Remaining work

- The deferred cross-team requirements above.
- M2 (#9, #10) needs its own design decisions and dispatch.
- Hosted M1 (#8) stays blocked pending separate written authorization and the Gate C conditions.

## Related architecture documents

- [`../plans/022-m1-identity-design-reconciliation.md`](../plans/022-m1-identity-design-reconciliation.md)
- [`../../shared/decisions/ADR-007-frontend-backend-alignment.md`](../../shared/decisions/ADR-007-frontend-backend-alignment.md)
- [`../../shared/contracts/m1-identity/README.md`](../../shared/contracts/m1-identity/README.md)
- [`004-m1-identity-schema.md`](004-m1-identity-schema.md)
