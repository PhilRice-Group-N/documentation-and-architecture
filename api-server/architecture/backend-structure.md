# Backend Structure and Request Flow

> **Status: MIXED — Full specification PROPOSED (not approved for implementation).** Only the WG-1 local scaffold subset of §§5.1–5.4 (minimal `app/{config,errors,main,db,routers/v1,schemas,services}` skeleton and static import boundaries) is authorized (`011` `APP-01`), independently verified (`019`), and owner-approved (`020`) at `api-server` `d0db14d` (PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), merged to `main` at `a79432e`). Later packages (`repositories`, `models`, `storage`, `core_adapter`, `security`, `workers`, `integrations`), the storage interface (`020` #2), and the `db_now_ms()` lease clock helper (`020` #3) remain **PROPOSED** and explicitly deferred (see [`../APPROVALS.md`](../APPROVALS.md)).
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); owner decisions recorded in [`026`](../plans/026-m1-owner-decision-record.md) (Package L); not implementation-authorized.
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/003`](../plans/003-backend-architecture-plan.md) (revision 3, `8a012f2`) §5, §14.2. Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

How the Python project is laid out, which module may import which, and where each transaction begins and ends.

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
│   ├── db/                     # engine, session factory, unit of work, SQLite pragmas, db_now_ms()
│   ├── models/                 # SQLAlchemy ORM classes, one file per domain
│   ├── schemas/                # Pydantic HTTP request/response DTOs (source of OpenAPI)
│   ├── routers/v1/             # thin HTTP handlers grouped by resource
│   ├── security/               # JWT verification, device-token checks, role dependencies
│   ├── services/               # use cases and transaction boundaries
│   ├── repositories/           # SQLAlchemy queries; no commits
│   ├── storage/                # BlobStore interface, local filesystem store, media sniffing
│   ├── integrations/           # supabase_auth.py (JWKS + Auth admin), supabase_storage.py (bucket client)
│   ├── core_adapter/           # the ONLY place that calls grainvision_core runtime/pipeline
│   └── workers/                # inference worker loop, lease heartbeat, sweeper, publisher
├── tests/
│   ├── conftest.py             # parametrizes every DB test over sqlite + postgres
│   ├── fakes/                  # test-only fake core (never importable from app/)
│   ├── unit/  contract/  recovery/  security/  blinding/  migrations/
│   └── test_layering.py
├── scripts/                    # bootstrap_admin, provision_device, register_model_artifact, load_synthetic_fixtures
├── .env.example                # names only, no values
├── README.md
└── AGENTS.md
```

### 5.2 Module responsibilities

| Directory | Responsibility | Example contents |
|---|---|---|
| `routers/v1/` | Parse and validate HTTP input (via `schemas`), call one service function, map the result to a response DTO. No SQL, no business rules. | `samples.py`, `sessions.py`, `runs.py`, `assets.py`, `edge.py`, `evaluator.py`, `benchmarks.py`, `devices.py`, `auth.py`, `admin.py`, `health.py` |
| `schemas/` | Pydantic models for `/v1`. Reuse `grainvision_core.contracts` types for `gv-kernel-v1.0` records instead of redefining them. | `RunOut`, `KernelPage`, `SyncRequest`, `BlindedTaskOut` |
| `security/` | `current_user` (verify Supabase JWT, load `users` row, check `is_active`), `require_role(...)`, `current_device`, evaluator assignment guard | |
| `integrations/` | The only modules that talk to Supabase REST APIs (Auth admin, Storage), with the server-only secret key | `supabase_auth.py`, `supabase_storage.py` |
| `services/` | Use cases. Own the transaction (`with uow:`). Raise domain errors, never `HTTPException`. | `capture_ingest`, `jobs`, `run_query`, `exports`, `sync`, `evaluation`, `benchmarks`, `devices`, `users`, `audit` |
| `repositories/` | Query and persist one aggregate each; flush but never commit. | `RunRepository`, `JobRepository` |
| `models/` | ORM table definitions matching `002`. | `identity.py`, `capture.py`, `analysis.py`, `evaluation.py`, `sync.py` |
| `db/` | Engine creation, SQLite `PRAGMA`s (`journal_mode=WAL`, `foreign_keys=ON`, `busy_timeout`, `synchronous=FULL`), `BEGIN IMMEDIATE` hook, `db_now_ms()` compiler (002 §10.3), unit of work | |
| `storage/` | `put(bytes) -> sha256` (staging file → fsync file → atomic rename → fsync directory) `[CX-14]`, `open(sha256)`, `exists`, `verify`; content sniffing and dimension checks; single-run GC command for unreferenced files past a grace period | |
| `core_adapter/` | Load and verify models; call the core pipeline; convert core result objects into ORM rows; expose `sweep`, `serialize_export`, `kappa` wrappers | |
| `workers/` | `python -m app.workers.inference`: claim → heartbeat (own DB connection) → run core → fenced publish or fenced failure; sweeper for expired leases | |

### 5.3 Import boundaries (enforced by Ruff `TID251` and `tests/test_layering.py`)

| Layer | May import | Must not import |
|---|---|---|
| `routers` | `schemas`, `services`, `security`, `errors` | `repositories`, `models`, `sqlalchemy`, `storage`, `core_adapter`, `grainvision_core.runtime` |
| `services` | `repositories`, `models`, `storage`, `core_adapter`, `grainvision_core.contracts`, `db` (unit of work) | `fastapi`, `routers` |
| `services/evaluation` | `repositories/evaluation`, `repositories/assets`, `models/evaluation`, `models/capture`, `storage` | Any run, instance or measurement repository **and** `models/analysis` (ORM classes), so evaluation code cannot even build a query over prediction tables — blinding by construction `[CX-11]` |
| `repositories` | `models`, `db`, `sqlalchemy` | `services`, `routers`, `fastapi`, `core_adapter` |
| `core_adapter` | `grainvision_core.*`, `models`, `storage` | `fastapi`, `routers`, `services` |
| `workers` | `services`, `repositories`, `core_adapter`, `db`, `storage` | `fastapi`, `routers` |
| `security` *(proposed, M1; [`022` R-05, R-07](../plans/022-m1-identity-design-reconciliation.md#3-implementation-reality-at-a79432e-amendments-to-016))* | `schemas`, `services`, `errors`, `integrations`, `jwt` (PyJWT allowed only under `app/security/`) | `sqlalchemy`, `app.db`, `app.repositories`, `app.models` |
| `integrations` *(proposed, M1; [`022` R-05, R-07](../plans/022-m1-identity-design-reconciliation.md#3-implementation-reality-at-a79432e-amendments-to-016))* | `httpx` (REST adapter; `supabase` SDK stays banned) | `fastapi`, `starlette`, `app.routers`, `app.services`, `app.db`, `app.repositories`, `app.models` |

### 5.4 Minimum initial structure and evolution

Start (work group WG-1 in `004`) with `main.py`, `config.py`, `errors.py`, `db/`, `models/`, `schemas/`, `routers/v1/health.py`, `services/`, `repositories/`, `storage/`, `security/`, the layering test and CI on both engines. Add `workers/` with the job queue (WG-6) and `core_adapter/` when the first `grainvision_core` wheel is available (WG-7). Evaluation and benchmark modules arrive at Gate 3A. No empty placeholder layers.

### 5.5 Request handling flow and transaction boundaries

1. Middleware assigns a `request_id`, enforces body-size limits and the CORS allowlist.
2. A security dependency authenticates the user (Supabase bearer token, verified locally) or device (headers) and checks the role.
3. The router validates the DTO and calls one service function.
4. The service opens **one** unit of work (transaction), calls repositories and the blob store, and commits once.
5. Domain errors map to the error envelope (§11).

| Operation | Transaction pattern |
|---|---|
| Upload pair | Write blobs first (idempotent by hash, file and directory fsync, outside the DB transaction), then one transaction inserting `assets` + `image_pairs`. An interrupted upload leaves only unreferenced blobs, which GC removes only after the grace period `[CX-14]`. |
| Enqueue run | One transaction: insert `job_queue` or return the existing row for the same key. |
| Worker claim / heartbeat / failure | Short transactions that take the job row lock first, then decide on `db_now_ms()`; the claim inserts the attempt row and every terminal or retry transition closes it, in the same transaction `[CX-01, CX-07]`. Inference runs **outside** any transaction. |
| Publish | One transaction, **lock and fence first** (002 §10.3): lock job row → fenced job update → close attempt → insert run, instances, measurements → verify summaries and publication guards → insert manifest/export asset rows → insert `run_seals` last → commit. |
| Edge sync | Recompute the canonical payload digest and verify referenced blobs; then one transaction that **first serializes per device** (PostgreSQL `SELECT … FROM devices WHERE id = :device FOR UPDATE`; SQLite `BEGIN IMMEDIATE`), then looks up the receipt, verifies ownership, inserts entities and finally the inbox row; conflicts commit quarantine before replying `[CX-08, CX-R05]`. |
| Reads, sweep, export | Read-only transactions; kernel pages are cursor-paged; exports stream the **sealed bytes** from the blob store (§7.2) `[CX-R03]`. |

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
