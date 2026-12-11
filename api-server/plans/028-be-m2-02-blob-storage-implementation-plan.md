# 028 — BE-M2-02 content-addressed blob storage and protected asset reads: implementation plan (api-server #10)

> **Status: IMPLEMENTED AND MERGED (both tiers).** Tier A merged in api-server PR [#39](https://github.com/PhilRice-Group-N/api-server/pull/39) (`cb6cfa8`); Tier B merged in PR [#40](https://github.com/PhilRice-Group-N/api-server/pull/40) (`5017133`). Both had a non-author human approval review on the final head.
> `GET /v1/assets/{sha256}` stays **provisional** until the OpenAPI freeze (#12). The frontend lead's A1 agreement is **owner-reported** and not yet recorded on GitHub (see §7).
> No hosted operation was authorized or performed. The central Supabase Storage adapter is tested against a fake only and is **not enabled**. Gate 0 and Gate 1 are not passed.
> Published without a documentation review, on the owner's instruction (deadline), 2026-12-08. Implementation evidence: [update 008](../updates/008-be-m2-02-blob-storage-protected-reads.md).

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-08 (planning 2026-12-07) |
| **Issue** | [api-server#10](https://github.com/PhilRice-Group-N/api-server/issues/10) (BE-M2-02) |
| **Baselines** | `api-server@50d26185abf8a915f00269aef0f1fbe4db7f5471` (planning; #9 merged) · `project-blueprint@4cc303d8` (requirements) · `documentation-and-architecture@b121bb9` (planning; re-checked at `e5554341`, no api-server change) |
| **Requirement sources** | blueprint `docs/backend/index.md` BE-OBJ-02 and "Input & Path Safety"; `docs/project/gates.md` GV-API-01 · [`011`](011-platform-and-wg1-approval-record.md) SB-03, SB-04 · [`027`](027-m2-capture-decision-record.md) D1, D3, D4, R10 |
| **Specifications** | [security-and-asset-storage](../database/security-and-asset-storage.md) §Asset storage, §11.3 · [api-design](../architecture/api-design.md) §7.3, §11 · [authentication-and-authorization](../architecture/authentication-and-authorization.md) §6.2, §7 · [backend-structure](../architecture/backend-structure.md) §5.2–5.5 · [testing-strategy](../architecture/testing-strategy.md) "Supabase in tests" |
| **Workflow** | Claude (planning) → AGY (implementation; Tier A `gemini-4-carbon-medium`, medium effort; Tier B `gemini-4-carbon-low`, low effort) → Codex (independent AI technical review) → human peer review |

## 1. Scope

#10 adds the storage layer that #9 deliberately left out. #9 created the `assets` table, its repository and the `GV_BLOB_*` settings; no migration was needed, because `0002_capture` already grants the runtime `SELECT, INSERT` on `assets` (027 R10).

| Tier | Delivered | PR |
|---|---|---|
| A | `BlobStore` port; durable local content-addressed store; internal asset registration service; blob-store readiness in `/v1/health`; fake-only central adapter; persistent compose blob volume | #39 |
| B | Staff-only `GET /v1/assets/{sha256}` | #40 |

**Out of scope:** hosted Supabase (database, bucket, live Storage) and a real HTTP transport; enabling `supabase_storage` in config; upload routes (#11, #17, #18); media sniffing and size limits (#11, OD-07); the evaluator assignment-scoped asset route (#22); GC, staging sweep, backup and purge (S2, OD-10); masks (OD-03); the OpenAPI freeze (#12).

## 2. Owner decisions

Recorded on #10: [decisions and Tier A dispatch](https://github.com/PhilRice-Group-N/api-server/issues/10#issuecomment-7475452374), [delivery update](https://github.com/PhilRice-Group-N/api-server/issues/10#issuecomment-7476508021), [Tier B dispatch](https://github.com/PhilRice-Group-N/api-server/issues/10#issuecomment-7487973311).

| ID | Decision |
|---|---|
| S1 | Detailed **local** storage design approved with refinements: (a) no-clobber hard-link publication instead of rename-over; (b) a corrupt existing object fails closed and is never repaired automatically; (c) bytes are verified before serving; (d) a missing object under a row is re-created only from verified identical bytes |
| S2 | GC, staging sweep, backup and purge lock **deferred** to a later maintenance issue (with OD-10) |
| S3 | Central adapter and transport protocol built and tested against a **fake only**; config stays `local_fs`-only; no real HTTP transport |
| S4 | `/v1/health` gains `blob_store_ready`; a store that is not ready gives `degraded` and HTTP 503 |
| A1 | `GET /v1/assets/{sha256}` for `admin`, `researcher`, `operator`; evaluator `403`; image types only; provisional until #12 |
| A2 | Internal `register()` is idempotent by hash; integrity metadata must match; informational metadata keeps the first value; purged → `409 immutable_record` |
| D | Tier A first; Tier B in a **separate** follow-up PR once A1 is agreed. Local SQLite and Docker PostgreSQL 17 only |

## 3. Final design (as merged)

### 3.1 Port and layout

- `BlobStore` (`app/domain/storage_contract.py`): `put(source, *, expected_sha256=None) -> PutResult(sha256, byte_size, created)`, `open_verified(sha256)`, `check_ready()`, `backend_name`. Errors: `InvalidBlobKey`, `EmptyBlob`, `BlobHashMismatch`, `BlobNotFound`, `BlobIntegrityError`, `BlobStoreUnavailable`, all with static messages (never a path, key, URL or secret).
- Key `sha256/<h[0:2]>/<h[2:4]>/<h>`; the digest must fullmatch `[0-9a-f]{64}` before any filesystem call.
- Layering: `app/storage/` may not import FastAPI, Starlette, SQLAlchemy, Alembic, routers, services, db, repositories, models, schemas or config (enforced by `tests/test_layering.py`).

### 3.2 Local store (`LocalFsBlobStore(root, *, ready_cache_seconds=0.0)`)

| Concern | Final behaviour |
|---|---|
| Write | Staging file opened `O_EXCL | O_NOFOLLOW`, streamed in 1 MiB chunks while hashing; empty → `EmptyBlob`; digest mismatch → `BlobHashMismatch`; `fchmod 0444`, file `fsync` |
| Same filesystem (D7) | `staging/` and `sha256/` share one root and device; `EXDEV` or any other link error → `BlobStoreUnavailable`; never a copy fallback or rename-over |
| Publication | `os.link(staging, final)`. `FileExistsError` → re-hash the existing object: valid → `created=False`; invalid → `BlobIntegrityError`, file untouched |
| Directory durability (D15) | After the link, **and** on the verified existing-object path, the writer itself fsyncs `cd/`, `ab/`, `sha256/` and the root before returning success. It never relies on another writer's fsync. This supersedes the per-`mkdir` parent fsync of the initial plan (D8) |
| Concurrency | Concurrent identical writes converge to one object; every successful caller has run the full chain itself |
| Post-link fault (D14) | A published object is **never unlinked**, even after a later fsync failure, because a concurrent writer may already have acknowledged it |
| Fail-closed latch (D16) | Any file or directory fsync failure in `put` or `check_ready` sets a sticky latch: `put` refuses before writing anything, `check_ready()` is `False`, `/v1/health` is 503. Reads are unaffected (they re-hash). Only a new store instance (process restart after an operator has checked the filesystem) clears it |
| Recovery boundary (D17) | Linux may report a writeback error once only, so a later successful fsync does not prove an earlier failed one became durable. Objects published around a failure are not proven durable. A re-hash scan of referenced objects belongs to S2. **Retries on the same instance do not, and are not claimed to, restore durability** |
| Read | Key validated; every level `lstat`-checked (symlink or non-directory → `BlobIntegrityError`); `O_NOFOLLOW`; missing root → `BlobStoreUnavailable`; missing object → `BlobNotFound`; whole file re-hashed, then served from the same descriptor |
| Readiness (D18) | Probe = staging write, fsync, link, unlink. `main.py` caches **successful** probes for 5 s; the latch or a missing root override the cache immediately; failures are never cached |

### 3.3 Registration service (`AssetService`, internal; consumed by #11 and #18)

1. Spool (8 MiB in memory) and hash; mismatch with `expected_sha256` → `422 asset_hash_mismatch`; empty → `422 validation_error`.
2. Read transaction: purged row → `409 immutable_record` (no write).
3. `store.put(...)` — writes, or verifies the existing object; re-creates a missing object under a row only from verified bytes.
4. Write transaction: existing row → compare integrity metadata (`sha256`, `byte_size`, `media_type`, `width_px`, `height_px`, `storage_backend`); mismatch → 409, row unchanged. Informational metadata (`first_registered_role`, `created_at`) keeps the first value. Otherwise insert and commit. `UniquenessConflict` → re-read and compare.
5. Success is returned only after commit (D11).

Storage errors map to: `BlobHashMismatch` → 422; `BlobNotFound`/`BlobIntegrityError` on read → 500 (logged with the hash, no path); `BlobStoreUnavailable` → `503 blob_store_unavailable`; database `StorageUnavailable` → `503 database_unavailable`.

### 3.4 Protected read route (Tier B)

| Aspect | Final behaviour |
|---|---|
| Access | `admin`, `researcher`, `operator`. Evaluator `403` with an identical body for an existing, unknown or malformed hash (audited `authz.forbidden`). Unauthenticated `401`; unprovisioned or inactive `403`. No device or anonymous access. `GET` only |
| Order | `401`/`403` → `422` (path `^[0-9a-f]{64}$`) → `404` (unknown, purged, non-image) → `503 blob_store_unavailable` + `Retry-After: 30` → `500 internal_error` (missing or corrupt object; no hash or path in the body) → `200`. The service is resolved inside the handler, after authorization and validation |
| Integrity | Bytes only from `open_image` (verified) and `iter_chunks` (64 KiB, re-hashed while streaming, final chunk held back). The route pulls the first chunk before responding, so an object of ≤ 64 KiB is fully verified before the status line and fails as a JSON 500 |
| `Content-Length` (DF-1) | Exactly `byte_size`. A mid-stream integrity failure on a multi-chunk object can only end as an incomplete transfer, never a complete successful download |
| Headers | `Content-Type` (stored media type), `ETag "<sha256>"`, `Cache-Control: private, no-store`, `X-Content-Type-Options: nosniff`, `Content-Security-Policy: default-src 'none'; sandbox` |
| Resources | The file handle is closed in a `finally` around the whole ASGI response, including on client disconnect or send failure |

### 3.5 Central adapter (S3)

`SupabaseBlobStore(transport)` uses the same port and key. `StorageTransport.put_object` must never overwrite; it returns `True` only if this call created the object, `False` only if it already existed, and raises `TransportUnavailable` on any other or uncertain outcome. Existing objects are verified (converge or fail closed). Transport errors are re-raised with static messages, so transport text, URLs and credentials cannot leak. **Not wired** into config or `main.py`; tested with a fake transport only.

### 3.6 Configuration and deployment

No new settings, error codes, audit actions, dependencies or migrations. Compose `api` service: `GV_BLOB_ROOT=/app/var/blobs` on the named volume `gv-api-blobs` (persistence verified across container recreation as the non-root user).

## 4. Delivery and review record

| Step | Tier A (PR #39) | Tier B (PR #40) |
|---|---|---|
| Commits | `17313e3` store and registry; `e723d95` D14 tests; `93dffa8` human-review corrections | `83d83e5` route; `ed42b83` Codex corrections |
| AI technical review (Codex; not approval) | Full audit of `17313e3`: one blocking finding, adjudicated as D14. Targeted re-review of `e723d95`: SATISFACTORY. Targeted review of `93dffa8`: SATISFACTORY | Review of `83d83e5`: three blocking findings (service resolved before authorization; handle not closed on disconnect; permissive DF-1 test), all fixed in `ed42b83`. Targeted re-review: SATISFACTORY |
| Human review | `everything73211`: changes requested on `e723d95` (review `6218051510`; durability of every publication, compose volume, D14 retry caveat, readiness cost, DF-1, DF-2); approved `93dffa8` (review `6224484957`) | `everything73211`: approved `ed42b83` (review `6225582388`) |
| Merge | `cb6cfa82fd3c6cb2ec20e27c3ed3445ceec86cfc` by `everything73211` (non-author), 2026-12-07 | `5017133a332af779b1127a689a000b780b3777aa` by the **author account**, 2026-12-07, 19 s after the approval; no change after approval (see §7) |
| Post-merge CI | Run [`47859416031`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47859416031): 669 passed, docker-build ok | Run [`47871173762`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47871173762): 701 passed, docker-build ok |

Baseline before #10: 594 passed (`50d2618`).

## 5. Superseded statements of the initial plan

| Initial statement | Superseded by |
|---|---|
| D8: fsync each created level's parent, then the final directory in both paths | D15: every successful writer fsyncs `cd`, `ab`, `sha256` and the root itself |
| D14: "a retry converges and registers normally" after a post-link fsync failure | D16/D17: the store latches closed; only a new instance converges, and durability of objects around the failure is not proven |
| Readiness probe on every health call | D18: success-only 5 s cache |
| §Asset storage / §11.3 wording "rename into place" | No-clobber `link` publication (S1-a) |

## 6. Deferred findings

- **DF-1** (Tier B `Content-Length`): **done** in #40.
- **DF-2** (S2 purge): a purge that runs between `register`'s purged check and `put` would re-create purged bytes on disk (the registration is still refused with 409). Coordinate purge with registration when purge and GC are built (maintenance lock, or purge-aware `put` plus GC of rowless or purged objects). Purge does not exist yet, and the runtime has no `UPDATE` on `assets`.
- **S2 maintenance:** GC, staging-orphan sweep, backup, and a re-hash scan after a latched sync failure.
- Hosted SB-03/04 release: real HTTP transport, enabling `supabase_storage`, bucket setup and hosted evidence.

## 7. Governance deviations (recorded, not approvals)

- **A1 frontend agreement is owner-reported.** The frontend lead's agreement was relayed by the owner and is not on GitHub. Under the team rule, it is not approval evidence until the frontend lead posts it on #10; the route stays provisional.
- **PR #40 was merged by the author account** after `everything73211`'s approval, contrary to the no-self-merge rule. The merged tree equals the approved head `ed42b83`.
- **#10 was closed automatically** at the PR #40 merge, because the PR body contained the words "close #10" (in "does not close #10"). The owner kept it closed; the final completion record on #10 was posted after this documentation was published.
- **This plan and update 008 were published without a documentation review**, on the owner's instruction because of the deadline. A later traceability review may correct them.
