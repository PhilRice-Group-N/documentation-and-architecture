# Development Update — BE-M3-05 Dashboard API Client Compatibility (Level A)

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-12` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Planner and coordinator: Claude (Sonnet 5.5, low). Implementer: Codex (`gpt-6-sol`; implementation and first correction medium, final correction low). Independent audit: Claude (Sonnet 5.5, medium) |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#16` (closed for the approved Level A scope). PR [#56](https://github.com/PhilRice-Group-N/api-server/pull/56) (merged) |
| **Branch** | `jones21312321313213/Issue-16` |
| **Source Commit SHA(s)** | `a26de35` (implementation), `c0a1cba` and `4aedbc6` (audit corrections), `909f913` (documentation sentence) |
| **Base SHA** | `5d3fe6b2b8deacebde1b9d6e77c290e1e7c3cad0` |
| **Final Head SHA** | `909f913e02a95207bf9c317ee84e1d4b39523aef` |
| **Merge SHA** | `294bd001e78934015596a4fb3bdaa1080ca51c29` (merged 2026-12-12T07:31:37Z by `everything73211`, not the author) |
| **Approved Specification** | Owner decision "BE-M3-05 Level A approved" (2026-12-12), recorded on [#16](https://github.com/PhilRice-Group-N/api-server/issues/16) |
| **Review Evidence** | Independent AI technical review (not an approval): changes required at `a26de35` and `c0a1cba`, PASS at `4aedbc6`. The `909f913` sentence fix was not re-audited by it. Human review: `everything73211` approved `909f913` ([PR #56](https://github.com/PhilRice-Group-N/api-server/pull/56)) |
| **Post-merge Verification** | Run [`48947406542`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48947406542) on `294bd00`: 1042 passed, 2 skipped; Docker build success |
| **Related Blueprint Objective** | DO-3.2, DO-3.3 |
| **Related GV Task** | GV-API-02; GV-WEB-01/02 (consumer) |
| **Status** | `Independently verified` (AI technical review) and `Merged with human peer approval`. Contracts are **provisional**, not frozen. No Gate or scientific acceptance claim. Not applied to hosted Supabase |

## Summary of Changes

- `POST /v1/runs` over the existing job queue: server-computed `config_sha256`, operator pair access, artifact and configuration checks, idempotent replay and conflict.
- Run status carries a sanitized, nullable `failure_code`; `GET /v1/runs/{run_id}` is published with the live schema.
- Artifact files are hashed outside database transactions (submission and worker paths).
- Regenerated OpenAPI, fixtures and the consumer handoff (`api-server` `docs/contracts/v1-consumer-handoff.md`).
- No migration, dashboard, CORS or hosted change.

## Commands and Actual Results

| Check | Result |
|---|---|
| Full suite, SQLite and local PostgreSQL, at `c0a1cba` | 1042 passed, 2 skipped (PostgreSQL-only cases on SQLite) |
| Focused tests at `4aedbc6`, both engines | 21 passed |
| Post-merge CI on `294bd00` | 1042 passed, 2 skipped; Docker build success |

The end-to-end flow uses the real worker and registry with a **test-only predictor**. The submission ownership test was mutation-checked.

## Integration Impact

- The dashboard API client can submit and follow runs. It must be given `model_artifact_id`; there is no artifact listing route.
- Cross-origin clients cannot read the export `ETag`.
- NIR is registered into the RGB frame for boxes and masks; the served NIR asset is the raw upload.
- Pairs with `failed` or `flagged` QC can still be submitted: no existing rule blocks them.

## Known Limitations

- **Paradigm 2** is rejected with `calibration_reference_unavailable` until calibrated NIR reference intensities exist ([api-server#55](https://github.com/PhilRice-Group-N/api-server/issues/55), open).

## Remaining Work

**Level B is mandatory, not executed, and not passed.** It is transferred to [api-server#19](https://github.com/PhilRice-Group-N/api-server/issues/19):

1. actual dashboard integration against the backend;
2. genuine approved RGB/NIR pairs;
3. approved model artifacts;
4. QA-UI-01 and QA-INT-01;
5. joint FE/QA evidence on exact backend and contract revisions.

Outstanding contract agreements and freeze requirements are unchanged.
