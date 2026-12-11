# Development Update — BE-M2-03 Pair Ingestion with the Capture QC Port and Replay Provenance

> Historical record of PR #45 as of 2026-12-08. Genuine QC integration and the later owner-directed #11 closure are recorded in [update 012](012-be-m2-03-genuine-capture-qc.md).

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-08` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Implementer: AGY (`gemini-4-carbon-low`, low effort), per the owner's written dispatch on api-server#11. Corrections C1/C2: Claude (owner-accepted, Codex re-verified) |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#11` (**open**). PR [#45](https://github.com/PhilRice-Group-N/api-server/pull/45) (merged) |
| **Branch** | `jones21312321313213/Issue-11` |
| **Source Commit SHA(s)** | `a8db8c5` (implementation), `971885e` (Codex corrections C1/C2) |
| **Final Head SHA** | `971885ebb6686696d4d94ea54a582d07866df7b9` |
| **Merge SHA** | `f12c16a9e18169cd65acdd9709e7215078df70be` (merged 2026-12-08 by `everything73211`, not the author). Merged tree equals the approved head |
| **Decisions** | Owner decisions 1–7 and dispatch ([#11 comment](https://github.com/PhilRice-Group-N/api-server/issues/11#issuecomment-7510665538)). Consolidated in [`029`](../plans/029-be-m2-03-pair-ingestion-implementation-plan.md) |
| **Review Evidence** | **AI technical review (Codex; not an approval):** one audit of `a8db8c5` (C1 blocking, C2 spec correction), focused re-verify of `971885e` SATISFACTORY. **Human peer review:** `everything73211` approved `971885e` ([review 6237176672](https://github.com/PhilRice-Group-N/api-server/pull/45#pullrequestreview-6237176672)) |
| **Post-merge Verification** | Run [`48025141598`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48025141598) on `f12c16a`: 809 passed, `docker-build` success |
| **Related Blueprint Objective** | DO-1.2, DO-3.2 / BE-OBJ-02 |
| **Related GV Task** | GV-API-01; GV-AI-01 (upstream, **not integrated**) |
| **Status** | `Independently verified` (AI technical review, findings fixed) and `Merged with human peer approval`. **Issue open:** genuine GV-AI-01 Capture QC pending. Routes **provisional** (frontend agreement outstanding) |

---

## Summary of Changes

Adds original RGB/NIR pair ingestion on top of the #9 schema and the #10 asset registry: a multipart upload route and a pair detail route, server-side image validation, replay and conflict handling, Mode A replay provenance with a required source manifest, and a Capture QC port with a deterministic, explicitly non-genuine fixture. No migration. Full design and decisions: [`029`](../plans/029-be-m2-03-pair-ingestion-implementation-plan.md).

## Technical Implementation Changes

- **Routes** (`app/routers/v1/pairs.py`): `POST /v1/sessions/{session_id}/pairs`, `GET /v1/image-pairs/{id}`; admin, researcher, operator (operators limited to their own sessions); evaluator `403`.
- **Validation** (`app/services/image_probe.py`): streamed byte limit, Pillow format check, verify and decode under the pixel limit; OD-07 formats and modes; RGB/NIR dimension match; filenames ignored.
- **Service** (`app/services/pair_ingest.py`): session authorization before frame lookup; replay `200`, changed bytes `409 immutable_record`, other principal `403`; race handling; assets via the existing `AssetService.register`, then one pair write.
- **QC port** (`app/core_adapter/capture_qc.py`): `CaptureQcPort`, `FixtureCaptureQc` (`qc_engine: "fixture"`, `genuine: false`, never `passed`).
- **Persistence:** `ImagePairRecord`, `SqlImagePairRepository`, unit-of-work wiring.
- **Settings:** `GV_MAX_UPLOAD_BYTES` (52,428,800), `GV_MAX_IMAGE_PIXELS` (40,000,000). **Dependencies:** `pillow`, `python-multipart` (hash-pinned locks regenerated).
- **New error code:** `422 pair_dimension_mismatch`. The other codes used (`400 unreadable_image`, `413 payload_too_large`, `415 unsupported_media_type`, `422 asset_hash_mismatch`, `409 immutable_record`) were already catalogued.

## Integration Impact

- **Affected Repositories:** `api-server`; `web-dashboard` (Test Grading uploads); `edge-client` (later, through #18); `ai-model` (GV-AI-01 Capture QC).
- **Contract / Interface Changes:** additive, provisional routes. The OpenAPI contract is **not frozen** (#12).
- **Required Action by Other Developers:** the frontend lead's `dataset_replay` question on [api-server#12](https://github.com/PhilRice-Group-N/api-server/issues/12) is an **open contract discussion**: dashboard uploads under `dataset_replay` must now include a source manifest. The AI Core lead should review the `CaptureQcPort` shape (OD-B02) before GV-AI-01 integration.

## Testing Results

- **Commands / Suites Run:**
  - PR CI on `971885e`: run [`48024565245`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48024565245): 809 passed, `docker-build` success.
  - Post-merge CI on `f12c16a`: run [`48025141598`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48025141598): 809 passed, `docker-build` success.
  - Baseline before #11: 790 passed (`7dd6409`). New: `tests/test_pair_ingest.py`, `tests/test_pair_routes.py` (images generated in-test; no binary fixtures).
- **Coverage:** valid ingest with server-derived dimensions; `415`, `400`, `413` (bytes and pixels), `422` dimension mismatch and checksum mismatch; filename isolation; missing NIR; replay, changed-bytes conflict, other principal, insert race; failure injected after asset registration and in the blob store (no pair row, retry succeeds); roles and operator ownership; Mode A manifest rules and flagged JPEG; fixture QC determinism.
- **Observed Outcome:** pass in all runs (SQLite WAL and PostgreSQL 17, including the runtime role). Local coordinator run matched CI. No hosted connection.
- **Environment:** Python `>=3.12,<3.13`; PostgreSQL 17 (Docker, CI); SQLite WAL.
- **Evidence Class:** Software Fixtures. **No genuine Capture QC or hardware evidence.**

## Execution Metrics

| Item | Value |
|---|---|
| Total active time | **41.5 min** (16:16:17 → 16:57:46 +08:00; target 30) |
| AGY implementation | ~30.5 min (target 15) |
| Codex audit | ~4 min |
| Corrections, re-verify, PR | ~5.5 min |
| Gemini quota (AGY) | weekly 20% → 6% at AGY end (~14 points); 5-hour 100% → 51% |
| After Codex runs | weekly 5%, 5-hour 50% |

## Known Issues

- **Capture QC is fixture-only** and must not be cited as QC evidence.
- **#11 was auto-closed by the PR #45 merge**, because the PR body contained "close #11" inside "does not close #11". Claude reopened it the same day, per the owner's instruction to keep it open.
- Asset rows without a pair can remain after a failed pair write (owner decision 5; S2).
- pytest reports 39 warnings; whether any are new was not assessed.

## Remaining Work

- Genuine GV-AI-01 Capture QC through `app/core_adapter/` and a real approved pair (closes the remaining #11 criterion); L1 agreement on the port (OD-B02).
- Frontend agreement on D7 and the pair DTOs, including the `dataset_replay` upload-source question.
- S2 orphan cleanup; OD-B03 bulk-import CLI; #12 OpenAPI freeze; edge sync (#18).

## Related Architecture Documents

- [`029-be-m2-03-pair-ingestion-implementation-plan.md`](../plans/029-be-m2-03-pair-ingestion-implementation-plan.md) — decisions, design, review record
- [`../architecture/api-design.md`](../architecture/api-design.md) — §7.2 pair upload and Mode A replay, §11
- [`../architecture/configuration-and-environments.md`](../architecture/configuration-and-environments.md) — upload limits
