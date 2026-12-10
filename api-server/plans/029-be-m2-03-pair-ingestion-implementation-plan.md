# 029 — BE-M2-03 pair ingestion with the Capture QC port and replay provenance: implementation plan (api-server #11)

> Historical plan and PR #45 acceptance record as of 2026-12-08. For genuine QC integration, merged PR #47 and the later owner-directed #11 closure, see [update 012](../updates/012-be-m2-03-genuine-capture-qc.md).

> **Status: IMPLEMENTED AND MERGED; ISSUE OPEN.** Merged in api-server PR [#45](https://github.com/PhilRice-Group-N/api-server/pull/45) (`f12c16a`) after a non-author human approval on the final head.
> api-server#11 **remains open**: its acceptance criterion "real approved pair with GV-AI-01" needs genuine Capture QC. **Fixture QC is not QC evidence.**
> Both routes are **provisional**: frontend lead agreement is outstanding (§6), and the OpenAPI contract is frozen only in #12.
> No hosted operation was authorized or performed. Gate 0 and Gate 1 are not passed. Implementation evidence: [update 010](../updates/010-be-m2-03-pair-ingestion.md).

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-08 |
| **Issue** | [api-server#11](https://github.com/PhilRice-Group-N/api-server/issues/11) (BE-M2-03) |
| **Baselines** | `api-server@7dd6409` (#9, #10 and #8 merged) · `project-blueprint@4cc303d8` (requirements) · `documentation-and-architecture@8e5038d` |
| **Requirement sources** | blueprint `docs/project/gates.md` GV-API-01, GV-AI-01 (upstream); `docs/reference/contracts.md` §2 · [`004`](004-backend-implementation-roadmap.md) WG-5 · [`008`](008-gate-0-decision-guide.md) OD-07, OD-B03 · [`027`](027-m2-capture-decision-record.md) D3, D4, D7 · [`028`](028-be-m2-02-blob-storage-implementation-plan.md) (`AssetService.register`) |
| **Specifications** | [api-design](../architecture/api-design.md) §7.2 (pair upload, Mode A replay), §11 · [configuration-and-environments](../architecture/configuration-and-environments.md) upload limits |
| **Workflow** | Claude (planning) → AGY (implementation, `gemini-4-carbon-low`, low effort) → Codex (one independent AI technical audit) → Claude (one correction batch, Codex re-verified) → human peer review and non-author merge |

## 1. Scope

| Delivered | Not delivered |
|---|---|
| `POST /v1/sessions/{session_id}/pairs` and `GET /v1/image-pairs/{id}` (provisional) | Genuine Capture QC (GV-AI-01); `grainvision_core` integration |
| Server-side validation: content sniffing, decode, byte and pixel limits, RGB/NIR dimension match, client checksum check, filename isolation | Backend scientific calculation, inference, hardware qualification |
| Replay, conflict and race handling on `(session_id, frame_index)` | Edge sync (`edge_sync`, #18); device credentials (#17) |
| Mode A replay with a required source manifest | Administrator bulk-import CLI (deferred, OD-B03) |
| `CaptureQcPort` and a deterministic, non-genuine fixture | Orphaned-asset GC (S2) |
| Settings `GV_MAX_UPLOAD_BYTES`, `GV_MAX_IMAGE_PIXELS`; dependencies `pillow`, `python-multipart` | Migrations (none needed: `0002` grants `SELECT, INSERT` on `assets` and `image_pairs`, 027 R10); hosted Supabase |

## 2. Owner decisions

Recorded on #11: [owner decisions and written dispatch](https://github.com/PhilRice-Group-N/api-server/issues/11#issuecomment-7510665538) (posted by Claude on the owner's instruction, owner `jones21312321313213`).

| # | Decision |
|---|---|
| 1 | **OD-07**, option (c). Configurable limits: 50 MB per upload, 40 MP per image. New captures: PNG or TIFF. RGB 8-bit. NIR 8- or 16-bit grayscale, or legacy Pi NoIR 3-channel. JPEG only in `dataset_replay` sessions, flagged `lossy_archival_jpeg` |
| 2 | **OD-B03.** Replay uses the ordinary upload endpoint with a required source manifest; the admin bulk-import CLI is deferred |
| 3 | **Pair DTOs and routes, provisional**, under the owner exception used for #9. Frontend agreement outstanding |
| 4 | **QC semantics.** Missing NIR → `failed` + `nir_missing`. Complete pair under the fixture → `flagged` + `qc_not_evaluated`. Fixture output is explicitly non-genuine and never `passed` |
| 5 | **Asset-first transaction boundary.** Assets are registered through the existing `AssetService`, then the pair commits. A failed pair write never returns success. Orphan cleanup deferred to S2. No `AssetService` refactor |
| 6 | **Dependencies:** `pillow`, `python-multipart` |
| 7 | **Dispatch:** AGY `gemini-4-carbon-low`, low effort; local SQLite and Docker PostgreSQL 17 only |

The owner later accepted (2026-12-08) Claude's direct implementation of the two Codex corrections (§5), on the condition that Codex independently re-verifies such corrections.

## 3. Final design

- **Request:** multipart parts `rgb` (required), `nir` (optional), `manifest` (optional), `metadata` (JSON, unknown fields rejected): `{frame_index, captured_at?, pairing_method, camera_telemetry? (≤ 16 KiB serialized), rgb_sha256?, nir_sha256?, source_manifest_sha256?}`.
- **Response:** `{image_pair_id, session_id, frame_index, rgb_sha256, nir_sha256, width_px, height_px, pairing_method, captured_at, source_manifest_sha256, qc_status, qc_report, ingested_via, created_at}`. `201` new, `200` replay; `GET` returns the same body.
- **Authorization:** admin, researcher, operator; evaluator `403`. An operator may use only sessions they created or operate, on both routes. The session is authorized **before** any frame lookup.
- **Validation** (`app/services/image_probe.py`): each part is streamed to a spooled temporary file and refused with `413` once it exceeds the byte limit (Content-Length is not trusted). Pillow checks the real format, verifies, then decodes under the pixel limit (decompression bombs → `413`). Undecodable → `400 unreadable_image`; type or mode not allowed → `415 unsupported_media_type`; RGB/NIR sizes differ → `422 pair_dimension_mismatch`; client hash differs → `422 asset_hash_mismatch`. Stored dimensions come from the server decode. Client filenames are never read.
- **Replay:** the existing row for `(session_id, frame_index)` is resolved first. A different ingesting principal → `403` (checked **before** content, so the slot's contents are not disclosed). Same principal with different RGB, NIR or manifest hashes → `409 immutable_record`, original row and blobs unchanged. Same principal and hashes → `200` with the existing pair. A unique-constraint race re-reads and applies the same rules.
- **Mode A:** a `dataset_replay` session requires the `manifest` part and `source_manifest_sha256`; the manifest is registered as an asset and its hash must match. Other sessions must send neither (`422`).
- **QC port** (`app/core_adapter/capture_qc.py`): `CaptureQcPort.evaluate(...)` and `FixtureCaptureQc`. Every fixture report carries `qc_engine: "fixture"`, `genuine: false` and `causes`. No `grainvision_core` import, no pixel statistics.
- **Transactions:** assets are committed by `AssetService.register` (blob durable before row, per 028); the pair row is then committed in one write scope. Any failure before that commit returns an error. Asset rows without a pair may remain; they are role-free (027 D4) and are cleaned up under S2.

## 4. Acceptance against #11

| #11 criterion | Status |
|---|---|
| Verified originals remain immutable | Met (changed-bytes conflict leaves row and blobs unchanged; tests on both engines) |
| Same frame and bytes replays; changed bytes conflict | Met |
| Failed writes receive no durable success | Met (failure injected after asset registration and in the blob store) |
| Incomplete pairs retain explicit QC causes | Met (`failed` + `nir_missing`) |
| Upload validation: type, dimensions, size, checksum, filename isolation | Met |
| Duplicate/conflict; crash before commit; missing-NIR fixture | Met |
| **Real approved pair with GV-AI-01** | **Not met.** Needs genuine Capture QC; #11 stays open |
| Transport and genuine QC evidence separately identified | Met: this record and update 010 label all QC results as fixture-only |

## 5. Review record

| Step | Result |
|---|---|
| AGY implementation | `a8db8c5` |
| Codex audit of `a8db8c5` (AI technical review) | CORRECTIONS REQUIRED. **C1 (blocking):** a different authorized principal uploading changed bytes received `409` instead of `403`, disclosing the occupied slot. **C2 (spec correction):** the frame was looked up before the operator's session ownership was checked |
| Corrections | `971885e`, applied directly by Claude with a regression assertion (owner accepted) |
| Codex focused re-verify of C1/C2 | SATISFACTORY |
| Human peer review | `everything73211` **approved** `971885e` ([review 6237176672](https://github.com/PhilRice-Group-N/api-server/pull/45#pullrequestreview-6237176672)) and merged as `f12c16a` (not the author). Merged tree equals the approved head |

## 6. Outstanding items

- **Frontend contract discussion (not agreement).** On 2026-12-08 the frontend lead (`Pakibabes`) asked on [api-server#12](https://github.com/PhilRice-Group-N/api-server/issues/12) whether dashboard uploads of saved RGB + NIR pairs should use `dataset_replay` (the only source without a device) or a new web-upload source. Under this design, every `dataset_replay` upload requires a source manifest. This question is **open**. It is not frontend agreement to D7 or to the pair DTOs.
- **Genuine Capture QC:** GV-AI-01 integration through `app/core_adapter/`; the port shape touches OD-B02 and needs AI Core lead (L1) agreement first.
- **S2:** orphaned asset cleanup. **OD-B03:** admin bulk-import CLI. **#12:** OpenAPI freeze.
