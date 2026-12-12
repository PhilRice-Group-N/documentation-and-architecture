# Development Update — BE-M5-01 Blinded Evaluation and Admissible Matching

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-12` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Planner and coordinator: Claude (Sonnet 5.5). Implementer: Codex (`gpt-6-sol`, medium; low for one correction pass), used because AGY credits were exhausted. Independent audit: a Claude Sonnet medium subagent |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#22`. PR [#59](https://github.com/PhilRice-Group-N/api-server/pull/59) (merged) |
| **Base SHA** | `294bd001e78934015596a4fb3bdaa1080ca51c29` (main with #58 merged in before the PR) |
| **Final Head SHA** | `ab4829b3397ce83df397b0ae2d969b5c4bce4acd` |
| **Merge SHA** | `5eacf562172e6e57d38304febe0f4ab64c6a7650` (merged 2026-12-12T14:38:20Z by `everything73211`, not the author) |
| **Approved Specification** | Owner authorization of 2026-12-12 for local backend implementation of #22 |
| **Review Evidence** | Independent AI technical review (not an approval): changes required on the first implementation; the corrections were **not** re-audited. Human review: `everything73211` requested changes on `d8b7acf`, then approved `ab4829b` |
| **Post-merge Verification** | Run [`48986577454`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48986577454) on `5eacf56`: 1068 passed, 2 skipped; run success |
| **Related Blueprint Objective** | DO-3.2, DO-4.3 / BE-OBJ-06 |
| **Related GV Task** | GV-API-03; GV-WEB-03 and GV-AI-05 (handoffs, outstanding) |
| **Status** | `Merged with human peer approval`. Backend scope only. Contracts are **provisional**. No Gate 3A or research acceptance claim. No hosted change |

---

## Summary of Changes

Assignment-scoped blinded evaluation, independent submissions, versioned adjudication, pre-adjudication agreement and admissible match import.

## Technical Implementation Changes

- Migration `0101_evaluation`: evaluators, assignments, reference kernels, submissions, adjudications, adjudication inputs, instance-reference matches.
- `/v1/evaluator/*`: blinded task, original RGB/NIR, submissions, adjudication. `/v1/evaluation/*`: reference kernels, assignments, agreement, match import.
- Kappa comes from `grainvision_core`, per rater pair, from first submissions.
- GV-B03: imported predictions must belong to the sealed run and references to its pair.
- `GET /v1/runs/*` now denies evaluators; an evaluator who owned a run could read predictions.
- Assignment, evaluator writes, agreement and match import return 409 until `evaluation_protocol_version` is set.
- Match import additionally requires capture QC passed, a non-pilot sample and complete coverage of predictions and reference kernels. These are conservative implementation rules that still need confirmation.
- No `mask_iou >= 0.5` database check (threshold not approved); reference pixel counts and `r_chalk` are left null.

## Integration Impact

- **Affected Repositories:** `api-server`; `web-dashboard` and `ai-model` (consumers).
- **Contract / Interface Changes:** new evaluator and evaluation routes; run reads no longer open to evaluators.
- **Required Action by Other Developers:** integrate against `openapi/v1.json` and `docs/contracts/v1-consumer-handoff.md`.

## Testing Results

- **Commands / Suites Run:** CI `pytest` (SQLite and PostgreSQL 17), Ruff and Docker build.
- **Observed Outcome:** 1068 passed, 2 skipped on the merge commit.
- **Evidence Class:** `Software Fixtures` (synthetic data; not scientific validation)

## Known Issues

- The database does not block adding inputs to an existing adjudication.
- Not tested: direct immutability of adjudications, adjudication inputs and matches; match rejection for unsealed, failed-QC or second-run cases; successful evaluator asset download.
- OD-09, OD-18, OD-B05 and OD-04 remain open.

## Remaining Work

**Mandatory, not executed, and not passed.** Transferred to [api-server#62](https://github.com/PhilRice-Group-N/api-server/issues/62).

## Related Architecture Documents

- [API design](../architecture/api-design.md)
- [Data dictionary](../database/data-dictionary.md)
