# System Architecture

> **Status: MIXED — Full architecture PROPOSED (not approved for implementation).** Platform directions `PD-01` (PostgreSQL central + SQLite edge) and `PD-06` (`grainvision_core` ownership, ADR-2/ADR-3 context) are human-approved in [`011`](../plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`), and the WG-1 local scaffold (`§3` stack, `§4`/`§4.1` boundaries) is independently verified (`019`) and owner-approved (`020`) at `api-server` `d0db14d` (PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), manual merge pending). All downstream architecture, worker/queue, Auth/Storage, edge-sync, and integration designs remain **PROPOSED** (see [`../APPROVALS.md`](../APPROVALS.md)).
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/003`](../plans/003-backend-architecture-plan.md) (revision 3, `8a012f2`) §1–§4, §14.1, §15, §16, §18; [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03). Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

What `api-server` is, what it owns, and how it fits with the dashboard, the AI core and the edge client.

## 1. Plain-English Summary

`api-server` is one Python web application plus one background worker process, both talking to the same database.

- The **web application** (FastAPI) answers HTTP requests: it stores samples and image pairs, accepts analysis requests, returns results, streams exports, accepts edge-device uploads and serves the blinded evaluator workspace.
- The **worker** picks one queued analysis job at a time, runs the shared `grainvision_core` package on the image pair, and publishes the result as an immutable run. If the worker crashes, another worker (or the same one after restart) safely takes the job over without creating duplicates.
- **No Redis, Celery, Kubernetes or message broker.** The database *is* the queue (ADR-2). This keeps the system runnable on a laptop, a lab workstation or a single Raspberry Pi.
- The backend **never calculates chalkiness itself.** It calls `grainvision_core`, stores what it returns, and checks it for consistency.

This is a **modular monolith**: one deployable codebase organized into clear layers, with a second entry point for the worker. A team of four with one backend developer cannot justify microservices.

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
| Human-token verification | `PyJWT[crypto]` (JWKS, ES256/RS256) | **NEW** (SB-02, SB-08 approved); `argon2-cffi` dropped |
| Supabase REST calls (Auth admin, Storage) | `httpx` behind `app/integrations/` | **NEW** (SB-02, SB-03 approved); the `supabase` Python client is not required |
| Multipart uploads | `python-multipart` | **NEW** (FastAPI requirement for file uploads) |
| Tests | `pytest`, `httpx` | Approved |
| Lint / layering | Ruff incl. `TID251` banned-API rules + a layering test | Approved |
| Packaging | Slim Python 3.12 image, no PyTorch | Approved |
| Dependency locking | Hash-pinned requirements (`pip install --require-hashes`) | Needed to pin the core wheel by SHA-256; lock tool choice left to the Backend Developer |

**Deliberately excluded:** Redis, Celery, RQ, Kafka, Kubernetes, PostgREST/Data API access, Supabase database client libraries, an async ORM layer, GraphQL, a separate auth server, Electron.

### 3.1 Key technology decisions

| Decision | Choice | Why | Trade-off |
|---|---|---|---|
| Sync vs async database access | **Synchronous SQLAlchemy** in plain `def` FastAPI endpoints (run in FastAPI's thread pool) | Simpler for an undergraduate team; identical code on SQLite and PostgreSQL; avoids two driver stacks (`aiosqlite`, `asyncpg`); request volume is small | Lower theoretical concurrency, irrelevant at GrainVision scale |
| Queue | Database table `job_queue` with leases | Approved ADR-2; survives restarts; no extra service | Polling latency (seconds), acceptable |
| Worker topology | **One** worker process per deployment, separate from the web process | Avoids sharing a mutable predictor across threads (predecessor P-09); bounded memory on a Pi-class host | Throughput limited to one job at a time; revisit per ADR-2 trigger |
| File storage | Content-addressed store behind a `BlobStore` interface: **private Supabase Storage bucket** centrally (SB-03, approved), local filesystem on edge, tests and offline stations | Shared and durable centrally; offline elsewhere; hashes verifiable everywhere | Supabase database backups exclude Storage, so our own backup copies the bucket; Free-plan limits (SB-05) |
| User auth | **Supabase Auth** issues tokens; FastAPI verifies them against the project JWKS and takes the role from GrainVision's `users` table (SB-02, approved) | No password storage in GrainVision; roles stay application-owned | Tokens live until expiry, so the per-request `is_active` check is the real revocation; offline lab login is SB-06 (pending) |
| Device auth | `X-Device-ID` + `X-Device-Token` checked against `device_credentials` | Approved contract | Secrets must be provisioned once per device |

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
| No direct database access by clients | Supabase Data API disabled, `anon`/`authenticated` grants revoked, RLS on with no policies, private bucket without policies (SB-04, approved); no database or secret credentials in frontend or edge builds |
| Contract alignment | OpenAPI generated from code and committed per release; `web-dashboard` regenerates its client from the frozen file; contract tests run `gv-kernel-v1.0` golden fixtures through the real export path |
| Core version pinning | `requirements.lock` pins `grainvision_core` by version and SHA-256; `/v1/health` reports the loaded version; every run records it |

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
    UI -- "Supabase bearer token" --> WEB
    WRK -- "calls" --> CORE
    WEB -- "contracts, QC, sweep, serializers" --> CORE
```

**Text equivalent.** The edge device captures and checks images, keeps them locally and syncs them to the API using its device credentials. The dashboard logs in with Supabase Auth and calls the API with the resulting bearer token. The API web process and the worker share the database and the blob store. Both call the pinned `grainvision_core` package: the worker for inference, the web process for contracts, QC, sweeps and serialization.

## 15. End-to-End Walkthrough (all four developers)

1. **AI Engineer** releases `grainvision_core` v0.1 and a frozen ONNX artifact with its manifest. **Backend Developer** pins the wheel by hash; an admin registers the artifact (`POST /v1/model-artifacts`), which stores the weights by SHA-256.
2. **Frontend Developer**'s dashboard creates sample `SMP-001` and session, then uploads a genuine RGB + NIR pair. The API stores both files by fingerprint and returns Capture QC.
3. The dashboard requests analysis with an idempotency key and receives `202` with a `run_id`.
4. The worker claims the job, verifies the files, calls the core and publishes one immutable run with kernels, masks and summaries. If the server restarts mid-run, the sweeper hands the job to the restarted worker with the same `run_id`.
5. The dashboard draws masks over the RGB and registered NIR images, shows each kernel's ratio, validity and the exact 0.50 label, offers the read-only 0.40–0.60 sweep, and downloads JSON/CSV exports that match the API.
6. **Shared Edge** (Gate 2): the legacy Pi captures offline, queues, then syncs; the server runs inference and labels the run `hybrid_host_api`.
7. **QA Tester** runs the dual-engine lease, recovery, sync, security, export and (Gate 3A) blinding suites, and records evidence against exact commits.

## 16. Trade-offs

| Choice | Benefit | Cost |
|---|---|---|
| Modular monolith + one worker | Simple deploy and debugging | One job at a time |
| Database as queue | No broker; durable | Polling; careful lease SQL |
| Sync SQLAlchemy | Simpler code, one driver per engine | Thread-pool concurrency only |
| Supabase Auth (approved) | No password code; managed login | Cloud needed to log in; offline lab login pending (SB-06) |
| Inline masks | Atomic publish | Larger database |
| Strict dual-engine portability | Edge and central share behaviour and tests | Avoids PostgreSQL-only features in the data model (enums, arrays); RLS and grants are added on PostgreSQL only as extra locks (SB-04) |

## 18. MVP Boundaries

**In the Gate 1 MVP (proposed):** health; Supabase-token verification and admin user management; samples, cultivars, sessions (staff and device), pairs, assets; model artifact registration; runs (enqueue, status, list, detail, kernels and summary projection, sweep, sealed export, manifest); device registration, server-side credential provisioning and revocation; edge sample pull, assets and `capture_pair_upload` sync with quarantine; durable worker; dual-engine tests. The full canonical OpenAPI is frozen, with later-gate routes returning `501`.

**Gate 2:** no new server features beyond configuration (`hybrid_host_api`) and any vocabulary additions.

**Gate 3A:** evaluator assignments, reference kernels, blinded tasks and assets, submissions, adjudication, agreement, matches import, evaluation reports and `/v1/benchmarks`.

**Gate 4:** imported edge runs (`analysis_run_upload`).

**Not planned:** server-to-device commands, real-time push, multi-worker scaling, sorting or ejection control, gravimetric computation, Electron.
