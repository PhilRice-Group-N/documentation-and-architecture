# Development Update — BE-M3-01 OpenAPI and WG-3 Consumer Draft

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-06 |
| **Source Repository** | `PhilRice-Group-N/api-server` |
| **Contributor** | Codex, on owner-authorized continuation |
| **GitHub Issue / PR** | Issue [#12](https://github.com/PhilRice-Group-N/api-server/issues/12), PR [#36](https://github.com/PhilRice-Group-N/api-server/pull/36) |
| **Branch** | `feat/12-be-m3-01-freeze-v1-openapi-consumer-fixtures` |
| **Source Commit SHA(s)** | `6c0bbca`, `2d6523d`, `90457c4`, `835dc48`, `8c01cd2`, `049f316`, `4c34dff`, `e28725e` |
| **Final Head SHA** | `e28725e` |
| **Merge SHA** | Not merged; PR #36 remains open |
| **Review Evidence** | Owner supplied the review findings and authorized this continuation; independent review is pending on PR #36 |
| **Post-merge Verification** | Not applicable |
| **Related Blueprint Objective** | BE-OBJ-02 and BE-OBJ-03; contract vocabulary from blueprint `4cc303d` |
| **Related GV Task** | GV-API-01 and GV-API-02, WG-3 / BE-M3-01 |
| **Status** | Self-validated |

## Summary of Changes

This revision completes the provisional OpenAPI consumer draft and its WG-3 fixtures for PR #36. The artifact preserves FastAPI security for approved M1 routes, documents the shared safe `ErrorEnvelope`, aligns kernel enums to the blueprint, and adds explicit draft DTOs and scoped device authentication for session creation. Issue #12, the WG-3 route inventory, and these wire contracts remain `status: proposed`; this work does not freeze the API or pass Gate 0.

## Technical Implementation Changes

- Rebased work includes merged PR #35 (`11521db`) and retains the original PR #36 commit SHAs listed above. Removed the OpenAPI exporter’s fabricated `HTTPBearer` fallback and verify exported security and role metadata against router dependencies. Approved `/v1/auth/me` and `/v1/users*` operations use the M1 `ErrorEnvelope`, including an explicit `422` override. `/v1/health` is marked executable.
- Updated all six kernel enum vocabularies and validated the provisional golden derived from blueprint §3. Corrected the run discriminator to `job_status`; `RunFailed.published_run_id` and `fallback_used` are tagged proposed additions.
- Added explicit request/response schemas for the WG-3 session, pair upload, sweep, export, blinded task, evaluator submission, edge sync, benchmark, and run-list query examples. The query DTO is associated with proposed `GET /v1/runs` (OD-B01).
- `POST /v1/sessions` now documents human or device credentials. The device path is scoped to its own `device_id`, following `api-design.md` §7 and the blueprint.
- Replaced the damaged cultivar text with UTF-8 text and restricted digest-vector numeric payloads to integers pending a shared RFC 8785 canonicalizer, as recorded under `[CX-R05]` in `edge-integration.md` and in the consumer handoff.
- Updated the ADR-007 description: documentation-and-architecture PR #15 is merged while ADR-007 remains proposed.

## Integration Impact

- **Affected Repositories:** `api-server`; consumer review is relevant to `web-dashboard`, `edge-client`, `ai-model`, and `qa`.
- **Contract / Interface Changes:** `openapi/v1.json` now contains explicit DTOs and security/error details for approved M1 routes plus clearly marked proposed WG-3 operations. Kernel enums match `project-blueprint` `4cc303d`, `docs/reference/contracts.md`. These WG-3 route and DTO shapes are review fixtures, not approval to implement them.
- **Required Action by Other Developers:** Consumers may validate generation against the proposed examples but should treat them as provisional. Keep the integer-only digest-vector rule until the released core provides a shared RFC 8785 implementation; review the device-owned-session scope and proposed run-list filters before any freeze.

## Testing Results

- **Environment:** Python 3.12.10, pytest 8.4.2, Windows local development environment.
- **Commands / Suites Run:** `ruff check .`; `ruff format --check .`; `python -m scripts.export_openapi --check`; `git diff --check`; `pytest tests/test_openapi_export.py tests/test_m1_integration.py`.
- **Observed Outcome:** Ruff passed; formatting check passed (71 files); OpenAPI artifact freshness check passed; diff whitespace check passed. Pytest: **17 passed, 5 skipped** across 22 tests. The 5 skipped checks are PostgreSQL acceptance cases requiring `GV_TEST_POSTGRES_ADMIN_URL`, which was not configured. There were 3 dependency deprecation warnings and no test failures.
- **Evidence Class:** Software Fixtures.

## Known Issues

- PostgreSQL acceptance checks were skipped; no PostgreSQL result is claimed.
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
