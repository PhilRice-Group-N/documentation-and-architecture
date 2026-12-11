# Development Update — BE-M3-04 Sealed Run Publication and Result, Sweep and Export APIs

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-11` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Implementer: Codex (`gpt-6-sol`, medium effort) in four bounded sessions, under the owner's dispatch on api-server#15. P2 review correction: Claude (Opus 5.5, medium), at the owner's direction |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#15` (closed as completed for the provisional backend implementation once this record is published; see [Remaining Work](#remaining-work)). PR [#49](https://github.com/PhilRice-Group-N/api-server/pull/49) (merged) |
| **Branch** | `jones21312321313213/BE-M3-04` |
| **Source Commit SHA(s)** | `279bb73` (results migration and fenced publisher), `a0a010c` (run reads, sweep, exports, OpenAPI), `60bd969` (immutability and access tests), `e274936` (audit corrections F1–F4), `ddb4897` (P2 source-manifest reader) |
| **Final Head SHA** | `ddb4897b2b32fe3d65d901376230a100e596d14a` |
| **Merge SHA** | `30f80a367dd99aa29ff4e7157c6fa31601b4df29` (merged 2026-12-11T14:30:06Z by `everything73211`, not the author) |
| **Decisions** | Owner decisions G1–G7 ([#15 comment](https://github.com/PhilRice-Group-N/api-server/issues/15#issuecomment-7613568668)); revised dispatch boundary ([#15 comment](https://github.com/PhilRice-Group-N/api-server/issues/15#issuecomment-7621237746)); L1 agreement to A1–A6 ([#15 comment](https://github.com/PhilRice-Group-N/api-server/issues/15#issuecomment-7622434746)). Earlier decisions reused: D1, D4–D6 and D8 on api-server#13 ([update 011](011-be-m3-02-durable-job-queue.md)) |
| **Review Evidence** | **Independent Claude technical audit (AI technical review; not an approval):** PASS-WITH-CORRECTIONS on `15d56e8..60bd969`; F1–F4 corrected in `e274936`; focused recheck **PASS**. **Human review:** `everything73211` requested changes for a P2 finding ([review 6300047494](https://github.com/PhilRice-Group-N/api-server/pull/49#pullrequestreview-6300047494)), which was corrected in `ddb4897`, then approved `ddb4897` ([review 6300203352](https://github.com/PhilRice-Group-N/api-server/pull/49#pullrequestreview-6300203352)) |
| **Post-merge Verification** | Run [`48803005281`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48803005281) on `30f80a3`: 936 passed, 2 skipped; `docker-build` success |
| **Related Blueprint Objective** | DO-2.2, DO-2.3, DO-3.2 / BE-OBJ-04 |
| **Related GV Task** | GV-API-02, GV-ARCH-02 |
| **Status** | `Independently verified` (AI technical review) and `Merged with human peer approval`. **Provisional:** contracts are not frozen (`gv-kernel-v1.0` freeze and OD-B01 outstanding). **No formal scientific acceptance:** the L2 agreement on A2 and the Research Adviser's REC-4 decision are outstanding. No Gate 0 or Gate 1 claim. Not applied to hosted Supabase |

---

## Summary of Changes

This adds the M3 result layer on top of the BE-M3-02 queue:
- `0004_results`, with the four result tables and their database protections;
- a transactional publisher that runs inside `JobQueueService.complete(claimed, publish)`: the lease fence runs first and the seal is written last;
- sealed, immutable runs and children;
- provisional read routes: run list/history, status, kernels, manifest, protected run assets, a read-only 21-point sweep, and sealed JSON/CSV exports.

All scientific computation stays in `grainvision-core==0.1.0` (ADR-3), which the owner and L1 accept as a provisional source (G7/A6). The decisions below are owner decisions within the owner's authority, plus L1's agreement; they are not formal scientific acceptance.

## Decisions Applied

| # | Decision | Owner (G) | L1 (A, JohnClyde121) | Still outstanding |
|---|---|---|---|---|
| 1 | OD-03: masks stored inline as COCO RLE text, provisional 65536-character (64 KiB) cap, SHA-256 over the canonical RLE including `[height, width]`, `mask_too_large` with no truncation | (a) | Agreed | — |
| 2 | OD-04: Paradigm 2 runs self-contained at Gate 1; `parent_masks_source_run_id` stays NULL | (a) | Agreed | **L2** |
| 3 | OD-05: truncated or empty-mask milled kernels are eligible with `invalid_geometry`, counted as invalid and never as 0 % chalky | (a) | Agreed (truncation and geometry scope) | **Research Adviser, REC-4** (broken-kernel eligibility) |
| 4 | OD-14: `inference_location` ∈ `host_api`, `hybrid_host_api`, `local_edge_legacy_pi`, `local_edge_pi5` | (a) | Agreed | — |
| 5 | OD-15: PCH-13 `run_seals` and PCH-15 role-free assets | (a) | Agreed | — |
| 6 | OD-B01: run read routes, provisional | (a), provisional | n/a | Contract freeze; documentation corrections (F5) |
| 7 | GV-ARCH-02: `grainvision-core==0.1.0` as the provisional serializer, sweep, digest and RLE source | provisional | Agreed, provisional | `gv-kernel-v1.0` freeze |

The owner waived separate frontend and QA agreements as gates for closing this backend issue. The technical acceptance tests stayed mandatory.

**Operator access (owner-approved):** run results follow the M2 capture rule. Admin and researcher can read every run. An operator can read a run only through their own capture session (`created_by_user_id`/`operator_user_id`) or as its requester. Every other role can read only the runs it requested.

## Technical Implementation Changes

- **Migration** (`alembic/versions/0004_results.py`, revises `0003_analysis`; this is the results migration that D1 moved to #15):
  - **Tables:** `analysis_runs`, `predicted_instances`, `kernel_measurements`, `run_seals`.
  - **CHECKs:** the G4 `inference_location` list; `ck_kernel_validity` equals core 0.1.0's 7 `measurement_validity` values; valid-count and invalid-null rules; no parent reuse (G2).
  - **Both engines:** UPDATE/DELETE-blocking triggers on all four tables, and a seal guard that rejects children for a sealed run.
  - **PostgreSQL only:** `TRUNCATE` blocks; `gv_runtime` gets only `SELECT, INSERT`, with RLS select/insert policies, following the 0002/0003 pattern.
  - **Chain:** a single head, and `include_object` is unchanged.
- **Models:** `app/models/results.py`.
- **Core adapter:** `app/core_adapter/grainvision_results.py` is the only import point for `grainvision_core` in this feature. It provides the sweep, the CSV projection, canonical JSON/SHA-256, RLE, record validation and the validity vocabulary. The TID251 rule and `tests/test_layering.py` allow it.
- **Publisher:** `app/services/result_publisher.py` `build_publish(payload)`. It validates the records through core, checks config and artifact provenance against the job, inserts the run, then the children, then the `run_seals` row (manifest, JSON bytes, CSV bytes, SHA-256s) last. Any error rolls back the whole `complete` transaction.
- **Reads:** `app/repositories/results.py`, `app/services/results.py`, `app/schemas/results.py`, `app/routers/v1/runs.py`:
  - `GET /v1/runs` (history, keyset cursor);
  - `GET /v1/runs/{run_id}` (status);
  - `GET /v1/runs/{run_id}/kernels` (paginated; `projection` = full or summary);
  - `GET /v1/runs/{run_id}/manifest` (sealed manifest, `inference_location`, config and artifact hashes, asset links);
  - `GET /v1/runs/{run_id}/assets/{sha256}` (RGB/NIR images and the dataset-replay source manifest of the run's own pair);
  - `GET /v1/runs/{run_id}/sweep` (0.40–0.60 in steps of 0.01 via core; writes nothing);
  - `GET /v1/runs/{run_id}/export.{json|csv}` (streams the sealed bytes verbatim; ETag is the sealed digest; `no-store`).
  - There is still no `POST /v1/runs` (D6).
- **P2 correction (`ddb4897`):** the manifest's `source_manifest` link went through the image-only reader and returned 404. A new `AssetService.open_source_manifest()` accepts only `application/octet-stream`. `asset_allowed()` sends RGB/NIR digests to `open_image()` and the pair's own source manifest to the new reader. Image-only validation is unchanged, and other non-image assets remain unreachable.
- **OpenAPI** (`openapi/v1.json`): adds 3 run paths and 4 schemas, and converts the 4 draft run operations to `implemented-provisional`. M1 identity and M2 capture paths are unchanged. The document still states "Not frozen; Gate 0 has not passed".
- **Dependencies:** none added (`grainvision-core==0.1.0` was already pinned).

## Integration Impact

- **Affected Repositories:**
  - `api-server`: #14 (worker) publishes through `build_publish`. The real integrated run is verified in #14/#19.
  - `ai-model`: L1 will align `quantify_paradigm_1`/`quantify_paradigm_2` in core `v0.1.1` to emit `eligible=True` on `invalid_geometry`. This is a **#14 integration prerequisite**; #15 keeps core 0.1.0, whose record, summary, sweep, digest, RLE and CSV paths already accept that combination.
  - `web-dashboard`: the run routes are provisional, so the generated client should treat them as subject to change.
- **Contract / Interface Changes:** provisional `/v1/runs` reads, as listed above. Nothing is frozen.
- **Database Changes:** `0004_results` (local and CI only). **Not applied to hosted Supabase.**

## Acceptance Criteria and Evidence

All tests run on both SQLite WAL and PostgreSQL 17 unless marked as PostgreSQL-only.

| AC | Requirement | Tests |
|---|---|---|
| AC1 | Fence first, seal last, no children after the seal | `test_expired_then_reclaimed_publish_once`, `test_sealed_results_reject_late_children_and_mutation` |
| AC2 | **QA-API-03 (a)** expiry before reclaim: late renewal and publication update 0 rows; zero rows in all four tables | `test_expired_then_reclaimed_publish_once` |
| AC3 | **QA-API-03 (b)** reclaim at `lease_generation = 2` with the same `run_id` seals exactly once; worker 1's late publication adds no rows | `test_expired_then_reclaimed_publish_once` |
| AC4 | **QA-API-03** partial write leaves zero rows | `test_partial_failure_rolls_back_all_result_rows`, `test_malformed_second_record_rolls_back`, `test_oversized_mask_rejects_without_truncation` |
| AC5 | Sealed runs and children are immutable; TRUNCATE blocked; least-privilege grants | `test_sealed_results_reject_late_children_and_mutation`, `test_postgres_result_truncate_and_runtime_grants` (PostgreSQL-only) |
| AC6 | Valid zero vs invalid null, DB→JSON→CSV→JSON; RLE, dimensions and SHA-256 round-trip | `test_db_json_csv_json_zero_null_and_rle` |
| AC7 | Exact 0.50 boundary, computed by core | `test_sweep_read_only_and_exports_are_sealed_bytes`, `test_core_partition_denominators_and_exact_boundary` |
| AC8 | Separate count and area denominators; the G3 partition; full core validity vocabulary | `test_core_partition_denominators_and_exact_boundary`, `test_publish_each_nonvalid_core_validity`, `test_db_validity_literals_match_core` |
| AC9 | **QA-SCI-07** 21-point read-only sweep (row counts and seal hashes unchanged) | `test_sweep_read_only_and_exports_are_sealed_bytes` |
| AC10 | **QA-API-07** exports byte-identical to the sealed bytes and SHA-256 across repeated requests | `test_sweep_read_only_and_exports_are_sealed_bytes` |
| AC11 | Kernel pagination, manifest provenance, protected assets, operator scope | `test_routes_history_pagination_manifest_and_authz`, `test_private_asset_link_and_stream_authorization`, `test_history_cursor_has_no_duplicates_or_gaps`, `test_operator_session_scope_on_all_run_reads`, `test_kernels_three_page_walk`, `test_dataset_replay_source_manifest_link_streams_octet_stream` |
| AC12 | OpenAPI synchronized and not frozen | `tests/test_openapi_export.py` |

**Tested scope of the QA items.** QA-API-03's integrated publisher checks (a), (b) and partial write ran through `JobQueueService.complete` with this issue's real publisher, using synthetic core-validated records. QA-SCI-07 and QA-API-07 ran on sealed fixture runs. Evidence from a genuine worker with real inference is left to #14/#19.

## Testing Results

- **Local, before the audit corrections (`e274936`):** full suite 932 passed, 2 skipped (SQLite WAL + PostgreSQL 17); `ruff check` and `ruff format --check` clean. Both skips are the SQLite runs of PostgreSQL-only grant and TRUNCATE tests.
- **Independent audit recheck:** targeted tests 33 passed, 1 skipped (the same PostgreSQL-only skip).
- **Local, P2 correction (`ddb4897`):** affected suites (`test_result_routes`, `test_asset_service`, `test_asset_routes`, `test_pair_ingest`, `test_pair_routes`, `test_layering`, `test_openapi_export`) 112 passed; `ruff check`, `ruff format --check` and `git diff --check` clean.
- **PR CI on `ddb4897`:** run [`48800271172`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48800271172). 936 passed, 2 skipped; `docker-build` success.
- **Post-merge CI on `30f80a3`:** run [`48803005281`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48803005281). 936 passed, 2 skipped (both are SQLite runs of PostgreSQL-only tests); `docker-build` success. No regression.
- **Baseline before #15:** `15d56e8`.

## Independent Audit Summary

| Finding | Severity | Outcome |
|---|---|---|
| F1: `ck_kernel_validity` rejected 4 of core's 7 validity values, so runs with those invalid kernels could never be sealed | High | Corrected in `e274936`: CHECK equals core's literals; test that the database and core sets match; publish test for each invalid value |
| F2: run reads gave operators global access | Medium | Corrected in `e274936` to the M2 operator rule; approved by the owner |
| F3: 11 stale expectations for the migration head, table catalog and route inventory (no regressions) | Gate | Corrected in `e274936` |
| F4: test gaps (over-cap mask, malformed-record rollback, a tautological SHA check, multi-page kernels) | Low | Corrected in `e274936` |
| F5: OpenAPI documentation accuracy. The implemented run responses still reference draft schemas, the new schemas carry the exporter's default status marker, and the superseded draft `/export` remains | Low | **Deferred** to the OD-B01 settlement. Makes no freeze claim |

Human review: `everything73211` found a P2 (the dataset-replay `source_manifest` link returned 404). It was corrected in `ddb4897` with regression tests on both engines, and the reviewer then approved.

## Execution Metrics

| Item | Value |
|---|---|
| Planning (Claude Opus 5.5, medium) | Handoff of 7.8 KB; owner decisions consolidated into one request |
| Codex implementation (`gpt-6-sol`, medium) | Four sessions: phase 1 ~8 min, phase 2 ~7 min, phase 3 ~10 min, corrections ~12 min. Each phase ended at a budget checkpoint (≤35/30 requests; 60K/80K context) |
| Independent Claude audit and recheck | ~6 min |
| Five-hour quota reading | 8 % at every snapshot from dispatch to recheck |
| Phase 1 peak input | 100,798 tokens (the #12 baseline was 150,540). Token and request totals are aggregated outside the agents with `gv-efficiency.py report` |
| Overrun | ~50 min from first dispatch to recheck, against a 30-min target. Causes: three budget checkpoints, a role-header error in the Codex spec, and two full dual-engine suite runs |

## Known Issues

- F5 OpenAPI documentation accuracy, deferred to OD-B01.
- The mask cap is provisional until it is measured on a dense real tray (OD-03).

## Remaining Work

- **Scientific:** the L2 agreement on A2 (OD-04); the Research Adviser's decision on broken-kernel eligibility under REC-4 (OD-05); the `gv-kernel-v1.0` freeze (GV-ARCH-02).
- **Contract:** the OD-B01 settlement and the F5 documentation corrections; the frozen contract.
- **#14 prerequisites:** runtime/ONNX artifacts and data; OD-B02; L1 agreement on the `model_artifacts` columns (PCH-14); the core `v0.1.1` quantifier alignment.
- **Genuine worker evidence:** #14/#19.

## Related Architecture Documents

- [`database/data-dictionary.md`](../database/data-dictionary.md) §7.C–E
- [`database/constraints-and-scientific-integrity.md`](../database/constraints-and-scientific-integrity.md) §8.2a
- [`plans/004-backend-implementation-roadmap.md`](../plans/004-backend-implementation-roadmap.md) WG-8
- [`plans/008-gate-0-decision-guide.md`](../plans/008-gate-0-decision-guide.md) OD-03, OD-04, OD-05, OD-14, OD-15, OD-B01
- [update 011](011-be-m3-02-durable-job-queue.md) (BE-M3-02 queue)
