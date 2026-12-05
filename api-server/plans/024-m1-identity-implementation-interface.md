# Proposed M1 identity implementation interface

> **Proposed.** This contract defines a future shared stub for backend issues
> #4–#6. Review and written dispatch precede implementation.
> [Plan 022](022-m1-identity-design-reconciliation.md).

## Neutral records and failures

Put immutable records and protocols in `app/domain/identity_contract.py`,
with no imports from ORM, HTTP, JWT, provider, settings or services. Use
UUIDs and aware UTC times. Return detached records. HTTP DTOs stay in
schemas and persistable mappings in repositories.

| Record | Contents |
|---|---|
| UserRecord | All §7.1 fields including actor FKs and version |
| UserChanges | Presence-aware non-null name, role and activity; compare an expected version separately |
| PageQuery / Page | Cursor (created_at, id) or null, limit, role/activity filters; ordered user tuple and next cursor |
| VerifiedToken / Principal | Verified subject, session ID, expiry; local user ID, role and display name. Token and subject stay out of browser responses |
| AuditEventRecord | §7.2 fields, typed action and outcome, bounded allowlisted details, null HTTP request ID for CLI |
| ProviderIdentity | Provider ID, normalized email, confirmation, banned/deleted/anonymous flags and marker |
| OperationRecord / AttemptClaim (P) | All §7.3 fields; claim holds operation ID, version fence and expiry |

Repository failures distinguish named uniqueness conflicts (UID, actor/key,
open email), version/fence mismatch, missing record and unavailable database.
Provider ports distinguish verified, absent, rejected, inconclusive and
unavailable outcomes. Auth returns a verified token or fixed
missing/malformed/expired/invalid/keys-unavailable classes. Services map
failures to §11.4 through #5's shared wire errors. SQL, provider error text,
client naming and raw input stay out of responses. #3 owns generic
validation sanitization (merged at `3de7442`); #5 owns M1-specific boundary projection,
including mapping `json_invalid` to `loc: ["body"]` and `Malformed JSON.` in
`app/errors.py` ([025 §2](025-m1-identity-finalization-record.md#2-malformed-json-normalization-stays-with-issue-5-n-02)).

## Transaction and repository ports

A factory opens fresh read or write scopes. PostgreSQL writes use READ
COMMITTED, SQLite writes start with BEGIN IMMEDIATE. Commit is explicit
and service-owned. An uncommitted scope rolls back on exit. Classifiable
integrity errors roll back a savepoint before rereads. No ORM sessions
escape storage interfaces. No provider calls occur inside write scopes.

| Port | Operations and guarantees |
|---|---|
| UnitOfWork | users, audit, optional provisioning; acquire_admin_guard(), savepoint(), db_decision_time(), commit(), rollback(). Take admin guard before actor/target reads or row locks for every users write. Multi-record P finalization takes guard before the operation row lock |
| UserRepository | get(id), by_auth_uid(uid), page(query), active_admin_versions(), bootstrap_exists(), insert(record), update_if_version(id, expected_version, changes, now). List stable by created_at and ID; versions increment atomically |
| AuditRepository | append(event) in current scope; success audit commits with mutation. Denial/provider audit uses a separate best-effort write scope |
| ProvisioningRepository (P) | by_actor_key(actor,key), by_id(id), open_by_email(email), insert_intent(record), claim(id,expected_version,duration), mark_dispatched(claim), transition(claim,change), abandon_settled(id,expected_version). Lease uses current DB decision time after lock, rather than PostgreSQL transaction-start time. Every write increments version. mark_dispatched validates the live fence, sets the one-way flag, and returns its replacement claim. Transition clears or reissues lease. Stale outcomes never write |
| AuthAdminPort | get_user(uid) for both packages; P also find_by_email(email) with bounded scan and explicit incomplete outcome, and create_unconfirmed(email,marker) once per dispatch permission. No adapter create retry, marker patch or automatic delete. *Proposed under ADR7-3, not dispatched:* read-only list_users(page, per_page) with explicit incomplete outcome, plus UserRepository.linked_auth_uids(uids) ([022 §11.10](022-m1-identity-design-reconciliation.md#1110-pending-accounts-proposed-under-adr-007-adr7-3-not-approved)) |
| TokenVerifier / JwksPort | verify(bearer) → verified result or typed failure; fetch issuer-pinned JWKS with bounded timeout. Test monotonic cache clock and UTC claim clock separately |
| ActorGate | Resolve verified subject into fresh local principal, then enforce role; shared #5 gate consumed by #6. Recheck mutation actors inside the admin guard |

The stub carries signatures and semantics. Fake transaction scopes model
commit, rollback, savepoints, lock order and stale generations. Test same-key
collision, lost acknowledgement, expired lease and audit rollback with
scripted clocks before using actual storage adapters.

## Ownership and concurrent delivery

| Work | Development start | Merge prerequisites | Final integration |
|---|---|---|---|
| Shared stub, led by #4 | Written dispatch and joint #4/#5/#6 interface agreement | Small interface-only change merges before dependent implementation changes. Slice work against reviewed stub can run concurrently | Shared shape changes require agreement of all three owners |
| [#4](https://github.com/PhilRice-Group-N/api-server/issues/4) schema and storage | D1–D4, PD-03/04 M1 portions, D9, TP-4 and written dispatch. Approved stub. Own sole 0001_identity, migration helpers, repositories, DB UoW and storage fakes. If D3 option (a) is chosen, also own the local Compose and CI step that creates `gv_runtime` before `alembic upgrade` ([025 §7](025-m1-identity-finalization-record.md#7-remaining-finding-dispositions)) | Rebase or explicitly reconcile #3's URL validation in alembic/env.py. Preserve normalized offline URL and online engine diagnostic behavior | Deliver real restricted-login ACL/RLS, dual-engine drift/downgrade and concurrency tests |
| [#5](https://github.com/PhilRice-Group-N/api-server/issues/5) verifier and auth route | D6, D9, SB-02/08, TP-1/2/6, approved stub and written dispatch. TP-5 needs separate scope | Sole dependency/lockfile owner. Own auth route/gate, app CORS/request IDs, shared HTTP errors and layering. Reconcile app/config.py and app/errors.py with #3 before overlap merges; deliver gate/error imports before #6 router wiring | Connect to #4 storage and consume #3 safety evidence before credential-bearing integration |
| [#6](https://github.com/PhilRice-Group-N/api-server/issues/6) administration | D4–D8 including D7, D9, approved stub and written dispatch. Develop against fake gate, repositories and provider | Own user routes/service, lifecycle scripts and provider adapter; ask #5 for dependency changes and #4 for schema changes. Real router wiring waits on required gate/error interfaces and selected repository adapters | Verify chosen package with #4/#5 and provider/recovery fault schedules |
| [#7](https://github.com/PhilRice-Group-N/api-server/issues/7) integration | Plan test matrix alongside authorized slices | Chosen #4/#5/#6 slices and accepted #3 on a pinned head | Run contract fixtures, route inventory, two-engine integration and consumer acceptance |

Issue #4 owns transaction-faithful fake storage and disposable fixtures. #5
owns local issuer, request gate mocks and cache clocks. #6 owns Auth fake
and schedules for before-send failure, lost provider response and stalled
reconciliation. #7 owns pinned copied fixtures and integrity verification.
The slot for shared stub approval and required merge order leaves slice
development parallel. Hosted provider verification requires separate
authorization.
