# Development Update — BE-M4-02 Capture Sync Receipts and Conflict Quarantine

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-12` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Planner and finalizer: Claude (Sonnet 5.5). Implementer: Codex (`gpt-6-sol`, medium effort), one session, under the owner's written dispatch. Independent AI auditor: Claude (Opus 5.5, medium) |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#18` (closed as completed for its accepted backend scope once this record is published). PR [#54](https://github.com/PhilRice-Group-N/api-server/pull/54) (merged) |
| **Branch** | `jones21312321313213/Issue-18` |
| **Source Commit SHA(s)** | `8830c79` (sync service, repository, routes, schemas, vectors, tests, OpenAPI), `e108bf6` (audit tests), `761d0d5` and `ddfca9a` (human-review corrections) |
| **Final Head SHA** | `ddfca9ad997729b521e7c8d8c66238d3528985ef` |
| **Merge SHA** | `5d3fe6b2b8deacebde1b9d6e77c290e1e7c3cad0` (merged 2026-12-12T03:13:13Z by `everything73211`, not the author) |
| **Decisions** | Owner decisions recorded on [#18](https://github.com/PhilRice-Group-N/api-server/issues/18#issuecomment-7641665751) before dispatch (see [Decisions Applied](#decisions-applied)) |
| **Review Evidence** | **Independent Claude technical audit (AI technical review; not an approval):** pass, no high or medium findings, tests added in `e108bf6`. **Human review:** `everything73211` requested changes on `e108bf6` and `761d0d5`, then approved `ddfca9a` |
| **Post-merge Verification** | Run [`48923813355`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48923813355) on `5d3fe6b`: `lint-and-test` success (1027 passed, 2 skipped); `docker-build` success |
| **Related Blueprint Objective** | DO-3.2, DO-3.4 / BE-OBJ-05 |
| **Related GV Task** | GV-API-02, GV-TEST-01; GV-EDGE-01 (consumer) |
| **Status** | `Independently verified` (AI technical review) and `Merged with human peer approval`. **Provisional:** the edge sync contract is not formally frozen. Edge cross-verification is outstanding. No Gate claim. Not applied to hosted Supabase |

---

## Summary of Changes

Device-authenticated capture synchronization for the backend, with no new migration (it reuses `sync_inbox` and `sync_conflicts` from `0005_device_sync`):
- sample pull for offline devices;
- verified image asset transport;
- one event type, `capture_pair_upload`, with a canonical payload digest;
- durable receipts, exact replay and conflict quarantine;
- a read-only quarantine view for staff.

Gate 4 run import, `/v1/edge/runs`, calibration events and conflict resolution are not part of this.

## Decisions Applied

| Decision | Applied as |
|---|---|
| **OD-16 = option A** | Samples are pre-registered; a capture for an unknown sample is `422 missing_dependency` |
| **OD-17 (a), from [update 015](015-be-m4-01-device-registration-and-credentials.md)** | Device routes reuse the merged `X-Device-ID` / `X-Device-Token` verifier; any failure is `401 device_unauthorized` |
| **Contract revisions from the blueprint's illustrative examples** | The implementation, not the blueprint examples, is the reference: device-generated UUIDs for session and pair; asset field `role` (`rgb`, `nir`) instead of `kind`; payload carries every immutable capture field and asset hash, so no separate top-level `assets` list; digest over `{event_type, payload}` only. The blueprint may be revised later to match |
| **Read-only conflict view** | `GET /v1/sync-conflicts` for admin and researcher; resolution endpoints stay out of scope |

## Technical Implementation Changes

### Routes (all provisional)

- `GET /v1/edge/samples` (device auth): cursor page of samples, same page shape as `/v1/samples`; archived samples excluded.
- `PUT /v1/edge/assets/{sha256}?role=rgb|nir` (device auth): bounded streaming upload; the server re-hashes the bytes (`422` on mismatch) and probes the image; `201` for a new asset, `200` for an existing one without rewriting.
- `POST /v1/edge/sync` (device auth): envelope `{event_type, idempotency_key, payload_sha256, payload}`.
- `GET /v1/sync-conflicts` (admin, researcher): metadata only (id, device, key, expected and received digests, received time, resolution). No secrets and no payload bodies.

### Canonical digest and receipt

- **Digest:** `sha256` of the canonical JSON (sorted keys, compact separators, UTF-8) of `{event_type, payload}`. Floats are rejected; UUIDs and UTC timestamps are normalized strings. The idempotency key and the declared digest are excluded. A mismatch with the declared `payload_sha256` is `422 payload_digest_mismatch`.
- **Payload fields:** `session_id`, `sample_id`, `device_id` (must equal the authenticated device), `capture_source`, `session_started_at`, `image_pair_id`, `frame_index`, `captured_at`, `pairing_method`, `camera_telemetry`, `rgb_sha256`, `nir_sha256`.
- **Receipt:** `{status: "committed" | "acknowledged_replay", receipt_id, device_id, idempotency_key, payload_sha256, event_type, image_pair_id, run_id: null, durable_commit_verified, assets_checksum_verified}`. `receipt_id` is the `sync_inbox` row id.
- **Fixture:** `tests/contracts/edge_sync_vectors.json`, recomputed by a backend test.

### Replay, quarantine and concurrency

- `201` for a new commit; `200` for an exact replay, which returns the original receipt with no writes.
- Same key with a different digest: the conflict row and the received payload (stored as an asset) are committed in their own transaction before `409 idempotency_digest_conflict` is returned. Concurrent conflicting submissions give one receipt and one quarantine row.
- Syncs from one device are serialized: `FOR UPDATE` on the device row on PostgreSQL, `BEGIN IMMEDIATE` on SQLite.
- The `sync_inbox` row is written last, in the same transaction as the session and the pair. An interrupted upload leaves no receipt.
- **Ownership:** the payload `device_id` must be the authenticated device; an existing session must have been created by that device and match immutably; an existing pair slot is immutable.
- **Missing dependencies:** a missing sample, asset or blob is `422` with no partial rows.
- **Lock scope (human-review correction):** blob probing and Capture QC run before the write transaction, so a slow image cannot hold SQLite's write lock. The locked phase re-checks the inbox, sample, session, pair and asset rows. If a reference only becomes available after the first check, the service leaves the transaction, prepares, and retries.

## Integration Impact

- Edge can implement its outbox against the routes and fixture above. Adoption is tracked in edge-client#13.
- BE-M4-03 (api-server#19), BE-M4-G2 (#20) and BE-M4-G4 (#21) can use the receipts, the `sync_inbox` rows and the quarantine view.

## Acceptance Criteria and Evidence

| Criterion | Evidence |
|---|---|
| Identical replay returns the prior durable receipt | `tests/test_edge_sync.py`, both engines |
| Conflict is quarantined before acknowledgement | Same file; one conflict row and one stored payload asset |
| Missing dependencies and assets fail safely; interrupted upload never acknowledges | Rejection, missing-blob and crash-retry tests |
| Ownership, spoofing, retired device | Other-device session and retired-device tests |
| Concurrency | Same-key and conflicting-key races on SQLite and PostgreSQL; four concurrent 1600x1200 syncs with unrelated writers |

## Testing Results

- Final full suite on `ddfca9a` with local PostgreSQL enabled: **1027 passed, 2 skipped** (the two skips are PostgreSQL-only privilege tests). Ruff and `openapi --check` clean.
- Earlier: 1021 passed, 2 skipped on `e108bf6`; the implementer's own run was 918 passed, 103 skipped because the PostgreSQL environment variable was unset.
- The concurrency tests use a thread pool without a barrier, so races are likely but not guaranteed on each run.

## Independent Audit Summary

Pass, no blocking defects. Low findings: the quality check ran under the device lock (fixed after human review), asset upload accepts image formats that sync later rejects for some capture sources, and an unsupported event with a different payload shape returns `validation_error`.

## Execution Metrics

Implementer: Codex `gpt-6-sol` medium, one session. Native usage is in the handoff progress record, not reproduced here.

## Known Issues

- Asset upload probes with the `dataset_replay` rules, so some formats are accepted at upload and rejected at sync for other capture sources.
- An unsupported `event_type` with a payload of another shape returns `validation_error` rather than `unsupported_event_type`.
- Credential-expiry on the edge routes is covered by the #17 device-auth tests, not repeated here.

## Remaining Work

- **Edge cross-verification** against the real client (edge-client#13) is outstanding and is not claimed.
- Conflict resolution endpoints, `/v1/edge/runs`, Gate 4 import and calibration events are later work.
- Contract freeze: none claimed. Not applied to hosted Supabase.

## Related Architecture Documents

[`edge-integration.md`](../architecture/edge-integration.md) §9.2–9.3 (proposed; this update records where the implementation differs), [update 015](015-be-m4-01-device-registration-and-credentials.md).
