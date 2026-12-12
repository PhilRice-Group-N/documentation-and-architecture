# Development Update — BE-M6-01 Reproducible Research Reports and Benchmarks

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-12` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Planner and coordinator: Claude (Sonnet 5.5, then Opus 5.5 low for the final integration and corrections). Implementer: Codex (`gpt-6-sol` medium, then low for corrections). Independent reviews: Claude Sonnet 5.5 (medium, then a fresh low session) |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#23`. PR [#60](https://github.com/PhilRice-Group-N/api-server/pull/60) (merged) |
| **Branch** | `jones21312321313213/Issue-23` |
| **Source Commit SHA(s)** | `e0e2e91` (implementation), `9256a48`–`b39b072` (audit corrections), `7cd9d2f` (merge of #22), `96312dc` and `54982b4` (retry and its regression test), `da2ee15` (merge of #21, migration order), `9d3e096` (route inventory) |
| **Base SHA** | `8681685ba6fa0ae7faa4d3dab3806bf559836d35` |
| **Final Head SHA** | `9d3e096b03d33991b477852d5e1ad785f0e4a45b` |
| **Merge SHA** | `c00a3687d5441d0f2ae91f3bc7d6c5b002328fed` (merged 2026-12-12T15:44:08Z by `everything73211`, not the author) |
| **Approved Specification** | Owner decisions of 2026-12-12 (report versioning, metric uniqueness key, admin/researcher access, provisional report contract from data dictionary §7.H, migration order) |
| **Review Evidence** | Independent AI technical reviews (not approvals): no critical or high findings at `291a542`; all six findings were corrected. A fresh review of the corrections at `54982b4` passed with two low findings, both corrected in `da2ee15`, which was not re-reviewed. Human review: `everything73211` approved `9d3e096` ([PR #60](https://github.com/PhilRice-Group-N/api-server/pull/60)) |
| **Pre-merge Verification** | PR CI run `48991610817` on `9d3e096`: 1103 passed, 6 skipped |
| **Post-merge Verification** | Run `48993213747` on `c00a368`: in progress when this update was written |
| **Related Blueprint Objective** | DO-3.2, DO-4.2 / BE-OBJ-06 |
| **Related GV Task** | GV-API-03; GV-AI-04/05 (report producers, outstanding), GV-AI-06 (supplementary) |
| **Status** | `Merged with human peer approval`. Backend infrastructure only. The report contract is **provisional**. No research, scientific or Gate acceptance claim. No hosted change |

---

## Summary of Changes

The backend can store approved research reports immutably and serve their metrics. Each metric stays traceable to its report, dataset version, reference snapshot and producer revision.

## Technical Implementation Changes

- Migration `0102_benchmarks`: `dataset_versions`, `evaluation_reports` and `evaluation_metrics`, per data dictionary §7.H, plus one column `evaluation_reports.report_version`. All three tables are append-only: UPDATE, DELETE and TRUNCATE are refused, and the runtime role has SELECT and INSERT only.
- Report identity is dataset version, gate (`3A` or `3B`) and experiment label. Identical report bytes replay to the existing report. The same identity and version with different content is a conflict. A corrected report uses a new version and is stored as a separate record. Accepted evidence is never overwritten.
- Metric uniqueness covers report, model artifact, model family and arm, quantification paradigm, seed, split, stratum, evaluation unit, population, denominator and metric name. Empty optional fields cannot bypass it on SQLite or PostgreSQL.
- Ingest is a service function, not an endpoint. It verifies the report, manifest and reference snapshot assets before one write transaction, so a failure leaves no partial rows. A concurrent import that loses a race retries once and ends as a replay, a conflict or the original database error.
- `GET /v1/benchmarks` (optional `gate` filter) is limited to `admin` and `researcher`. Evaluators, including adjudicators, operators and devices are denied before any other error. Response schemas are marked `implemented-provisional`.
- No new dependency or CORS change.

## Migration Order

Owner-approved order: `0101_evaluation → 0103_edge_import → 0102_benchmarks`. `0102_benchmarks` is the single head. The numbers are not in order because #21 merged `0103_edge_import` first; no migration was renamed.

## Integration Impact

- **Affected Repositories:** `api-server`; `ai-model` (report producer); `web-dashboard` (benchmark view).
- **Contract / Interface Changes:** additive. The live route replaces the draft `BenchmarksResponseDraft`, which lacked provenance, population, unit and denominator.
- **Required Action by Other Developers:** the AI team adapts its report producer to the provisional contract (data dictionary §7.H fields plus `report_version`). The dashboard adapts to the live `GET /v1/benchmarks` response.

## Testing Results

- **Commands / Suites Run:** CI `pytest` (SQLite and PostgreSQL 17) and Docker build; focused local `pytest`, `ruff check`, `ruff format --check`, OpenAPI export check.
- **Observed Outcome:** PR CI on `9d3e096`: 1103 passed, 6 skipped. Focused tests cover provenance and hash checks, replay, conflicts, corrected versions, atomic rollback, distinct populations, strata, units and denominators, role denials, separate Gate 3A and 3B fixtures, migrations on both engines and PostgreSQL concurrent imports.
- **Evidence Class:** `Software Fixtures` (synthetic reports labelled provisional; not research results)

## Known Issues

- The AI report schema does not exist yet; the contract is provisional.
- The last corrections (`da2ee15`, `9d3e096`) passed CI but had no independent AI re-review.

## Remaining Work

**Not executed and not passed:**

1. validation of a genuine AI-produced report against the provisional contract (GV-AI-04/05);
2. QA-RES-01 (Gate 3A) and QA-RES-02 (Gate 3B) procedures, which need real research outputs;
3. dashboard integration of the benchmark view.

## Related Architecture Documents

- [Data dictionary §7.H](../database/data-dictionary.md)
- [Technical record 004, WG-13](../plans/004-backend-implementation-roadmap.md#wg-13--benchmarks-and-research-data-access)
