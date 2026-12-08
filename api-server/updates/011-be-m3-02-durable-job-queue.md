# Development Update — BE-M3-02 Durable Job Queue with Live-Lease Fencing

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-08` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Implementer: Codex (`gpt-6-sol`, medium effort), under the owner's issue-specific workflow exception (D7) on api-server#13. Corrections: Claude (owner-accepted; re-verified by the independent auditor) |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#13` (closes on this record's merge, under D8). PR [#46](https://github.com/PhilRice-Group-N/api-server/pull/46) (merged) |
| **Branch** | `jones21312321313213/Issue-13` |
| **Source Commit SHA(s)** | `0cf05e2` (implementation and corrections, one commit) |
| **Final Head SHA** | `0cf05e2` |
| **Merge SHA** | `d7441a1f456c5c035466bb5a1df0eb0f4a73119d` (merged 2026-12-08 by `everything73211`, not the author). The merged tree equals the approved head |
| **Decisions** | Owner decisions D1–D7 and dispatch ([#13 comment](https://github.com/PhilRice-Group-N/api-server/issues/13#issuecomment-7512096204)); D8, the revised acceptance boundary ([#13 comment](https://github.com/PhilRice-Group-N/api-server/issues/13#issuecomment-7513676255)). Consolidated in [`030`](../plans/030-be-m3-02-durable-job-queue-implementation-plan.md) |
| **Review Evidence** | **Independent Claude technical audit (AI technical review; not an approval):** PASS, no blockers; it also re-verified Claude's two corrections. **Human review:** `everything73211` focused review with no blocking issues ([review 6238019636](https://github.com/PhilRice-Group-N/api-server/pull/46#pullrequestreview-6238019636)); formal approval of `0cf05e2` ([review 6238244370](https://github.com/PhilRice-Group-N/api-server/pull/46#pullrequestreview-6238244370)) |
| **Post-merge Verification** | Run [`48036899419`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48036899419) on `d7441a1`: 834 passed, 1 skipped; `docker-build` success |
| **Related Blueprint Objective** | DO-3.1, DO-3.2, DO-4.1 / BE-OBJ-03 |
| **Related GV Task** | GV-API-01, GV-ARCH-03, GV-TEST-01 |
| **Status** | `Independently verified` (AI technical review) and `Merged with human peer approval`. **Accepted within the D8 boundary.** **QA-API-03 not passed:** queue-level parts pass; the integrated `analysis_runs` checks are transferred to #15 (mandatory). `model_artifacts` columns are **provisional** (L1 agreement outstanding; tracked prerequisite of #14) |

---

## Summary of Changes

This adds the durable job-queue infrastructure for M3:
- `0003_analysis`, with four tables and their database protections;
- the `db_now_ms()` database clock;
- lease-fenced claim, renew, complete, fail and sweep transitions with job-attempt evidence;
- enqueue with principal-scoped idempotency;
- the OD-B06 timing settings.

It adds no scientific result tables, no HTTP route, no worker process and no `grainvision_core` import. Design and decisions: [`030`](../plans/030-be-m3-02-durable-job-queue-implementation-plan.md).

## Technical Implementation Changes

- **Migration** (`alembic/versions/0003_analysis.py`, revises `0002_capture`):
  - **Tables:** `calibration_profiles`, `model_artifacts` (provisional columns), `job_queue`, `job_attempts`.
  - **Constraints:** CHECKs and partial indexes from the data dictionary.
  - **Protection on both engines:** PD-04 triggers.
  - **PostgreSQL only:** `TRUNCATE` blocks, and least-privilege runtime grants with no `DELETE`. `job_queue` UPDATE is limited to its state columns.
  - **Chain:** a single head, and `include_object` is unchanged.
- **Clock:** `app/db/clock.py`, `db_now_ms()` with SQL for each dialect.
- **Models:** `app/models/analysis.py`, registered in `alembic/env.py`.
- **Repository:** `app/repositories/jobs.py`. Every transition locks the row, then runs one fenced update; the attempt is mutated only after a one-row result (CX-R02).
- **Service:** `app/services/job_queue.py`.
  - Calls: `enqueue`, `claim_next`, `renew`, `complete(claimed, publish)`, `fail`, `sweep_expired`.
  - Errors: `IdempotencyKeyReuse` (`idempotency_key_reuse`) and `JobRequestError`.
- **Settings:** in `app/config.py`, with `.env.example` placeholders:
  - `GV_LEASE_TTL_SECONDS=120`
  - `GV_HEARTBEAT_SECONDS=40`
  - `GV_POLL_SECONDS=2`
  - `GV_MAX_ATTEMPTS=3`
  - `GV_RETRY_BACKOFF_SECONDS=10`
- **Dependencies:** none added.

## Integration Impact

- **Affected Repositories:**
  - `api-server`: #14 (worker and artifact registry) and #15 (publication and results migration) build on this queue and its `publish` callback. The #17 device-sync migration moves later in the chain.
  - `ai-model`: the AI Core lead (L1) needs to agree the `model_artifacts` columns.
- **Contract / Interface Changes:** no public API change. Run creation has no route until OD-B01 and frontend agreement.
- **Required Action by Other Developers:**
  - **AI Core lead (L1):** review the provisional `model_artifacts` columns (PCH-14; contract fields 12–13).
  - **#15 owner:** add the results migration after `0003_analysis`, and pass the transferred QA-API-03 integrated criterion (mandatory, D8).
- **Database Changes:** `0003_analysis` (local and CI only). **Not applied to hosted Supabase.**

## Testing Results

- **Commands / Suites Run:**
  - Local coordinator run on `0cf05e2`: 834 passed, 1 skipped (SQLite WAL and PostgreSQL 17); `ruff check` and `ruff format --check` clean.
  - PR CI on `0cf05e2`: run [`48033393428`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48033393428). 834 passed, 1 skipped; `docker-build` success.
  - Post-merge CI on `d7441a1`: run [`48036899419`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48036899419). 834 passed, 1 skipped; `docker-build` success. No regression.
  - Baseline before #13: 809 passed (`f12c16a`).
  - New test files: `tests/test_analysis_migration.py`, `tests/test_job_queue.py`. Three existing tests had their head-revision assertions updated to `0003_analysis`.
- **Coverage:**
  - migration upgrade and downgrade between `0002` and `0003`;
  - every protection trigger, PostgreSQL `TRUNCATE`, and the runtime-role grants;
  - idempotency: replay, a reused key with a different body, principal namespacing, concurrent same-key enqueue, reanalysis with a new key, refused source run, refused retired artifact;
  - concurrent claim with one winner;
  - a lease that expires before any sweep (renewal and completion rejected, nothing published);
  - a stale worker after reclaim;
  - a lease checked at exactly its deadline;
  - a rollback after a successful fence;
  - an old worker's failure racing a new claim;
  - transient, permanent and exhausted failures;
  - restart recovery with a stable `run_id`;
  - settings validation;
  - the full lifecycle as `gv_runtime`.
- **Observed Outcome:** pass on both engines. The skipped test is the SQLite run of the PostgreSQL-only runtime-role test. There was no hosted connection.
- **Environment:** Python `>=3.12,<3.13`; PostgreSQL 17 (Docker, CI); SQLite WAL.
- **Evidence Class:** Software Fixtures. Publication evidence is represented by an `assets` row written inside `publish`. There is **no `analysis_runs` evidence until #15**.

## Execution Metrics

| Item | Value |
|---|---|
| Total active time | **~32 min** (17:16:14 → ~17:48 +08:00; target 30; overrun accepted by the owner) |
| Codex implementation (`gpt-6-sol`, medium) | ~9 min (17:18:05 → 17:26:53); 72,459 tokens |
| Coordinator verification | ~8 min, including building a test venv from `requirements-dev.lock`: the shared venv lacked `python-multipart`, `cryptography` and Pillow |
| Independent Claude audit | ~3 min |
| Corrections, re-verify, commit | ~5 min |
| Final dual-engine full suite | ~5 min |
| Overrun cause | Building the test environment and two full dual-engine suite runs (~4.5 min each). Follow-up: a dependency and test-environment check before dispatching any worker |

## Known Issues

- These non-blocking audit notes were accepted by the owner and deferred:
  - `enqueue` raises a raw `IntegrityError` for a CHECK-violating paradigm, location or hash value;
  - the rollback test doesn't assert the lease fields;
  - the second-closure trigger test only covers `error_message`;
  - after a lost fence, `complete`/`fail` commit an empty transaction (no effect on data).
- pytest reports 39 warnings, the same count as before this change (Starlette deprecation).

## Remaining Work

- QA-API-03 integrated `analysis_runs` checks: a mandatory acceptance criterion of #15 (D8). QA-API-03 is not passed until then.
- L1 agreement on the `model_artifacts` columns: a tracked prerequisite of #14 (D8).
- OD-03, OD-04, OD-05, OD-14 and a frozen `gv-kernel-v1.0` for the results migration (#15).
- OD-B01 and frontend agreement for `POST /v1/runs`. The worker (#14). The OD-B06 re-measurement at Gate 1.

## Related Architecture Documents

- [`030-be-m3-02-durable-job-queue-implementation-plan.md`](../plans/030-be-m3-02-durable-job-queue-implementation-plan.md): decisions, design, review record
- [`../database/migration-strategy.md`](../database/migration-strategy.md): the revised M3 split
- [`../database/constraints-and-scientific-integrity.md`](../database/constraints-and-scientific-integrity.md): §10.3 lease timing
- [`../architecture/configuration-and-environments.md`](../architecture/configuration-and-environments.md): worker settings
