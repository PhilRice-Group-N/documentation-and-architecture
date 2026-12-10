# Development Update — BE-M2-03 Genuine Capture QC Integration

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-10` |
| **Source Repository** | `PhilRice-Group-N/api-server` |
| **Contributor** | `jones21312321313213`; Codex `gpt-6-sol` low implemented under the owner-approved #11 exception |
| **GitHub Issue / PR** | [api-server#11](https://github.com/PhilRice-Group-N/api-server/issues/11) (closed on the owner's later instruction); [PR #47](https://github.com/PhilRice-Group-N/api-server/pull/47) (merged) |
| **Branch** | `jones21312321313213/BE-M2-03-implementation` |
| **Source Commit SHA(s) / Final Head SHA** | `b1ae8f72674aea11486b0ac00393c06a6c0856b2` |
| **Merge SHA** | `4b66281df3f80d50a64431f64407d68f93faa99a` |
| **Specification and decisions** | [Earlier plan 029](../plans/029-be-m2-03-pair-ingestion-implementation-plan.md) covers transport and fixture history. [Owner's genuine-QC decisions](https://github.com/PhilRice-Group-N/api-server/issues/11#issuecomment-7513811150) and AI Core lead L1's recorded reply govern this adapter. Core source: `PhilRice-Group-N/ai-model@b517dd933fe6a8d248ae417dfc4ee2ca38b5759b` (`v0.1.0`) |
| **Review Evidence** | Fresh, independent Codex audit of `d7441a1..b1ae8f7`: **SATISFACTORY**, no findings (Orca dispatch `ctx_a1ce90604cb2`, summarized in [PR #47](https://github.com/PhilRice-Group-N/api-server/pull/47)). `everything73211` [approved](https://github.com/PhilRice-Group-N/api-server/pull/47#pullrequestreview-6274741580) the final head and merged it |
| **Post-merge Verification** | [CI run 48485361842](https://github.com/PhilRice-Group-N/api-server/actions/runs/48485361842) on merge SHA: 842 passed, 1 skipped, 39 warnings; Ruff and Docker jobs passed |
| **Related Blueprint Objective** | DO-1.2, DO-3.2 / BE-OBJ-02 |
| **Related GV Task** | GV-AI-01 Capture QC component integrated through GV-API-01; no claim that all of GV-AI-01 or Gate 1 is complete |
| **Status** | Independently verified and merged. The owner closed #11 administratively with real-pair evidence and frontend agreement still unverified |

## Summary of Changes

PR #47 connects `grainvision_core.qc.evaluate_capture_qc` v0.1.0 behind the existing `CaptureQcPort`. Configuration selects the genuine engine or the explicitly non-genuine fixture; production requires the genuine engine. Pair transport, replay, storage, ownership, asset-first persistence and public DTOs from PR #45 remain unchanged. No migration or hosted Supabase operation occurred.

## Technical Implementation Changes

- **Adapter and provenance:** `app/core_adapter/grainvision_qc.py` decodes RGB to `uint8` BGR; 8-bit `L` NIR stays two-dimensional, while legacy RGB NIR becomes `uint8` BGR. It passes `require_nir=True` and provisional thresholds `min_laplacian_var=12.0`, `max_clipped_high_frac=0.25`, `max_clipped_low_frac=0.98` explicitly. Genuine reports include core version `0.1.0`, source commit, function, raw flags, mapped causes and five metrics.
- **Status mapping:** a core pass is `passed`; core failure is `failed` with flags in order (`missing_nir` becomes `nir_missing`). For a replayed JPEG, a pass becomes `flagged` with `lossy_archival_jpeg`; a failure stays `failed` with that cause appended. A 16-bit NIR image is never rescaled or evaluated: `flagged`, `genuine: false`, `evaluated: false`, causes `qc_not_evaluated` and `unsupported_nir_bit_depth`. The fixture remains `genuine: false` and never reports `passed`.
- **Failure and memory boundary:** when genuine QC is configured but core import fails, app creation fails clearly. Decode or core exceptions produce typed `capture_qc_unavailable` HTTP 503 before asset registration, leaving no new asset or pair row. A `threading.BoundedSemaphore` limits concurrent genuine evaluations (`GV_CAPTURE_QC_MAX_CONCURRENCY`, default 2, minimum 1); decoded arrays are released after the call.
- **Dependencies and image:** `grainvision-core==0.1.0` is in hash-pinned locks; the approved wheel SHA-256 is `8f8544c594f4045efd2c691be1231165f78405505514d43f2c9599b5042c344f`. CI downloads the private release using the repository `AI_MODEL_RELEASE_TOKEN` Actions secret, then installs with `--require-hashes`. The wheel is copied from ignored `vendor/` for Docker build, removed after installation, and `torch` remains absent.

## Integration Impact

- **Affected repositories:** `api-server` consumes the pinned `ai-model` release. `web-dashboard` consumes the existing provisional pair response and must distinguish genuine, unevaluated and fixture reports.
- **Contract:** no new endpoint or public DTO; `qc_report` gains genuine provenance, causes and metrics. The frontend pair contract remains provisional pending [api-server#12](https://github.com/PhilRice-Group-N/api-server/issues/12#issuecomment-7513803545); its request for agreement has no recorded reply.
- **Configuration:** `GV_CAPTURE_QC_ENGINE=fixture|grainvision_core` (default fixture; production forbids fixture) and `GV_CAPTURE_QC_MAX_CONCURRENCY` (default 2, minimum 1). Provisional QC thresholds remain in the adapter pending physical rig and REC-1 optics approval.

## Testing Results

- **Local targeted tests:** 55 passed on SQLite and local PostgreSQL 17 (`tests/test_grainvision_qc.py`, pair ingest/routes, settings and layering).
- **Local full suite:** 842 passed, 1 expected skip; Ruff lint and format passed. Docker image built and imported `grainvision_core`; `torch` and `/app/vendor` were absent.
- **Post-merge CI:** [run 48485361842](https://github.com/PhilRice-Group-N/api-server/actions/runs/48485361842) passed both `lint-and-test` and `docker-build`. The test job reported 842 passed, 1 skipped and 39 warnings on SQLite WAL and PostgreSQL 17. CI downloaded the wheel and installed the hash-pinned locks; the image imported core and excluded `torch`.
- **Memory:** one synthetic 40 MP RGB/NIR pair (8000 × 5000) peaked at 985,428 KiB RSS (about 962 MiB).
- **Evidence class:** genuine *core integration on synthetic software fixtures*. No approved real-pair run, physical-capture quality result, hardware qualification or Gate 1 pass is claimed.

## Known Issues and Closure Boundary

- The AI team had not posted an approved real RGB/NIR pair with provenance and usage rights on [ai-model#3](https://github.com/PhilRice-Group-N/ai-model/issues/3) when this update was prepared. Genuine adapter execution on such a pair remains unverified.
- The frontend lead had not agreed to the provisional pair contract or resolved the replay-manifest question on [api-server#12](https://github.com/PhilRice-Group-N/api-server/issues/12#issuecomment-7513803545).
- The owner directed [#11](https://github.com/PhilRice-Group-N/api-server/issues/11) to be closed despite these two outstanding items. Closure records that project-management decision; it does not convert synthetic fixture tests into real-pair evidence or freeze the frontend contract.
- A 16-bit NIR image remains intentionally unevaluated until the rig sensor bit depth is calibrated under REC-1. QC thresholds are provisional. Asset rows can remain orphaned after a later pair write failure under the earlier asset-first S2 decision.

## Related Architecture Documents

- [Pair API and QC behavior](../architecture/api-design.md)
- [QC configuration](../architecture/configuration-and-environments.md)
- [Earlier pair-ingestion implementation record](010-be-m2-03-pair-ingestion.md)
