# Development Update — BE-M3-03 Core Runtime Worker and Artifact Registry

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-12` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Implementer: Codex (`gpt-6-sol`, medium effort), one session in two bounded phases (initial implementation and the F1–F6 audit corrections), dispatched by the owner on api-server#14. Coordinator verification and the corrections for the human review: Claude (Opus 5.5, medium), at the owner's direction |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#14` (closed as completed for its D9 backend scope once this record is published; see [Remaining Work](#remaining-work)). PR [#50](https://github.com/PhilRice-Group-N/api-server/pull/50) (merged) |
| **Branch** | `jones21312321313213/Issue-14` |
| **Source Commit SHA(s)** | `4661eec` (registry, runtime adapter, worker, entry point, docs, tests), `2638e79` (audit corrections F1–F6), `84512b7` (human review P1/P1/P2), `4b9a223` (lost-lease test strengthened) |
| **Final Head SHA** | `4b9a223` |
| **Merge SHA** | `c03816939d8230d9db5a95384b0d8783219f27cf` (merged 2026-12-11T16:30:36Z by `everything73211`, not the author) |
| **Decisions** | Owner decision **D9**, the revised completion boundary ([#14 comment](https://github.com/PhilRice-Group-N/api-server/issues/14#issuecomment-7624824690)). It records OD-B02 against the existing core interfaces, defers PCH-14 L1 agreement, and moves acceptance of genuine paired inference to api-server#19. Reused: D8 (api-server#13), and G1–G7 with L1 agreement A1–A6 (api-server#15, [update 013](013-be-m3-04-sealed-run-publication-and-results.md)) |
| **Review Evidence** | **Independent Claude technical audit (AI technical review; not an approval):** CHANGES REQUIRED on `4661eec` (F1–F6); focused re-audit of `2638e79` **APPROVE**; audit of the human-review corrections `84512b7` **APPROVE**. **Human review:** `everything73211` requested changes ([review 6301966498](https://github.com/PhilRice-Group-N/api-server/pull/50#pullrequestreview-6301966498): two P1 findings and one P2), which were corrected in `84512b7` and `4b9a223`, then approved `4b9a223` ([review 6302367932](https://github.com/PhilRice-Group-N/api-server/pull/50#pullrequestreview-6302367932)) |
| **Pre-merge CI** | Run [`48824772376`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48824772376) on `4b9a223`: success |
| **Post-merge Verification** | Run [`48825761998`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48825761998) on `c038169`: `lint-and-test` success (989 passed, 2 skipped, including both `test_auth_verifier` timing cases); `docker-build` success |
| **Related Blueprint Objective** | DO-2.4, DO-3.2 / BE-OBJ-03 |
| **Related GV Task** | GV-API-02; GV-AI-02 and GV-ARCH-02 (upstream) |
| **Status** | `Independently verified` (AI technical review) and `Merged with human peer approval`, **for the D9 backend scope only**. **Provisional:** the `model_artifacts` columns (PCH-14 L1 agreement deferred) and every result contract stay provisional and unfrozen. **No genuine inference evidence and no formal scientific acceptance:** no approved GV-AI-02 artifact or genuine paired input was used. No Gate 0 or Gate 1 claim. Not applied to hosted Supabase |

---

## Summary of Changes

The M3 inference path is now built on the BE-M3-02 queue and the BE-M3-04 sealed publisher:
- an artifact registry with integrity validation;
- a PyTorch-free core runtime adapter;
- a single durable inference worker that claims a job, renews its lease while it works, infers, and publishes through `JobQueueService.complete(claimed, build_publish(...))`.

Every missing, mismatched, unsupported or incompatible artifact or input fails explicitly with a typed code, and production has no fixture fallback. All scientific logic stays in `grainvision-core==0.1.0` and is reached only through `app/core_adapter/` (ADR-3).

## Decisions Applied (D9)

| # | Item | D9 outcome |
|---|---|---|
| 1 | **OD-B02 runtime** | Recorded against existing interfaces: `grainvision_core.runtime` (`ModelArmManifest`, `OnnxArmPredictor`, `PredictedInstance`, `compute_artifact_identity_sha256`), with the existing registration, quantification, fusion and contract functions. CPU ONNX Runtime 1.32.0 from the existing lock. AI reference: ai-model `main` at `b517dd9`. AI PR #4 is exploratory and is not approved evidence |
| 2 | **PCH-14 (`model_artifacts` columns)** | L1 agreement **deferred**. Columns unchanged and provisional; no migration in this PR |
| 3 | **`invalid_geometry` eligibility (core v0.1.1)** | No backend compensation. Core output that fails publisher validation ends as a permanent `invalid_result` with zero rows |
| 4 | **Genuine paired inference acceptance** | **Moved to api-server#19** as mandatory. Not executed here and not marked as passed |
| 5 | **Fixture fallback** | Forbidden in production. Test-only predictors, registries and registration stand-ins live under `tests/` only |

## Technical Implementation Changes

- **Artifact registry** (`app/services/artifact_registry.py`):
  - **Register:** computes the identity digest through core.
  - **Resolve:** checks that the file exists, the file SHA-256, the identity digest, retirement, and that the format, arm and precision are supported.
  - **Typed errors:** `artifact_missing`, `artifact_checksum_mismatch`, `artifact_identity_mismatch`, `artifact_unsupported`, `artifact_retired`.
- **Core runtime adapter** (`app/core_adapter/runtime.py`):
  - **Model setup:** builds `ModelArmManifest` and `OnnxArmPredictor`.
  - **Image routing:** RGB goes to the predictor and BGR only to core registration. NIR-only (B) and dual-branch (C) arms predict on NIR registered into RGB coordinates, and the early-fusion arm (D) stacks registered NIR with RGB. Registration that does not converge fails with `registration_failed`.
  - **Quantification and fusion:** paradigm 1, paradigm 2 and Model C fusion go through core.
  - **Calibration:** goes through core `Paradigm2Config.from_profile`. With no calibrated reference intensities, the job fails with `calibration_reference_unavailable`.
  - **Runtime configuration:** `apply_runtime_config` checks `config_sha256` with core `compute_config_sha256` and applies `conf_threshold` and `nms_iou_threshold`. Unknown keys, a different `input_size` and out-of-range values fail explicitly.
  - **Input errors:** carry their own codes (`InferenceInputError`).
- **Durable worker** (`app/services/inference_worker.py`, entry point `app/worker.py`):
  - **One worker per process:** stable `worker_lease_id` (injectable for tests) and `sweep_expired` at start-up and before each claim.
  - **Lease heartbeat:** a background thread renews the lease every `heartbeat_seconds` while the model loads and inference runs. A lost lease or a failed final fenced renew publishes nothing.
  - **Failure mapping:** any error while loading the model is a permanent `artifact_unsupported`. Storage unavailability is transient. Any other unexpected error is a fenced, permanent `inference_failed`, and only the exception class is logged.
- **Provenance in the sealed manifest:** core wheel version; onnxruntime version; artifact identity and primary/secondary SHA-256; `config_sha256` and the effective thresholds; RGB and NIR asset SHA-256s; `inference_location`; lease id, generation and attempt.
- **Layering:** new `grainvision_core` imports exist only in `app/core_adapter/`. `torch` is absent from the import graph and from both locks.

## Integration Impact

- **Unchanged:** no schema change, migration, route or OpenAPI change. Publication reuses #15's `build_publish` unchanged.
- **Downstream:** #16, #19 and #20 can depend on this worker. Their own authorization and integration requirements still apply (see [Remaining Work](#remaining-work)).

## Acceptance Criteria and Evidence

| AC | Result | Evidence (SQLite and PostgreSQL unless noted) |
|---|---|---|
| AC1: missing, checksum-mismatched, identity-mismatched, unsupported and retired artifacts fail explicitly; no production fallback | Pass | `test_registry_integrity_matrix`; `test_real_registry_failure_matrix` (real registry and `OnnxArmPredictor` through the worker, including non-ONNX bytes with a matching hash and a file swapped after resolve), each with its typed code and zero runs or seals |
| AC2: publication only through `complete` and `build_publish`; complete provenance | Pass | `test_worker_seals_once`; audit review of the provenance fields |
| AC3: restart or lost lease keeps one run ID and one seal | Pass | `test_expired_during_inference_reclaims_same_run`, `test_lost_lease_during_inference_publishes_nothing`, `test_heartbeat_keeps_lease_through_slow_inference`. Mutation checks showed both heartbeat tests fail when the heartbeat is disabled |
| AC4: software determinism | Pass (zero-kernel path) | `test_same_provenance_seals_identically_in_fresh_databases`: the worker runs twice in fresh databases and the seals are identical. This is software determinism only, not scientific reproducibility |
| AC5: PyTorch-free runtime | Pass | `test_worker_import_has_no_torch`; no `torch` in the locks |
| AC6: rejected core output fails explicitly, with no compensation | Pass | `test_publisher_rejects_invalid_core_record_permanently` |
| Runtime config is applied and sealed | Pass | `test_worker_applies_job_runtime_config_and_seals_it`, `test_runtime_config_*`, `test_worker_rejects_config_hash_mismatch_permanently` |
| AC7: layering, Ruff, OpenAPI consistency | Pass | `tests/test_layering.py`, TID251, `ruff check` and `ruff format --check` |
| Genuine paired inputs give reproducible counts and ratios; known-good paired run | **Not executed: moved to #19** | No approved artifact or genuine paired input was used |

## Testing Results

- **Coordinator full suite on `2638e79`** (SQLite and local Docker PostgreSQL 17): 972 passed, 2 skipped. Ruff check and format clean.
- **Focused tests after the human review on `84512b7` / `4b9a223`:** 45 worker tests passed on both engines. Ruff clean.
- **Coordinator full local suite on `4b9a223`:** 987 passed and 2 failed. Both failures are in `tests/test_auth_verifier.py::test_invalid_claims_are_401` (the `nbf` and `iat` cases). They compute "now + 2 min" at collection time, so the claims had expired by the time they ran in a slow run. That timing problem predates this PR, this PR does not touch auth, and the tests pass when run alone.
- **CI:** pre-merge run `48824772376` succeeded on `4b9a223`; post-merge run `48825761998` on `c038169` gave 989 passed, 2 skipped, and `docker-build` success.

## Independent Audit Summary

The audit is an AI technical review, not an approval.

**Audit of `4661eec`: CHANGES REQUIRED.**
- **F1:** untyped runtime errors escaped the worker.
- **F2:** typed adapter codes were lost.
- **F3:** the backend did calibration midpoint math, an ADR-3 violation.
- **F4:** the determinism test bypassed the worker.
- **F5:** the failure matrix ran only at unit level.
- **F6:** possible BGR input to the predictor.

**Re-audit of `2638e79`: APPROVE.** F1–F5 were fixed, and F6 was fixed in code. The core does not document the predictor's channel order as a contract, so verifying it moves to #19.

**Human review** (`everything73211`, P1, P1, P2): lease renewal during inference, registered NIR for the B arm, and applying the job's `runtime_config`. These were corrected in `84512b7`, and the audit of that commit returned **APPROVE**. The lost-lease test was then strengthened in `4b9a223`.

## Execution Metrics

- **Codex:** one session, `01a265a8-e449-7583-af7a-b358f461d3b2`. Both phases stopped at the guard's quota checkpoint: the first at the authorized 15 pp, and the F1–F6 corrections at a 25 pp cumulative cap that the owner authorized. The coordinator ran the final gates without using Codex quota.
- **Elapsed time:** about 44 minutes from planning to opening the PR, against a 30-minute target. The overrun came from the correction round and two full-suite runs.

## Known Issues

- **R1 (low):** a transient database `OperationalError` inside the worker fails the job permanently as `inference_failed` instead of retrying. Tracked separately.
- **N2 (low):** enqueue does not yet check `config_sha256` against `runtime_config`. The worker rejects mismatches permanently. Validate at enqueue once the enqueue route exists. Hashing floats the same way across languages is still provisional.
- **Paradigm 2:** the schema has no calibrated NIR reference intensities, so every paradigm 2 job fails explicitly with `calibration_reference_unavailable`.

## Remaining Work

| Item | Owner | Tracking |
|---|---|---|
| Genuine paired inference: reproducible counts and ratios; known-good paired run with exact input, wheel and model hashes (mandatory) | Backend (`jones21312321313213`) | api-server#19 |
| Predictor channel-order verification against the approved GV-AI-02 export and training preprocessing (mandatory) | Backend (`jones21312321313213`), confirmed by L1 (`JohnClyde121`) | api-server#19 |
| Approved GV-AI-02 ONNX artifact delivered with its exact hashes | AI Core lead L1 (`JohnClyde121`) | api-server#19 prerequisite |
| Core `v0.1.1` quantifier alignment (`eligible=True` on `invalid_geometry`) | L1 (`JohnClyde121`) | api-server#19 prerequisite |
| Calibrated NIR reference intensities for paradigm 2 (core profile fields, then an Alembic-only schema change once agreed) | L1 (`JohnClyde121`) for the definition; backend for the migration | api-server#19 prerequisite |
| PCH-14 L1 agreement on the `model_artifacts` columns | L1 (`JohnClyde121`) | api-server#19 prerequisite |
| R1: handle transient database failures in the worker | Backend (`jones21312321313213`) | [api-server#51](https://github.com/PhilRice-Group-N/api-server/issues/51) |
| Still outstanding from update 013 | Owners as recorded in [update 013](013-be-m3-04-sealed-run-publication-and-results.md) | L2 on A2, Research Adviser REC-4, `gv-kernel-v1.0` freeze, OD-B01 |

## Related Architecture Documents

- [Inference jobs and AI core](../architecture/inference-jobs-and-ai-core.md)
- [Backend implementation roadmap, WG-7](../plans/004-backend-implementation-roadmap.md#wg-7--grainvision_core-integration-and-the-real-worker)
- [Update 011: durable job queue](011-be-m3-02-durable-job-queue.md); [update 013: sealed run publication](013-be-m3-04-sealed-run-publication-and-results.md)
