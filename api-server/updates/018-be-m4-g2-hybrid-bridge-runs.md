# Development Update — BE-M4-G2 Hybrid Bridge Inference for Device-Owned Pairs

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-12` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Planner and coordinator: Claude (Sonnet 5.5). Implementer: Codex (`gpt-6-sol`, low), used because AGY was at its quota reserve. Independent audit: a separate Claude session (Sonnet 5.5, medium) |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#20`. PR [#58](https://github.com/PhilRice-Group-N/api-server/pull/58) (merged) |
| **Branch** | `jones21312321313213/Issue-20` |
| **Source Commit SHA(s)** | `13e3aef` (implementation), `7be6a1e` (audit correction) |
| **Base SHA** | `294bd001e78934015596a4fb3bdaa1080ca51c29` |
| **Final Head SHA** | `7be6a1eef86c006d9899d80741e527b8164064f1` |
| **Merge SHA** | `8681685ba6fa0ae7faa4d3dab3806bf559836d35` (merged 2026-12-12T13:20:46Z by `everything73211`, not the author) |
| **Approved Specification** | Owner authorization of 2026-12-12 for `POST /v1/edge/runs`, `GET /v1/edge/runs/{run_id}` and the backend scope of BE-M4-G2 |
| **Review Evidence** | Independent AI technical review (not an approval): pass with one minor fix at `13e3aef`; the fix in `7be6a1e` was not re-audited by it. Human review: `everything73211` approved `7be6a1e` ([PR #58](https://github.com/PhilRice-Group-N/api-server/pull/58)) |
| **Post-merge Verification** | Run [`48979142571`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48979142571) on `8681685`: 1048 passed, 2 skipped; run success |
| **Related Blueprint Objective** | DO-3.4, DO-4.4 / BE-OBJ-05 |
| **Related GV Task** | GV-API-02; GV-EDGE-02 (integration, outstanding) |
| **Status** | `Independently verified` (AI technical review) and `Merged with human peer approval`. Backend scope only. Contracts are **provisional**. No Gate or scientific acceptance claim. No hosted change |

---

## Summary of Changes

A provisioned device can request host inference for a capture pair it synced itself, and read the status and sealed result of that run. The routes reuse device authentication, the inference queue, the artifact registry, the worker and result sealing.

## Technical Implementation Changes

- `POST /v1/edge/runs` (202): existing run request body; job recorded as `hybrid_host_api` and attributed to the device.
- `GET /v1/edge/runs/{run_id}`: run status, plus manifest and paged kernels once sealed. No asset URLs, export or sweep.
- Eligibility: only pairs this device synced, from a session that is not `dataset_replay`. Other pairs and runs return 404 before any artifact lookup. Owned replay pairs return 422. A calibration profile of another device is rejected.
- A replayed idempotency key returns the same job. A new key creates a new run.
- OpenAPI requires both device headers. Behavior is documented in `api-server` `docs/contracts/v1-consumer-handoff.md`.
- No migration, new dependency or CORS change.

## Integration Impact

- **Affected Repositories:** `api-server`; `edge-client` (consumer).
- **Contract / Interface Changes:** additive, two device routes.
- **Required Action by Other Developers:** the Edge client integrates against these routes and needs the `model_artifact_id` supplied to it.

## Testing Results

- **Commands / Suites Run:** CI `pytest` (SQLite and PostgreSQL 17) and Docker build; focused local `pytest`, `ruff check`, `ruff format --check`.
- **Observed Outcome:** PR CI run `48977920313` on `7be6a1e`: 1048 passed, 2 skipped. Local affected files: 48 passed, 5 PostgreSQL-only skips.
- **Evidence Class:** `Software Fixtures` (test-only predictor, synthetic images; not scientific validation)

## Known Issues

- Not yet tested on the edge route: paging and limit bounds; own or global calibration and paradigm 2/NIR; failed-run `failure_code`.
- `tests/test_auth_verifier.py` has two pre-existing `nbf`/`iat` cases that fail if they run more than 2 minutes after test collection.
- Paradigm 2 remains pending [api-server#55](https://github.com/PhilRice-Group-N/api-server/issues/55).

## Remaining Work

**Mandatory, not executed, and not passed.** Transferred to [edge-client#16](https://github.com/PhilRice-Group-N/edge-client/issues/16) (Gate 2 evidence):

1. genuine inference with approved ONNX models;
2. physical Raspberry Pi capture and Edge client integration (GV-EDGE-02);
3. LAN disconnect, reconnect and retry producing one durable host result;
4. QA-HW-01 hardware evidence, including the legacy-hardware evidence plan;
5. formal Gate 2 acceptance with owner and QA verification at exact backend and edge revisions;
6. the edge-route test gaps listed above.

## Related Architecture Documents

- [API design, proposed additions](../architecture/api-design.md)
