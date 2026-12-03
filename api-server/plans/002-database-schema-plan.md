# 002 — GrainVision Database Schema Plan

> **Status: PROPOSED — AWAITING INDEPENDENT REVIEW.**
> Planning document only. Every table, column, constraint and SQL fragment here is **proposed and unexecuted**. No database has been created and no migration has been run. Operational SQLAlchemy models and Alembic migrations will live in `api-server` after human approval; this repository keeps only the design and its rationale.

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-03 |
| **Author** | Claude (Planner role) |
| **Source Repository** | `api-server` (planning only) |
| **Project Blueprint Objective** | `GO-03` / `DO-3.1` / `BE-OBJ-01`; supports `DO-2.3`, `DO-3.2`, `DO-3.4`, `DO-4.3` |
| **Related GV Task ID** | `GV-ARCH-03` (Gate 0 schema), `GV-API-01`, `GV-API-02` (Gate 1), `GV-API-03` (Gate 3A) |
| **Baseline** | `project-blueprint` `4cc303d8baee68ce56d3505f91c78cf3b560929d`; master plan SHA-256 `2fcffd5f…dc00d` |
| **Predecessor analysis** | [`001-predecessor-schema-analysis.md`](001-predecessor-schema-analysis.md) |
| **Status** | PROPOSED — AWAITING INDEPENDENT REVIEW |

---

## 0. Plain-English Overview

GrainVision's database has one job: **keep every scientific result traceable to the exact images, calibration, model and code that produced it, and never lose or silently change that evidence.**

Think of it as five layers, each pointing to the one before it:

1. **Things in the real world** — a physical rice *sample* (one bag or lot), its *cultivar*, the *device* that photographed it, and the *calibration* of that device.
2. **Photographs** — a *capture session* of a sample produces *image pairs*; each pair points to two original files (RGB and NIR) stored by their SHA-256 fingerprint. Files never change once stored.
3. **Analyses** — a *job* asks the worker to analyse one image pair with one model and one configuration. When it succeeds it publishes exactly one *analysis run*. A run is never edited; analysing again creates a new run.
4. **Measurements** — a run contains *predicted instances* (kernel masks and chalk masks) and one *kernel measurement* per kernel: pixel counts, ratio, the exact 50% label, and — if something went wrong — an explicit "invalid" state with a reason instead of a fake zero.
5. **Research evidence** (Gate 3A) — human evaluators' blinded judgments, adjudicated reference answers, matches between AI kernels and reference kernels, and imported evaluation reports.

Large files (images, model weights, manifests) live in a **content-addressed file store**, not inside database rows. The database stores their fingerprints. Kernel masks are small and are stored inline (Section 8.3 explains why).

The same schema must run on **SQLite in WAL mode** (an offline edge station or a developer laptop) and **PostgreSQL** (the central server), as already decided in ADR-2.

---

## 1. Database Design Objectives

| # | Objective | Traces to |
|---|---|---|
| D-1 | Preserve original captures immutably and by checksum | ADR-2, ADR-5; contracts §6.1 |
| D-2 | Store per-kernel measurements in typed, constrained rows that make invalid states unrepresentable as zero | DO-2.3; contracts fields 30–41; `QA-SCI-01`–`06` |
| D-3 | Make every run reproducible: model, core version, configuration, calibration, registration and masks | DO-2.4; master §10.3 |
| D-4 | Never overwrite a published result; reanalysis creates a new run | contracts §6.1; BE-OBJ-04 |
| D-5 | Survive worker crashes without duplicate or lost runs | BE-OBJ-03; `QA-API-01`–`03`, `QA-INT-01` |
| D-6 | Accept offline edge uploads idempotently | BE-OBJ-05; `QA-API-04`, `QA-API-05` |
| D-7 | Keep count-based, area-based and gravimetric quantities separate | DO-2.3; Research Design §9 |
| D-8 | Support blinded evaluation, adjudication and benchmark access without leaking predictions | BE-OBJ-06; `QA-API-08` |
| D-9 | Run identically on SQLite WAL and PostgreSQL | ADR-2; BE-OBJ-01 |
| D-10 | Stay small enough for an undergraduate team: no table without a requirement | Task brief; blueprint "Avoid over-engineering" |

---

## 2. Requirements Traceability

| Requirement | Tables / mechanism | Enforced by | QA oracle |
|---|---|---|---|
| Exact half is chalky (`2*c >= g`) | `kernel_measurements.is_chalky_at_050` | **Computed** by `grainvision_core`; **checked** by DB `CHECK` | `QA-SCI-01` |
| Multi-spot chalk counted once | `kernel_measurements.chalky_pixels` from clipped union; `clipped_chalk_rle` | Computed by core; DB checks `chalky_pixels <= grain_pixels` | `QA-SCI-02` |
| Invalid → `null` + reason, never `0.0` | `measurement_validity`, `invalid_reason`, nullable ratio/label columns | Core + Pydantic + DB `CHECK` | `QA-SCI-03` |
| Calibration invalid → `length_mm`, `width_mm` null | `analysis_runs.calibration_valid`, `kernel_measurements.length_mm` | Core + DB `CHECK` via run-level flag (service-verified; cross-table) | `QA-SCI-04` |
| No cross-scale pooling | `analysis_runs.sum_valid_*_pixels`, `px_per_mm`, `calibration_profile_id` | Derived queries stratify by scale; summaries computed by core | `QA-SCI-05` |
| Zero denominator → null summaries; gravimetric always null | `analysis_runs` summary columns + `CHECK`s; no gravimetric column | Core + DB `CHECK` | `QA-SCI-06` |
| Sweep never mutates stored label | Read-only query; append-only triggers on `kernel_measurements` | DB trigger + grants + test | `QA-SCI-07` |
| Missing / checksum-mismatched artifact fails explicitly | `model_artifacts.sha256` → `assets`; `job_queue.status='failed'` | Worker verification; no fallback | `QA-API-01` |
| Restart keeps stable `run_id`, no duplicates | `job_queue.run_id UNIQUE`, `analysis_runs.id = job_queue.run_id`, `analysis_runs.job_id UNIQUE` | DB uniqueness + fenced publish | `QA-API-02`, `QA-INT-01` |
| Expired / stale lease cannot renew or publish | `job_queue` lease columns | Fenced conditional `UPDATE` | `QA-API-03` |
| Sync replay `200`, conflict `409` + quarantine | `sync_inbox UNIQUE(device_id, idempotency_key)`, `sync_conflicts` | DB uniqueness + service | `QA-API-04`, `QA-API-05` |
| Device auth, upload validation, path safety | `devices`, `device_credentials`, `assets` | Service + security middleware | `QA-API-06` |
| JSON null vs CSV blank | Nullable columns preserved as `NULL` | `grainvision_core.contracts` serializers | `QA-API-07` |
| Blinding and assignment isolation | `evaluator_assignments`, `evaluators`, role on `users` | Service authorization (DB cannot enforce response shaping) | `QA-API-08` |

---

## 3. Recommended Database Platform

### 3.1 Distinguish the pieces

| Piece | What it is | Role in GrainVision |
|---|---|---|
| **PostgreSQL** | The database engine | Central `api-server` database (approved, ADR-2) |
| **SQLite (WAL mode)** | Embedded single-file database engine | Edge station and offline single-station `api-server` (approved, ADR-2) |
| **SQLAlchemy 2.0** | Python data-access library and ORM | The only way `api-server` code touches the database (approved) |
| **Alembic** | Migration tool for SQLAlchemy | The single migration history, in `api-server` (approved) |
| **Supabase** | A hosted platform bundling PostgreSQL with Auth, Storage, an auto-generated REST/GraphQL "Data API" (PostgREST), Row Level Security helpers and Realtime | **Not part of the approved architecture.** Evaluated below as an optional *host* for PostgreSQL only. |

### 3.2 Hosting options for the central PostgreSQL

| Option | Offline / edge fit | Cost | Portability | Operational burden | Fit |
|---|---|---|---|---|---|
| **A. Local PostgreSQL in Docker** (developer machine, lab workstation) | Works fully offline on the LAN; matches Gate 1 "host workstation" and Gate 2 Hybrid Bridge | None | Full | Low (one container, team-managed backups) | **Recommended default for Gate 0–2** |
| **B. Managed PostgreSQL** (any provider) | Requires internet for central access; edge still offline-capable via SQLite | Varies; free tiers usually limited | Full (plain PostgreSQL) | Lowest | Acceptable later, for multi-site research review |
| **C. Supabase-hosted PostgreSQL, used as plain PostgreSQL** | Same as B | Free tier available, limits apply | Full, *if* no Supabase-only features are used | Low, but the Data API surface must be locked down | Acceptable as a B-variant, with conditions below |
| **D. Supabase as a full platform** (Auth + Storage + RLS + Data API) | **Breaks** offline edge operation: Supabase Auth and Storage are not available on an air-gapped Pi; RLS policies are PostgreSQL-only and do not exist in SQLite | Free tier | Low: auth, storage and policy logic become platform-specific | Two authorization surfaces (FastAPI and PostgREST) to keep consistent | **Not recommended** |

**Recommendation (PROPOSED).** Develop and run Gate 0–2 on **local PostgreSQL in Docker** plus **SQLite WAL**. Defer the choice of a hosted central database to a human decision (**OD-01**). If Supabase is chosen as the host, use it only as a PostgreSQL connection string and:

- disable the Data API, or at minimum remove the application schema from the exposed schemas, so PostgREST cannot bypass `api-server` authorization and evaluator blinding ([Supabase: Securing your API](https://supabase.com/docs/guides/database/hardening-data-api));
- keep all authentication and authorization in `api-server` (OD-02);
- keep the service-role key out of every frontend and edge build;
- keep the content-addressed store behind `api-server` (Supabase Storage only as an optional remote blob backend, never the only copy).

**Why not keep Supabase because the predecessor used it?** The predecessor needed a cloud connection to boot (finding P-10), let the browser write identity rows directly (P-07), and kept policies that may never have been created (M-3). GrainVision's approved architecture requires offline SQLite operation and a single API as the enforcement point for blinding. Supabase's distinctive services do not help with either.

### 3.3 Engine version floors (PROPOSED, to verify at implementation)

- **PostgreSQL ≥ 14** (any currently supported major version). Nothing in this design needs a newer feature.
- **SQLite ≥ 3.35** — required for `UPDATE … RETURNING` in the job-claim query ([SQLite 3.35.0 release notes](https://www.sqlite.org/releaselog/3_35_0.html)). `api-server` and `edge-client` must check `sqlite3.sqlite_version` at start-up and refuse to run below the floor.
- **SQLAlchemy 2.0.x**, **Alembic 1.x** — exact pins chosen in `api-server`.

---

## 4. Proposed Changes Relative to the Blueprint Logical Model

The blueprint's contracts page defines 17 logical entities. This plan keeps all of them and their canonical field names. The changes below are **proposals** that need the contract owners' agreement; none is applied silently.

| ID | Proposed change | Why | Needs agreement from |
|---|---|---|---|
| **PCH-01** | `assets` becomes a **content-addressed registry keyed by `sha256`**, referenced by typed columns (`image_pairs.rgb_sha256`, `analysis_runs.registered_nir_sha256`, `model_artifacts.sha256`, …) instead of carrying `image_pair_id`. | Derived run artifacts, model weights and manifests are also content-addressed but do not belong to an image pair. The blueprint already names `IMAGE_PAIRS.rgb_sha256`/`nir_sha256`, so this is the same idea made consistent. | L1 + Backend |
| **PCH-02** | Server keeps **`sync_inbox`** and **`sync_conflicts`**. `SYNC_OUTBOX` stays an **edge-client** table. | The blueprint ERD draws `SYNC_OUTBOX` inside the central model, but an outbox is the sender's queue. The server needs a receipt log and a quarantine. | Backend + Shared Edge |
| **PCH-03** | Drop `cultivar_id` from `capture_sessions`; the cultivar belongs to the physical `samples` row only. `POST /v1/sessions` may still accept `cultivar_id` and must reject a mismatch. | Two copies can disagree. A physical lot has one cultivar. | L1 + Backend |
| **PCH-04** | Split adjudication out of `reference_kernels` into an append-only **`adjudications`** table. | Master §7.4 requires retaining "each original annotation and adjudicated version"; a mutable `adjudicated_is_chalky` column on the footprint row cannot do that. | L2 + Backend |
| **PCH-05** | Add **`evaluator_assignments`**. | Contracts §4.4 returns an `assignment_id` and requires assignment-scoped access, but no entity holds assignments. | Backend |
| **PCH-06** | Add **`users`**, **`user_sessions`**, **`device_credentials`**, **`job_attempts`**, **`audit_events`**. | Authentication, credential rotation, "attempt history" (BE-OBJ-03 DoD) and security auditing need somewhere to live. | Backend |
| **PCH-07** | On `analysis_runs`: move `idempotency_key` to `job_queue`/`sync_inbox` only; make `job_id` nullable for runs imported from an edge device; add `sum_valid_grain_pixels`, `sum_valid_chalky_pixels`, `detected_count`, `parent_masks_source_run_id`. | One source of truth for idempotency; Gate 4 edge-computed runs have no server job; sums make cross-run pooling reproducible without rescanning kernels. | Backend + L1 |
| **PCH-08** | Sync idempotency keys are unique **per device**: `UNIQUE(device_id, idempotency_key)`. | Prevents one device's key colliding with, or probing, another device's records. | Backend + Shared Edge |
| **PCH-09** | Lease checks use the database's **statement-time** clock (PostgreSQL `clock_timestamp()`, not `CURRENT_TIMESTAMP`, which is fixed at transaction start), and publication **fences first**: the fenced `UPDATE` on `job_queue` is the first statement of the publish transaction. | Keeps the blueprint's "current live lease at database decision time" true even when inserting many kernel rows takes time. See Section 10.3. | Backend (refines, does not contradict, the blueprint) |
| **PCH-10** | Add **`dataset_versions`**, **`evaluation_reports`**, **`evaluation_metrics`** (Gate 3A). | `GET /v1/benchmarks` needs data that `ai-model` produces offline; there is no entity for it. | L2 + Backend |
| **PCH-11** | *Suggestion to the contract owner:* compute `is_borderline_040_060` and the sweep with integer arithmetic (`5*c >= 2*g AND 5*c <= 3*g`; `100*c >= k*g`). | Mathematically identical to `0.40 <= r <= 0.60` but immune to floating-point edge cases, matching the exact-integer philosophy of the 0.50 rule. | L1 (owner of `gv-kernel-v1.0`) |
| **PCH-12** | Store kernel and chalk masks **inline** as compact COCO RLE text with a SHA-256 column (see OD-03). | Atomic publication of a run with its masks; no thousands of tiny files per run. | L1 + Backend |

---

## 5. Entity Overview

### 5.1 Domain map

| Domain | Tables | Gate |
|---|---|---|
| A. Identity and access | `users`, `user_sessions`, `devices`, `device_credentials`, `evaluators` | Gate 1 (evaluators: 3A) |
| B. Sample management | `cultivars`, `samples` | Gate 1 |
| C. Image acquisition | `capture_sessions`, `image_pairs`, `assets`, `calibration_profiles` | Gate 1 |
| D. Analysis and inference | `model_artifacts`, `job_queue`, `job_attempts`, `analysis_runs` | Gate 1 |
| E. Kernel-level measurement | `predicted_instances`, `kernel_measurements` | Gate 1 |
| F. Additional defects | Class vocabulary on `predicted_instances`; future `defect_measurements` (not created) | Gate 1 vocabulary; future table |
| G. Sample-level results | Run-level summary columns on `analysis_runs`; cross-run aggregation as a **derived query** | Gate 1 |
| H. Research experiments | `dataset_versions`, `evaluation_reports`, `evaluation_metrics` | Gate 3A |
| I. Human evaluation | `evaluator_assignments`, `reference_kernels`, `evaluator_submissions`, `adjudications`, `instance_reference_matches` | Gate 3A |
| J. Edge integration | `sync_inbox`, `sync_conflicts` (server); `sync_outbox` (edge-client, not here) | Gate 1 |
| K. Reporting and traceability | Exports and run manifests generated on demand; `audit_events` | Gate 1 |

### 5.2 What is deliberately *not* a table

| Item | Where it lives instead | Why |
|---|---|---|
| Threshold sweep results | Computed on read by `grainvision_core` from stored counts | Must be non-mutating; storing it invites drift |
| JSON/CSV exports and run manifests | Generated on demand; a manifest may be stored as an asset when an export is frozen for a report | Avoid a second copy of the truth |
| Dataset split membership | The versioned split manifest file (owned by `ai-model`), referenced by `dataset_versions.manifest_sha256` | `ai-model`'s splitter and leak detector own it |
| Experiment and training configuration | Training manifests in `ai-model`, referenced by hash | Training is not an `api-server` responsibility |
| Inter-rater kappa | Computed on read from `evaluator_submissions` (function supplied by `grainvision_core`); may be snapshotted into `evaluation_metrics` | Derived statistic |
| Device telemetry history | Deferred (`G-03`, `GV-EDGE-03`) | No owner yet |
| Model weights, images | Content-addressed file store | Large binaries do not belong in rows |
| `official_gravimetric_chalky_pct` | Serialized as `null`; no column until laboratory data exists | Never computed by GrainVision |
| Regions | Not modelled (OD-12) | No requirement |

---

## 6. Conventions

| Convention | Rule |
|---|---|
| Table names | `snake_case`, plural (`analysis_runs`) |
| Primary keys | `id`, SQLAlchemy `Uuid` (native `uuid` on PostgreSQL, `CHAR(32)` on SQLite). **Generated by the producer** (server or edge device) with UUIDv4, so records created offline never need ID remapping. `assets` is the exception: its key is the SHA-256 hex string. |
| Foreign keys | `<entity>_id`; default `ON DELETE RESTRICT`. **No cascading deletes on scientific evidence.** Only `user_sessions` cascades from `users`. |
| Times | `DateTime(timezone=True)`; always UTC. SQLite stores ISO-8601 text; the application normalizes to UTC. Lease comparisons use a dialect-specific `db_now()` expression (Section 10.3). |
| Booleans | SQLAlchemy `Boolean` (native on PostgreSQL; `0/1` with a `CHECK` on SQLite). |
| Pixel counts | `BigInteger` (64-bit on both engines), so `100 * chalky_pixels` in a sweep cannot overflow. |
| Ratios | `Float` (double precision); unitless `[0, 1]`. Percentages `[0, 100]`. |
| Vocabularies | `TEXT` + `CHECK (col IN (…))` for every controlled vocabulary. Values match `gv-kernel-v1.0` exactly. Extending a vocabulary is a migration (SQLite uses Alembic batch mode). |
| JSON | SQLAlchemy `JSON` with a PostgreSQL `JSONB` variant. **Only** for validated, non-essential payloads (runtime configuration snapshot, camera telemetry, QC diagnostics, audit detail). No measurement used in a calculation is stored only in JSON. |
| Hash columns | `CHAR(64)` lowercase hex; `CHECK (length(col) = 64)`. |
| Mutability | Each table is labelled **append-only**, **write-once state machine**, or **mutable**. Append-only tables get `BEFORE UPDATE/DELETE` triggers on both engines (Section 11.2). |

---

## 7. Data Dictionary

Each table lists: purpose, owner, objectives/tasks, columns, keys, constraints, indexes, lifecycle, access patterns, security and priority. Types are SQLAlchemy-level. `PK` primary key, `FK` foreign key, `UK` unique.

### 7.A Identity and Access

#### `users` — Gate 1 (P0) — mutable
- **Purpose:** People who use the dashboard or API: administrators, researchers, operators and evaluators.
- **Owner:** `api-server`. **Objectives:** DO-3.2, BE-OBJ-02, BE-OBJ-06. **Task:** `GV-API-01`.

| Column | Type | Null | Default | Notes |
|---|---|---|---|---|
| `id` | Uuid | No | uuid4 | PK |
| `username` | Text | No | | UK; case-folded |
| `display_name` | Text | No | | |
| `password_hash` | Text | Yes | | Argon2id encoded hash; `NULL` only if OD-02 selects an external identity provider |
| `role` | Text | No | | `CHECK IN ('admin','researcher','operator','evaluator')` — one role per user so evaluator accounts cannot hold prediction-reading roles |
| `is_active` | Boolean | No | true | Deactivate instead of delete |
| `created_by_user_id` | Uuid | Yes | | FK `users` (null for the bootstrap admin) |
| `created_at` | DateTime | No | now | |
| `deactivated_at` | DateTime | Yes | | |

- **Indexes:** UK `username`. **Lifecycle:** never deleted (referenced by evidence). **Access:** login lookup by username; role check per request (cached in the session). **Security:** roles assigned only by an `admin` through the API; never by the client (fixes predecessor P-07).

#### `user_sessions` — Gate 1 (P0) — mutable
- **Purpose:** Server-side login sessions (opaque token in an HttpOnly cookie; see `003`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `user_id` | Uuid | No | FK `users` **ON DELETE CASCADE** (sessions are not evidence) |
| `token_sha256` | Char(64) | No | UK; only the hash of the token is stored |
| `created_at`, `expires_at` | DateTime | No | |
| `revoked_at`, `last_seen_at` | DateTime | Yes | |

- **Indexes:** UK `token_sha256`; `(user_id)`. **Lifecycle:** expired rows purged by a maintenance task. **Security:** a stolen database copy does not reveal usable tokens.

#### `devices` — Gate 1 (P0) — mutable (identity fields write-once)
- **Purpose:** Registered capture devices (legacy Pi, Pi 5, replay station). Holds **acquisition** hardware profile, distinct from the execution `hardware_profile` recorded on runs (contracts "Acquisition vs. Execution Profile Separation").
- **Objectives:** BE-OBJ-05. **Task:** `GV-API-01`.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK; issued by the server at registration |
| `display_name` | Text | No | |
| `hardware_profile` | Text | No | Acquisition profile, e.g. `legacy_rpi_noir`, `pi5_conveyor_v2` |
| `hal_mode` | Text | No | `CHECK IN ('replay','legacy_pi','pi5_conveyor')` |
| `status` | Text | No | `CHECK IN ('active','retired')`, default `active` |
| `registered_by_user_id` | Uuid | No | FK `users` |
| `created_at` | DateTime | No | |
| `last_seen_at` | DateTime | Yes | Convenience only; not evidence |
| `retired_at` | DateTime | Yes | |

- **Lifecycle:** retired, never deleted. **Security:** registration requires an authenticated `admin` (fixes predecessor P-06).

#### `device_credentials` — Gate 1 (P0) — write-once rows (revocation sets one column)
- **Purpose:** Rotatable device secrets. Several rows per device allow overlap during rotation.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `device_id` | Uuid | No | FK `devices` |
| `secret_hash` | Text | No | HMAC-SHA256 of the random 256-bit secret with a server-side key (pepper). A slow password hash is unnecessary for high-entropy random secrets and would make every device request expensive. |
| `created_by_user_id` | Uuid | No | FK `users` |
| `created_at` | DateTime | No | |
| `expires_at`, `revoked_at` | DateTime | Yes | |

- **Indexes:** `(device_id) WHERE revoked_at IS NULL` (partial; portable). **Access:** one lookup per device request. **Security:** plaintext secret shown once at creation; the pepper lives in server configuration, never in the database.

#### `evaluators` — Gate 3A (P1) — write-once
- **Purpose:** Pseudonymous evaluator identity used in research outputs.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `user_id` | Uuid | No | FK `users`, UK (1:1); user's `role` must be `evaluator` (service-enforced) |
| `evaluator_code` | Text | No | UK, e.g. `EVAL-01`; used in reports instead of names |
| `evaluator_role` | Text | No | `CHECK IN ('primary','adjudicator')` |
| `created_at` | DateTime | No | |

### 7.B Sample Management

#### `cultivars` — Gate 1 (P0) — mutable reference data
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `nsic_code` | Text | No | UK, e.g. `NSIC Rc 222` |
| `common_name` | Text | Yes | |
| `grain_type` | Text | Yes | Descriptive only |
| `created_at` | DateTime | No | |

- **Lifecycle:** never deleted once referenced. **Pending:** the cultivar panel is undecided (*Human Evaluator & NSIC Cultivar Protocol*).

#### `samples` — Gate 1 (P0) — mutable metadata, identity write-once
- **Purpose:** A **physical** rice sample or lot. It is the independent unit for research statistics (master §7.4) and may span many sessions and captures.
- **Objectives:** DO-2.3, DO-4.3.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK (`sample_id` in contracts) |
| `sample_code` | Text | No | UK; the physical label on the bag |
| `cultivar_id` | Uuid | Yes | FK `cultivars`; `NULL` = untagged pilot sample (contracts field 6) |
| `is_pilot` | Boolean | No | Pilot vs research-qualified material |
| `provenance_note` | Text | Yes | Free-text origin (OD-12 may replace with structured fields) |
| `created_by_user_id` | Uuid | No | FK `users` |
| `created_at` | DateTime | No | |
| `archived_at` | DateTime | Yes | Hidden from default lists; never deleted |

### 7.C Image Acquisition

#### `assets` — Gate 1 (P0) — append-only
- **Purpose:** Registry of every immutable binary in the content-addressed store (PCH-01).
- **Objectives:** DO-3.2, BE-OBJ-02. **Task:** `GV-API-01`.

| Column | Type | Null | Notes |
|---|---|---|---|
| `sha256` | Char(64) | No | **PK**; lowercase hex of the exact stored bytes |
| `kind` | Text | No | `CHECK IN ('rgb_original','nir_original','registered_nir','registration_transform','model_weights','run_manifest','dataset_manifest','evaluation_report','calibration_report','sync_payload')` |
| `media_type` | Text | No | Sniffed from content, not trusted from the client |
| `byte_size` | BigInteger | No | `CHECK (byte_size > 0)` |
| `width_px`, `height_px` | Integer | Yes | Images only; `CHECK (> 0)` |
| `storage_backend` | Text | No | `CHECK IN ('local_fs')` initially; OD-01 may add `s3_compatible` |
| `created_at` | DateTime | No | |
| `purged_at` | DateTime | Yes | Set only by the rights-withdrawal procedure (OD-10); row kept as evidence the file existed |

- **No `storage_key` column:** the on-disk path is derived from the hash (`sha256/ab/cd/<hash>`), which makes path traversal impossible by construction.
- **Access:** lookup by hash; existence check before accepting references. **Security:** bytes are served only through authorized API routes.

#### `capture_sessions` — Gate 1 (P0) — write-once
- **Purpose:** One sitting in which a sample is captured on one device (or replayed).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK (`session_id`); may be generated on the edge device |
| `sample_id` | Uuid | No | FK `samples` |
| `device_id` | Uuid | Yes | FK `devices`; `CHECK (device_id IS NOT NULL OR capture_source = 'dataset_replay')` |
| `capture_source` | Text | No | `CHECK IN ('dataset_replay','legacy_rpi_noir','pi5_conveyor_v2')` (contracts field 8) |
| `operator_user_id` | Uuid | Yes | FK `users` |
| `started_at` | DateTime | No | |
| `notes` | Text | Yes | |
| `created_at` | DateTime | No | |

- **Indexes:** `(sample_id)`, `(device_id, started_at)`.

#### `image_pairs` — Gate 1 (P0) — append-only
- **Purpose:** One paired RGB + NIR capture. Holds **originals only**; registered NIR and warp belong to runs.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK (`image_pair_id`) |
| `session_id` | Uuid | No | FK `capture_sessions` |
| `frame_index` | Integer | No | `CHECK (frame_index >= 0)` |
| `rgb_sha256` | Char(64) | No | FK `assets` (kind `rgb_original`) |
| `nir_sha256` | Char(64) | Yes | FK `assets` (kind `nir_original`). Nullable only to *record* a missing-NIR capture honestly; NIR-dependent runs then yield `invalid_missing_nir`. `CHECK (nir_sha256 IS NULL OR nir_sha256 <> rgb_sha256)` |
| `width_px`, `height_px` | Integer | No | RGB frame = canonical coordinate frame |
| `captured_at` | DateTime | Yes | Device clock; may be unknown for archival data |
| `pairing_method` | Text | No | `CHECK IN ('sequential_capture','archival_timestamp_match','manual_pairing')` — records *how* the pair was formed (archival pairs were matched by timestamp, master §2.3) |
| `camera_telemetry_json` | JSON | Yes | Exposure, gain, LED state; diagnostic |
| `qc_status` | Text | No | `CHECK IN ('passed','flagged','failed')` from Capture QC |
| `qc_report_json` | JSON | Yes | Blur variance, clipping fraction, channel checks; produced by `grainvision_core.registration` QC |
| `source_manifest_sha256` | Char(64) | Yes | FK `assets`; original file names and provenance for replayed or archival data |
| `ingested_via` | Text | No | `CHECK IN ('api_upload','edge_sync')` |
| `ingested_by_user_id` | Uuid | Yes | FK `users` |
| `sync_inbox_id` | Uuid | Yes | FK `sync_inbox`; `CHECK` that exactly one of user / sync provenance is set |
| `created_at` | DateTime | No | |

- **Constraints:** UK `(session_id, frame_index)`. **Indexes:** `(rgb_sha256)`, `(session_id)`.
- **Lifecycle:** permanent. **Access:** inspector loads by id; run list joins to session and sample.

#### `calibration_profiles` — Gate 1 (P0, nullable use) — append-only
- **Purpose:** Versioned optical calibration of a device: scale, polarity, residual.
- **Objectives:** DO-1.2. **Tasks:** `GV-AI-01` (computation), `GV-EDGE-03` (workflow), `GV-API-01` (storage).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK (`calibration_profile_id`) |
| `device_id` | Uuid | Yes | FK `devices`; `NULL` for an archival dataset's documented calibration |
| `version_tag` | Text | No | |
| `image_width_px`, `image_height_px` | Integer | No | Resolution the calibration applies to |
| `px_per_mm` | Float | Yes | `CHECK (px_per_mm IS NULL OR px_per_mm > 0)` |
| `reprojection_rms_px` | Float | Yes | `< 0.5` required for validity (computed by core) |
| `nir_chalky_polarity` | Text | Yes | `CHECK IN ('brighter','darker')`; `NULL` until empirically calibrated (pending sign-off) |
| `nir_clear_min`, `nir_clear_max`, `nir_chalky_min`, `nir_chalky_max` | Float | Yes | Paradigm 2 reference bands |
| `residual_mean_px`, `residual_p95_px`, `residual_max_px` | Float | Yes | Independent target residual (H1 evidence) |
| `residual_measurement_source` | Text | Yes | `CHECK IN ('calibration_target','embedded_landmarks')` |
| `warp_model` | Text | Yes | `CHECK IN ('euclidean','affine')` |
| `is_valid` | Boolean | No | Validity as computed by `grainvision_core.calibration` at creation |
| `calibrated_at` | DateTime | No | |
| `valid_until` | DateTime | Yes | Expiry |
| `calibration_report_sha256` | Char(64) | Yes | FK `assets` |
| `created_at` | DateTime | No | |

- **Constraints:** UK `(device_id, version_tag)`. **Lifecycle:** permanent; a new calibration is a new row.

### 7.D Analysis and Inference

#### `model_artifacts` — Gate 1 (P0) — append-only (retire flag mutable)
- **Purpose:** Identity of a frozen, exportable model. Configuration is **not** stored here (multiple configurations may reuse one artifact).
- **Objectives:** DO-2.4, BE-OBJ-03. **Tasks:** `GV-AI-02`, `GV-API-02`.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `family` | Text | No | `CHECK IN ('yolo26n-seg','yolo11n-seg','rf-detr-seg-nano','rtmdet-ins-tiny')` (contracts field 12; ADR-4 fallback included) |
| `arm_code` | Text | No | `CHECK IN ('A_rgb','B_nir','C_dual_branch','D_4ch_early_fusion')` (contracts field 13) |
| `version_tag` | Text | No | `model_version` |
| `runtime_format` | Text | No | `CHECK IN ('onnx','ncnn')` |
| `precision` | Text | No | `CHECK IN ('fp32','fp16','int8')` |
| `sha256` | Char(64) | No | UK; FK `assets` (kind `model_weights`) |
| `secondary_sha256` | Char(64) | Yes | FK `assets`; `CHECK ((arm_code = 'C_dual_branch') = (secondary_sha256 IS NOT NULL))` |
| `input_channels` | Integer | No | `CHECK IN (3, 4)` |
| `input_size` | Integer | No | e.g. 640; RF-DETR may differ (ADR-4) |
| `class_map_json` | JSON | No | Output index → class name; **essential for decoding**, validated by Pydantic against the class vocabulary |
| `training_manifest_sha256` | Char(64) | Yes | FK `assets`; seeds, git SHA, dataset version |
| `dataset_version_tag` | Text | Yes | Dataset the model was trained on |
| `license_id` | Text | Yes | Pending license review |
| `registered_by_user_id` | Uuid | No | FK `users` |
| `created_at` | DateTime | No | |
| `retired_at` | DateTime | Yes | Retired artifacts cannot be selected for new jobs |

- **Constraints:** UK `(family, arm_code, version_tag, precision, runtime_format)`.

#### `job_queue` — Gate 1 (P0) — **write-once state machine** (the only mutable table in the analysis path)
- **Purpose:** Durable, lease-fenced inference job. Reserves the stable `run_id` at enqueue time.
- **Objectives:** BE-OBJ-03. **Task:** `GV-API-01` (queue), `GV-API-02` (worker).

| Column | Type | Null | Default | Notes |
|---|---|---|---|---|
| `id` | Uuid | No | uuid4 | PK (`job_id`) |
| `run_id` | Uuid | No | uuid4 | **UK**; returned in `202 Accepted`; becomes `analysis_runs.id` |
| `idempotency_key` | Text | No | | **UK** (scoped: see note) |
| `request_sha256` | Char(64) | No | | Hash of the canonical request body; same key + different body → `409` (OD-13) |
| `image_pair_id` | Uuid | No | | FK `image_pairs` |
| `model_artifact_id` | Uuid | No | | FK `model_artifacts` |
| `quantification_paradigm` | Text | No | | `CHECK IN ('paradigm_1_end_to_end','paradigm_2_modular_nir')` |
| `runtime_config_json` | JSON | No | | Requested configuration snapshot |
| `config_sha256` | Char(64) | No | | Hash of canonical config JSON (computed by `grainvision_core.contracts`) |
| `calibration_profile_id` | Uuid | Yes | | FK `calibration_profiles` |
| `parent_masks_source_run_id` | Uuid | Yes | | FK `analysis_runs`; Paradigm 2 conditioned on a Stage-1 run (OD-04) |
| `inference_location` | Text | No | | Fixed at enqueue (`host_api`, or `hybrid_host_api` when a device requested inference on its own synced capture) and copied to the run |
| `requested_by_user_id` | Uuid | Yes | | FK `users` |
| `requested_by_device_id` | Uuid | Yes | | FK `devices`; `CHECK` exactly one requester |
| `status` | Text | No | `queued` | `CHECK IN ('queued','running','succeeded','failed','cancelled')` |
| `attempt_count` | Integer | No | 0 | `CHECK (>= 0)` |
| `max_attempts` | Integer | No | 3 | Proposed; configurable |
| `worker_lease_id` | Text | Yes | | |
| `lease_generation` | Integer | No | 0 | `CHECK (>= 0)`; incremented on every claim |
| `lease_expires_at` | DateTime | Yes | | |
| `next_attempt_at` | DateTime | No | now | Back-off for transient failures |
| `last_error` | Text | Yes | | Truncated, no secrets or paths |
| `last_error_class` | Text | Yes | | `CHECK IN ('transient','permanent')` |
| `created_at`, `updated_at` | DateTime | No | | |
| `finished_at` | DateTime | Yes | | |

- **Constraints:** `CHECK (status <> 'running' OR (worker_lease_id IS NOT NULL AND lease_expires_at IS NOT NULL))`; `CHECK (status NOT IN ('succeeded','failed','cancelled') OR finished_at IS NOT NULL)`.
- **Indexes:** partial `(next_attempt_at) WHERE status = 'queued'`; partial `(lease_expires_at) WHERE status = 'running'`; `(image_pair_id)`.
- **Idempotency scope:** `idempotency_key` is globally unique; the API prefixes or namespaces keys per principal (user or device) before storing, so different clients cannot collide.
- **Lifecycle:** permanent (it is the record of failed attempts that never produced a run). **Access:** worker claim and sweep; `GET /v1/runs/{run_id}` before publication.

#### `job_attempts` — Gate 1 (P0) — append-only (end fields set once)
- **Purpose:** One row per claim, so restart recovery evidence (`QA-API-02`) shows every attempt, not only the last error.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `job_id` | Uuid | No | FK `job_queue` |
| `attempt_no` | Integer | No | UK `(job_id, attempt_no)` |
| `lease_generation` | Integer | No | |
| `worker_lease_id` | Text | No | |
| `started_at` | DateTime | No | |
| `ended_at` | DateTime | Yes | |
| `outcome` | Text | Yes | `CHECK IN ('succeeded','failed_transient','failed_permanent','lease_expired')` |
| `error_message` | Text | Yes | Truncated |

#### `analysis_runs` — Gate 1 (P0) — **append-only**
- **Purpose:** The immutable published result of analysing one image pair with one model artifact, configuration and paradigm. Carries contract fields 1–26 (run-level provenance) and run-level summaries.
- **Objectives:** BE-OBJ-04, DO-2.3, DO-2.4. **Task:** `GV-API-02`.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK = `job_queue.run_id` (server runs) or edge-generated UUID (imported runs) |
| `job_id` | Uuid | Yes | FK `job_queue`, **UK**; `NULL` only when `origin = 'edge_import'` |
| `origin` | Text | No | `CHECK IN ('server_worker','edge_import')`; `CHECK ((origin = 'server_worker') = (job_id IS NOT NULL))` |
| `image_pair_id` | Uuid | No | FK `image_pairs` |
| `model_artifact_id` | Uuid | No | FK `model_artifacts` |
| `calibration_profile_id` | Uuid | Yes | FK `calibration_profiles` |
| `parent_masks_source_run_id` | Uuid | Yes | FK `analysis_runs` (OD-04) |
| `ai_core_version` | Text | No | Exact `grainvision_core` version (field 11) |
| `runtime_config_json` | JSON | No | Snapshot actually used (field 17) |
| `config_sha256` | Char(64) | No | |
| `quantification_paradigm` | Text | No | Same `CHECK` as `job_queue` (field 18) |
| `operational_threshold` | Float | No | `CHECK (operational_threshold = 0.5)` (field 37; fixed) |
| `dataset_version` | Text | Yes | Field 7 |
| `inference_location` | Text | No | `CHECK IN ('host_api','hybrid_host_api','local_edge_legacy_pi','local_edge_pi5')` (field 9; exact list to confirm with contract owner — contracts says "etc.") |
| `hardware_profile` | Text | No | **Execution** profile (field 10) |
| `registration_status` | Text | No | `CHECK IN ('converged','failed','not_required_rgb_only')` (field 19) |
| `registration_residual_px` | Float | Yes | Field 20; `CHECK (>= 0)` |
| `residual_measurement_source` | Text | Yes | Field 21 |
| `ecc_correlation` | Float | Yes | Field 22; `CHECK BETWEEN -1 AND 1` |
| `registration_transform_sha256` | Char(64) | Yes | FK `assets` (field 23, `registration_transform_ref`) |
| `registered_nir_sha256` | Char(64) | Yes | FK `assets`; run-specific derived image |
| `calibration_valid` | Boolean | No | Field 25 |
| `px_per_mm` | Float | Yes | Field 26; `CHECK (calibration_valid OR px_per_mm IS NULL)` |
| `detected_count` | Integer | No | All top-level kernel/object instances |
| `eligible_kernel_count` | Integer | No | |
| `eligible_valid_kernel_count` | Integer | No | Denominator for count and mean metrics |
| `invalid_kernel_count` | Integer | No | |
| `excluded_kernel_count` | Integer | No | |
| `chalky_kernel_count` | Integer | No | |
| `sum_valid_grain_pixels` | BigInteger | No | Σ over eligible-valid kernels |
| `sum_valid_chalky_pixels` | BigInteger | No | |
| `count_chalky_pct` | Float | Yes | `[0,100]` |
| `mean_r_chalk` | Float | Yes | `[0,1]` |
| `area_weighted_chalky_pct` | Float | Yes | `[0,100]`; single frame = comparable scale |
| `inference_latency_ms`, `peak_ram_mb`, `soc_temp_c` | Float | Yes | Only when actually measured; never estimated |
| `run_manifest_sha256` | Char(64) | Yes | FK `assets`; manifest generated at publication |
| `published_at` | DateTime | No | |

- **Summary consistency `CHECK`s (proposed):**
  - `eligible_kernel_count = eligible_valid_kernel_count + invalid_kernel_count`
  - `detected_count = eligible_kernel_count + excluded_kernel_count`
  - `chalky_kernel_count <= eligible_valid_kernel_count`
  - `sum_valid_chalky_pixels <= sum_valid_grain_pixels`
  - `(eligible_valid_kernel_count = 0) = (count_chalky_pct IS NULL)`, and likewise for `mean_r_chalk` and `area_weighted_chalky_pct` (zero denominator → null, `QA-SCI-06`)
  - all counts `>= 0`; percentages within `[0,100]`; `mean_r_chalk` within `[0,1]`
- **Cross-row consistency** (summaries vs kernel rows) cannot be a `CHECK`; the publish service verifies it inside the publish transaction and a test asserts it.
- **Indexes:** `(image_pair_id, published_at)`, `(model_artifact_id)`, `(config_sha256)`, UK `job_id`, UK `(id, quantification_paradigm)` (target of the composite FK from `kernel_measurements`).
- **Lifecycle:** permanent. **Security:** prediction-bearing; denied to the `evaluator` role.

### 7.E Kernel-Level Measurements

#### `predicted_instances` — Gate 1 (P0) — append-only
- **Purpose:** Every instance mask a run produced: parent kernels, nested `chalky_region` children and excluded-class objects.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `run_id` | Uuid | No | FK `analysis_runs` |
| `instance_index` | Integer | No | Deterministic within the run; UK `(run_id, instance_index)` |
| `class_name` | Text | No | `CHECK IN ('milled_grain','chalky_region','discolored','red','paddy_admixture','foreign_matter')` |
| `parent_instance_id` | Uuid | Yes | FK `predicted_instances`; set only for `chalky_region` children that were **assigned** to a parent. `CHECK (parent_instance_id IS NULL OR class_name = 'chalky_region')` |
| `association_status` | Text | Yes | For `chalky_region` only: `CHECK IN ('assigned','rejected_noise','ambiguous')` — keeps rejected and ambiguous children as evidence (master §7.3) |
| `confidence` | Float | Yes | `[0,1]` |
| `area_px` | BigInteger | No | Raw mask pixel count, `CHECK (>= 0)` |
| `bbox_x_min`, `bbox_y_min`, `bbox_x_max`, `bbox_y_max` | Integer | No | Half-open, original RGB frame; `CHECK (x_min < x_max AND y_min < y_max AND x_min >= 0 AND y_min >= 0)`. Four typed columns instead of JSON so they can be validated and indexed. |
| `mask_rle` | Text | No | COCO compressed RLE `counts`; size taken from the image pair. `CHECK (length(mask_rle) <= 65536)` |
| `mask_rle_sha256` | Char(64) | No | Integrity of the RLE text |

- **Indexes:** UK `(run_id, instance_index)`; `(parent_instance_id)`.
- **Note:** For Paradigm 2 runs conditioned on a Stage-1 run, parent masks are *not* copied; measurements reference the source run's instances (OD-04).

#### `kernel_measurements` — Gate 1 (P0) — **append-only**; the scientific core
- **Purpose:** One measurement per (run, top-level instance, paradigm). Holds contract fields 27–48 that are kernel-specific.
- **Objectives:** DO-2.3. **Tasks:** `GV-AI-02` (computation), `GV-API-02` (persistence).

| Column | Type | Null | Contract field / notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `run_id` | Uuid | No | FK `analysis_runs` |
| `instance_id` | Uuid | No | FK `predicted_instances` (the parent or excluded object) |
| `quantification_paradigm` | Text | No | Composite FK `(run_id, quantification_paradigm)` → `analysis_runs(id, quantification_paradigm)` guarantees it equals the run's paradigm |
| `kernel_index` | Integer | No | 28; UK `(run_id, kernel_index)` |
| `grain_class` | Text | No | 29; same vocabulary minus `chalky_region` |
| `is_eligible_for_chalkiness` | Boolean | No | 30 |
| `measurement_validity` | Text | No | 31; `CHECK IN ('valid','excluded_class','invalid_registration','invalid_missing_nir','invalid_geometry','invalid_ambiguous_association','invalid_uncertain_roi')` |
| `invalid_reason` | Text | Yes | 32; machine-readable |
| `grain_pixels` | BigInteger | Yes | 33 |
| `chalky_pixels` | BigInteger | Yes | 34 |
| `chalky_component_count` | Integer | Yes | 35 |
| `r_chalk` | Float | Yes | 36 |
| `is_chalky_at_050` | Boolean | Yes | 38 |
| `is_exact_zero` | Boolean | Yes | 39 |
| `exploratory_severity_band` | Text | Yes | 40; `CHECK IN ('trace_or_clear','moderate','high','severe')` |
| `is_borderline_040_060` | Boolean | Yes | 41 |
| `confidence_chalky` | Float | Yes | 43 |
| `length_mm`, `width_mm` | Float | Yes | 44–45 |
| `clipped_chalk_rle` | Text | Yes | 48; COCO RLE counts of `G_i & union(C_j)` |
| `clipped_chalk_rle_sha256` | Char(64) | Yes | |

Fields 1–26 come from the joined run; 27 (`kernel_id`) is derived as `<run_id>:k<kernel_index>`; 37 from the run; 42 (`confidence_grain`), 46 (`bbox_xyxy_px`) and 47 (`grain_mask_rle`) from the joined instance. Nothing is stored twice.

- **Constraints:** UK `(run_id, instance_id, quantification_paradigm)` (contracts §6.2); UK `(run_id, kernel_index)`. Scientific `CHECK`s in Section 8.2.
- **Indexes:** `(run_id, measurement_validity)` for summaries and sweeps; `(instance_id)`.
- **Access:** paginated by `(run_id, kernel_index)`; sweep scans `(run_id)` valid rows only.

### 7.F Additional Defects

No dedicated table in the MVP. The class vocabulary on `predicted_instances.class_name` and `kernel_measurements.grain_class` already represents the approved supporting and exclusion classes. Future defect quantification is a designed extension boundary, not a table to create now — see Section 9.

### 7.G Sample-Level Results

Run-level summaries are columns on `analysis_runs` (above). **Cross-run, sample-level aggregation is a derived, read-only query** grouped by `(sample_id, model_artifact_id, config_sha256, quantification_paradigm)` and **stratified by scale** (`calibration_profile_id`, `px_per_mm`) for area pooling. Which runs belong in one sample-level result (for example, every pair in a session, or the latest run per pair) is **OD-06**. If the research protocol later requires frozen sample-level results, add an append-only `sample_aggregates` snapshot table at Gate 3A; do not add it before the definition is approved.

### 7.H Research Experiments — Gate 3A (P1)

#### `dataset_versions` — append-only
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `version_tag` | Text | No | UK, e.g. `pilot-v0.1`, `nsic-v1.0` |
| `manifest_sha256` | Char(64) | No | FK `assets` (kind `dataset_manifest`); the split manifest from `ai-model` |
| `split_strategy` | Text | No | e.g. `sample_grouped_70_20_10` |
| `rights_confirmation_ref` | Text | Yes | Reference to the written rights decision (dataset-rights sign-off) |
| `frozen_at` | DateTime | Yes | |
| `created_at` | DateTime | No | |

#### `evaluation_reports` — append-only
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `report_sha256` | Char(64) | No | FK `assets` (kind `evaluation_report`), UK |
| `dataset_version_id` | Uuid | No | FK `dataset_versions` |
| `gate` | Text | No | `CHECK IN ('3A','3B')` |
| `experiment_label` | Text | No | |
| `producer_git_sha` | Char(40) | No | `ai-model` commit |
| `ai_core_version` | Text | No | |
| `ingested_by_user_id` | Uuid | No | FK `users` |
| `created_at` | DateTime | No | |

#### `evaluation_metrics` — append-only, long format
- **Why long format here:** metrics vary by experiment and are only read and displayed, never used as inputs to scientific calculations. A controlled `metric_name` vocabulary keeps it validated.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `report_id` | Uuid | No | FK `evaluation_reports` |
| `model_artifact_id` | Uuid | Yes | FK `model_artifacts` |
| `model_family`, `model_arm` | Text | No | |
| `quantification_paradigm` | Text | Yes | |
| `seed` | Integer | Yes | e.g. 42, 1337, 2026 |
| `split` | Text | No | `CHECK IN ('val','test')` |
| `stratum` | Text | No | `all` or a cultivar code |
| `evaluation_unit` | Text | No | `CHECK IN ('sample','kernel','instance')` |
| `metric_name` | Text | No | `CHECK IN ('mask_map50','mask_map50_95','chalky_iou','dice','r_chalk_mae','accuracy','sensitivity','specificity','f1','cohen_kappa','coverage','registration_residual_px')` |
| `value` | Float | No | |
| `ci_low`, `ci_high` | Float | Yes | Bootstrap 95% CI |
| `n_samples`, `n_kernels` | Integer | Yes | |

### 7.I Reference Human Evaluation — Gate 3A (P1)

#### `evaluator_assignments` — write-once state machine
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK (`assignment_id`) |
| `evaluator_id` | Uuid | No | FK `evaluators` |
| `image_pair_id` | Uuid | No | FK `image_pairs` |
| `protocol_version` | Text | No | Frozen evaluator protocol |
| `status` | Text | No | `CHECK IN ('assigned','submitted','withdrawn')` |
| `assigned_by_user_id` | Uuid | No | FK `users` |
| `assigned_at` | DateTime | No | |
| `submitted_at` | DateTime | Yes | |

- **Constraints:** UK `(evaluator_id, image_pair_id)`. **Security:** the authorization key for every `/v1/evaluator/*` route.

#### `reference_kernels` — append-only
- **Purpose:** The reference kernel footprints shown (as outlines only) to evaluators; anchored to an image pair, therefore independent of any model run. They are the **cross-run correspondence anchor**.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `image_pair_id` | Uuid | No | FK `image_pairs` |
| `canonical_kernel_index` | Integer | No | UK `(image_pair_id, canonical_kernel_index)` |
| `bbox_x_min` … `bbox_y_max` | Integer | No | Half-open |
| `grain_mask_rle`, `grain_mask_rle_sha256` | Text, Char(64) | No | Reference footprint |
| `annotation_version` | Text | No | Annotation SOP version |
| `created_by_user_id` | Uuid | No | FK `users` |
| `created_at` | DateTime | No | |

#### `evaluator_submissions` — append-only
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `assignment_id` | Uuid | No | FK `evaluator_assignments` |
| `reference_kernel_id` | Uuid | No | FK `reference_kernels`; service checks it belongs to the assignment's pair |
| `evaluator_id` | Uuid | No | FK `evaluators` |
| `judgment` | Text | No | `CHECK IN ('chalky','not_chalky','cannot_judge')` |
| `human_is_chalky` | Boolean | Yes | `CHECK ((judgment = 'cannot_judge') = (human_is_chalky IS NULL))` |
| `chalk_mask_rle`, `chalk_mask_rle_sha256` | Text, Char(64) | Yes | Independent region-level reference mask |
| `grain_mask_rle`, `grain_mask_rle_sha256` | Text, Char(64) | Yes | Optional independent footprint |
| `annotation_version` | Text | No | |
| `ai_labels_hidden` | Boolean | No | `CHECK (ai_labels_hidden)` — always true; records the blinding condition |
| `submitted_at` | DateTime | No | |

- **Constraints:** UK `(evaluator_id, reference_kernel_id, annotation_version)`.

#### `adjudications` — append-only, versioned (PCH-04)
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `reference_kernel_id` | Uuid | No | FK `reference_kernels` |
| `adjudication_version` | Integer | No | UK `(reference_kernel_id, adjudication_version)`; `CHECK (>= 1)` |
| `supersedes_adjudication_id` | Uuid | Yes | FK `adjudications` |
| `adjudicator_evaluator_id` | Uuid | No | FK `evaluators` (role `adjudicator`) |
| `adjudicated_is_chalky` | Boolean | No | |
| `reference_chalk_rle`, `reference_chalk_rle_sha256` | Text, Char(64) | Yes | |
| `reference_grain_pixels`, `reference_chalky_pixels` | BigInteger | Yes | |
| `reference_r_chalk` | Float | Yes | Same consistency `CHECK`s as kernel measurements |
| `notes` | Text | Yes | |
| `decided_at` | DateTime | No | |

The current answer is the highest version (a view, `current_adjudications`).

#### `instance_reference_matches` — append-only
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `run_id` | Uuid | No | FK `analysis_runs` |
| `matching_algorithm_version` | Text | No | |
| `predicted_instance_id` | Uuid | Yes | FK `predicted_instances` |
| `reference_kernel_id` | Uuid | Yes | FK `reference_kernels` |
| `match_status` | Text | No | `CHECK IN ('matched','unmatched_prediction','unmatched_reference')` with matching nullability `CHECK`s |
| `mask_iou` | Float | Yes | `[0,1]`; `CHECK (match_status <> 'matched' OR mask_iou >= 0.5)` (proposed threshold, pending sign-off) |
| `created_at` | DateTime | No | |

- **Constraints (partial unique indexes, portable):** UK `(run_id, matching_algorithm_version, predicted_instance_id) WHERE predicted_instance_id IS NOT NULL`; UK `(run_id, matching_algorithm_version, reference_kernel_id) WHERE reference_kernel_id IS NOT NULL` — one-to-one matching, with unmatched cases recorded explicitly.
- **Computation:** matching is performed by `grainvision_core` (or `ai-model` evaluation code); `api-server` persists the result.

### 7.J Edge Integration (server side)

#### `sync_inbox` — Gate 1 (P0) — append-only
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `device_id` | Uuid | No | FK `devices` |
| `idempotency_key` | Text | No | UK `(device_id, idempotency_key)` (PCH-08) |
| `payload_sha256` | Char(64) | No | |
| `event_type` | Text | No | `CHECK IN ('capture_pair_upload','analysis_run_upload','calibration_profile_upload')` |
| `image_pair_id` | Uuid | Yes | FK `image_pairs` |
| `run_id` | Uuid | Yes | FK `analysis_runs` |
| `committed_at` | DateTime | No | Only rows that were durably committed exist |

#### `sync_conflicts` — Gate 1 (P0) — mutable resolution fields only
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `device_id` | Uuid | No | FK `devices` |
| `idempotency_key` | Text | No | |
| `expected_payload_sha256` | Char(64) | No | From the existing inbox row |
| `received_payload_sha256` | Char(64) | No | |
| `received_payload_asset_sha256` | Char(64) | Yes | FK `assets` (kind `sync_payload`); quarantined copy for review |
| `received_at` | DateTime | No | |
| `resolution` | Text | No | `CHECK IN ('pending','rejected','accepted_as_new_key')`, default `pending` |
| `resolved_by_user_id` | Uuid | Yes | FK `users` |
| `resolved_at` | DateTime | Yes | |

### 7.K Reporting and Traceability

#### `audit_events` — Gate 1 (P0, small) — append-only
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `occurred_at` | DateTime | No | |
| `actor_type` | Text | No | `CHECK IN ('user','device','system')` |
| `actor_id` | Uuid | Yes | |
| `action` | Text | No | e.g. `user.login_failed`, `device.registered`, `device.credential_rotated`, `role.changed`, `evaluator.access_denied`, `sync.conflict_quarantined`, `export.generated` |
| `entity_type`, `entity_id` | Text | Yes | |
| `outcome` | Text | No | `CHECK IN ('success','denied','error')` |
| `request_id` | Text | Yes | Correlates with logs |
| `detail_json` | JSON | Yes | Non-secret context only |

---

## 8. Chalkiness Measurement Storage

### 8.1 What is stored, and why

For every top-level instance in a run, `kernel_measurements` stores the **integer evidence** (`grain_pixels`, `chalky_pixels`, `chalky_component_count`), the **derived values** produced by `grainvision_core` (`r_chalk`, `is_chalky_at_050`, `is_exact_zero`, severity band, borderline flag), the **validity** and **reason**, and the **clipped chalk mask**. The parent mask is on `predicted_instances`. The run carries model, configuration, calibration and registration provenance. From this, anyone can recompute `R_chalk` and the 50% label from pixels and masks, and check that the stored values agree.

**Union and clipping** are performed once, in `grainvision_core.quantification`. The database stores the *result* (`clipped_chalk_rle`, `chalky_pixels`) and keeps every child instance with its `association_status`, so double counting can be audited: `chalky_pixels` must equal the pixel count of `clipped_chalk_rle`, which is a subset of the parent mask (verified in tests, not in SQL).

### 8.2 Proposed `CHECK` constraints on `kernel_measurements`

These do **not** compute anything new; they reject rows that contradict the contract. They are portable to SQLite and PostgreSQL.

```sql
-- PROPOSED, UNEXECUTED, ILLUSTRATIVE. Final DDL is generated by Alembic in api-server.
-- 1. Non-negative evidence
CHECK (grain_pixels  IS NULL OR grain_pixels  >= 0),
CHECK (chalky_pixels IS NULL OR chalky_pixels >= 0),
CHECK (chalky_component_count IS NULL OR chalky_component_count >= 0),

-- 2. Eligibility and validity agree
CHECK (measurement_validity <> 'valid' OR is_eligible_for_chalkiness),
CHECK ((measurement_validity = 'excluded_class') = (NOT is_eligible_for_chalkiness
        AND grain_class IN ('paddy_admixture','foreign_matter','discolored','red'))),  -- OD-05 may revise

-- 3. Valid rows: complete, non-empty, chalk within grain, reason absent
CHECK (measurement_validity <> 'valid' OR (
         grain_pixels > 0                         -- zero grain pixels can never be valid
     AND chalky_pixels IS NOT NULL
     AND chalky_pixels <= grain_pixels            -- chalk cannot exceed its parent
     AND r_chalk IS NOT NULL AND is_chalky_at_050 IS NOT NULL
     AND is_exact_zero IS NOT NULL AND exploratory_severity_band IS NOT NULL
     AND is_borderline_040_060 IS NOT NULL
     AND invalid_reason IS NULL)),

-- 4. Invalid or ineligible rows: no ratio, no label, a reason is required (never 0.0)
CHECK (measurement_validity = 'valid' OR (
         r_chalk IS NULL AND is_chalky_at_050 IS NULL AND is_exact_zero IS NULL
     AND exploratory_severity_band IS NULL AND is_borderline_040_060 IS NULL
     AND chalky_pixels IS NULL AND chalky_component_count IS NULL
     AND clipped_chalk_rle IS NULL
     AND invalid_reason IS NOT NULL)),

-- 5. Stored label equals the exact integer rule (backstop, not a second implementation)
CHECK (measurement_validity <> 'valid' OR is_chalky_at_050 = (2 * chalky_pixels >= grain_pixels)),
CHECK (measurement_validity <> 'valid' OR is_exact_zero    = (chalky_pixels = 0)),
CHECK (measurement_validity <> 'valid' OR
       is_borderline_040_060 = (5 * chalky_pixels >= 2 * grain_pixels
                            AND 5 * chalky_pixels <= 3 * grain_pixels)),    -- PCH-11

-- 6. Stored ratio agrees with the counts (tolerance for float representation)
CHECK (r_chalk IS NULL OR (r_chalk >= 0 AND r_chalk <= 1
       AND abs(r_chalk * grain_pixels - chalky_pixels) <= 1e-6 * grain_pixels)),

-- 7. Severity band agrees with integer thresholds
CHECK (measurement_validity <> 'valid' OR exploratory_severity_band = CASE
         WHEN 4 * chalky_pixels <     grain_pixels THEN 'trace_or_clear'
         WHEN 2 * chalky_pixels <     grain_pixels THEN 'moderate'
         WHEN 4 * chalky_pixels < 3 * grain_pixels THEN 'high'
         ELSE 'severe' END)
```

**Why both the core and the database?** The core is the only place that *computes*. The database constraint is a tripwire: if a bug, a hand-written fixture or a malformed edge upload tries to store a contradictory row, the insert fails and the whole run publication rolls back. On SQLite, boolean comparisons evaluate to `0`/`1`, so the same expressions work on both engines (to be confirmed by the dual-engine migration test).

Calibration-dependent nulls (`length_mm`, `width_mm` must be null when the run's `calibration_valid` is false) span two tables, so they are enforced by the publish service and a test (`QA-SCI-04`).

### 8.3 Mask storage decision (OD-03)

| Option | Pros | Cons |
|---|---|---|
| **Inline compact RLE text in rows** (recommended) | Published atomically with the run in one transaction; no orphan files; simple backup; masks are small (a COCO compressed RLE for one kernel is typically well under a few KB because it scales with the kernel's outline, not the image area — to be measured on real data) | Larger database; must cap size |
| Content-addressed file per mask | Matches the contracts page wording | Hundreds of tiny files per run; publication spans DB and filesystem (orphans on crash) |
| One mask bundle file per run | Few files | Partial reads need custom indexing; still non-atomic |

**Recommendation:** inline, with a `length <= 65536` cap and a SHA-256 column. Exports may still inline RLE; nothing in `gv-kernel-v1.0` changes. This needs L1's agreement because the contracts page currently says "content-addressed mask references".

### 8.4 Where each rule is enforced

| Rule | `grainvision_core` | Pydantic (`contracts`) | Database | `api-server` service | Tests |
|---|---|---|---|---|---|
| `R_chalk`, union, clipping, association | **Computes** | | | Never recomputes | Golden fixtures in `ai-model` |
| Exact 0.50 label | **Computes** | Validates type | `CHECK` backstop | | `QA-SCI-01` both repos |
| Invalid → null + reason | **Decides** | Validates nullability | `CHECK` | | `QA-SCI-03` |
| Chalk ≤ grain; grain > 0 when valid | Computes | Validates | `CHECK` | | |
| Calibration nulls | Decides | Validates | | Verifies run/kernel agreement before commit | `QA-SCI-04` |
| Summary arithmetic | **Computes** | | Per-row `CHECK`s | Verifies against kernel rows | `QA-SCI-05`, `06` |
| Sweep | **Computes** from counts | | Append-only trigger | Read-only endpoint | `QA-SCI-07` |
| Immutability | | | Triggers + grants | No update code paths | Trigger tests |
| Non-overwrite across runs | | | New run per job; UK constraints | Reanalysis = new job key | `QA-API-02` |
| Exploratory threshold cannot touch official label | | | Append-only triggers | Sweep has no write path | `QA-SCI-07` |

---

## 9. Additional Defect Extensibility

### 9.1 Scope classification

| Tier | Classes / items | Status | Database treatment |
|---|---|---|---|
| 1. Primary research target | `chalky_region` nested in `milled_grain`; per-kernel `R_chalk` | Approved | Fully typed (`kernel_measurements`) |
| 2. Required supporting class | `milled_grain` (intact and eligible broken kernels; broken eligibility pending `REC-4`) | Approved, pending eligibility sign-off | Parent instances |
| 3. Exclusion / separation classes | `paddy_admixture`, `foreign_matter` (excluded from denominator); `discolored`, `red` (annotated to separate from chalk) | Approved as annotation classes (Research Design §7: "annotated only to help separate them from chalk") | `class_name`, `measurement_validity = 'excluded_class'` |
| 4. Future optional defect quantification | Broken-kernel percentage, discoloration severity, immature grains, damaged kernels | **Not approved.** Needs Human + Adviser approval | Extension boundary only (9.3) |

Broken, immature and damaged kernels are **not** classes in `gv-kernel-v1.0`. The predecessor's `broken`/`brewers` reclassification (length thresholds) and `damaged` class are not carried over.

### 9.2 Options for future defects

| Option | Validation | Queryability | Reproducibility | Verdict |
|---|---|---|---|---|
| A new column per defect on `kernel_measurements` | Strong | Easy | Good | Rejected: widens the core table, couples unrelated science, migration per defect |
| Generic JSON blob per kernel | Weak | Poor | Poor | Rejected: repeats the predecessor's `metrics` problem |
| Generic EAV (`name`, `value`) | Weak units and ranges | Awkward | Medium | Rejected for measurements |
| **Defect registry + typed measurement table** (recommended *if* approved) | Strong (definition fixes unit, method, range) | Good | Good | Recommended boundary |

### 9.3 Recommended extension boundary (not created now)

If a defect measurement is approved, add **two** tables in one migration:

- `defect_definitions` — `code` (UK), `measurement_method` (e.g. `pixel_ratio`, `length_ratio_to_reference`, `binary_presence`), `unit` (`ratio`, `mm`, `boolean`), `value_min`, `value_max`, `eligibility_rule_version`, `reference_standard`, `approved_decision_id` (link to the decision register).
- `defect_measurements` — `run_id`, `instance_id`, `defect_code` (FK), `measurement_validity`, `invalid_reason`, `numerator_px`, `denominator_px`, `value_numeric`, `value_boolean`, `confidence`, `region_rle`; UK `(run_id, instance_id, defect_code)`; `CHECK`s that the populated value column matches the definition's unit (enforced per definition in the service, with a small set of generic `CHECK`s).

Chalkiness stays in its own fixed, strongly typed table regardless. Different defects may need different methods, units, eligibility and standards; the chalkiness formula is never assumed to apply.

---

## 10. Count, Area and Weight Distinctions

### 10.1 Quantities

| Quantity | Definition | Stored? |
|---|---|---|
| Per-kernel projected chalky-area ratio | `r_chalk = chalky_pixels / grain_pixels` | Yes, per kernel |
| Count-based chalky-kernel percentage | `100 × chalky_kernel_count / eligible_valid_kernel_count` | Yes, per run |
| Mean per-kernel ratio | mean of valid `r_chalk` | Yes, per run |
| Area-weighted chalky percentage | `100 × Σchalky_px / Σgrain_px` within one comparable scale | Yes, per run; cross-run only stratified by scale |
| Gravimetric chalky percentage | Chalky-kernel weight / sample weight from a laboratory balance | **No.** Always `null` in API and exports |

### 10.2 Mass compatibility boundary (future, not created)

The Concept Proposal expects outputs that a separate gravimetric mass-estimation study can consume. GrainVision provides that through its exports (pixel counts, `length_mm`, `width_mm`, `px_per_mm`, masks). If integration is later approved:

- `gravimetric_measurements` — **measured** laboratory values: `sample_id`, `procedure_ref`, `reference_mass_g`, `chalky_mass_g`, `balance_id`, `measured_by`, `measured_at`, `provenance_ref`. Only this table could ever populate `official_gravimetric_chalky_pct`.
- `mass_estimates` — **estimated** values from an external model: `run_id`, `instance_id`, `estimated_mass_mg`, `estimation_method`, `model_ref`, `uncertainty_mg`.

The two are separate tables so a measured value and an estimate can never be confused, and "unavailable" is simply the absence of a row. No constant area-to-mass multiplier is ever used (predecessor P-02).

### 10.3 Lease timing detail (PCH-09)

On PostgreSQL, `CURRENT_TIMESTAMP` is the **transaction start time**. A publish transaction that inserts hundreds of kernel rows could therefore evaluate the lease against a stale clock. The proposed pattern:

1. Run inference **outside** any transaction.
2. Open the publish transaction. **First** statement: the fenced update
   `UPDATE job_queue SET status = 'succeeded', finished_at = db_now() WHERE id = :job_id AND status = 'running' AND worker_lease_id = :lease AND lease_generation = :gen AND lease_expires_at > db_now() RETURNING run_id`.
   If zero rows: roll back, discard the result.
3. Insert the run, instances and measurements; verify summaries; commit.

Holding the job row lock from step 2 means no sweeper can reclaim the job until the commit finishes (a concurrent reclaim waits, then re-reads the row as no longer `running`). `db_now()` compiles to `clock_timestamp()` on PostgreSQL and `strftime('%Y-%m-%d %H:%M:%f','now')` on SQLite, with lease timestamps stored in the same textual format on SQLite. On SQLite the publish transaction must start with `BEGIN IMMEDIATE` to take the write lock up front. Both behaviours are verified by the dual-engine lease tests the blueprint already requires.

---

## 11. Integrity, Security and Lifecycle

### 11.1 Deletion behaviour

| Rule | Detail |
|---|---|
| Evidence is never cascade-deleted | `ON DELETE RESTRICT` on every FK except `user_sessions.user_id` |
| Retire instead of delete | `users.deactivated_at`, `devices.retired_at`, `model_artifacts.retired_at`, `samples.archived_at` |
| Rights withdrawal (OD-10) | An admin procedure deletes the **file**, sets `assets.purged_at`, and records an `audit_events` row. Rows that reference the hash remain so the history stays honest ("this run used an image that has since been purged"). Requires a human decision on whether runs derived from purged data must also be suppressed from exports. |

### 11.2 Immutability enforcement

Append-only tables: `assets`, `image_pairs`, `calibration_profiles`, `analysis_runs`, `predicted_instances`, `kernel_measurements`, `reference_kernels`, `evaluator_submissions`, `adjudications`, `instance_reference_matches`, `sync_inbox`, `audit_events`, `dataset_versions`, `evaluation_reports`, `evaluation_metrics` (plus `model_artifacts` except `retired_at`, and `assets` except `purged_at`).

```sql
-- PROPOSED, UNEXECUTED. PostgreSQL variant.
CREATE FUNCTION gv_reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'table % is append-only', TG_TABLE_NAME; END $$;
CREATE TRIGGER kernel_measurements_append_only
  BEFORE UPDATE OR DELETE ON kernel_measurements
  FOR EACH ROW EXECUTE FUNCTION gv_reject_mutation();

-- PROPOSED, UNEXECUTED. SQLite variant (one trigger per operation).
CREATE TRIGGER kernel_measurements_no_update BEFORE UPDATE ON kernel_measurements
BEGIN SELECT RAISE(ABORT, 'kernel_measurements is append-only'); END;
CREATE TRIGGER kernel_measurements_no_delete BEFORE DELETE ON kernel_measurements
BEGIN SELECT RAISE(ABORT, 'kernel_measurements is append-only'); END;
```

On PostgreSQL, two database roles add a second layer: a **migration owner** role (DDL) and an **application** role with `SELECT, INSERT` only on append-only tables and `UPDATE` only on the mutable ones. SQLite has no roles; there the triggers plus file permissions apply.

### 11.3 Security considerations

- Only `api-server` connects to the central database. No browser or edge device holds database credentials. (Edge devices hold only their own device secret and their local SQLite file.)
- Secrets stored as hashes only: user passwords (Argon2id), session tokens (SHA-256), device secrets (HMAC-SHA256 with a pepper held in configuration).
- Prediction-bearing tables (`analysis_runs`, `predicted_instances`, `kernel_measurements`, `instance_reference_matches`, `evaluation_metrics`) are never returned to the `evaluator` role; enforcement is in the API (Section 6 of `003`).
- JSON columns never contain credentials, local file paths or personal data beyond display names.
- Backups: nightly `pg_dump` of the central database **plus** a copy of the content-addressed store; the hash registry makes restore verification mechanical (re-hash every file). SQLite: online `.backup` or file copy after a WAL checkpoint. Backup scope and retention: OD-10.

---

## 12. Edge Synchronization Implications

| Concern | Design |
|---|---|
| Identity | Session, pair and (Gate 4) run IDs are UUIDs generated on the device, so the server stores them as-is. **No local-to-central ID mapping table is needed.** Device IDs are issued by the server at registration. |
| Assets | Uploaded by hash before the sync event (`PUT /v1/edge/assets/{sha256}`, proposed in `003`). Re-uploading the same bytes is naturally idempotent. The event is accepted only if every referenced hash exists and verifies. |
| Capture before run | `capture_pair_upload` creates `capture_sessions` (if new) and `image_pairs` with `ingested_via = 'edge_sync'`. No run is required. |
| Replay | Same `(device_id, idempotency_key)` and same `payload_sha256` → `200`, no new rows. |
| Conflict | Same key, different digest → `409`, row in `sync_conflicts`, payload kept as a `sync_payload` asset for review. |
| Durable acknowledgement | The response is sent only after the database commit **and** the file-store fsync. |
| Hybrid Bridge (Gate 2) | The server runs inference on synced pairs; runs record `inference_location = 'hybrid_host_api'` while the session records the legacy device as acquisition source. |
| Local edge inference (Gate 4) | `analysis_run_upload` imports a run computed on the Pi (`origin = 'edge_import'`, `inference_location = 'local_edge_pi5'`), validated with `grainvision_core.contracts` and the same `CHECK`s, **not** recomputed by the server. |
| Edge schema ownership | `edge-client` owns its SQLite schema (captures, `sync_outbox`, local runs). Compatibility is defined by the **wire contract** (`gv-kernel-v1.0` + sync envelope), not by sharing DDL across repositories. The edge may reuse the same column names and `CHECK`s for consistency. |

---

## 13. Entity Relationship Diagrams

### 13.1 Software MVP (Gate 1) — beginner-friendly

```mermaid
erDiagram
    CULTIVARS ||--o{ SAMPLES : "classifies"
    SAMPLES ||--o{ CAPTURE_SESSIONS : "is captured in"
    DEVICES ||--o{ CAPTURE_SESSIONS : "captures"
    CAPTURE_SESSIONS ||--|{ IMAGE_PAIRS : "contains"
    ASSETS ||--o{ IMAGE_PAIRS : "stores RGB and NIR originals"
    IMAGE_PAIRS ||--o{ JOB_QUEUE : "is queued for analysis"
    MODEL_ARTIFACTS ||--o{ JOB_QUEUE : "is requested by"
    JOB_QUEUE ||--o| ANALYSIS_RUNS : "publishes at most one"
    IMAGE_PAIRS ||--o{ ANALYSIS_RUNS : "is analysed by"
    ANALYSIS_RUNS ||--|{ PREDICTED_INSTANCES : "contains masks"
    ANALYSIS_RUNS ||--o{ KERNEL_MEASUREMENTS : "contains"
    PREDICTED_INSTANCES ||--o| KERNEL_MEASUREMENTS : "is measured as"

    SAMPLES {
        uuid id PK
        text sample_code UK
        uuid cultivar_id FK
    }
    IMAGE_PAIRS {
        uuid id PK
        uuid session_id FK
        char rgb_sha256 FK
        char nir_sha256 FK
        text qc_status
    }
    ANALYSIS_RUNS {
        uuid id PK
        uuid job_id FK
        uuid image_pair_id FK
        uuid model_artifact_id FK
        text quantification_paradigm
        float count_chalky_pct
        float mean_r_chalk
    }
    KERNEL_MEASUREMENTS {
        uuid id PK
        uuid run_id FK
        uuid instance_id FK
        text measurement_validity
        bigint grain_pixels
        bigint chalky_pixels
        float r_chalk
        bool is_chalky_at_050
    }
```

**How to read it.** A *sample* (bag of rice) is photographed in one or more *sessions*; each session holds *image pairs*, whose two original files are *assets* identified by SHA-256. To analyse a pair, the API creates a *job* naming a *model artifact*; the worker publishes at most one *analysis run* per job. A run contains *predicted instances* (kernel and chalk masks) and one *kernel measurement* per kernel. Users, devices' credentials, calibration, attempts, sync and audit tables are omitted here for clarity.

### 13.2 Complete proposed logical schema

```mermaid
erDiagram
    USERS ||--o{ USER_SESSIONS : "logs in"
    USERS ||--o| EVALUATORS : "may be"
    DEVICES ||--o{ DEVICE_CREDENTIALS : "authenticates with"
    DEVICES ||--o{ CALIBRATION_PROFILES : "is calibrated by"
    CULTIVARS ||--o{ SAMPLES : "classifies"
    SAMPLES ||--o{ CAPTURE_SESSIONS : "spans"
    DEVICES ||--o{ CAPTURE_SESSIONS : "acquires"
    CAPTURE_SESSIONS ||--|{ IMAGE_PAIRS : "records"
    ASSETS ||--o{ IMAGE_PAIRS : "original bytes"
    ASSETS ||--o{ MODEL_ARTIFACTS : "weights"
    IMAGE_PAIRS ||--o{ JOB_QUEUE : "enqueued"
    MODEL_ARTIFACTS ||--o{ JOB_QUEUE : "requested"
    JOB_QUEUE ||--|{ JOB_ATTEMPTS : "attempted"
    JOB_QUEUE ||--o| ANALYSIS_RUNS : "publishes once"
    IMAGE_PAIRS ||--o{ ANALYSIS_RUNS : "analysed by"
    MODEL_ARTIFACTS ||--o{ ANALYSIS_RUNS : "executed with"
    CALIBRATION_PROFILES o|--o{ ANALYSIS_RUNS : "scales"
    ANALYSIS_RUNS o|--o{ ANALYSIS_RUNS : "P2 reuses parent masks"
    ANALYSIS_RUNS ||--|{ PREDICTED_INSTANCES : "outputs"
    PREDICTED_INSTANCES o|--o{ PREDICTED_INSTANCES : "parent of chalk child"
    PREDICTED_INSTANCES ||--o{ KERNEL_MEASUREMENTS : "measured"
    ANALYSIS_RUNS ||--o{ KERNEL_MEASUREMENTS : "contains"
    DEVICES ||--o{ SYNC_INBOX : "uploads"
    SYNC_INBOX o|--o{ IMAGE_PAIRS : "delivered"
    SYNC_INBOX o|--o| ANALYSIS_RUNS : "delivered edge run"
    DEVICES ||--o{ SYNC_CONFLICTS : "conflicts"
    IMAGE_PAIRS ||--o{ REFERENCE_KERNELS : "reference footprints"
    EVALUATORS ||--o{ EVALUATOR_ASSIGNMENTS : "assigned"
    IMAGE_PAIRS ||--o{ EVALUATOR_ASSIGNMENTS : "assigned for"
    EVALUATOR_ASSIGNMENTS ||--o{ EVALUATOR_SUBMISSIONS : "yields"
    REFERENCE_KERNELS ||--o{ EVALUATOR_SUBMISSIONS : "judged"
    REFERENCE_KERNELS ||--o{ ADJUDICATIONS : "adjudicated"
    ANALYSIS_RUNS ||--o{ INSTANCE_REFERENCE_MATCHES : "evaluated"
    PREDICTED_INSTANCES o|--o{ INSTANCE_REFERENCE_MATCHES : "matched pred"
    REFERENCE_KERNELS o|--o{ INSTANCE_REFERENCE_MATCHES : "matched ref"
    ASSETS ||--o{ DATASET_VERSIONS : "manifest"
    DATASET_VERSIONS ||--o{ EVALUATION_REPORTS : "evaluated on"
    EVALUATION_REPORTS ||--|{ EVALUATION_METRICS : "reports"
    MODEL_ARTIFACTS o|--o{ EVALUATION_METRICS : "measured model"
```

### 13.3 Relationship summary (text)

| Relationship | Cardinality | Meaning and deletion behaviour |
|---|---|---|
| Cultivar → samples | 1 to many (optional) | Pilot samples may have no cultivar. Restrict. |
| Sample → capture sessions | 1 to many | A physical lot can be photographed many times. Restrict. |
| Device → capture sessions | 1 to many (optional) | Replay sessions may have no device. Restrict. |
| Session → image pairs | 1 to at least 1 | Restrict. |
| Asset → image pairs | 1 to many | The same bytes could in principle be referenced twice; originals are never deleted. |
| Image pair → jobs, runs | 1 to many | Many models, configurations and paradigms may analyse one pair. |
| Job → run | 1 to 0..1 | Exactly one published run per successful job; failed jobs publish nothing. |
| Run → run (P2 source) | optional self-reference | A Paradigm 2 run may reuse the parent masks of a Stage-1 run (OD-04). |
| Run → instances → measurements | 1 to many; instance 1 to 0..1 per paradigm | Kernel IDs are **run-scoped**; independent runs never share kernel IDs. |
| Instance → child instances | self-reference | Assigned `chalky_region` children point to their parent kernel. |
| Image pair → reference kernels | 1 to many | Reference kernels are the run-independent anchor. **Cross-run correspondence** is expressed only through `instance_reference_matches` (each run matched to the same reference kernels), never by assuming equal kernel indices. |
| Evaluator → assignments → submissions | 1 to many | Submissions are immutable; adjudications are versioned. |
| Device → sync inbox / conflicts | 1 to many | Receipts and quarantine. |
| Dataset version → reports → metrics | 1 to many | Benchmarks for `/v1/benchmarks`. |

---

## 14. Data Ownership

| Data | Created by | Owned (authoritative) by | Consumers |
|---|---|---|---|
| Original images | `edge-client` or uploader | `api-server` store (central); `edge-client` store (local) | All |
| Kernel measurements, masks, summaries | `grainvision_core` (computation) | `api-server` database (persistence) | `web-dashboard`, exports, `ai-model` research |
| Contract types and serializers | `ai-model` (`grainvision_core.contracts`) | `ai-model` | `api-server`, `edge-client` |
| Schema and migrations | `api-server` | `api-server` | — |
| Dataset split manifests, training manifests, evaluation reports | `ai-model` | `ai-model` (files) | `api-server` (references and imported metrics) |
| Reference annotations and evaluator judgments | Human evaluators via `web-dashboard` | `api-server` database | `ai-model` (`GV-AI-05`) |
| Calibration profiles | `grainvision_core.calibration` via `edge-client` workflow | `api-server` (central copy) | All |

---

## 15. MVP vs Later Scope

| Scope | Tables |
|---|---|
| **Gate 0 (`GV-ARCH-03`)** | Migrations for all Gate 1 tables exist and pass on both engines with fixtures; no Gate 3A tables required |
| **Gate 1 (`GV-API-01`, `GV-API-02`) — 19 tables** | `users`, `user_sessions`, `devices`, `device_credentials`, `cultivars`, `samples`, `capture_sessions`, `assets`, `image_pairs`, `calibration_profiles`, `model_artifacts`, `job_queue`, `job_attempts`, `analysis_runs`, `predicted_instances`, `kernel_measurements`, `sync_inbox`, `sync_conflicts`, `audit_events` |
| **Standalone Edge MVP** | Nothing new centrally (edge owns its SQLite schema) |
| **Gate 2** | No new tables; uses `devices`, `sync_*`, `inference_location = 'hybrid_host_api'` |
| **Gate 3A (`GV-API-03`) — 9 tables** | `evaluators`, `evaluator_assignments`, `reference_kernels`, `evaluator_submissions`, `adjudications`, `instance_reference_matches`, `dataset_versions`, `evaluation_reports`, `evaluation_metrics` |
| **Gate 3B** | No new tables (vocabulary already includes supplementary families) |
| **Gate 4** | No new tables (`origin = 'edge_import'` already supported) |
| **Not created without approval** | `defect_definitions`, `defect_measurements`, `gravimetric_measurements`, `mass_estimates`, `device_telemetry`, `sample_aggregates` |

---

## 16. Migration Roadmap (proposed Alembic revisions in `api-server`)

| # | Revision | Contents | Gate | Depends on |
|---|---|---|---|---|
| R0 | `0001_baseline_identity` | `users`, `user_sessions`, `devices`, `device_credentials`, `audit_events` | Gate 0 | Pre-start decisions OD-02 |
| R1 | `0002_samples_capture` | `cultivars`, `samples`, `assets`, `capture_sessions`, `image_pairs`, `calibration_profiles` | Gate 0 | R0 |
| R2 | `0003_models_jobs` | `model_artifacts`, `job_queue`, `job_attempts` | Gate 0 | R1 |
| R3 | `0004_runs_measurements` | `analysis_runs`, `predicted_instances`, `kernel_measurements` + scientific `CHECK`s | Gate 0 | R2; `gv-kernel-v1.0` frozen (`GV-ARCH-02`); OD-03, OD-05 |
| R4 | `0005_sync` | `sync_inbox`, `sync_conflicts` | Gate 0 | R1 |
| R5 | `0006_immutability` | Dialect-specific append-only triggers; PostgreSQL role grants (separate script) | Gate 0 | R1–R4 |
| R6 | `0101_evaluation` | Gate 3A human-evaluation tables | Gate 3A | Evaluator protocol frozen; OD-09 |
| R7 | `0102_benchmarks` | `dataset_versions`, `evaluation_reports`, `evaluation_metrics` | Gate 3A | `ai-model` report format |

**Rules.** One linear Alembic history. Every revision has a tested `downgrade()` for **pre-release** use only; once real research data exists, recovery is "restore from backup + roll forward", never a destructive downgrade. SQLite revisions use Alembic batch mode. CI applies `upgrade head` and `downgrade base` on empty SQLite and PostgreSQL, then runs a metadata-vs-database comparison (`alembic check` or equivalent) so models and migrations cannot drift (predecessor M-1, M-2). Vocabulary extensions (for example a new `inference_location`) are small dedicated revisions.

**Test data.** Synthetic golden fixtures from `grainvision_core` (`0%`, exact `50%`, `100%`, multi-spot union, invalid/null, missing NIR, failed ECC, invalid calibration) loaded through the real publish path; never real research images in the repository.

**Indexing strategy.** Start with the indexes listed per table (all on FK and access paths that the endpoints use). Add others only from measured slow queries on realistic volumes.

---

## 17. Proposed Decisions (for approval)

| ID | Decision proposed |
|---|---|
| PD-01 | PostgreSQL (central) + SQLite WAL (edge/local) via SQLAlchemy 2.0 + Alembic, as ADR-2; local Docker PostgreSQL for Gates 0–2. |
| PD-02 | Supabase is not required; if used, only as a plain PostgreSQL host with the Data API disabled. |
| PD-03 | Adopt PCH-01 to PCH-12 above. |
| PD-04 | Append-only enforcement with triggers (both engines) and PostgreSQL role grants. |
| PD-05 | Producer-generated UUIDv4 identifiers; no ID mapping tables. |
| PD-06 | Scientific values computed only in `grainvision_core`; database `CHECK`s as backstops. |

## 18. Open Questions

| ID | Question | Owner | Blocks |
|---|---|---|---|
| OD-01 | Central PostgreSQL host after Gate 2 (local, managed, Supabase-as-PostgreSQL)? | Project Owner + Backend | Nothing before Gate 3A multi-site use |
| OD-02 | User authentication: local accounts in `api-server` (recommended) vs Supabase Auth vs institutional OIDC? | Project Owner + Backend | R0 |
| OD-03 | Masks inline (recommended) vs content-addressed files? (contract wording conflict PC-MASK) | L1 + Backend | R3 |
| OD-04 | Paradigm 2: does a P2 run reference a Stage-1 run's parent masks (`parent_masks_source_run_id`), or produce its own grain masks? | L1/L2 | R3 (column is nullable either way) |
| OD-05 | Validity for truncated/degenerate `milled_grain` (eligible + `invalid_geometry`, or ineligible + new value)? (PC-ELIG) | L1; `REC-4` | Exact `CHECK` #2 |
| OD-06 | Definition of a sample-level result across pairs and sessions (PC-SUMMARY) | L2 + Research Adviser | Gate 3A statistics; dashboard sample view |
| OD-07 | Accepted original formats, bit depth (8- vs 16-bit NIR), maximum size and dimensions | L1/L2 + Shared Edge | Upload validation |
| OD-08 | Accept PCH-03 (cultivar only on samples)? | L1 + Backend | R1 |
| OD-09 | Accept PCH-04/05 (adjudication split, assignments)? | L2 + Backend | R6 |
| OD-10 | Retention, backup scope and purge procedure on dataset-rights withdrawal | Project Owner + Data Custodian | Before research data is stored |
| OD-11 | Organization and repository names (PC-ORG) | Project Owner | Documentation links |
| OD-12 | Is structured sample provenance (region, farm, harvest date) required by the cultivar protocol? | Project Owner + Research Adviser | R1 (additive later) |
| OD-13 | `POST /v1/runs` with a reused key and different body → `409` (proposed)? | Backend + Frontend | OpenAPI freeze |
| OD-14 | Exact `inference_location` vocabulary (contracts lists examples "etc.") | L1 | R3 |

## 19. Acceptance Criteria for this Plan

- [ ] Every one of the blueprint's 17 logical entities is present or explicitly re-homed (PCH-02), with canonical field names preserved.
- [ ] Every `gv-kernel-v1.0` field maps to exactly one stored column or a documented derivation (Section 7.E).
- [ ] Every `QA-SCI-*` and `QA-API-*` oracle maps to a table and an enforcement point (Section 2).
- [ ] No measurement used in a calculation is stored only in JSON.
- [ ] No cascade deletes on evidence; append-only tables identified.
- [ ] MVP (19 tables) is separable from Gate 3A (9 tables) and from future boundaries (not created).
- [ ] Every deviation from the blueprint is listed (PCH-01–12) with an owner.
- [ ] Open decisions have named owners and the gate they block.
- [ ] Independent review (Codex) completed and reconciled; human approval recorded before any migration is written.
