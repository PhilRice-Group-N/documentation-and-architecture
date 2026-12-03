# Inference Jobs and AI Core Integration

> **Status: PROPOSED — not approved for implementation unless listed as authorized in the README status table. Nothing described here is implemented. Durable database-backed jobs are approved by ADR-2; the details are proposed; the core interface is OD-B02 (pending, AI Engineer).**
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/003`](../plans/003-backend-architecture-plan.md) (revision 3, `8a012f2`) §8; lease SQL timing in [`../database/constraints-and-scientific-integrity.md`](../database/constraints-and-scientific-integrity.md) §10.3. Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

How a request to analyse an image pair becomes one immutable, sealed analysis run, and exactly which functions the backend needs from `grainvision_core`. With Supabase, the worker reads inputs from and writes outputs to the private bucket through `BlobStore`, using a local cache keyed by hash and re-verifying every hash; nothing else in the lifecycle changes.

## 8. AI Core Integration and Durable Job Architecture

### 8.1 Interface the backend needs from `grainvision_core` (handoff H-AI-01)

The exact function names belong to `ai-model`. The backend needs these capabilities, all pure Python with no I/O beyond the bytes passed in:

| Capability | Used by | Notes |
|---|---|---|
| Load an exported model from its arm manifest, verifying the SHA-256 of **every** weight file (both branches for Model C) and computing `artifact_identity_sha256` | worker, artifact registration | Returns an immutable predictor object owned by one process `[CX-04]` |
| Analyse one pair: QC, registration, inference, Paradigm 1 or 2, kernel measurements, run summaries, derived artifacts (registered NIR bytes, transform bytes) | worker | Returns a validated result object (Pydantic) |
| Capture QC on raw bytes | upload service | Fast; runs inline |
| `config_sha256` of a canonical runtime config | runs service | Same hash everywhere |
| Validate and serialize `gv-kernel-v1.0` JSON/CSV and the run manifest (once, at publication); canonical JSON and digest; RLE encode/decode with size checks | publish, sync, evaluator submissions | |
| Sweep from integer counts | sweep endpoint | |
| Cohen's kappa from paired judgments | Gate 3A agreement endpoint | Avoids a second implementation in `api-server` |
| Validate an imported edge run (Gate 4) | sync service | Same rules as server runs |

Until the real `GV-ARCH-02` wheel exists, tests use `tests/fakes/fake_core.py`, which returns golden fixtures. The fake lives only under `tests/`; the production settings validator refuses to start if a fake is configured, and `app/` contains no fallback path (`QA-API-01`: "no mock fallback").

### 8.2 Job states

```mermaid
stateDiagram-v2
    [*] --> queued: POST /v1/runs (202, run_id reserved)
    queued --> running: claim (lease_generation += 1, attempt_count += 1)
    running --> running: heartbeat renews lease (fenced)
    running --> succeeded: fenced publish commits one analysis_run
    running --> queued: lease expired, sweeper reclaims (attempts remain)
    running --> queued: fenced transient error, back-off (attempts remain)
    running --> failed: fenced permanent error (missing or mismatched artifact, invalid input)
    running --> failed: attempts exhausted
    queued --> cancelled: admin cancels before claim
    succeeded --> [*]
    failed --> [*]
    cancelled --> [*]
```

**Text equivalent.** A job starts `queued`. A claim moves it to `running` with a new lease and a higher generation. While running, the worker renews the lease periodically; renewal only succeeds if the lease is still live and unchanged. A successful fenced publish moves it to `succeeded` and creates exactly one run. If the lease expires, the sweeper returns it to `queued` for another attempt with the same `run_id`. Transient errors (for example a database timeout) also return it to `queued` after a back-off. Permanent errors (missing or checksum-mismatched model file, undecodable image) and exhausted attempts end in `failed`, with no run. Scientific invalidity (failed ECC, ambiguous chalk) is **not** a job failure: the run is published with invalid kernels and explicit reasons.

### 8.3 Claim, heartbeat, failure, sweep (illustrative, unexecuted) — revised `[CX-01]`, `[CX-07]`

All times are integer UTC epoch milliseconds produced by `db_now_ms()` (002 §10.3). `:ttl_ms` and `:backoff_ms` are bound integers. Each block is **one transaction**.

```sql
-- CLAIM. PostgreSQL: the candidate row is locked first (FOR UPDATE SKIP LOCKED), so the
-- outer UPDATE runs with write authority. SQLite: the transaction starts with BEGIN IMMEDIATE,
-- so the SELECT and UPDATE already run under the single write lock (no SKIP LOCKED there).
UPDATE job_queue
   SET status = 'running', worker_lease_id = :lease, lease_generation = lease_generation + 1,
       attempt_count = attempt_count + 1, lease_expires_at_ms = db_now_ms() + :ttl_ms,
       updated_at = CURRENT_TIMESTAMP
 WHERE id = (SELECT id FROM job_queue
              WHERE status = 'queued' AND next_attempt_at_ms <= db_now_ms()
              ORDER BY next_attempt_at_ms, created_at
              LIMIT 1 FOR UPDATE SKIP LOCKED)             -- PostgreSQL only
RETURNING id, run_id, lease_generation, attempt_count;
INSERT INTO job_attempts (id, job_id, attempt_no, lease_generation, worker_lease_id, started_at)
VALUES (:attempt_id, :job_id, :attempt_count, :gen, :lease, CURRENT_TIMESTAMP);

-- HEARTBEAT (own connection). Lock first, then decide.
SELECT id FROM job_queue WHERE id = :job FOR UPDATE;      -- PostgreSQL; SQLite: BEGIN IMMEDIATE
UPDATE job_queue SET lease_expires_at_ms = db_now_ms() + :ttl_ms
 WHERE id = :job AND status = 'running' AND worker_lease_id = :lease
   AND lease_generation = :gen AND lease_expires_at_ms > db_now_ms();  -- 0 rows => stop work

-- WORKER-ORIGINATED FAILURE (fenced exactly like success)
SELECT id FROM job_queue WHERE id = :job FOR UPDATE;
UPDATE job_queue
   SET status = CASE WHEN :permanent OR attempt_count >= max_attempts THEN 'failed' ELSE 'queued' END,
       next_attempt_at_ms = db_now_ms() + :backoff_ms, worker_lease_id = NULL, lease_expires_at_ms = NULL,
       finished_at = CASE WHEN :permanent OR attempt_count >= max_attempts THEN CURRENT_TIMESTAMP END,
       last_error = :msg, last_error_class = :error_class
 WHERE id = :job AND status = 'running' AND worker_lease_id = :lease
   AND lease_generation = :gen AND lease_expires_at_ms > db_now_ms();  -- 0 rows => write nothing
UPDATE job_attempts SET ended_at = CURRENT_TIMESTAMP, outcome = :outcome, error_message = :msg
 WHERE job_id = :job AND lease_generation = :gen AND ended_at IS NULL;

-- SWEEPER (per expired job, generation-scoped)
SELECT id, lease_generation FROM job_queue
 WHERE status = 'running' AND lease_expires_at_ms <= db_now_ms() FOR UPDATE SKIP LOCKED;
UPDATE job_queue
   SET status = CASE WHEN attempt_count >= max_attempts THEN 'failed' ELSE 'queued' END,
       next_attempt_at_ms = db_now_ms() + :backoff_ms, worker_lease_id = NULL, lease_expires_at_ms = NULL,
       finished_at = CASE WHEN attempt_count >= max_attempts THEN CURRENT_TIMESTAMP END,
       last_error = 'lease_expired', last_error_class = 'transient'
 WHERE id = :job AND lease_generation = :gen AND status = 'running'
   AND lease_expires_at_ms <= db_now_ms();
UPDATE job_attempts SET ended_at = CURRENT_TIMESTAMP, outcome = 'lease_expired'
 WHERE job_id = :job AND lease_generation = :gen AND ended_at IS NULL;

-- PUBLISH: 002 §10.3 (lock, fence, close attempt, insert, seal, commit)
```

`CURRENT_TIMESTAMP` is used only for human-readable audit columns; no lease decision depends on it. The test list in 002 §10.3 applies to every block above on both engines.

### 8.4 Worker loop

1. On start: verify configuration, database head revision, blob store, core version; run the sweeper once (restart recovery).
2. Loop: sweep expired leases; claim one job; if none, sleep `GV_POLL_SECONDS`.
3. Load inputs: pair bytes from the blob store (re-verify hashes), calibration, model artifact. If the model file is missing or its SHA-256 differs from `model_artifacts.sha256` (and `secondary_sha256` for Model C): **permanent failure**, no fallback (`QA-API-01`).
4. Start a heartbeat thread with its own database connection, renewing every `GV_LEASE_TTL_SECONDS / 3`. If any renewal returns 0 rows or exceeds the SQLite busy timeout, the worker marks the attempt lost and will neither publish nor write a failure.
5. Run the core pipeline (no database transaction open).
6. Store derived artifacts (registered NIR, transform, sealed manifest, JSON and CSV export bytes) in the blob store, with directory fsync.
7. Fenced publish transaction, which also closes the attempt and writes the seal. If the fence fails, discard (derived blobs remain unreferenced; GC removes them after the grace period).
8. On any exception before step 7, run the fenced failure transaction (transient or permanent). On an exception inside step 7, or an uncertain commit, follow 002 §10.3 "Errors during publication" (check `run_seals` first). The attempt row is mutated only in a transaction whose fenced job update returned one row; loop. `[CX-07, CX-R02]`

**Model loading:** one cached predictor per `artifact_identity_sha256` (so Model C's two branches, or an A and a C sharing RGB-branch bytes, never alias) `[CX-04]` inside the single worker process; never shared with the web process; never used from more than one thread. **Resource use:** one runnable artifact in memory at a time by default (`GV_MAX_CACHED_MODELS = 1`; a Model C artifact counts once but loads two ONNX sessions, so its peak memory must be measured on the target host before Gate 2/4) so the worker fits modest hardware.

**Proposed parameters (to confirm by measurement):** lease TTL 120 s, heartbeat 40 s, poll 2 s, `max_attempts` 3, back-off 10 s × 2^(attempt−1).

### 8.5 Result persistence sequence

```mermaid
sequenceDiagram
    participant W as Inference worker
    participant BS as Blob store
    participant C as grainvision_core
    participant DB as Database
    W->>DB: claim job (lease gen n)
    W->>BS: read RGB and NIR originals, verify SHA-256
    W->>BS: read model weights, verify SHA-256
    W->>C: analyse pair (paradigm, config, calibration)
    C-->>W: run result (provenance, instances, kernels, summaries, derived artifacts)
    W->>BS: put registered NIR, transform, manifest (by hash)
    W->>DB: BEGIN, lock job row, then fenced UPDATE job_queue RETURNING run_id
    alt fence holds
        W->>DB: INSERT analysis_runs, predicted_instances, kernel_measurements
        W->>DB: close attempt, verify summaries and guards, INSERT run_seals last, then COMMIT
    else lease lost
        W->>DB: ROLLBACK (no partial run)
    end
```

**Text equivalent.** The worker claims a job, reads and re-verifies the originals and model file, calls the core, saves derived files by hash, then opens one transaction that first takes the job row's write lock (PostgreSQL `FOR UPDATE`; SQLite `BEGIN IMMEDIATE`) and only then re-checks its lease `[CX-R01]`. Only if the lease still holds does it insert the run, its instances and kernel measurements, verify that run summaries match the kernel rows and the publication guards hold (and database `CHECK`s accept every row), write the seal last, and commit. Otherwise it rolls back and nothing is published.
