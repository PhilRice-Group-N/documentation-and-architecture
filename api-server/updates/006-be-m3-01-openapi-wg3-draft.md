# Development Update — BE-M3-01 OpenAPI and WG-3 Consumer Draft

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-08 |
| **Source Repository** | `PhilRice-Group-N/api-server` |
| **Contributor** | Codex, on owner-authorized continuation |
| **GitHub Issue / PR** | Issue [#12](https://github.com/PhilRice-Group-N/api-server/issues/12), PR [#36](https://github.com/PhilRice-Group-N/api-server/pull/36) |
| **Branch** | `feat/12-be-m3-01-freeze-v1-openapi-consumer-fixtures` |
| **Source Commit SHA(s)** | `6c0bbca`, `2d6523d`, `90457c4`, `835dc48`, `8c01cd2`, `049f316`, `4c34dff`, `e28725e`, `7dd6409`, `0be6bb5`, `5086778`, `d7441a1`, `0f117be` |
| **Final Head SHA** | `0f117be` |
| **Merge SHA** | Not merged; PR #36 remains open |
| **Review Evidence** | Owner supplied the review findings and authorized this continuation; independent review is pending on PR #36 |
| **Post-merge Verification** | Not applicable |
| **Related Blueprint Objective** | BE-OBJ-02 and BE-OBJ-03; contract vocabulary from blueprint `4cc303d` |
| **Related GV Task** | GV-API-01 and GV-API-02, WG-3 / BE-M3-01 |
| **Status** | Self-validated |

## Summary of Changes

This revision completes the provisional OpenAPI consumer draft and its WG-3 fixtures for PR #36, then refreshes the artifact against current `main`. The artifact preserves raw FastAPI security and separates live operations from proposed WG-3 catalog entries. Issue #12, the WG-3 route inventory, and these wire contracts remain `status: proposed`; this work does not freeze the API or pass Gate 0.

## Technical Implementation Changes

- Rebased work includes merged PR #35 (`11521db`) and retains the original PR #36 commit SHAs listed above. Removed the OpenAPI exporter’s fabricated `HTTPBearer` fallback and verify exported security and role metadata against router dependencies. Approved `/v1/auth/me` and `/v1/users*` operations use the M1 `ErrorEnvelope`, including an explicit `422` override. `/v1/health` is marked executable.
- Updated all six kernel enum vocabularies and validated the provisional golden derived from blueprint §3. Corrected the run discriminator to `job_status`; `RunFailed.published_run_id` and `fallback_used` are tagged proposed additions.
- Added explicit request/response schemas for the WG-3 session, pair upload, sweep, export, blinded task, evaluator submission, edge sync, benchmark, and run-list query examples. The query DTO is associated with proposed `GET /v1/runs` (OD-B01).
- The WG-3 catalog proposes human or device credentials for `POST /v1/sessions`, scoped to the device's own `device_id` as described by `api-design.md` §7 and the blueprint. The live operation from the updated `main` currently documents its actual HTTPBearer requirement; device authentication remains a proposal and is not claimed as implemented.
- PR #38 (Issue #9) added the live capture routes. PR #41 (Issue #8) added the Supabase Auth adapter. After merging current `main` (through PR #46), regenerated `openapi/v1.json`; live `/v1/health` remains `approved-foundation`, M1 identity routes remain `approved-m1-identity`, and other live routes are `implemented-provisional`. The exporter skips WG-3 consumer examples on executable operations; the session draft example remains in the WG-3 catalog.
- Resolved the `requirements-dev.lock` merge conflict by preserving the `python-multipart` pin from current `main` and the JSON Schema validator dependency required by this draft.
- Replaced the damaged cultivar text with UTF-8 text and restricted digest-vector numeric payloads to integers pending a shared RFC 8785 canonicalizer, as recorded under `[CX-R05]` in `edge-integration.md` and in the consumer handoff.
- Updated the ADR-007 description: documentation-and-architecture PR #15 is merged while ADR-007 remains proposed.

## Integration Impact

- **Affected Repositories:** `api-server`; consumer review is relevant to `web-dashboard`, `edge-client`, `ai-model`, and `qa`.
- **Contract / Interface Changes:** `openapi/v1.json` reflects live operations on the updated `main` plus WG-3 draft catalog and schemas. Kernel enums match `project-blueprint` `4cc303d`, `docs/reference/contracts.md`. Draft fixtures remain proposals and do not approve changes to live operations.
- **Required Action by Other Developers:** Consumers may validate generation against proposed examples but should treat them as provisional. Keep the integer-only digest-vector rule until the released core provides a shared RFC 8785 implementation; review device-owned-session scope and run-list filters before any freeze.

## Testing Results

- **Environment:** Python 3.12.10, pytest 8.4.2, Windows local development environment.
- **Commands / Suites Run:** `python -m scripts.export_openapi`; `python scripts/export_openapi.py --check`; `ruff check .`; `ruff format --check .`; `git diff --check`; `pytest tests/test_openapi_export.py`.
- **Observed Outcome:** On the merged current-main tree, exporter freshness passed; Ruff passed; formatting check passed (122 files); diff whitespace check passed. `pytest tests/test_openapi_export.py`: **9 passed**, with one Starlette/httpx deprecation warning. GitHub CI had passed at the prior head `5086778` (799 passed, 37 warnings; Docker build passed for push and pull request). CI for `0f117be` was not yet complete when this update was written. PostgreSQL checks were not run locally.
- **Evidence Class:** Software Fixtures.

## Known Issues

- PostgreSQL acceptance checks were skipped; no PostgreSQL result is claimed.
- A local combined run of exporter and M1 conformance tests reported 60 passed, 35 skipped, and one vendored README hash mismatch caused by Windows checkout line endings. The local Windows full suite was interrupted after platform-sensitive database/storage failures; both authoritative GitHub Linux CI runs passed.
- Contracts for the 11 canonical WG-3 routes and the OD-B01 run list remain provisional. Consumer integration, core-release alignment, and owner sign-off are still required for Gate 0.
- Float digest canonicalization remains unspecified by the fixture until the shared RFC 8785 core implementation is available.

## Remaining Work

- Complete independent review and required owner approval for PR #36. No route freeze or Gate 0 pass is claimed.
- After PR #36 is merged, record the merge SHA and any post-merge verification in this update.

## Related Architecture Documents

- [`api-design.md` §7 and §11](../architecture/api-design.md)
- [`edge-integration.md`](../architecture/edge-integration.md) `[CX-R05]`
- Blueprint [`docs/reference/contracts.md`](https://github.com/PhilRice-Group-N/project-blueprint/blob/4cc303d/docs/reference/contracts.md) at `4cc303d`
- Technical Record 004, WG-3; Issue [#12](https://github.com/PhilRice-Group-N/api-server/issues/12); PR [#36](https://github.com/PhilRice-Group-N/api-server/pull/36)
