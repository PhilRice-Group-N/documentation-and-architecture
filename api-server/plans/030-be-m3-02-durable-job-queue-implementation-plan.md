# 030 — BE-M3-02 durable jobs and live-lease recovery: implementation plan (api-server #13)

> **Status: IMPLEMENTED AND MERGED; ACCEPTED WITHIN THE D8 BOUNDARY.** Merged in api-server PR [#46](https://github.com/PhilRice-Group-N/api-server/pull/46) (`d7441a1`) after a non-author human approval on the final head. api-server#13 closes once this record is merged ([D8](https://github.com/PhilRice-Group-N/api-server/issues/13#issuecomment-7513676255), §4).
> **QA-API-03 is not passed.** Its queue-level fencing checks pass on both engines. Its integrated checks against real `analysis_runs` rows were **transferred (not waived)** to BE-M3-04 (#15) as a mandatory acceptance criterion.
> The `model_artifacts` columns are **provisional**. The owner approved them; **AI Core lead (L1) agreement is outstanding**, is not recorded as given, and is a tracked prerequisite of #14.
> No hosted operation was authorized or performed. `0003_analysis` has **not** been applied to hosted Supabase. Gate 1 is not passed. Implementation evidence: [update 011](../updates/011-be-m3-02-durable-job-queue.md).

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-08 |
| **Issue** | [api-server#13](https://github.com/PhilRice-Group-N/api-server/issues/13) (BE-M3-02) |
| **Baselines** | `api-server@f12c16a` (#11 merged; implementation base) · `api-server@d7441a1` (#46 merged) · `project-blueprint@4cc303d8` (requirements) · `documentation-and-architecture@8e5038d` |
| **Requirement sources** | blueprint `docs/reference/contracts.md` §6.3 (live-lease fencing), `docs/qa/index.md` QA-API-02, QA-API-03 · [`004`](004-backend-implementation-roadmap.md) WG-6 · [`008`](008-gate-0-decision-guide.md) OD-B06, OD-13, OD-15, PD-04 · [`009`](009-backend-implementation-readiness.md) |
| **Specifications** | [data-dictionary](../database/data-dictionary.md) §7.C `calibration_profiles`, §7.D `model_artifacts`, `job_queue`, `job_attempts` · [constraints-and-scientific-integrity](../database/constraints-and-scientific-integrity.md) §10.3 (lease timing, CX-R02), §11.2 (immutability) · [migration-strategy](../database/migration-strategy.md) |
| **Workflow (this issue only)** | Claude (planning and orchestration) → Codex `gpt-6-sol`, reasoning effort medium (implementation) → a fresh Claude session (one independent AI technical audit) → Claude (consolidation; two small corrections re-verified by the auditor) → human review and non-author merge. AGY was not dispatched (D7). The default workflow (Claude → AGY → Codex) is unchanged |

## 1. Scope

- **In scope:**
  - **`0003_analysis`:** four queue-infrastructure tables, with their database protections.
  - **DB clock:** `db_now_ms()`.
  - **Durable queue:** enqueue with idempotency; claim, renew, complete, fail and sweep, each fenced, with job-attempt evidence; OD-B06 settings.
  - **Integration interface for #14/#15:** `ClaimedJob`, and a `publish(session)` callback that runs inside the fenced completion transaction.
- **Out of scope:**
  - scientific result tables (`analysis_runs`, `predicted_instances`, `kernel_measurements`, `run_seals`);
  - `POST /v1/runs` or any other HTTP route;
  - a worker process or loop;
  - any `grainvision_core` import or real inference;
  - hosted migrations.

## 2. Owner decisions

Approved in writing by the owner (`jones21312321313213`) on 2026-12-08: D1–D7 with the dispatch ([#13 comment](https://github.com/PhilRice-Group-N/api-server/issues/13#issuecomment-7512096204)), and D8 after the merge ([#13 comment](https://github.com/PhilRice-Group-N/api-server/issues/13#issuecomment-7513676255)).

| # | Decision |
|---|---|
| D1 | **M3 migration split.** `0003_analysis` creates only `calibration_profiles`, `model_artifacts`, `job_queue` and `job_attempts`. The four result tables move to a later results migration owned by BE-M3-04 (#15). The device-sync migration for BE-M4-01 (#17) moves later in the chain. See the revised [migration strategy](../database/migration-strategy.md). |
| D2 | **OD-B06, option (a).** Configurable defaults: lease 120 s, heartbeat 40 s, poll 2 s, at most 3 attempts, retry wait 10 s × 2^(attempt−1). Re-measured at Gate 1. The heartbeat may not exceed one third of the lease. |
| D3 | **OD-13, option (a).** Same key with a different body → `idempotency_key_reuse` (a later route will return it as `409`). Same key and body → the same `job_id`/`run_id`, whatever the job's state. Keys are namespaced per principal (user or device) and kept permanently. A reanalysis needs a new key and gets a new `run_id`. When two inserts race on one key, the loser re-reads the stored row and applies the same rule. |
| D4 | **PD-04 (M3 portion).** Triggers on both engines:<br>• `calibration_profiles` is append-only.<br>• `model_artifacts` allows only `retired_at` to be set once.<br>• `job_attempts` closure fields are set once, together.<br>• `job_queue` identity columns are immutable, a finished job cannot change, and `lease_generation`/`attempt_count` never decrease.<br>• No table allows `DELETE`.<br>PostgreSQL also blocks `TRUNCATE` and grants the runtime role only least-privilege access. |
| D5 | **OD-15 (M3 portion).** Adopts PCH-14 (`artifact_identity_sha256` is unique; the weight hash is not) and PCH-16 (`parent_masks_source_run_id` has no foreign key). PCH-13 (`run_seals`) is deferred with the result tables. The `model_artifacts` columns are **provisional**, and L1 agreement is outstanding. |
| D6 | **Enqueue through the service only.** There is no HTTP route; it needs OD-B01 and frontend agreement. Enqueue refuses a non-null `parent_masks_source_run_id` until OD-04 is decided. The caller supplies `config_sha256`; `grainvision_core` is not imported. |
| D7 | **Temporary workflow for this issue only.** Codex `gpt-6-sol` at medium effort as implementer, and a fresh Claude session as auditor. |
| D8 | **Revised acceptance boundary, following D1.** #13 owns the queue infrastructure: the four `0003_analysis` tables, job and attempt persistence, lease fencing, concurrent claims, idempotency, retry and recovery, the transactional publication interface, and both-engine verification. QA-API-03's integrated `analysis_runs` checks move to #15 as a mandatory acceptance criterion (a transfer of verification, **not a waiver**). L1 agreement on `model_artifacts` moves to #14 as a tracked prerequisite. #13 no longer waits for #15. |

## 3. Final design

- **Clock:** `app/db/clock.py`, `db_now_ms()`. It reads the database clock in integer UTC milliseconds:
  - PostgreSQL: `clock_timestamp()`;
  - SQLite: `julianday('now')`, rounded.

  A deadline is always `db_now_ms() + :ttl_ms`. A lease is **live** while `lease_expires_at_ms > db_now_ms()` and **expired** when `<=`, so equality counts as expired. No lease decision uses the Python clock.
- **Fencing** (`app/repositories/jobs.py`):
  1. Lock the job row: `SELECT … FOR UPDATE` on PostgreSQL, `BEGIN IMMEDIATE` on SQLite.
  2. Run one fenced `UPDATE … WHERE status = 'running' AND worker_lease_id = :lease AND lease_generation = :gen AND lease_expires_at_ms > db_now_ms() RETURNING …`.
  3. Only if that returns **one row** is the attempt for `(job_id, lease_generation)` mutated, in the same transaction. If it returns zero rows, nothing is mutated (CX-R02).
- **Claim:** PostgreSQL selects with `FOR UPDATE SKIP LOCKED`. A guarded update then increments both `attempt_count` and `lease_generation`, which a CHECK keeps equal. The attempt row is inserted in the same transaction.
- **Service** (`app/services/job_queue.py`):
  - `enqueue`, `claim_next`, `renew`;
  - `complete(claimed, publish)`: fence, then close the attempt as `succeeded`, then run `publish(session)`, then commit. Any exception rolls back everything: the job stays `running` and the attempt stays open.
  - `fail`: `failed_transient` re-queues the job with back-off. `failed_permanent`, or running out of attempts, marks the job `failed`.
  - `sweep_expired`: one transaction per job, using `<= db_now_ms()`. The attempt is closed as `lease_expired`, then the job is retried or failed.
- **Idempotency:**
  - `idempotency_key` is stored as `user:<id>:<key>` or `device:<id>:<key>`.
  - `request_sha256` is the SHA-256 of the request in canonical JSON. This is request hashing, not scientific logic.
  - `run_id` is reserved at enqueue.
- **Settings:** `GV_LEASE_TTL_SECONDS`, `GV_HEARTBEAT_SECONDS`, `GV_POLL_SECONDS`, `GV_MAX_ATTEMPTS`, `GV_RETRY_BACKOFF_SECONDS`.

## 4. Acceptance against #13

| Criterion | Status |
|---|---|
| Decision time read after the lock; strict live `>`; expired at equality | Met (deadline-equality test; compiled-SQL operator test) |
| A lost fence changes no attempt or evidence | Met (expiry-before-reclaim, stale-after-reclaim, an old worker's failure racing a new claim; `publish` is never called) |
| Every accepted transition closes the applicable attempt exactly once with an outcome-specific message | Met (DB-enforced single closure; tests per outcome) |
| Dual-engine migrations, concurrent claim, stale-before/after reclaim, deadline equality, restart/reanalysis, atomic attempt update, no partial publication | Met at fixture level. Publication evidence is represented by an `assets` row written inside `publish` |
| QA-API-02 | Met at fixture level: stable `run_id` across crash, sweep and reclaim; a new key gives a new `run_id` |
| QA-API-03 | **Not passed; partially verified.** Queue-level parts pass on both engines: (a) late renewal and late publication rejected after expiry before reclaim; (b) Worker 2 reclaims (generation 2, same `run_id`) and publishes, Worker 1's late publication rejected; concurrent claims. The integrated parts ("zero partial `ANALYSIS_RUNS` rows"; Worker 2's one atomic result) are **transferred to #15** (D8) |

**Revised definition of done (D8):**

| Condition | Evidence |
|---|---|
| PR #46 merged after a non-author human approval | `everything73211` approved the final head `0cf05e2` ([review 6238244370](https://github.com/PhilRice-Group-N/api-server/pull/46#pullrequestreview-6238244370)) and merged it as `d7441a1` on 2026-12-08. The merged tree equals the approved head |
| Post-merge CI on `main` passes | Run [`48036899419`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48036899419): 834 passed, 1 skipped; `docker-build` success |
| Both-engine queue-level QA-API-02/03 evidence linked on #13 | PR run [`48033393428`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48033393428) and post-merge run `48036899419` |
| Plan 030 and update 011 merged in one docs PR with a non-author approval | This documentation PR. Its merge is linked in the closure comment on #13 |

## 5. Review record

| Step | Result |
|---|---|
| Implementation (Codex `gpt-6-sol`, medium) | Four-table migration, clock, models, repository, service and tests in about 9 minutes |
| Independent Claude technical audit (AI technical review, not an approval) | **PASS, no blockers.** It also ran the full lifecycle as the restricted `gv_runtime` role |
| Claude corrections (re-verified by the auditor) | Head-revision test assertions changed to `0003_analysis`; a runtime-role lifecycle test; `.env.example` placeholders |
| Deferred, owner-accepted non-blocking notes | `enqueue` raises a raw `IntegrityError` for a CHECK-violating vocabulary value; the rollback test doesn't assert the lease fields; the second-closure trigger test only covers `error_message`; a lost fence commits an empty transaction instead of rolling back (no effect on data) |
| Human review | `everything73211`: focused review with no blocking issues ([review 6238019636](https://github.com/PhilRice-Group-N/api-server/pull/46#pullrequestreview-6238019636)), then formal approval of `0cf05e2` ([review 6238244370](https://github.com/PhilRice-Group-N/api-server/pull/46#pullrequestreview-6238244370)) and merge as `d7441a1` (not the author). The merged tree equals the approved head |

## 6. Outstanding items

- **QA-API-03 integrated checks:** a mandatory acceptance criterion of #15 (D8). QA-API-03 is recorded as passed only when that criterion passes.
- **L1 agreement** on the `model_artifacts` columns (PCH-14; contract fields 12–13): a tracked prerequisite of #14 (D8).
- **OD-03, OD-04, OD-05, OD-14** and a frozen `gv-kernel-v1.0` (GV-ARCH-02), all for the results migration in #15.
- **OD-B01 and frontend agreement** for `POST /v1/runs`.
- **OD-B06:** re-measure the timing defaults at Gate 1.
- **Roadmap correction (owner decision, 2026-12-08):** the D1 split also affects the order of later migrations. #17 owns the device-sync migration, and `sync_inbox.run_id` references `analysis_runs`, so #17 is now blocked by #15 ([#17 comment](https://github.com/PhilRice-Group-N/api-server/issues/17)). The foreign key and the single Alembic chain are kept. The `0004_device_sync` number no longer applies.
