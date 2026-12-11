# Development Update — BE-M2-02 Content-Addressed Blob Storage and Protected Asset Reads

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-08` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Implementer: AGY (Tier A `gemini-4-carbon-medium`, medium effort; Tier B `gemini-4-carbon-low`, low effort), per the owner's written dispatches on api-server#10 |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#10`. Tier A: PR [#39](https://github.com/PhilRice-Group-N/api-server/pull/39) (merged). Tier B: PR [#40](https://github.com/PhilRice-Group-N/api-server/pull/40) (merged) |
| **Branch** | Tier A `jones21312321313213/Issue-10`; Tier B `jones21312321313213/Issue-10-tier-b` |
| **Source Commit SHA(s)** | Tier A: `17313e3` (store, registry, readiness), `e723d95` (D14 post-link fsync tests), `93dffa8` (human-review corrections: full publication-chain fsync, fail-closed latch, readiness cache, compose blob volume). Tier B: `83d83e5` (route), `ed42b83` (Codex corrections) |
| **Final Head SHA** | Tier A: `93dffa86b6804a0cd9c079e78ef0a36ee6b3abe8`. Tier B: `ed42b830865bb555b7c03139bec08e0ce0ff5aeb` |
| **Merge SHA** | Tier A: `cb6cfa82fd3c6cb2ec20e27c3ed3445ceec86cfc` (merged 2026-12-07 by `everything73211`, not the author). Tier B: `5017133a332af779b1127a689a000b780b3777aa` (merged 2026-12-07 by the **author account**, after a non-author approval; see Known Issues) |
| **Decisions** | Owner decisions S1–S4, A2, D and Tier A dispatch ([#10 comment](https://github.com/PhilRice-Group-N/api-server/issues/10#issuecomment-7475452374)); delivery update ([#10 comment](https://github.com/PhilRice-Group-N/api-server/issues/10#issuecomment-7476508021)); A1 contract and Tier B dispatch ([#10 comment](https://github.com/PhilRice-Group-N/api-server/issues/10#issuecomment-7487973311)). Consolidated in [`028`](../plans/028-be-m2-02-blob-storage-implementation-plan.md) |
| **Review Evidence** | **AI technical review (Codex; not an approval):** Tier A full audit of `17313e3` (one blocking finding, adjudicated as D14), targeted re-reviews of `e723d95` and `93dffa8` SATISFACTORY; Tier B review of `83d83e5` (three blocking findings, fixed in `ed42b83`), targeted re-review SATISFACTORY. **Human peer review:** `everything73211` requested changes on `e723d95` (review `6218051510`), approved `93dffa8` (review `6224484957`) and approved `ed42b83` (review `6225582388`). **A1 frontend agreement: owner-reported only**, not recorded on GitHub by the frontend lead |
| **Post-merge Verification** | Tier A: run [`47859416031`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47859416031) on `cb6cfa8`, 669 passed, `docker-build` success. Tier B: run [`47871173762`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47871173762) on `5017133`, 701 passed, `docker-build` success. Both merged trees equal their approved heads |
| **Related Blueprint Objective** | DO-3.2 / BE-OBJ-02 |
| **Related GV Task** | GV-API-01, GV-ARCH-03 |
| **Status** | `Independently verified` (AI technical review, findings fixed) and `Merged with human peer approval` (both tiers). `GET /v1/assets/{sha256}` remains **provisional** until #12 and the frontend lead's own confirmation |

---

## Summary of Changes

Adds the storage layer that #9 left out: a SHA-256 content-addressed blob store behind a `BlobStore` port, an internal idempotent asset-registration service over the existing `assets` table (no migration), blob-store readiness in `/v1/health`, a fake-only central adapter, and the staff-only `GET /v1/assets/{sha256}` read route. The full design and decision history are in [`028`](../plans/028-be-m2-02-blob-storage-implementation-plan.md).

## Technical Implementation Changes

### Tier A: storage foundation (PR #39)

- **`BlobStore` port** (`app/domain/storage_contract.py`): key `sha256/<2>/<2>/<sha256>`, validated before any filesystem access; static error messages.
- **Local content-addressed store** (`app/storage/local_fs.py`):
  - staged writes are hashed and fsynced, then published with a no-clobber hard link (no rename-over, no copy fallback); staging and objects must be on the same filesystem;
  - before `put` returns success (created or existing), the writer itself fsyncs `cd/`, `ab/`, `sha256/` and the root, so no database commit depends on another writer's fsync;
  - any fsync failure latches the store closed: writes are refused and health reports 503 until a process restart after operator checks. Retries on the same instance do not claim to restore durability, and objects published around a failure are not proven durable;
  - a published object is never unlinked (D14); corrupt objects fail closed; symlinks are refused; every read re-hashes.
- **Central adapter** (`app/storage/supabase.py`): same port, fake transport only, `put_object` never overwrites. **Not wired**: `GV_BLOB_BACKEND` remains `local_fs`.
- **Asset registry service** (`app/services/assets.py`): blob first, then one write transaction; success only after commit; integrity metadata must match (else `409 immutable_record`), informational metadata keeps the first value; purged → 409; verified, bounded, re-hashed streaming reads.
- **Readiness:** `/v1/health` gains `blob_store_ready` (additive). The only new 503 is a store that is not ready (including a latched store). Successful probes are cached for 5 s; failures are never cached.
- **Docker:** compose `api` service keeps blobs in the named volume `gv-api-blobs` at `/app/var/blobs`.

### Tier B: protected asset reads (PR #40)

- **`GET /v1/assets/{sha256}`** (`app/routers/v1/assets.py`, registered in `app/main.py`):
  - `admin`, `researcher`, `operator` only; evaluator `403` with an identical body for existing, unknown and malformed hashes; `401` unauthenticated; `GET` only;
  - order `401`/`403` → `422` → `404` (unknown, purged, non-image) → `503 blob_store_unavailable` + `Retry-After: 30` → `500` (no hash or path in the body);
  - the first chunk is read before responding, so a corrupt object of ≤ 64 KiB returns a JSON 500; `Content-Length` equals `byte_size`, so a later mid-stream integrity failure is an incomplete transfer, never a complete download;
  - headers `ETag "<sha256>"`, `Cache-Control: private, no-store`, `X-Content-Type-Options: nosniff`, `Content-Security-Policy: default-src 'none'; sandbox`;
  - the file handle is closed on every exit, including client disconnect.
- No new settings, error codes, audit actions, dependencies or migrations.

## Integration Impact

- **Affected Repositories:** `api-server` (this change); `web-dashboard` (inspector consumes `GET /v1/assets/{sha256}`).
- **Contract / Interface Changes:** Additive. `blob_store_ready` in the health body; new provisional asset route. The OpenAPI contract is **not frozen** (#12).
- **Required Action by Other Developers:** The frontend lead should confirm the A1 route contract on [api-server#10](https://github.com/PhilRice-Group-N/api-server/issues/10). #11 can now call `AssetService.register` for pair uploads.

## Testing Results

- **Commands / Suites Run:**
  - Tier A PR CI on `93dffa8`: run [`47788623171`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47788623171): 669 passed, `docker-build` success.
  - Tier A post-merge CI on `cb6cfa8`: run [`47859416031`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47859416031): 669 passed, `docker-build` success.
  - Tier B PR CI on `ed42b83`: run [`47869464353`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47869464353): 701 passed, `docker-build` success.
  - Tier B post-merge CI on `5017133`: run [`47871173762`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47871173762): 701 passed, `docker-build` success.
  - Baseline before #10: 594 passed (`50d2618`).
- **Observed Outcome:** Pass in all runs (SQLite WAL and PostgreSQL 17). Local checks before each push matched the CI counts. Compose blob persistence across `--force-recreate` was verified locally with a synthetic blob. No hosted Supabase connection, bucket or migration was used.
- **Environment:** Python `>=3.12,<3.13`; PostgreSQL 17 (Docker, CI); SQLite WAL.
- **Evidence Class:** Software Fixtures (the central provider was tested against a fake only).

## Known Issues

- **A1 frontend agreement is owner-reported**, not posted on GitHub by the frontend lead. The route stays provisional until that confirmation and #12.
- **PR #40 was merged by the author account** 19 s after `everything73211`'s approval, contrary to the no-self-merge rule. No code changed after approval.
- **#10 was auto-closed by the PR #40 merge** because its body contained "close #10" (inside "does not close #10"). The owner kept it closed after this documentation was published.
- **Published without a documentation review**, on the owner's instruction (deadline).
- Orphaned verified blobs from interrupted registrations accumulate until GC exists; they are never served without a row.
- DF-2: a purge racing with registration could re-create purged bytes on disk (registration still refused with 409); to be coordinated when purge/GC is built.

## Remaining Work

- Frontend lead confirmation of A1 on #10.
- S2 maintenance: GC, staging sweep, backup and purge coordination (DF-2), and a re-hash scan after a latched sync failure (OD-10).
- Hosted SB-03/04 release: real Supabase Storage transport, enabling `supabase_storage`, bucket setup.
- Evaluator assignment-scoped asset route (#22); upload routes (#11, #17, #18); OpenAPI freeze (#12).
- Unblocked by this work: [BE-M2-03 #11](https://github.com/PhilRice-Group-N/api-server/issues/11) (its own readiness conditions apply).

## Related Architecture Documents

- [`028-be-m2-02-blob-storage-implementation-plan.md`](../plans/028-be-m2-02-blob-storage-implementation-plan.md) — decisions, final design, review record
- [`../database/security-and-asset-storage.md`](../database/security-and-asset-storage.md) — §Asset storage, §11.3 store durability
- [`../architecture/api-design.md`](../architecture/api-design.md) — §7.3 health and asset rows, §11
- [`../architecture/configuration-and-environments.md`](../architecture/configuration-and-environments.md) — `GV_BLOB_*`, readiness
- [`../architecture/testing-strategy.md`](../architecture/testing-strategy.md) — storage tests
