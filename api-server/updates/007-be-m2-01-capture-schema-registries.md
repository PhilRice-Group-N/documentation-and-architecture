# Development Update — BE-M2-01 Capture Schema and Sample/Cultivar/Session Registries

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-07` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213` (implementer: Codex, per the owner's dispatch on api-server#9; reviewed as described below) |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#9` (closed as completed); implementation PR `PhilRice-Group-N/api-server#38` (merged) |
| **Branch** | `jones21312321313213/Issue-9` |
| **Source Commit SHA(s)** | `881dbc0` (dual-engine capture tests and scoped M1 test updates), `aedf8f2` (tests), `7dac3c1` (review findings), `1be33f6` (session replay order) |
| **Final Head SHA** | `1be33f635154695f5650dd26cba343803047f1cb` |
| **Merge SHA** | `50d26185abf8a915f00269aef0f1fbe4db7f5471` (merged 2026-12-06 17:35 UTC by a teammate, not the author) |
| **Review Evidence** | Api-server PR #38: request-changes review on `7dac3c1` (session replay ordering, `PRR_kwDOWE4YiM8AAAABckM40Q`); approval on `1be33f6` by `everything73211` (`PRR_kwDOWE4YiM8AAAABckSi1Q`), non-author human peer review. AI technical review of the implementation: SATISFACTORY, findings fixed ([issue #9 comment](https://github.com/PhilRice-Group-N/api-server/issues/9#issuecomment-7457638064)); this is not an approval. Design: documentation-and-architecture PR #23 (merged at `a6a41c0`, by `everything73211`), with D1–D4 and D6 approved by the AI Core lead (L1) `JohnClyde121` ([review](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/23#pullrequestreview-6210492871)). **D7 (routes, DTOs, replay rules, provisional error codes): frontend lead agreement NOT received.** Owner decisions D1–D10 and the owner exception to start implementation before affected-lead agreement are recorded on #9 and #23. |
| **Post-merge Verification** | Post-merge CI run [`47680020553`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47680020553) on `50d2618`: `lint-and-test` success (594 passed), `docker-build` success. |
| **Related Blueprint Objective** | DO-3.1, DO-3.2 / BE-OBJ-02 |
| **Related GV Task** | GV-ARCH-03, GV-API-01; correction of GV-B01 (creator null/mismatch) |
| **Status** | `Independently verified` (AI technical review, findings fixed) and `Merged with human peer approval`. Frontend agreement on D7 is pending, so the Tier B routes remain **provisional**. |

---

## Summary of Changes

Adds the `0002_capture` Alembic revision and the capture domain: proposed devices, cultivars, samples, assets, capture sessions and image pairs. It also adds the sample, cultivar and session registry repositories, services and `/v1` routes (provisional, D7). Attribution controls enforce an explicit, matching, non-null device for device-created sessions, and the GV-B01 creator null/mismatch defect is corrected. Producer-generated IDs are preserved. The implementation follows [`027-m2-capture-decision-record.md`](../plans/027-m2-capture-decision-record.md).

## Technical Implementation Changes

- `alembic/versions/0002_capture.py` (revision `0002_capture`, down-revision `0001_identity`): six capture tables, with FK, index and CHECK constraints for device-creator attribution (D5) and pilot-only null `cultivar_id` (D6). Raw capture immutability is enforced in the database (D3).
- Capture models and domain types, and registry repositories under `app/models/`, `app/db/` and `app/repositories/`.
- Capture unit of work and services (`app/services/capture_registry.py`): `CaptureSessionService.create` checks the replay rules for an existing `session_id` before sample validation. A non-owner submitting an existing session ID gets 403. The same creator with different stored fields gets 409 `immutable_record`. A valid replay keeps the explicit cultivar consistency check.
- Provisional routes and DTOs: `/v1/samples` (`app/routers/v1/samples.py`), `/v1/cultivars` (`app/routers/v1/cultivars.py`) and `/v1/sessions` (`app/routers/v1/sessions.py`). Error codes `sample_archived`, `sample_code_exists` and `cultivar_exists` are proposed and provisional under D7.
- Tests: dual-engine (SQLite WAL and PostgreSQL 17) schema and FK tests; null, mismatch and second-principal denial; same-creator retry; cultivar mismatch; pilot-null fixtures; scoped M1 test updates.

## Integration Impact

- **Affected Repositories:** `api-server` (this change); `web-dashboard` and `edge-client` consumers of the capture routes, once D7 is agreed.
- **Contract / Interface Changes:** Additive. New `/v1/samples`, `/v1/cultivars` and `/v1/sessions` routes, marked **provisional (D7)**. The OpenAPI contract is **not frozen** (#12).
- **Required Action by Other Developers:** The frontend lead (`@Pakibabes`) must agree to D7 on documentation-and-architecture#23 or record concerns. Until then, the routes, DTOs and provisional error codes can change.

## Testing Results

- **Commands / Suites Run:**
  - Pre-merge CI on `7dac3c1`: run [`47649894737`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47649894737): `592 passed, 33 warnings`, `lint-and-test` and `docker-build` success (as recorded on #9).
  - Pre-merge CI on final head `1be33f6`: run [`47677605343`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47677605343): `594 passed, 33 warnings`, `lint-and-test` and `docker-build` success.
  - Post-merge CI on `50d2618`: run [`47680020553`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47680020553): `594 passed, 33 warnings`, `lint-and-test` and `docker-build` success.
  - M1 baseline: 516 tests (recorded in [update 006](006-m1-integration-and-pending-accounts.md)).
- **Observed Outcome:** Pass in all three CI runs. Local SQLite and Docker PostgreSQL 17 only. No hosted Supabase connection or migration was performed. These counts are the CI logs' own; they were not re-run locally for this update.
- **Environment:** Python `>=3.12,<3.13` (`pyproject.toml`); PostgreSQL 17 (Docker, CI); SQLite WAL.
- **Evidence Class:** Software Fixtures

## Known Issues

- **D7 is not agreed.** The frontend lead has not agreed to the provisional routes, DTOs, replay rules or error codes. The routes stay provisional until that agreement is recorded on documentation-and-architecture#23.
- Non-blocking (raised in the approving review, to be confirmed by the owner): a non-owner submitting an existing `session_id` gets 403 rather than 404, which reveals that the session exists (low risk with UUIDs). A valid replay still succeeds after its sample is archived. Both look intentional and are recorded as implemented; the owner has not yet confirmed them.
- Out of scope and not done: device credentials, real image QC, hosted migration (#8 stays deferred), blob store (#10).

## Remaining Work

- Frontend lead agreement to D7 (documentation-and-architecture#23); update api-design §7 status from *provisional* once recorded.
- Owner confirmation of the two non-blocking behaviours above.
- Unblocked by this work: [BE-M2-03 #11](https://github.com/PhilRice-Group-N/api-server/issues/11), [BE-M3-02 #13](https://github.com/PhilRice-Group-N/api-server/issues/13), [BE-M4-01 #17](https://github.com/PhilRice-Group-N/api-server/issues/17) (dependency satisfied; each has its own readiness conditions).
- OpenAPI freeze remains with [#12](https://github.com/PhilRice-Group-N/api-server/issues/12).

## Related Architecture Documents

- [`027-m2-capture-decision-record.md`](../plans/027-m2-capture-decision-record.md) — owner decisions D1–D10 and implementation reconciliation
- [`../architecture/api-design.md`](../../architecture/api-design.md) — §7.2, §7.3, §11 (provisional M2 routes and error codes)
- [`../database/data-dictionary.md`](../../database/data-dictionary.md) — §7.B–7.C (GV-B01 CHECK, pilot-null CHECK)
- [`../plans/015-foundational-audit-reconciliation.md`](../plans/015-foundational-audit-reconciliation.md) — GV-B01 resolved
