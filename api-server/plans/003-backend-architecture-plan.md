# 003 — GrainVision Backend Architecture Plan (`api-server`)

> **Status: PROPOSED — AWAITING INDEPENDENT REVIEW.**
> Planning document only. No `api-server` code exists yet. Every route, module, diagram and example below is **planned and unexecuted**; examples are **synthetic and illustrative**. This plan uses the database design in [`002-database-schema-plan.md`](002-database-schema-plan.md).

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-03 |
| **Author** | Claude (Planner role) |
| **Source Repository** | `api-server` (planning only) |
| **Project Blueprint Objective** | `GO-03` / `DO-3.1`, `DO-3.2`; `BE-OBJ-01` … `BE-OBJ-06`; supports `DO-2.3`, `DO-2.4`, `DO-3.4`, `DO-4.1` |
| **Related GV Task IDs** | `GV-ARCH-03`, `GV-API-01`, `GV-API-02`, `GV-API-03`, `GV-TEST-01` |
| **Baseline** | `project-blueprint` `4cc303d8baee68ce56d3505f91c78cf3b560929d`; master plan SHA-256 `2fcffd5f…dc00d` |
| **Database plan** | `002-database-schema-plan.md` at commit `35e4c74ec91e9309463edd9fc13a70da4c1270a4` |
| **Status** | PROPOSED — AWAITING INDEPENDENT REVIEW |

---

## 1. Plain-English Summary

`api-server` is one Python web application plus one background worker process, both talking to the same database.

- The **web application** (FastAPI) answers HTTP requests: it stores samples and image pairs, accepts analysis requests, returns results, streams exports, accepts edge-device uploads and serves the blinded evaluator workspace.
- The **worker** picks one queued analysis job at a time, runs the shared `grainvision_core` package on the image pair, and publishes the result as an immutable run. If the worker crashes, another worker (or the same one after restart) safely takes the job over without creating duplicates.
- **No Redis, Celery, Kubernetes or message broker.** The database *is* the queue (ADR-2). This keeps the system runnable on a laptop, a lab workstation or a single Raspberry Pi.
- The backend **never calculates chalkiness itself.** It calls `grainvision_core`, stores what it returns, and checks it for consistency.

This is a **modular monolith**: one deployable codebase organized into clear layers, with a second entry point for the worker. A team of four with one backend developer cannot justify microservices.

---

## 2. Architecture Objectives

| # | Objective | Traces to |
|---|---|---|
| A-1 | Single, versioned `/v1` HTTP contract with a generated OpenAPI artifact | BE-OBJ-01; `GV-ARCH-03` |
| A-2 | Durable, crash-recoverable, lease-fenced inference with stable `run_id` | BE-OBJ-03; `QA-API-01`–`03`, `QA-INT-01` |
| A-3 | Immutable originals and runs; scientific math only in `grainvision_core` | BE-OBJ-02, BE-OBJ-04; ADR-3 |
| A-4 | Authenticated devices and idempotent offline sync | BE-OBJ-05; `QA-API-04`–`06` |
| A-5 | Server-enforced blinding with assignment isolation | BE-OBJ-06; `QA-API-08` |
| A-6 | Identical behaviour on SQLite WAL and PostgreSQL | ADR-2 |
| A-7 | Runs fully offline; no cloud dependency at start-up | ADR-2; predecessor finding P-10 |
| A-8 | Small enough to build incrementally: a working Gate 1 slice before research features | Gates; task brief |

---

## 3. Recommended Stack

All items below are already approved in the blueprint (backend guide "Approved Tools & Stack") unless marked **NEW**. Exact versions are pinned in `api-server` at implementation time; versions here are floors to verify, not claims about installed software.

| Concern | Choice | Notes |
|---|---|---|
| Language | Python 3.12 | Approved |
| Web framework | FastAPI + Uvicorn | Approved |
| Validation | Pydantic v2, `pydantic-settings` | Approved (settings: same family) |
| Data access | SQLAlchemy 2.0, **synchronous** sessions | Approved library; *sync* style is a proposal (3.1) |
| PostgreSQL driver | `psycopg` 3 | **NEW** (a driver is required; psycopg 3 is the maintained PostgreSQL driver supported by SQLAlchemy 2.0) |
| SQLite | Python `sqlite3` (≥ 3.35 runtime check) | Approved engine |
| Migrations | Alembic | Approved |
| Scientific core | `grainvision_core[runtime]`, pinned by version **and** SHA-256 | Approved (ADR-3) |
| Inference runtime | ONNX Runtime (via `grainvision_core[runtime]`; no PyTorch) | Approved |
| Password hashing | `argon2-cffi` (Argon2id) | **NEW**, only if OD-02 selects local accounts |
| Multipart uploads | `python-multipart` | **NEW** (FastAPI requirement for file uploads) |
| Tests | `pytest`, `httpx` | Approved |
| Lint / layering | Ruff incl. `TID251` banned-API rules + a layering test | Approved |
| Packaging | Slim Python 3.12 image, no PyTorch | Approved |
| Dependency locking | Hash-pinned requirements (`pip install --require-hashes`) | Needed to pin the core wheel by SHA-256; lock tool choice left to the Backend Developer |

**Deliberately excluded:** Redis, Celery, RQ, Kafka, Kubernetes, Supabase client libraries, an async ORM layer, GraphQL, a separate auth server, Electron.

### 3.1 Key technology decisions

| Decision | Choice | Why | Trade-off |
|---|---|---|---|
| Sync vs async database access | **Synchronous SQLAlchemy** in plain `def` FastAPI endpoints (run in FastAPI's thread pool) | Simpler for an undergraduate team; identical code on SQLite and PostgreSQL; avoids two driver stacks (`aiosqlite`, `asyncpg`); request volume is small | Lower theoretical concurrency, irrelevant at GrainVision scale |
| Queue | Database table `job_queue` with leases | Approved ADR-2; survives restarts; no extra service | Polling latency (seconds), acceptable |
| Worker topology | **One** worker process per deployment, separate from the web process | Avoids sharing a mutable predictor across threads (predecessor P-09); bounded memory on a Pi-class host | Throughput limited to one job at a time; revisit per ADR-2 trigger |
| File storage | Local content-addressed filesystem store behind a `BlobStore` interface | Works offline; trivially verifiable | Central backup must include the store; S3-compatible backend can be added behind the same interface (OD-01) |
| User auth | Local accounts + server-side sessions (opaque HttpOnly cookie) — **pending OD-02** | Works offline and on a LAN; revocable; no JWT key management | Team maintains password reset by admin |
| Device auth | `X-Device-ID` + `X-Device-Token` checked against `device_credentials` | Approved contract | Secrets must be provisioned once per device |

---

## 4. System Responsibilities and Repository Boundaries

| Repository | Owns | Must not |
|---|---|---|
| **`api-server`** | `/v1` HTTP contract and OpenAPI; authentication and authorization; database schema and Alembic migrations; content-addressed store; job queue, worker, leases and recovery; persistence of runs; sweep and export endpoints (using core functions); device registration and sync ingestion; evaluator assignment, blinding and submissions; benchmark data access; health checks; audit log | Compute `R_chalk`, union/clipping, association, labels, severity, borderline, sweep counts, kappa or registration itself; train models; hold browser secrets |
| **`ai-model` (`grainvision_core`)** | Registration, calibration, QC, runtime execution, Paradigms 1 and 2, `gv-kernel-v1.0` Pydantic types, RLE codec, JSON/CSV serializers, sweep function, statistics helpers (e.g. kappa) | HTTP, ORM, auth, GPIO |
| **`web-dashboard`** | UI; generated OpenAPI client; rendering masks from RLE; read-only slider that calls the sweep endpoint | Compute authoritative results; read the database directly; hold service secrets |
| **`edge-client`** | Capture HAL, on-device QC (via core), local SQLite schema, `sync_outbox`, Hybrid Bridge client, Gate 4 local inference (via core), kiosk hosting | Claim local inference when in bridge mode; use Electron |

### 4.1 How the boundaries are enforced

| Boundary | Enforcement |
|---|---|
| Backend never re-implements science | Only `app/core_adapter/` may import `grainvision_core.runtime`/pipeline modules (Ruff `TID251` + layering test); code review checklist item; DB `CHECK`s catch inconsistent values |
| Frontend never computes authoritative results | Every scientific number arrives from the API; the sweep is a server endpoint; exports are server-generated |
| No direct database access by clients | Database not exposed beyond the API host; no PostgREST; no credentials in frontend or edge builds |
| Contract alignment | OpenAPI generated from code and committed per release; `web-dashboard` regenerates its client from the frozen file; contract tests run `gv-kernel-v1.0` golden fixtures through the real export path |
| Core version pinning | `requirements.lock` pins `grainvision_core` by version and SHA-256; `/v1/health` reports the loaded version; every run records it |

---

## 5. Directory Structure

### 5.1 Proposed layout

The blueprint fixes `alembic/` and `app/{routers,services,repositories,workers}/`. This plan keeps those and adds only directories that have a concrete job.

```text
api-server/
├── pyproject.toml              # project metadata, Ruff config incl. TID251 banned-API rules
├── requirements.lock           # hash-pinned deps incl. grainvision_core[runtime] wheel SHA-256
├── Dockerfile                  # python:3.12-slim, non-root user, no PyTorch
├── compose.yaml                # dev only: postgres + api + worker
├── alembic.ini
├── alembic/
│   ├── env.py
│   └── versions/               # the single migration history (002 §16)
├── app/
│   ├── main.py                 # create_app(): routers, middleware, error handlers
│   ├── config.py               # Settings (pydantic-settings), validated at start-up
│   ├── errors.py               # domain exceptions -> HTTP error envelope
│   ├── db/                     # engine, session factory, unit of work, SQLite pragmas, db_now()
│   ├── models/                 # SQLAlchemy ORM classes, one file per domain
│   ├── schemas/                # Pydantic HTTP request/response DTOs (source of OpenAPI)
│   ├── routers/v1/             # thin HTTP handlers grouped by resource
│   ├── security/               # password/session/device-token checks, role dependencies
│   ├── services/               # use cases and transaction boundaries
│   ├── repositories/           # SQLAlchemy queries; no commits
│   ├── storage/                # BlobStore interface, local filesystem store, media sniffing
│   ├── core_adapter/           # the ONLY place that calls grainvision_core runtime/pipeline
│   └── workers/                # inference worker loop, lease heartbeat, sweeper, publisher
├── tests/
│   ├── conftest.py             # parametrizes every DB test over sqlite + postgres
│   ├── fakes/                  # test-only fake core (never importable from app/)
│   ├── unit/  contract/  recovery/  security/  blinding/  migrations/
│   └── test_layering.py
├── scripts/                    # create_admin, register_model_artifact, load_synthetic_fixtures
├── .env.example                # names only, no values
├── README.md
└── AGENTS.md
```

### 5.2 Module responsibilities

| Directory | Responsibility | Example contents |
|---|---|---|
| `routers/v1/` | Parse and validate HTTP input (via `schemas`), call one service function, map the result to a response DTO. No SQL, no business rules. | `samples.py`, `sessions.py`, `runs.py`, `assets.py`, `edge.py`, `evaluator.py`, `benchmarks.py`, `devices.py`, `auth.py`, `admin.py`, `health.py` |
| `schemas/` | Pydantic models for `/v1`. Reuse `grainvision_core.contracts` types for `gv-kernel-v1.0` records instead of redefining them. | `RunOut`, `KernelPage`, `SyncRequest`, `BlindedTaskOut` |
| `security/` | `current_user`, `require_role(...)`, `current_device`, evaluator assignment guard, CSRF/Origin check | |
| `services/` | Use cases. Own the transaction (`with uow:`). Raise domain errors, never `HTTPException`. | `capture_ingest`, `jobs`, `run_query`, `exports`, `sync`, `evaluation`, `benchmarks`, `devices`, `users`, `audit` |
| `repositories/` | Query and persist one aggregate each; flush but never commit. | `RunRepository`, `JobRepository` |
| `models/` | ORM table definitions matching `002`. | `identity.py`, `capture.py`, `analysis.py`, `evaluation.py`, `sync.py` |
| `db/` | Engine creation, SQLite `PRAGMA`s (`journal_mode=WAL`, `foreign_keys=ON`, `busy_timeout`, `synchronous=FULL`), `BEGIN IMMEDIATE` hook, `db_now()` compiler, unit of work | |
| `storage/` | `put(bytes) -> sha256` (temp file → fsync → atomic rename), `open(sha256)`, `exists`, `verify`; content sniffing and dimension checks | |
| `core_adapter/` | Load and verify models; call the core pipeline; convert core result objects into ORM rows; expose `sweep`, `serialize_export`, `kappa` wrappers | |
| `workers/` | `python -m app.workers.inference`: claim → heartbeat → run core → fenced publish; sweeper for expired leases | |

### 5.3 Import boundaries (enforced by Ruff `TID251` and `tests/test_layering.py`)

| Layer | May import | Must not import |
|---|---|---|
| `routers` | `schemas`, `services`, `security`, `errors` | `repositories`, `models`, `sqlalchemy`, `storage`, `core_adapter`, `grainvision_core.runtime` |
| `services` | `repositories`, `models`, `storage`, `core_adapter`, `grainvision_core.contracts`, `db` (unit of work) | `fastapi`, `routers` |
| `services/evaluation` | as `services`, **except** run, instance and measurement repositories | `RunRepository`, `KernelRepository`, `InstanceRepository` — blinding by construction |
| `repositories` | `models`, `db`, `sqlalchemy` | `services`, `routers`, `fastapi`, `core_adapter` |
| `core_adapter` | `grainvision_core.*`, `models`, `storage` | `fastapi`, `routers`, `services` |
| `workers` | `services`, `repositories`, `core_adapter`, `db`, `storage` | `fastapi`, `routers` |

### 5.4 Minimum initial structure and evolution

Start (work group WG-1 in `004`) with `main.py`, `config.py`, `errors.py`, `db/`, `models/`, `schemas/`, `routers/v1/health.py`, `services/`, `repositories/`, `storage/`, `security/`, the layering test and CI on both engines. Add `workers/` with the job queue (WG-6) and `core_adapter/` when the first `grainvision_core` wheel is available (WG-7). Evaluation and benchmark modules arrive at Gate 3A. No empty placeholder layers.

### 5.5 Request handling flow and transaction boundaries

1. Middleware assigns a `request_id`, enforces body-size limits and the CORS allowlist.
2. A security dependency authenticates the user (session cookie) or device (headers) and checks the role.
3. The router validates the DTO and calls one service function.
4. The service opens **one** unit of work (transaction), calls repositories and the blob store, and commits once.
5. Domain errors map to the error envelope (§11).

| Operation | Transaction pattern |
|---|---|
| Upload pair | Write blobs first (idempotent by hash, outside the DB transaction), then one transaction inserting `assets` + `image_pairs`. An interrupted upload leaves only unreferenced blobs, which are harmless and can be garbage-collected. |
| Enqueue run | One transaction: insert `job_queue` or return the existing row for the same key. |
| Worker claim / heartbeat | Short transactions; inference runs **outside** any transaction. |
| Publish | One transaction, **fence first** (002 §10.3): fenced job update → insert run, instances, measurements → verify summaries → commit. |
| Edge sync | Verify all referenced blobs exist and match their hashes, then one transaction inserting the inbox row and entities; respond only after commit. |
| Reads, sweep, export | Read-only transactions; exports stream rows in pages. |

---

## 6. Authentication, Authorization and Blinding

### 6.1 Principals

| Principal | How it authenticates | Notes |
|---|---|---|
| User (browser) | `POST /v1/auth/login` → opaque token in an `HttpOnly; Secure; SameSite=Strict` cookie; token hash stored in `user_sessions` | Pending OD-02. Unsafe methods also require an allowed `Origin` header (CSRF defence). |
| User (scripts, CI) | Same session token sent as `Authorization: Bearer` | For QA tooling only |
| Device | `X-Device-ID` + `X-Device-Token` on every `/v1/edge/*` request, over TLS on untrusted networks | Token verified against non-revoked `device_credentials`; device must be `active` |

### 6.2 Role matrix (proposed)

| Capability | admin | researcher | operator | evaluator | device |
|---|---|---|---|---|---|
| Manage users, roles, devices, credentials, model artifacts | ✔ | | | | |
| Create samples, sessions, upload pairs | ✔ | ✔ | ✔ | | |
| Enqueue runs | ✔ | ✔ | ✔ | | |
| Read runs, kernels, sweep, exports, run assets | ✔ | ✔ | ✔ | **403** | |
| Benchmarks | ✔ | ✔ | ✔ | **403** | |
| Create evaluator assignments, reference kernels; import evaluation reports | ✔ | ✔ | | | |
| Blinded task, assigned assets, submissions (own assignments only) | | | | ✔ | |
| Adjudication (blinded; `evaluator_role = 'adjudicator'`) | | | | ✔ | |
| Resolve sync quarantine | ✔ | | | | |
| `/v1/edge/*` | | | | | ✔ |

Each user has exactly one role (002 `users.role`). Whether one *person* may hold both an evaluator account and a researcher account is a protocol question for the evaluator protocol owner, recorded as OD-B05.

### 6.3 Blinding rules (BE-OBJ-06, `QA-API-08`)

1. The evaluator service builds blinded payloads **only** from `reference_kernels`, `evaluator_assignments` and original RGB/NIR assets; it cannot import run or measurement repositories (§5.3).
2. Every `/v1/evaluator/*` request checks that the assignment belongs to the authenticated evaluator; anything else is `403` with a generic body and an `audit_events` row.
3. A deny-by-default route policy: every router declares its allowed roles; a test enumerates **all** registered routes and asserts that the `evaluator` role receives `403` on every route outside `/v1/evaluator/*` and `/v1/auth/*`. New routes are therefore blinded unless explicitly opened.
4. Evaluator asset URLs are assignment-scoped (`/v1/evaluator/assets/{assignment_id}/{rgb|nir}`); content hashes are not revealed to evaluators.
5. Adjudicators see the two evaluators' submissions for the kernel but no model output.

---

## 7. API Design

### 7.1 Conventions

- Base path `/v1`; JSON bodies; `snake_case` field names identical to `gv-kernel-v1.0` where they overlap.
- IDs are UUID strings. (The contracts page shows readable synthetic IDs such as `run_syn_0001`; those are fixture labels.)
- Pagination: cursor-based (`?after=<last key>&limit=<n>`, default 100, max 1000).
- Errors: one envelope (§11).
- Idempotency: `POST /v1/runs` and `POST /v1/edge/sync` require `idempotency_key`; asset uploads are idempotent by content hash.
- OpenAPI generated from the FastAPI app and committed as `openapi/v1.json` per release; frozen at Gate 0 (`GV-ARCH-03`).

### 7.2 Canonical endpoints (from the blueprint contracts page — preserved)

**`POST /v1/sessions`** — Gate 1, P0, `GV-API-01`, BE-OBJ-02
- *Purpose:* register a capture session for an existing sample.
- *Request:* `{sample_id, device_id?, capture_source, started_at, notes?}`; `cultivar_id` accepted for compatibility and must equal the sample's cultivar (PCH-03).
- *Response:* `201` `{session_id, …}`.
- *Auth:* admin, researcher, operator. (Devices create sessions through sync.)
- *Validation:* sample exists and is not archived; `device_id` required unless `capture_source = 'dataset_replay'`.
- *DB:* insert `capture_sessions`.
- *Errors:* `404` sample; `422` validation; `409` cultivar mismatch.

**`POST /v1/sessions/{session_id}/pairs`** — Gate 1, P0, `GV-API-01`, BE-OBJ-02
- *Purpose:* upload one genuine RGB + NIR original pair with telemetry.
- *Request:* `multipart/form-data`: `rgb` file, `nir` file (optional only to record a missing-NIR capture), `metadata` JSON `{frame_index, captured_at?, pairing_method, camera_telemetry?, source_manifest_sha256?}`.
- *Response:* `201` `{image_pair_id, rgb_sha256, nir_sha256, qc_status, qc_report}`; `200` with the existing pair if the same `(session_id, frame_index)` and identical hashes are re-uploaded.
- *Auth:* admin, researcher, operator.
- *Validation:* content-sniffed media type in the accepted set (OD-07), byte size ≤ `GV_MAX_UPLOAD_BYTES`, pixel dimensions ≤ `GV_MAX_IMAGE_PIXELS`, RGB and NIR dimensions consistent with OD-07 rules, client filenames ignored (path traversal impossible). Capture QC is computed by `grainvision_core` (QC is fast, so it runs inline).
- *DB:* blobs → `assets` + `image_pairs` in one transaction.
- *Errors:* `400` unreadable image; `413` too large; `415` media type; `409` frame index reused with different content; `422`.

**`POST /v1/runs`** — Gate 1, P0, `GV-API-01`/`02`, BE-OBJ-03
- *Request:* `{idempotency_key, image_pair_id, model_artifact_id, paradigm, runtime_config, calibration_profile_id?, parent_masks_source_run_id?}`.
- *Response:* `202` `{run_id, job_id, status: "queued"}`. Replay of the same key and body: `202` (or `200`) with the **same** `run_id`. Same key, different body: `409 idempotency_key_reuse` (OD-13).
- *Auth:* admin, researcher, operator.
- *Validation:* artifact exists and is not retired; `runtime_config` validated by a core-provided schema and hashed by the core (`config_sha256`); paradigm–artifact compatibility; pair exists.
- *DB:* insert `job_queue` (reserves `run_id`).
- *Idempotency:* key namespaced per principal (002 `job_queue`).

**`GET /v1/runs/{run_id}`** — Gate 1, P0, `GV-API-02`, BE-OBJ-04
- *Response:* before publication `{run_id, job_status, attempt_count, last_error_class?, last_error?}`; after publication the immutable run: provenance (contract fields 1–26), registration metrics, validity counts, `count_chalky_pct`, `mean_r_chalk`, `area_weighted_chalky_pct`, and `official_gravimetric_chalky_pct: null`.
- *Auth:* admin, researcher, operator; evaluator `403`.
- *Errors:* `404` unknown run.

**`GET /v1/runs/{run_id}/kernels`** — Gate 1, P0, `GV-API-02`
- *Response:* page of `gv-kernel-v1.0` records (serialized by `grainvision_core.contracts`), with masks inline as COCO RLE; `?include_masks=false` for list views; cursor on `kernel_index`.
- *Auth:* as above; evaluator `403`.

**`GET /v1/runs/{run_id}/sweep?min=0.40&max=0.60&step=0.01`** — Gate 1, P0, `GV-API-02`, `QA-SCI-07`
- *Behaviour:* read-only; loads `(grain_pixels, chalky_pixels)` of eligible-valid kernels and calls the core sweep function (integer threshold comparisons). Returns 21 points with `read_only: true` and `stored_operational_threshold: 0.50`.
- *Validation:* `0 ≤ min ≤ max ≤ 1`, `step` from an allowed set, at most 101 points.
- *DB:* `SELECT` only; the transaction is opened read-only.

**`GET /v1/evaluator/tasks/{pair_id}/blinded`** — Gate 3A, P1, `GV-API-03`
- *Response:* contract §4.4 shape: `assignment_id`, `evaluator_code`, `image_pair_id`, `ai_labels_hidden: true`, assignment-scoped asset refs, reference kernel outlines.
- *Auth:* evaluator with an active assignment for that pair; otherwise `403`.

**`POST /v1/evaluator/submissions`** — Gate 3A, P1, `GV-API-03`
- *Request:* `{assignment_id, reference_kernel_id, judgment, chalk_mask_rle?, grain_mask_rle?, annotation_version}`.
- *Validation:* assignment ownership; reference kernel belongs to the assignment's pair; RLE decodes to the pair's dimensions (core codec).
- *Response:* `201`; resubmitting the same `(evaluator, reference_kernel, annotation_version)` → `409` (immutable).

**`POST /v1/edge/sync`** — Gate 1, P0, `GV-API-02`, BE-OBJ-05
- *Request:* contract envelope `{event_type, idempotency_key, payload_sha256, image_pair_id?, run_id?, assets[], payload}` where `payload` carries the session/pair metadata (`capture_pair_upload`) or a run manifest plus `gv-kernel-v1.0` records (`analysis_run_upload`, Gate 4).
- *Behaviour:* see §9.
- *Responses:* `201` first commit; `200` `acknowledged_replay`; `409` `idempotency_digest_conflict` + quarantine; `401`/`403` credentials; `422` missing or mismatched assets.

**`GET /v1/benchmarks`** — Gate 3A, P1, `GV-API-03`
- *Response:* metrics from `evaluation_metrics` grouped by family, arm, paradigm, seed and stratum, keeping conditional matched-kernel metrics separate from end-to-end coverage.
- *Auth:* admin, researcher, operator; evaluator `403`.

**`GET /v1/runs/{run_id}/export?format=json|csv`** — Gate 1, P0, `GV-API-02`, `QA-API-07`
- *JSON:* one streamed document `{"manifest": {…}, "kernels": [ …gv-kernel-v1.0… ]}`.
- *CSV:* streamed CSV produced by the core serializer (null → blank, complex fields JSON-encoded); the run manifest is available from `GET /v1/runs/{run_id}/manifest` and its SHA-256 is sent in an `X-GV-Manifest-SHA256` header.
- *Auth:* as runs; evaluator `403`; `audit_events` row `export.generated`.

### 7.3 Proposed additions (not in the canonical list — need agreement before the OpenAPI freeze)

| Method & route | Purpose | Auth | Gate | Why it is needed |
|---|---|---|---|---|
| `GET /v1/health` | Liveness/readiness: DB reachable, migration head, blob store writable, core version, worker heartbeat age | none (no secrets in body) | 0 | Deployment and QA |
| `POST /v1/auth/login`, `POST /v1/auth/logout`, `GET /v1/auth/me` | User sessions | public / user | 1 | No user auth route exists in the contract |
| `POST /v1/users`, `PATCH /v1/users/{id}` | Admin-managed accounts and roles | admin | 1 | Roles must never be client-assigned (predecessor P-07) |
| `POST /v1/samples`, `GET /v1/samples`, `GET /v1/samples/{id}` | Register and browse physical samples | admin, researcher, operator | 1 | `POST /v1/sessions` needs an existing `sample_id`; frontend `GV-WEB-01` creates samples |
| `GET /v1/cultivars`, `POST /v1/cultivars` | Cultivar reference data | read: staff; write: admin, researcher | 1 | `samples.cultivar_id` |
| `GET /v1/sessions/{id}`, `GET /v1/image-pairs/{id}` | Session and pair detail (incl. QC) | staff | 1 | Inspector and run list |
| `GET /v1/runs` | Run list with filters (sample, pair, model, status) | staff; evaluator `403` | 1 | `GV-WEB-01` Run List |
| `GET /v1/runs/{run_id}/manifest` | Run manifest (provenance, denominators, exclusions, scale, checksums) | staff | 1 | CSV exports need a companion manifest |
| `GET /v1/assets/{sha256}` | Stream an original or run-derived image to staff (inspector) | staff; evaluator `403` | 1 | Inspector must load RGB, raw NIR and registered NIR |
| `GET /v1/model-artifacts`, `POST /v1/model-artifacts` | List and register frozen artifacts (manifest + uploaded weights, verified) | list: staff; register: admin | 1 | Jobs reference `model_artifact_id` |
| `POST /v1/devices`, `POST /v1/devices/{id}/credentials`, `DELETE /v1/devices/{id}/credentials/{cred_id}` | Register device (secret shown once), rotate, revoke | admin | 1 | Contract requires rotatable scoped credentials; predecessor registration was public |
| `PUT /v1/edge/assets/{sha256}` | Device uploads one blob by hash (server re-hashes; mismatch `422`) | device | 1 | The sync envelope lists asset hashes but has no byte transport |
| `GET /v1/sync/conflicts`, `POST /v1/sync/conflicts/{id}/resolve` | Review quarantined uploads | admin | 1 | Quarantine needs an operator workflow |
| `POST /v1/calibration-profiles`, `GET /v1/calibration-profiles` | Store calibration computed by the core | write: admin, researcher, device (via sync); read: staff | 1 (nullable use) / 2+ | Runs reference calibration |
| `POST /v1/edge/runs`, `GET /v1/edge/runs/{run_id}` | Device requests host inference for its own synced pair (Hybrid Bridge) and reads back the result to display `inference_location` provenance on the kiosk; device may only read runs of pairs it uploaded | device | 2 | Gate 2 requires the legacy Pi to display host-computed results with provenance |
| `GET /v1/evaluator/assets/{assignment_id}/{rgb\|nir}` | Assignment-scoped image | evaluator | 3A | Named in contracts §4.4 and `QA-API-08` but not in the endpoint table |
| `POST /v1/evaluator/assignments`, `POST /v1/reference-kernels` | Create assignments and reference footprints | admin, researcher | 3A | PCH-05 |
| `GET /v1/evaluator/adjudication/{reference_kernel_id}`, `POST /v1/adjudications` | Blinded adjudication | evaluator (adjudicator) | 3A | PCH-04 |
| `GET /v1/evaluator-agreement?protocol_version=…` | Pre-adjudication Cohen's kappa (computed by a core function) | admin, researcher | 3A | BE-OBJ-06 "kappa service" |
| `POST /v1/evaluation-reports` | Import an `ai-model` evaluation report and its metrics | admin, researcher | 3A | Source data for `/v1/benchmarks` |
| `POST /v1/instance-reference-matches:import` | Persist matching results computed by the core | admin, researcher | 3A | `instance_reference_matches` |

**Mode A replay through `api-server`.** The frontend guide mentions "upload or Mode A replay". In `api-server`, replay is treated as an ordinary upload of stored genuine pairs with `capture_source = 'dataset_replay'`, `pairing_method` and a `source_manifest_sha256`. The server never browses its own filesystem on request (path-traversal risk). A server-side bulk import CLI (`scripts/`) may exist for administrators. Recorded as OD-B03.

### 7.4 Illustrative examples (synthetic)

```http
POST /v1/runs HTTP/1.1
Content-Type: application/json
Cookie: gv_session=<opaque-token-placeholder>

{
  "idempotency_key": "runreq_syn_0001",
  "image_pair_id": "6f1c2a9e-0000-4000-8000-000000000004",
  "model_artifact_id": "0b7d3c11-0000-4000-8000-0000000000d1",
  "paradigm": "paradigm_1_end_to_end",
  "runtime_config": {"backend": "onnxruntime", "precision": "fp32", "input_size": 640}
}
```

```json
{
  "run_id": "9a4e8f20-0000-4000-8000-000000000001",
  "job_id": "1d2c3b4a-0000-4000-8000-000000000011",
  "status": "queued"
}
```

```json
{
  "error": "idempotency_key_reuse",
  "message": "This idempotency_key was already used with a different request body.",
  "request_id": "req_syn_77",
  "details": {"idempotency_key": "runreq_syn_0001"}
}
```

---

## 8. AI Core Integration and Durable Job Architecture

### 8.1 Interface the backend needs from `grainvision_core` (handoff H-AI-01)

The exact function names belong to `ai-model`. The backend needs these capabilities, all pure Python with no I/O beyond the bytes passed in:

| Capability | Used by | Notes |
|---|---|---|
| Load an exported model from bytes/path + manifest, verifying SHA-256 | worker | Returns an immutable predictor object owned by one process |
| Analyse one pair: QC, registration, inference, Paradigm 1 or 2, kernel measurements, run summaries, derived artifacts (registered NIR bytes, transform bytes) | worker | Returns a validated result object (Pydantic) |
| Capture QC on raw bytes | upload service | Fast; runs inline |
| `config_sha256` of a canonical runtime config | runs service | Same hash everywhere |
| Validate and serialize `gv-kernel-v1.0` JSON/CSV; RLE encode/decode | exports, sync, evaluator submissions | |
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
    running --> queued: transient error, back-off (attempts remain)
    running --> failed: permanent error (missing or mismatched artifact, invalid input)
    running --> failed: attempts exhausted
    queued --> cancelled: admin cancels before claim
    succeeded --> [*]
    failed --> [*]
    cancelled --> [*]
```

**Text equivalent.** A job starts `queued`. A claim moves it to `running` with a new lease and a higher generation. While running, the worker renews the lease periodically; renewal only succeeds if the lease is still live and unchanged. A successful fenced publish moves it to `succeeded` and creates exactly one run. If the lease expires, the sweeper returns it to `queued` for another attempt with the same `run_id`. Transient errors (for example a database timeout) also return it to `queued` after a back-off. Permanent errors (missing or checksum-mismatched model file, undecodable image) and exhausted attempts end in `failed`, with no run. Scientific invalidity (failed ECC, ambiguous chalk) is **not** a job failure: the run is published with invalid kernels and explicit reasons.

### 8.3 Claim, heartbeat, publish (illustrative, unexecuted)

```sql
-- CLAIM (PostgreSQL form; SQLite uses the same UPDATE without FOR UPDATE SKIP LOCKED,
-- inside BEGIN IMMEDIATE, which already serializes writers)
UPDATE job_queue
   SET status = 'running', worker_lease_id = :lease, lease_generation = lease_generation + 1,
       attempt_count = attempt_count + 1, lease_expires_at = db_now() + :ttl, updated_at = db_now()
 WHERE id = (SELECT id FROM job_queue
              WHERE status = 'queued' AND next_attempt_at <= db_now()
              ORDER BY next_attempt_at, created_at
              LIMIT 1 FOR UPDATE SKIP LOCKED)
RETURNING id, run_id, lease_generation;

-- HEARTBEAT (fenced)
UPDATE job_queue SET lease_expires_at = db_now() + :ttl, updated_at = db_now()
 WHERE id = :job AND status = 'running' AND worker_lease_id = :lease
   AND lease_generation = :gen AND lease_expires_at > db_now();     -- 0 rows => stop work

-- SWEEPER (expired leases)
UPDATE job_queue
   SET status = CASE WHEN attempt_count >= max_attempts THEN 'failed' ELSE 'queued' END,
       worker_lease_id = NULL, lease_expires_at = NULL,
       finished_at = CASE WHEN attempt_count >= max_attempts THEN db_now() END,
       last_error = 'lease_expired', last_error_class = 'transient', updated_at = db_now()
 WHERE status = 'running' AND lease_expires_at <= db_now();

-- PUBLISH: see 002 §10.3 (fence first, then inserts, then commit)
```

`db_now()` is `clock_timestamp()` on PostgreSQL and a millisecond-precision `strftime` on SQLite (002 §10.3). `job_attempts` rows are inserted at claim and closed at the end of each attempt.

### 8.4 Worker loop

1. On start: verify configuration, database head revision, blob store, core version; run the sweeper once (restart recovery).
2. Loop: sweep expired leases; claim one job; if none, sleep `GV_POLL_SECONDS`.
3. Load inputs: pair bytes from the blob store (re-verify hashes), calibration, model artifact. If the model file is missing or its SHA-256 differs from `model_artifacts.sha256` (and `secondary_sha256` for Model C): **permanent failure**, no fallback (`QA-API-01`).
4. Start a heartbeat thread with its own database connection, renewing every `GV_LEASE_TTL_SECONDS / 3`. If any renewal returns 0 rows, the worker marks the attempt lost and will not publish.
5. Run the core pipeline (no database transaction open).
6. Store derived artifacts (registered NIR, transform, manifest) in the blob store.
7. Fenced publish transaction. If the fence fails, discard (derived blobs remain unreferenced and harmless).
8. Close the attempt row; loop.

**Model loading:** one cached predictor per artifact SHA-256 inside the single worker process; never shared with the web process; never used from more than one thread. **Resource use:** one ONNX session in memory at a time by default (`GV_MAX_CACHED_MODELS = 1`) so the worker fits a Pi-class host in Gate 2 bridge scenarios on modest hardware.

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
    W->>DB: BEGIN, then fenced UPDATE job_queue RETURNING run_id
    alt fence holds
        W->>DB: INSERT analysis_runs, predicted_instances, kernel_measurements
        W->>DB: verify summaries against kernel rows, then COMMIT
    else lease lost
        W->>DB: ROLLBACK (no partial run)
    end
```

**Text equivalent.** The worker claims a job, reads and re-verifies the originals and model file, calls the core, saves derived files by hash, then opens one transaction whose first statement re-checks its lease. Only if the lease still holds does it insert the run, its instances and kernel measurements, verify that run summaries match the kernel rows (and database `CHECK`s accept every row), and commit. Otherwise it rolls back and nothing is published.

---

## 9. Edge and Offline Integration

### 9.1 Modes

| Mode | Who runs inference | `inference_location` | Server role |
|---|---|---|---|
| Dataset replay via dashboard/API (Gate 1) | Central worker | `host_api` | Full |
| Legacy Pi Hybrid Bridge (Gate 2 default) | Central (host) worker | `hybrid_host_api` | Receives synced captures, runs inference |
| Legacy Pi direct (Gate 2, opt-in after `QA-HW-02`) | Pi | `local_edge_legacy_pi` (vocabulary to confirm, OD-14) | Imports runs |
| Pi 5 local (Gate 4) | Pi 5 | `local_edge_pi5` | Imports runs; local operation never depends on the server |

### 9.2 Sync protocol

1. **Registration:** an admin registers the device and receives a one-time secret, installed on the device out of band.
2. **Assets first:** for each blob in a pending outbox item, the device calls `PUT /v1/edge/assets/{sha256}`. The server re-hashes the bytes; a mismatch is `422`. An existing hash is `200` without rewriting.
3. **Event:** the device sends `POST /v1/edge/sync` with the envelope and its own `idempotency_key` (stable across retries) and `payload_sha256` (hash of the canonical payload).
4. **Server decision:**
   - authenticate the device; reject unknown, retired or revoked (`401`/`403`);
   - look up `(device_id, idempotency_key)` in `sync_inbox`:
     - found with same digest → `200 acknowledged_replay`, no writes;
     - found with different digest → insert `sync_conflicts`, store the payload as a `sync_payload` asset, `409`;
     - not found → verify every referenced asset exists and is the declared `kind`; validate the payload with core contracts; in one transaction insert the session (if new), pair or imported run, and the inbox row; commit; respond `201` with `durable_commit_verified: true` and `assets_checksum_verified: true`.
5. **Device side:** marks the outbox row acknowledged only on `200`/`201`; keeps retrying on network errors and `5xx`; surfaces `409` to the operator.

```mermaid
sequenceDiagram
    participant E as edge-client (outbox)
    participant API as api-server
    participant BS as Blob store
    participant DB as Database
    loop each referenced asset
        E->>API: PUT /v1/edge/assets/{sha256} (device headers)
        API->>BS: store if absent, re-hash
        API-->>E: 200 or 201 (422 on hash mismatch)
    end
    E->>API: POST /v1/edge/sync (idempotency_key, payload_sha256)
    API->>DB: lookup (device_id, idempotency_key)
    alt same key, same digest
        API-->>E: 200 acknowledged_replay
    else same key, different digest
        API->>DB: INSERT sync_conflicts (quarantine)
        API-->>E: 409 idempotency_digest_conflict
    else new key
        API->>DB: BEGIN, INSERT session and pair or imported run and sync_inbox, COMMIT
        API-->>E: 201 committed (durable_commit_verified)
    end
    Note over E: Outbox row marked acknowledged only after 200 or 201
```

**Text equivalent.** The device uploads each file by fingerprint (safe to repeat), then sends one sync event. The server answers from its receipt log: identical repeats are acknowledged without changes; a different payload under a used key is quarantined with `409`; a new event is validated and committed in one transaction before the server replies. The device only forgets an item after a success reply.

### 9.2a Hybrid Bridge inference (Gate 2)

After a capture is synced, the device calls `POST /v1/edge/runs` with its own idempotency key, the `image_pair_id` and the model artifact named in its configuration. The server enqueues a normal job with `requested_by_device_id` set and `inference_location = 'hybrid_host_api'` stored on the job, so the published run carries the correct provenance regardless of which worker executed it. The device polls `GET /v1/edge/runs/{run_id}` (scoped to pairs it uploaded) and shows the result with its provenance badge. While disconnected it shows "Queued Offline" and never claims local inference (ADR-6).

### 9.3 Consistency guarantees

- **At-least-once delivery, exactly-once effect** per `(device_id, idempotency_key)`.
- **No acknowledgement before durability:** the database commit and blob fsync complete before the response.
- **Capture before run:** captures sync independently; runs (Gate 4) reference already-synced pairs, otherwise `422 missing_dependency` and the device retries later.
- **Conflicting or incomplete records** are never merged automatically; they are quarantined or rejected.
- **Ownership:** the device owns its outbox and retry policy; the server owns acceptance, receipts and quarantine.
- **Provenance:** acquisition device and execution location are recorded separately on the session and the run.

---

## 10. Security, Privacy and Research Integrity

| Area | Measure |
|---|---|
| User authentication | Local accounts (pending OD-02); Argon2id; login rate limiting per username and IP (in-process counter is enough for one instance); generic failure messages; `audit_events` for failures |
| Sessions | Opaque random token in `HttpOnly; Secure; SameSite=Strict` cookie; SHA-256 stored; expiry and revocation; `Origin` check on unsafe methods |
| Authorization | Role dependency on every route; deny-by-default route inventory test; evaluator isolation (§6.3) |
| Device authentication | Header pair over TLS on untrusted networks; HMAC-SHA256 with server pepper; rotation and revocation; admin-only registration |
| Database access | Only the API host reaches the database; PostgreSQL application role without DDL and without `UPDATE/DELETE` on append-only tables; migration role used only by Alembic |
| Secrets | Environment variables or a mounted secrets file; `.env.example` lists names only; nothing secret in Git, logs, OpenAPI examples or frontend bundles; Supabase service-role keys (if ever used) never leave the server |
| Uploads | Size limit enforced while streaming; content sniffing (magic bytes) and decode check; maximum pixel count (decompression-bomb guard); client filenames ignored; storage path derived from hash only |
| Asset access | Through authorized API routes only; no public bucket; evaluator assets only via assignment-scoped routes |
| CORS | Explicit allowlist from configuration; no wildcard with credentials. Preferred deployment serves dashboard and API from one origin (reverse proxy), making CORS unnecessary in production |
| Logging | Structured JSON logs with `request_id`; never log tokens, secrets, raw images or full request bodies |
| Research integrity | Append-only evidence tables; no update code paths for runs or submissions; `ai_labels_hidden` recorded; exports carry manifests and checksums |
| Data retention and backup | Nightly database dump + blob store copy; restore verified by re-hashing; retention and rights-withdrawal purge procedure pending OD-10 |
| Compliance | No compliance certification is claimed. |

---

## 11. Error Handling

Envelope (aligned with the contracts page's `409` example):

```json
{"error": "<machine_code>", "message": "<safe human text>", "request_id": "<id>", "details": {}}
```

| HTTP | Typical codes |
|---|---|
| `400` | `unreadable_image`, `invalid_rle` |
| `401` | `not_authenticated`, `invalid_device_credentials` |
| `403` | `forbidden` (no detail about what exists) |
| `404` | `not_found` |
| `409` | `idempotency_key_reuse`, `idempotency_digest_conflict`, `immutable_record`, `cultivar_mismatch` |
| `413` / `415` | `payload_too_large`, `unsupported_media_type` |
| `422` | Pydantic validation; `asset_hash_mismatch`; `missing_dependency` |
| `503` | `database_unavailable`, `blob_store_unavailable` |

Job failures are reported in `GET /v1/runs/{run_id}` (`job_status = "failed"`, `last_error_class`, sanitized `last_error`), not as HTTP errors. Error messages never include file-system paths, SQL or secrets.

---

## 12. Configuration

| Variable | Purpose |
|---|---|
| `GV_ENV` | `dev`, `test`, `prod` (prod forbids debug, insecure cookies, wildcard CORS) |
| `GV_DATABASE_URL` | `postgresql+psycopg://…` or `sqlite:///…` |
| `GV_BLOB_ROOT` | Content-addressed store root |
| `GV_DEVICE_SECRET_PEPPER` | HMAC key for device secrets (secret) |
| `GV_SESSION_TTL_SECONDS`, `GV_COOKIE_SECURE` | Session behaviour |
| `GV_CORS_ALLOWED_ORIGINS` | Explicit list |
| `GV_MAX_UPLOAD_BYTES`, `GV_MAX_IMAGE_PIXELS`, `GV_ACCEPTED_MEDIA_TYPES` | Upload limits (OD-07) |
| `GV_LEASE_TTL_SECONDS`, `GV_HEARTBEAT_SECONDS`, `GV_POLL_SECONDS`, `GV_MAX_ATTEMPTS` | Worker |
| `GV_EXECUTION_HARDWARE_PROFILE` | Execution hardware profile written to runs by this worker. `inference_location` is **not** a worker setting: it is fixed on the job at enqueue time (`hybrid_host_api` when a device requested inference on its own synced capture, `host_api` otherwise). |
| `GV_LOG_LEVEL` | Logging |

Settings are validated at start-up; the process refuses to start on invalid or unsafe production values.

---

## 13. Testing Strategy

| Suite | What it proves | QA IDs |
|---|---|---|
| Migrations (both engines) | `upgrade head` / `downgrade base` on empty DBs; ORM metadata matches migrated schema; append-only triggers fire | Gate 0 checklist |
| Scientific constraint tests | Golden fixtures (`0%`, exact `50%`, `100%`, multi-spot, invalid) publish; contradictory rows are rejected by `CHECK`s | `QA-SCI-01`–`06` (persistence side) |
| Lease and recovery (both engines) | Expiry-before-reclaim, late-publish-after-reclaim, concurrent claims, restart mid-run, missing artifact | `QA-API-01`–`03`, `QA-INT-01` |
| Contract and export | JSON null vs CSV blank, RLE round-trip, exports equal API responses, manifest checksums | `QA-API-07`, `QA-SCI-07` |
| Sync | Replay `200`, conflict `409` + quarantine, capture-before-run, asset hash mismatch | `QA-API-04`, `QA-API-05` (server side) |
| Security | Missing/invalid/spoofed device credentials, revoked secret, oversize/invalid media, traversal filenames, role escalation attempts, CORS | `QA-API-06` |
| Blinding route matrix | Every route vs `evaluator` role; cross-assignment reads, assets and writes | `QA-API-08` |
| Layering | Import rules of §5.3 | BE-OBJ-01 |

Every database test is parametrized over SQLite WAL and PostgreSQL (PostgreSQL as a CI service container). Tests that need real inference are marked and run only where the real core wheel and a compatible artifact are available; they are never replaced by the fake in Gate 1 evidence (`QA-INT-01`).

---

## 14. Architecture Diagrams

### 14.1 Overall system (planned)

```mermaid
flowchart LR
    subgraph EDGE["edge-client (planned)"]
        HAL["Capture HAL\nModes A/B/C"] --> EQC["Capture QC\n(grainvision_core)"] --> ELOC["Local SQLite WAL\n+ blob store + outbox"]
    end
    subgraph API["api-server (planned)"]
        WEB["FastAPI /v1\nweb process"]
        WRK["Inference worker\nprocess"]
        DB[("PostgreSQL or\nSQLite WAL")]
        BS[("SHA-256\nblob store")]
        WEB <--> DB
        WEB <--> BS
        WRK <--> DB
        WRK <--> BS
    end
    CORE["grainvision_core[runtime]\n(pinned wheel from ai-model)"]
    UI["web-dashboard\n(generated OpenAPI client)"]
    ELOC -- "device-authenticated sync" --> WEB
    UI -- "user session" --> WEB
    WRK -- "calls" --> CORE
    WEB -- "contracts, QC, sweep, serializers" --> CORE
```

**Text equivalent.** The edge device captures and checks images, keeps them locally and syncs them to the API using its device credentials. The dashboard talks to the API with a user session. The API web process and the worker share the database and the blob store. Both call the pinned `grainvision_core` package: the worker for inference, the web process for contracts, QC, sweeps and serialization.

### 14.2 Backend internal modules (planned)

```mermaid
flowchart TB
    R["routers/v1"] --> S["services"]
    R --> SEC["security"]
    S --> REPO["repositories"]
    S --> ST["storage"]
    S --> CA["core_adapter"]
    W["workers"] --> S
    W --> REPO
    W --> CA
    REPO --> M["models + db"]
    CA --> CORE["grainvision_core"]
```

**Text equivalent.** Routers call services and security only. Services own transactions and call repositories, storage and the core adapter. Workers reuse services, repositories and the core adapter. Repositories use the ORM models and database helpers. Only the core adapter calls `grainvision_core`'s runtime.

### 14.3 Sample creation and image acquisition (planned)

```mermaid
sequenceDiagram
    actor O as Operator
    participant UI as web-dashboard
    participant API as api-server
    participant BS as Blob store
    participant DB as Database
    O->>UI: create sample (code, cultivar)
    UI->>API: POST /v1/samples
    API->>DB: INSERT samples
    UI->>API: POST /v1/sessions (sample_id, capture_source)
    API->>DB: INSERT capture_sessions
    O->>UI: choose RGB and NIR files
    UI->>API: POST /v1/sessions/{id}/pairs (multipart)
    API->>API: size, media type, dimensions, Capture QC (core)
    API->>BS: put RGB, put NIR (by SHA-256)
    API->>DB: INSERT assets, image_pairs
    API-->>UI: 201 image_pair_id, qc_status
```

**Text equivalent.** The operator registers the physical sample, opens a session and uploads the two original files. The API validates them, runs Capture QC through the core, stores them by fingerprint and records the pair.

### 14.4 Frontend result retrieval (planned)

```mermaid
sequenceDiagram
    participant UI as web-dashboard
    participant API as api-server
    participant DB as Database
    UI->>API: POST /v1/runs (idempotency_key)
    API-->>UI: 202 run_id
    loop until published or failed
        UI->>API: GET /v1/runs/{run_id}
        API-->>UI: job_status (queued, running) or the published run
    end
    UI->>API: GET /v1/runs/{run_id}/kernels
    UI->>API: GET /v1/assets/{rgb_sha256}, {registered_nir_sha256}
    UI->>API: GET /v1/runs/{run_id}/sweep?min=0.40&max=0.60&step=0.01
    API->>DB: SELECT only (read-only transaction)
    UI->>API: GET /v1/runs/{run_id}/export?format=csv
```

**Text equivalent.** The dashboard queues a run, polls its status, then loads kernels with masks, the images for the inspector, the read-only sweep and finally an export. None of these calls changes stored results.

### 14.5 Blinded human evaluation (planned, Gate 3A)

```mermaid
sequenceDiagram
    actor R as Researcher
    actor E as Evaluator
    participant API as api-server
    participant DB as Database
    R->>API: POST /v1/reference-kernels, POST /v1/evaluator/assignments
    API->>DB: INSERT reference_kernels, evaluator_assignments
    E->>API: GET /v1/evaluator/tasks/{pair_id}/blinded
    API->>DB: check assignment belongs to evaluator
    API-->>E: outlines only, ai_labels_hidden = true
    E->>API: GET /v1/runs/{run_id}
    API-->>E: 403 Forbidden (audited)
    E->>API: POST /v1/evaluator/submissions
    API->>DB: INSERT evaluator_submissions (immutable)
    R->>API: GET /v1/evaluator-agreement
    API-->>R: Cohen's kappa (computed by core)
```

**Text equivalent.** A researcher defines reference kernels and assigns pairs. An evaluator sees only outlines for their own assignments; any attempt to read predictions is refused and audited. Submissions are stored immutably, and agreement is computed before adjudication.

Job lifecycle with error recovery is shown in §8.2 and §8.5; edge synchronization in §9.2.

---

## 15. End-to-End Walkthrough (all four developers)

1. **AI Engineer** releases `grainvision_core` v0.1 and a frozen ONNX artifact with its manifest. **Backend Developer** pins the wheel by hash; an admin registers the artifact (`POST /v1/model-artifacts`), which stores the weights by SHA-256.
2. **Frontend Developer**'s dashboard creates sample `SMP-001` and session, then uploads a genuine RGB + NIR pair. The API stores both files by fingerprint and returns Capture QC.
3. The dashboard requests analysis with an idempotency key and receives `202` with a `run_id`.
4. The worker claims the job, verifies the files, calls the core and publishes one immutable run with kernels, masks and summaries. If the server restarts mid-run, the sweeper hands the job to the restarted worker with the same `run_id`.
5. The dashboard draws masks over the RGB and registered NIR images, shows each kernel's ratio, validity and the exact 0.50 label, offers the read-only 0.40–0.60 sweep, and downloads JSON/CSV exports that match the API.
6. **Shared Edge** (Gate 2): the legacy Pi captures offline, queues, then syncs; the server runs inference and labels the run `hybrid_host_api`.
7. **QA Tester** runs the dual-engine lease, recovery, sync, security, export and (Gate 3A) blinding suites, and records evidence against exact commits.

---

## 16. Trade-offs

| Choice | Benefit | Cost |
|---|---|---|
| Modular monolith + one worker | Simple deploy and debugging | One job at a time |
| Database as queue | No broker; durable | Polling; careful lease SQL |
| Sync SQLAlchemy | Simpler code, one driver per engine | Thread-pool concurrency only |
| Local accounts | Offline; no vendor | Team owns password reset |
| Inline masks | Atomic publish | Larger database |
| Strict dual-engine portability | Edge and central share behaviour and tests | Avoids PostgreSQL-only features (RLS, enums, arrays) |

---

## 17. Open Decisions (backend)

| ID | Decision | Owner |
|---|---|---|
| OD-01–OD-14 | Database decisions (see `002` §18) | as listed there |
| OD-B01 | Accept the proposed endpoint additions (§7.3) before the OpenAPI freeze | Backend + Frontend + Shared Edge |
| OD-B02 | Interface of `grainvision_core` needed by the backend (§8.1), incl. kappa and sweep living in the core | AI Engineer (L1) + Backend |
| OD-B03 | Meaning of "Mode A replay" for `api-server` (upload of stored pairs vs server-side import CLI) | Backend + Frontend + L1 |
| OD-B04 | Accepted original image formats and limits (= OD-07) | L1/L2 + Shared Edge |
| OD-B05 | May one person hold both evaluator and researcher accounts? | Evaluator protocol owner + Research Adviser |
| OD-B06 | Proposed worker parameters (lease TTL, attempts, back-off) | Backend (measure first) |
| OD-B07 | Deployment topology for Gate 1 demo (single host with Docker Compose vs bare processes) | Backend + Project Owner |

## 18. MVP Boundaries

**In the Gate 1 MVP:** health; auth and admin user management; samples, cultivars, sessions, pairs, assets; model artifact registration; runs (enqueue, status, list, detail, kernels, sweep, export, manifest); device registration and credentials; edge assets and sync with quarantine; durable worker; dual-engine tests.

**Gate 2:** no new server features beyond configuration (`hybrid_host_api`) and any vocabulary additions.

**Gate 3A:** evaluator assignments, reference kernels, blinded tasks and assets, submissions, adjudication, agreement, matches import, evaluation reports and `/v1/benchmarks`.

**Gate 4:** imported edge runs (`analysis_run_upload`).

**Not planned:** server-to-device commands, real-time push, multi-worker scaling, sorting or ejection control, gravimetric computation, Electron.
