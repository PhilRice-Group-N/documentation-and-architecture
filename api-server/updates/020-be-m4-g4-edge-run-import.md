# Development Update — BE-M4-G4 Edge-Run Import Infrastructure

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-12` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Claude (Sonnet 5.5) planned, coordinated and finished the implementation on owner authorization; Codex (`gpt-6-sol`, medium) implemented the first part; Codex (`gpt-6-sol`, low) audited |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#21` (closed, backend scope). PR [#61](https://github.com/PhilRice-Group-N/api-server/pull/61) (merged) |
| **Base SHA** | `8681685ba6fa0ae7faa4d3dab3806bf559836d35` |
| **Final Head SHA** | `12d1a033f0bbfa17cf34f2a5f64504fa356e3759` |
| **Merge SHA** | `c70e15aaa53a317c13aefc227df4971ec189d3d9` (merged 2026-12-12T15:05:06Z by `everything73211`, not the author) |
| **Approved Specification** | Owner authorization of 2026-12-12: backend implementation before physical Gate 4 qualification |
| **Review Evidence** | One Codex audit of `e423fee` found three gaps, corrected in `12d1a03`; the corrections were not re-audited by it. Human review: `everything73211` approved PR #61 |
| **Post-merge Verification** | Run [`48989235297`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48989235297) on `c70e15a`: 1085 passed, 3 skipped; run success |
| **Related Blueprint Objective** | DO-3.4, DO-4.4 / BE-OBJ-05 |
| **Related GV Task** | GV-API-02; GV-EDGE-04 (server support) |
| **Status** | `Merged with human peer approval`. Backend infrastructure only. Contracts are **provisional**. **Production imports are not functional.** No Gate or scientific acceptance claim. No hosted change |

---

## Summary of Changes

`POST /v1/edge/sync` accepts the `analysis_run_upload` event and can publish and seal a device's run. In production every such upload is still rejected, because `grainvision_core` 0.1.0 has no run-manifest or summary validator. No replacement validator was added.

## Technical Implementation Changes

- Qualification is a server-side setting, empty by default, binding device, runtime, Core version, model artifact ID and identity hash.
- A separate digest for run events allows finite floats; duplicate keys and non-finite numbers are rejected. The capture digest is unchanged.
- Checks: device ownership of the capture, model identity, input hashes, re-hashed stored files, the device's own calibration profile, capture-sized kernel and instance masks.
- Publication, sealing and receipt share one transaction through the existing publisher. Replay, changed-content conflict and duplicate runs are handled. A replay returns 403 after qualification is revoked.
- Imported runs have no job and are readable through the result routes.
- Alembic revision `0103_edge_import` (on `0101_evaluation`): adds `analysis_runs.origin`; `job_id` may be null only for `edge_import`.

## Integration Impact

- **Affected Repositories:** `api-server`; `edge-client` (future producer); `ai-model` / core (validator dependency).
- **Contract / Interface Changes:** additive event type; run responses carry `origin` and a nullable `job_id`.
- **Required Action by Other Developers:** provide the Core validator; dashboard consumers must accept a null `job_id`; the open benchmarks migration must revise `0103_edge_import`.

## Testing Results

- **Commands / Suites Run:** CI `pytest` (SQLite and PostgreSQL 17) and Docker build; focused local `pytest` and `ruff`.
- **Observed Outcome:** PR CI run `48987523305` on `12d1a03`: success. Post-merge run: 1085 passed, 3 skipped.
- **Evidence Class:** `Software Fixtures`. Successful-import tests replace the scientific validator with a test double; they verify the backend contract only.

## Known Issues

- No real scientific validation of imported runs is possible yet.
- Shared calibration profiles with no device are rejected for imported runs.

## Remaining Work

**Mandatory, not executed, and not passed.** Transferred to [api-server#63](https://github.com/PhilRice-Group-N/api-server/issues/63): Core validator integration, Edge contract confirmation and genuine edge results, Pi 5 qualification, REC-1/REC-3, QA-HW-03 and formal Gate 4 acceptance. Legacy-direct import stays excluded under OD-19.
