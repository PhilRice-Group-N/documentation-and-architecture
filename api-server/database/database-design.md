# Database Design

> **Status: PROPOSED — not approved for implementation unless listed as authorized in the README status table. Nothing described here is implemented. Platform choices SB-01, SB-04, SB-07, SB-08, PD-01 and PD-05 are human-approved (2026-12-03).**
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); owner decisions recorded in [`026`](../plans/026-m1-owner-decision-record.md) (Package L); not implementation-authorized.
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/002`](../plans/002-database-schema-plan.md) (revision 3, `8a012f2`) §0–§6, §9, §10.1–10.2, §12, §14–§15; [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03). Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

This page explains **what the GrainVision database is for, which platform it runs on, and how it is organised**. Table-by-table detail is in [`data-dictionary.md`](data-dictionary.md); rules that protect scientific evidence are in [`constraints-and-scientific-integrity.md`](constraints-and-scientific-integrity.md).

## 0. Plain-English Overview

GrainVision's database has one job: **keep every scientific result traceable to the exact images, calibration, model and code that produced it, and never lose or silently change that evidence.**

Think of it as five layers, each pointing to the one before it:

1. **Things in the real world** — a physical rice *sample* (one bag or lot), its *cultivar*, the *device* that photographed it, and the *calibration* of that device.
2. **Photographs** — a *capture session* of a sample produces *image pairs*; each pair points to two original files (RGB and NIR) stored by their SHA-256 fingerprint. Files never change once stored.
3. **Analyses** — a *job* asks the worker to analyse one image pair with one model and one configuration. When it succeeds it publishes exactly one *analysis run*. A run is never edited; analysing again creates a new run.
4. **Measurements** — a run contains *predicted instances* (kernel masks and chalk masks) and one *kernel measurement* per kernel: pixel counts, ratio, the exact 50% label, and — if something went wrong — an explicit "invalid" state with a reason instead of a fake zero.
5. **Research evidence** (Gate 3A) — human evaluators' blinded judgments, adjudicated reference answers, matches between AI kernels and reference kernels, and imported evaluation reports.

Large files (images, model weights, manifests) live in a **content-addressed file store**, not inside database rows. The database stores their fingerprints. Kernel masks are small and are stored inline (Section 8.3 explains why).

The same schema must run on **SQLite in WAL mode** (an offline edge station or a developer laptop) and **PostgreSQL** (the central server: Supabase-hosted for shared development, Docker for tests), as decided in ADR-2 and SB-01.

Large files on the central server live in a **private Supabase Storage bucket**, still named by SHA-256 (SB-03).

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

## 2. Requirements Traceability

| Requirement | Tables / mechanism | Enforced by | QA oracle |
|---|---|---|---|
| Exact half is chalky (`2*c >= g`) | `kernel_measurements.is_chalky_at_050` | **Computed** by `grainvision_core`; **checked** by DB `CHECK` | `QA-SCI-01` |
| Multi-spot chalk counted once | `kernel_measurements.chalky_pixels` from clipped union; `clipped_chalk_rle` | Computed by core; DB checks `chalky_pixels <= grain_pixels` | `QA-SCI-02` |
| Invalid → `null` + reason, never `0.0` | `measurement_validity`, `invalid_reason`, nullable ratio/label columns | Core + Pydantic + DB `CHECK` | `QA-SCI-03` |
| Calibration invalid → `length_mm`, `width_mm` null | `analysis_runs.calibration_valid`, `kernel_measurements.length_mm` | Core + DB `CHECK` via run-level flag (service-verified; cross-table) | `QA-SCI-05` `[CX-18]` |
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

## 3. Database Platform (revised by `010`)

| Piece | Role in GrainVision | Status |
|---|---|---|
| **PostgreSQL** | Central database engine | Approved (PD-01, ADR-2) |
| **Supabase (hosted)** | Hosts the **shared development** PostgreSQL (project `rorrrqisjaaskztsdcdx`), plus Auth (people) and Storage (central files) | Approved (SB-01, SB-02, SB-03); project configuration **not yet verified** |
| **Docker PostgreSQL** | Local development and all automated tests; same major version as the Supabase project once known | Approved (OD-B07, as narrowed by SB-01) |
| **SQLite (WAL)** | Edge devices and offline single stations; also a test engine | Approved (PD-01, ADR-2) |
| **SQLAlchemy 2.0 (sync) + Alembic** | Data access and the **only** schema-change mechanism | Approved (ADR-2, SB-07) |

What stays the same whatever the host: the schema is portable across SQLite and PostgreSQL, no Supabase-only object is referenced by GrainVision tables (no FK to `auth.users`, no `storage.*` objects), and no client other than `api-server` reaches the tables. Supabase-specific settings (Data API off, RLS, grants, pooler connection) are described in [`security-and-asset-storage.md`](security-and-asset-storage.md) and [`../architecture/supabase-integration.md`](../architecture/supabase-integration.md).

Plan limits (Free plan: 500 MB database, 1 GB storage, 50 MB per file, pause after a week idle, no backups) restrict the shared project to **synthetic and explicitly authorized pilot data** until SB-05 is decided with the adviser.


## 4. Proposed Changes Relative to the Blueprint Logical Model

The blueprint's contracts page defines 17 logical entities. This plan keeps all of them and their canonical field names. The changes below are **proposals** that need the contract owners' agreement; none is applied silently.

| ID | Proposed change | Why | Needs agreement from |
|---|---|---|---|
| **PCH-01** | `assets` becomes a **content-addressed registry keyed by `sha256`**, referenced by typed columns (`image_pairs.rgb_sha256`, `analysis_runs.registered_nir_sha256`, `model_artifacts.sha256`, …) instead of carrying `image_pair_id`. | Derived run artifacts, model weights and manifests are also content-addressed but do not belong to an image pair. The blueprint already names `IMAGE_PAIRS.rgb_sha256`/`nir_sha256`, so this is the same idea made consistent. | L1 + Backend |
| **PCH-02** | Server keeps **`sync_inbox`** and **`sync_conflicts`**. `SYNC_OUTBOX` stays an **edge-client** table. | The blueprint ERD draws `SYNC_OUTBOX` inside the central model, but an outbox is the sender's queue. The server needs a receipt log and a quarantine. | Backend + Shared Edge |
| **PCH-03** | Drop `cultivar_id` from `capture_sessions`; the cultivar belongs to the physical `samples` row only. `POST /v1/sessions` may still accept `cultivar_id` and must reject a mismatch. | Two copies can disagree. A physical lot has one cultivar. | L1 + Backend |
| **PCH-04** | Split adjudication out of `reference_kernels` into an append-only **`adjudications`** table. | Master §7.4 requires retaining "each original annotation and adjudicated version"; a mutable `adjudicated_is_chalky` column on the footprint row cannot do that. | L2 + Backend |
| **PCH-05** | Add **`evaluator_assignments`**. | Contracts §4.4 returns an `assignment_id` and requires assignment-scoped access, but no entity holds assignments. | Backend |
| **PCH-06** | Add **`users`** (Supabase-linked, see `010`), ~~`user_sessions`~~ (removed by `010`), **`device_credentials`**, **`job_attempts`**, **`audit_events`**. | Authentication, credential rotation, "attempt history" (BE-OBJ-03 DoD) and security auditing need somewhere to live. | Backend |
| **PCH-07** | On `analysis_runs`: move `idempotency_key` to `job_queue`/`sync_inbox` only; make `job_id` nullable for runs imported from an edge device; add `sum_valid_grain_pixels`, `sum_valid_chalky_pixels`, `detected_count`, `parent_masks_source_run_id`. | One source of truth for idempotency; Gate 4 edge-computed runs have no server job; sums make cross-run pooling reproducible without rescanning kernels. | Backend + L1 |
| **PCH-08** | Sync idempotency keys are unique **per device**: `UNIQUE(device_id, idempotency_key)`. | Prevents one device's key colliding with, or probing, another device's records. | Backend + Shared Edge |
| **PCH-09** | Lease deadlines are stored as **integer UTC epoch milliseconds** computed by the database (`db_now_ms()`), the job row's write lock is taken **before** the time comparison, and publication **fences first**: lock, fenced `UPDATE`, then inserts, all in one transaction. `[CX-01]` | Keeps the blueprint's "current live lease at database decision time" true even when inserting many kernel rows takes time, and gives both engines the same exact integer comparison. See Section 10.3. | Backend (refines, does not contradict, the blueprint) |
| **PCH-10** | Add **`dataset_versions`**, **`evaluation_reports`**, **`evaluation_metrics`** (Gate 3A). | `GET /v1/benchmarks` needs data that `ai-model` produces offline; there is no entity for it. | L2 + Backend |
| **PCH-11** | *Suggestion to the contract owner:* compute `is_borderline_040_060` and the sweep with integer arithmetic (`5*c >= 2*g AND 5*c <= 3*g`; `100*c >= k*g`). | Mathematically identical to `0.40 <= r <= 0.60` but immune to floating-point edge cases, matching the exact-integer philosophy of the 0.50 rule. | L1 (owner of `gv-kernel-v1.0`) |
| **PCH-12** | Store kernel and chalk masks **inline** as compact COCO RLE text with a SHA-256 column (see OD-03). The baseline wording (content-addressed mask references) **remains in force until OD-03 is decided**. `[CX-19]` | Atomic publication of a run with its masks; no thousands of tiny files per run. | L1 + Backend |
| **PCH-13** | Add **`run_seals`**: the last row written by the publish (or import) transaction. It binds the frozen run manifest and the frozen JSON/CSV export bytes, and insert triggers reject any instance or measurement for a run that is already sealed. Runs snapshot `schema_version`, `sample_id` and the cultivar code at publication. `[CX-05]` | Immutable run rows alone do not freeze an export; a sealed byte-identical export does. | L1 + Backend |
| **PCH-14** | `model_artifacts` is identified by an **artifact identity hash** over the arm manifest (ordered primary and secondary weight hashes, class map, input specification), not by the primary weight hash alone. `[CX-04]` | Models A and C may legitimately share the same RGB-branch bytes; the controlled A–D comparison needs both records. | L1 + Backend |
| **PCH-15** | `assets` records bytes only; the **role** of a file (original RGB, registered NIR, weights …) is given by the referencing column, not by a single `kind` on the asset. `[CX-19]` | Identical bytes can serve two roles (for example an identity-warp registered NIR equal to the original). | Backend |
| **PCH-16** | Break the two foreign-key cycles of revision 1: `image_pairs` no longer references `sync_inbox` (the receipt references the pair), and `job_queue.parent_masks_source_run_id` is validated by the service at enqueue instead of by a foreign key (the run's own FK enforces it at publication). `[CX-02]` | With immediate FKs and append-only rows, neither row of a cycle could be inserted first. | Backend |

## 5. Entity Overview

### 5.1 Domain map

| Domain | Tables | Gate |
|---|---|---|
| A. Identity and access | `users`, `devices`, `device_credentials`, `evaluators` (people log in through Supabase Auth; no session table) | Gate 1 (evaluators: 3A) |
| B. Sample management | `cultivars`, `samples` | Gate 1 |
| C. Image acquisition | `capture_sessions`, `image_pairs`, `assets`, `calibration_profiles` | Gate 1 |
| D. Analysis and inference | `model_artifacts`, `job_queue`, `job_attempts`, `analysis_runs` | Gate 1 |
| E. Kernel-level measurement | `predicted_instances`, `kernel_measurements` | Gate 1 |
| F. Additional defects | Class vocabulary on `predicted_instances`; future `defect_measurements` (not created) | Gate 1 vocabulary; future table |
| G. Sample-level results | Run-level summary columns on `analysis_runs`; cross-run aggregation as a **derived query** | Gate 1 |
| H. Research experiments | `dataset_versions`, `evaluation_reports`, `evaluation_metrics` | Gate 3A |
| I. Human evaluation | `evaluator_assignments`, `reference_kernels`, `evaluator_submissions`, `adjudications`, `adjudication_inputs`, `instance_reference_matches` | Gate 3A |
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

## 6. Conventions

| Convention | Rule |
|---|---|
| Table names | `snake_case`, plural (`analysis_runs`) |
| Primary keys | `id`, SQLAlchemy `Uuid` (native `uuid` on PostgreSQL, `CHAR(32)` on SQLite). **Generated by the producer** (server or edge device) with UUIDv4, so records created offline never need ID remapping. `assets` is the exception: its key is the SHA-256 hex string. |
| Foreign keys | `<entity>_id`; default `ON DELETE RESTRICT`. **No cascading deletes anywhere** (the only cascade in revision 3, `user_sessions`, was removed with that table). |
| Times | `DateTime(timezone=True)`; always UTC. SQLite stores ISO-8601 text; the application normalizes to UTC. **Exception `[CX-01]`:** lease and retry deadlines (`job_queue.lease_expires_at_ms`, `next_attempt_at_ms`) are `BigInteger` UTC epoch milliseconds written and compared only through the database expression `db_now_ms()` (Section 10.3), so no text-time arithmetic is ever performed. |
| Booleans | SQLAlchemy `Boolean(create_constraint=True)` so SQLite receives an explicit `CHECK (col IN (0,1))` (SQLAlchemy 2.0 does not emit it by default). `[CX-15]` |
| Pixel counts | `BigInteger`, additionally bounded `CHECK (col <= 2147483647)` (far above any accepted image size, `GV_MAX_IMAGE_PIXELS`), so `100 * chalky_pixels` and `5 * chalky_pixels` provably fit in 64 bits. The publish service also checks counts against the pair's `width_px * height_px`. `[CX-15]` |
| Ratios | `Float` (double precision); unitless `[0, 1]`. Percentages `[0, 100]`. |
| Vocabularies | `TEXT` + `CHECK (col IN (…))` for every controlled vocabulary. Values match `gv-kernel-v1.0` exactly. Extending a vocabulary is a migration (SQLite uses Alembic batch mode). |
| JSON | SQLAlchemy `JSON` with a PostgreSQL `JSONB` variant. **Only** for validated, non-essential payloads (runtime configuration snapshot, camera telemetry, QC diagnostics, audit detail). No measurement used in a calculation is stored only in JSON. |
| Hash columns | `CHAR(64)` lowercase hex. `CHECK` per dialect `[CX-15]`: PostgreSQL `col ~ '^[0-9a-f]{64}$'`; SQLite `length(col) = 64 AND col NOT GLOB '*[^0-9a-f]*'`. Every hash-to-path conversion re-validates the same pattern. |
| Mutability | Each table is labelled **append-only**, **write-once state machine**, or **mutable**. Append-only tables get `BEFORE UPDATE/DELETE` triggers on both engines (Section 11.2). |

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

## 12. Edge Synchronization Implications

| Concern | Design |
|---|---|
| Identity | Session, pair and (Gate 4) run IDs are UUIDs generated on the device, so the server stores them as-is. **No local-to-central ID mapping table is needed.** Device IDs are issued by the server at registration. **Samples** must already exist centrally (pulled before going offline); offline creation of new lots is OD-16 `[CX-09]`. |
| Assets | Uploaded by hash before the sync event (`PUT /v1/edge/assets/{sha256}`, proposed in `003`). Re-uploading the same bytes is naturally idempotent. The event is accepted only if every referenced hash exists and verifies. |
| Capture before run | `capture_pair_upload` creates `capture_sessions` (if new) and `image_pairs` with `ingested_via = 'edge_sync'`. No run is required. |
| Replay | Same `(device_id, idempotency_key)` and same **server-recomputed** `payload_sha256` → `200`, no new rows. Two simultaneous first submissions: the loser hits the unique key, rolls back, re-reads the winner and answers replay or conflict `[CX-08]`. |
| Conflict | Same key, different digest → the quarantine row and payload asset are **committed first**, then `409` `[CX-08]`. |
| Durable acknowledgement | The response is sent only after the database commit **and** the file and directory fsync. The acknowledgement echoes `device_id`, `idempotency_key`, `payload_sha256`, receipt id and the durability flags; the device verifies all of them before dropping its outbox row `[CX-08]`. |
| Ownership | A device may only create sessions with its own `device_id`, and only add pairs to sessions it created `[CX-08, CX-10]`. |
| Hybrid Bridge (Gate 2) | The server runs inference on synced pairs; runs record `inference_location = 'hybrid_host_api'` while the session records the legacy device as acquisition source. |
| Local edge inference (Gate 4) | `analysis_run_upload` imports a run computed on the Pi (`origin = 'edge_import'`, `inference_location = 'local_edge_pi5'`), validated with `grainvision_core.contracts`, the same `CHECK`s, publication guards and seal, **not** recomputed by the server. Import of legacy-Pi direct runs (Gate 2, opt-in after `QA-HW-02`) is **not supported** unless OD-19 enables it `[CX-13]`. |
| Edge schema ownership | `edge-client` owns its SQLite schema (captures, `sync_outbox`, local runs). Compatibility is defined by the **wire contract** (`gv-kernel-v1.0` + sync envelope), not by sharing DDL across repositories. The edge may reuse the same column names and `CHECK`s for consistency. |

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

## 15. MVP vs Later Scope

| Scope | Tables |
|---|---|
| **Gate 0 (`GV-ARCH-03`)** | Proposed: migrations for the Gate 1 tables exist and pass on both engines with fixtures (see [`migration-strategy.md`](migration-strategy.md) for the step order). **Currently authorized: only M0, the empty baseline.** |
| **Gate 1 (`GV-API-01`, `GV-API-02`) — 19 tables (20 with `account_provisioning` if M1-D4 is approved; [`022` §7.5](../plans/022-m1-identity-design-reconciliation.md#75-table-counts))** | `users`, `devices`, `device_credentials`, `cultivars`, `samples`, `capture_sessions`, `assets`, `image_pairs`, `calibration_profiles`, `model_artifacts`, `job_queue`, `job_attempts`, `analysis_runs`, `predicted_instances`, `kernel_measurements`, `run_seals`, `sync_inbox`, `sync_conflicts`, `audit_events` |
| **Standalone Edge MVP** | Nothing new centrally (edge owns its SQLite schema) |
| **Gate 2** | No new tables; uses `devices`, `sync_*`, `inference_location = 'hybrid_host_api'` |
| **Gate 3A (`GV-API-03`) — 10 tables** | `evaluators`, `evaluator_assignments`, `reference_kernels`, `evaluator_submissions`, `adjudications`, `adjudication_inputs`, `instance_reference_matches`, `dataset_versions`, `evaluation_reports`, `evaluation_metrics` |
| **Gate 3B** | No new tables (vocabulary already includes supplementary families) |
| **Gate 4** | No new tables (`origin = 'edge_import'` already supported) |
| **Not created without approval** | `defect_definitions`, `defect_measurements`, `gravimetric_measurements`, `mass_estimates`, `device_telemetry`, `sample_aggregates` |
