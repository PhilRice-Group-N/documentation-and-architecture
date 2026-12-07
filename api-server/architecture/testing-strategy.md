# Testing Strategy

> **Status: MIXED — Full strategy PROPOSED.** Only the WG-1 foundation test suite below is authorized (`011` `APP-01`, `OD-B07`), independently verified (`019`, PASS WITH NON-BLOCKING FINDINGS; 80 tests in CI [`47048406328`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328), 74 non-PostgreSQL tests reproduced locally), and owner-approved (`020`, including #4 local PostgreSQL fallback conditions) at `api-server` `d0db14d` (PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), merged to `main` at `a79432e`). The secret-hygiene check is a limited-pattern repository hygiene sample, not a comprehensive secret-scanning guarantee. All post-WG-1 test suites (M1+ auth/storage/worker/sync) remain **PROPOSED** (see [`../APPROVALS.md`](../APPROVALS.md)).
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); owner decisions recorded in [`026`](../plans/026-m1-owner-decision-record.md) (Package L); not implementation-authorized.
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/003`](../plans/003-backend-architecture-plan.md) (revision 3, `8a012f2`) §13; [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03). Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

What is tested, on which engines, and which tests belong to WG-1.

## WG-1 foundation tests (authorized)

| Test | Proves |
|---|---|
| App factory and settings | App starts with valid settings; refuses unsafe `prod` settings; secrets are not printed |
| `GET /v1/health` | Returns status, database reachability and migration head; no secrets in the body; reports `503`-style degraded status when the database is down |
| Alembic baseline | `upgrade head` and `downgrade base` on SQLite and Docker PostgreSQL; **no GrainVision domain table exists** after upgrade (only `alembic_version`) |
| Layering | Import rules of §5.3 (a deliberate bad import fails) |
| Secret hygiene | No real-looking keys in tracked files; `.env` ignored |
| Docker image | Builds; contains no `torch` |

**Supabase in tests.** No test connects to the hosted project. Auth tests (from WG-4) use a local issuer: a test key pair, a JWKS fixture and minted tokens; Storage tests (from WG-5) use `local_fs` plus a fake `SupabaseBlobStore` transport (implemented in api-server #10: `test_blob_store_local.py`, `test_blob_store_central.py`, `test_asset_service.py`, `test_asset_routes.py`, dual-engine where a database is involved; [`028`](../plans/028-be-m2-02-blob-storage-implementation-plan.md)). A separate, manually triggered smoke check against the hosted project may be added only after hosted initialization is authorized, and its results are recorded as such.

## 13. Testing Strategy

| Suite | What it proves | QA IDs |
|---|---|---|
| Migrations (both engines) | `upgrade head` / `downgrade base` on empty DBs; ORM metadata matches migrated schema; append-only triggers fire | Gate 0 checklist |
| Scientific constraint tests | Golden fixtures (`0%`, exact `50%`, `100%`, multi-spot, invalid) publish; contradictory rows are rejected by `CHECK`s | `QA-SCI-01`–`06` (persistence side) |
| Lease and recovery (both engines) | The full list in 002 §10.3: equality at expiry, lock-contention delays, stale generation, concurrent claims, failure racing a new claim, crash at each transition, missing artifact | `QA-API-01`–`03`, `QA-INT-01` |
| Publication guards and seals | Swapped pairs, foreign source run, child in another run, late insert after seal, export bytes stable across cultivar edit and core upgrade | `QA-API-07`, `QA-SCI-05` |
| Contract and export | JSON null vs CSV blank, RLE round-trip, exports equal API responses, manifest checksums | `QA-API-07`, `QA-SCI-07` |
| Sync | Replay `200`, conflict `409` + committed quarantine, simultaneous identical and conflicting submissions, lost response, altered asset list, declared-digest mismatch, unknown sample, malformed acknowledgement (edge side), capture-before-run, asset hash mismatch | `QA-API-04`, `QA-API-05` (server side) |
| Security | Missing/invalid/spoofed device credentials, revoked secret, oversize/invalid media, traversal filenames, role escalation attempts, CORS | `QA-API-06` |
| Blinding route matrix | Every route × rater, assigned adjudicator, unassigned adjudicator, assigning staff; cross-assignment reads, assets and writes | `QA-API-08` |
| Durability and backup | Interrupted placement and commit; concurrent backup and restore; re-hash of every acknowledged pair | — (operational) |
| Layering | Import rules of §5.3 | BE-OBJ-01 |
| M1 identity (proposed) | Real runtime login on PG, two-database role setup/cleanup, dual-engine drift and lock interleavings, controlled-clock JWKS, conditional link and fenced provisioning fault injection, lifecycle/last-admin/bootstrap/break-glass recovery, append-only audit correlation, CORS preflight, safe `422` validation, and provisional fixture contract tests ([`022` §14A](../plans/022-m1-identity-design-reconciliation.md#14a-acceptance-mapping), [`016` §11](../plans/016-corrected-m1-implementation-readiness.md#11-m1-implementation-acceptance-criteria)) | `GV-ARCH-03`, `GV-API-01`, `QA-API-08` |

Every database test is parametrized over SQLite WAL and PostgreSQL (PostgreSQL as a CI service container). Tests that need real inference are marked and run only where the real core wheel and a compatible artifact are available; they are never replaced by the fake in Gate 1 evidence (`QA-INT-01`).
