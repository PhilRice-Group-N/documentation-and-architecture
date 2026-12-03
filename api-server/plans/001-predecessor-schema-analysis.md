# 001 — Predecessor Schema Analysis and GrainVision Gap Analysis

> **Status: PROPOSED — INDEPENDENTLY REVIEWED AND REVISED; AWAITING HUMAN APPROVAL.**
> Revision 2 corrects P-01 and P-04 after the independent review ([`005`](005-codex-viability-review.md) CX-17; see [`006`](006-planning-reconciliation.md)).
> This is a planning document. It does not approve any architecture, does not describe implemented software, and does not change any approved requirement. Nothing in it has been executed against a database.

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-03 |
| **Author** | Claude (Planner role) |
| **Source Repository** | `api-server` (no commits yet; planning only) |
| **Related GitHub Issue** | None yet |
| **Project Blueprint Objective** | `GO-03` / `DO-3.1` / `BE-OBJ-01` (schema), supporting `DO-2.3`, `DO-3.2` |
| **Related GV Task ID** | `GV-ARCH-03` (schema and contract freeze), feeding `GV-API-01`, `GV-API-02`, `GV-API-03` |
| **Status** | PROPOSED — REVISED AFTER INDEPENDENT REVIEW (r2); AWAITING HUMAN APPROVAL |
| **Companion documents** | [`002-database-schema-plan.md`](002-database-schema-plan.md), `003-backend-architecture-plan.md`, `004-backend-implementation-roadmap.md` |

### Source revisions used

| Source | Revision |
|---|---|
| `PhilRice-Group-N/project-blueprint` (engineering baseline) | `4cc303d8baee68ce56d3505f91c78cf3b560929d` |
| Frozen master plan `planning/reference/GRAINVISION_MVP_MASTER_PLAN.md` | SHA-256 `2fcffd5fe5390378f3f6033be225757deeba37a4a14f70b81de4bf04fc8dc00d` (verified unchanged) |
| `PhilRice-Group-N/documentation-and-architecture` (this repository, base) | `ba26360f2bccaa34bedfb95a19c75202bd2bef0c` |
| Predecessor fork `PhilRice-CITU-Group-N/docs-and-architecture` (read-only) | `1b41ef490901c33afd6924a17da5da14946d014c` |
| Predecessor fork `PhilRice-CITU-Group-N/api-server` (read-only) | `46f647c7da21f735884e2190a07128c811a7a1f0` |
| Predecessor fork `PhilRice-CITU-Group-N/web-dashboard` (read-only) | `b4abfe8728620fbdd21552995a81035c34820f48` |
| Predecessor fork `PhilRice-CITU-Group-N/edge-client` (read-only) | `6b51710887d0680458b2d1cde01e12b963e226f6` |

The original upstream organization was **not** accessed. Local read-only copies of the four fork repositories were confirmed to sit at the same commits as the fork's `main` branches. Two local copies had uncommitted local edits, so this analysis reads only **committed** content (`git show HEAD:<path>`). No live Supabase project was accessed: no credentials were available or requested, so every deployment-state statement below is **unverified**.

---

## Part A — Project Understanding Summary

This summary was written **before** the predecessor was examined, from the blueprint, the frozen master plan and the research documents. Its purpose is to make sure the database is designed for GrainVision, not copied from the earlier system.

### A.1 Plain-English answers

1. **What GrainVision does.** It photographs a tray of milled rice twice, once under white light (RGB) and once under 850 nm near-infrared light (NIR), with the same camera. It aligns the two images. A segmentation model then finds each kernel and the chalky (opaque, white) regions inside it. For every eligible kernel it computes the projected chalky-area ratio, and it labels the kernel chalky when at least half of its projected area is chalky. It reports traceable results per kernel and per sample. It is a non-destructive **research screening aid**, never an official or gravimetric grade. *(Blueprint `docs/project/objectives.md` "Overall Project Purpose"; Research Design §7, §9.)*
2. **How it differs from the predecessor.** The predecessor graded whole kernels into categories (clear, chalky, broken, …) with two separate models, then converted areas into a "% by weight" using one constant mass-per-area for every class, and computed a PNS grade. GrainVision measures **how much** of each kernel is chalky (a ratio from nested masks), fuses RGB and NIR into one 4-channel input, compares quantification methods, and explicitly does **not** compute weight percentages or official grades. *(Concept Proposal §§2–3; master plan §2.2; blueprint `docs/project/objective-matrix.md` C-04, C-05.)*
3. **Inputs.** Pairs of original images: one visible RGB frame and one 850 nm NIR frame of the same scene, plus capture telemetry (exposure, gain, lighting) and Capture QC results. Pairs come from dataset replay (Mode A), the borrowed legacy Raspberry Pi (Mode B), or, at Gate 4, the Pi 5 conveyor (Mode C). Supporting inputs are calibration profiles (`px_per_mm`, NIR polarity, registration residual), model artifacts with SHA-256 checksums, and, for research, human reference annotations. *(Blueprint `docs/architecture/index.md` "End-to-End Scientific Workflow".)*
4. **How RGB and NIR captures relate.** They are captured sequentially from one NoIR camera, so they are two views of the same physical scene at nearly the same moment. The NIR frame is warped onto the **original RGB pixel frame** with OpenCV ECC. The RGB frame is the canonical coordinate system for every mask and bounding box. ECC correlation is only a convergence diagnostic; registration accuracy is measured separately as a geometric residual in pixels on calibration targets. Original frames stay immutable; the registered NIR image and warp matrix are run-specific derived artifacts. *(Master §7.1; contracts "Coordinate Frame".)*
5. **What the AI models produce.** Instance segmentation masks: parent `milled_grain` masks, child `chalky_region` masks, and masks for other classes (`discolored`, `red`, `paddy_admixture`, `foreign_matter`) that exist to exclude contaminants or separate them from chalk. Models are YOLO26n-seg arms A (RGB), B (replicated NIR), C (dual-branch, two checkpoints), D (4-channel early fusion), the YOLO11n-seg historical baseline, and a Gate 3B supplementary RF-DETR-Seg-Nano. Paradigm 2 uses the neural grain masks plus calibrated NIR thresholding instead of a neural chalk head. *(Blueprint `docs/ai/index.md`; ADR-4, ADR-5.)*
6. **How per-kernel chalkiness is measured.** For kernel `G_i`, assigned chalk masks `C_j` are unioned and clipped to the kernel: `clipped = G_i & union(C_j)`. Then `R_chalk = pixels(clipped) / pixels(G_i)`. The operational label uses exact integer arithmetic: chalky when `2 * chalky_pixels >= grain_pixels`. Ambiguous parent association, failed registration, missing NIR (for NIR-dependent arms) or bad geometry produce an **invalid** measurement with a reason and `null` values — never `0.0`. *(Master §7.3; ADR-5; contracts fields 30–41.)*
7. **How kernel results become sample results.** Per run: `count_chalky_pct = 100 × chalky / eligible-valid`, `mean_r_chalk` = mean of valid ratios, `area_weighted_chalky_pct = 100 × Σchalky_px / Σgrain_px` (only within a comparable optical scale). Detected, eligible, eligible-valid, excluded and invalid counts are reported separately; a zero denominator gives `null`. `official_gravimetric_chalky_pct` stays `null` unless an external laboratory weight measurement exists. For research statistics the **physical sample/lot** is the independent unit; captures inside one sample are not independent. *(Master §7.3, §7.4; DO-2.3.)*
8. **How the applications interact.** `edge-client` captures (or replays) pairs, runs Capture QC, stores them locally in SQLite WAL and queues them in a `SYNC_OUTBOX`. `api-server` ingests pairs, stores originals by SHA-256, queues durable inference jobs, runs the pinned `grainvision_core[runtime]` in a single lease-fenced worker, persists immutable runs and serves `/v1`. `web-dashboard` reads the API through a generated OpenAPI client to inspect masks, sweep thresholds read-only, run blinded evaluation and export. `ai-model` owns training, evaluation and the `grainvision_core` package, which is the single authority for scientific calculations. *(Blueprint architecture page; ADR-2, ADR-3.)*
9. **What must be preserved for reproducibility.** Original RGB/NIR bytes and their SHA-256; capture source, device and telemetry; calibration profile; registration status, residual and its source, ECC correlation and the warp transform; model family, arm, version, primary and secondary artifact SHA-256; `grainvision_core` version; full runtime configuration and its hash; quantification paradigm and operational threshold; per-kernel integer pixel counts, validity and reason; masks (lossless COCO RLE); dataset version and split manifest; independent evaluator annotations and every adjudicated version. *(Master §10.3; contracts §6.)*
10. **Software MVP features.** Gate 0: frozen contracts, migrations on SQLite WAL and PostgreSQL, golden fixtures. Gate 1: upload or replay genuine pairs, real `grainvision_core` ONNX inference via the durable worker, restart without duplicate or lost runs, immutable runs and masks, inspector with read-only 0.40–0.60 sweep, matching JSON/CSV exports, device-token auth and idempotent edge sync. The Standalone Edge MVP runs Mode A replay with local persistence and outbox without the dashboard. *(Blueprint `docs/project/gates.md`.)*
11. **Later research and hardware gates.** Gate 2: borrowed legacy Pi with Hybrid Bridge (`inference_location = "hybrid_host_api"`). Gate 3A: research-qualified NSIC dataset, Models A–D, Paradigm 1 vs 2, blinded two-evaluator review with adjudication, statistics. Gate 3B: supplementary architecture, never blocking 3A. Gate 4: Pi 5 + conveyor local inference (`local_edge_pi5`), outside the current MVP.
12. **Unresolved decisions.** `REC-1` (optical filter), `REC-2` (RRL sorting claims), `REC-3` (Pi 5 RAM), `REC-4` (eligibility and class taxonomy, broken-kernel eligibility), dataset rights (IR metadata marked Private), NIR polarity calibration, evaluator and cultivar protocol, controlled-standards alignment, proposed algorithmic thresholds, licenses, legacy Pi audit, role assignments, gaps `G-01`–`G-08` and conflicts `C-01`–`C-08`. *(Blueprint `docs/project/decisions.md`, `docs/project/objective-matrix.md`.)*

### A.2 Authoritative sources for important requirements

| Requirement | Authority |
|---|---|
| Projected chalky-area ratio and 50% criterion | Concept Proposal §3 (objective 3); Research Design §7; master §7.3; contracts fields 33–38 |
| Exact integer classification `2 * chalky_pixels >= grain_pixels` | ADR-5; master §7.3; `documentation-and-architecture/AGENTS.md` |
| Invalid ≠ zero; JSON `null`, CSV blank | contracts "Nullability & Zero-Coercion Prohibition"; DO-2.3 (`QA-SCI-03`) |
| Count vs area vs gravimetric separation; no weight claims | Research Design §9 ("an area ratio is not a weight percentage"); master §7.3; DO-2.3 (`QA-SCI-06`) |
| Defect classes only to separate from chalk | Research Design §7 ("other NCT defect classes are annotated only to help separate them from chalk"); `REC-4` |
| JSON/CSV outputs compatible with separate mass-estimation work | Concept Proposal §6.0 (expected output) |
| SQLite WAL + PostgreSQL, SQLAlchemy 2.0 + Alembic, durable `JOB_QUEUE`, `SYNC_OUTBOX`, SHA-256 store | ADR-2 |
| `grainvision_core` owns scientific logic | ADR-3; `DEC-REPO-01` |
| 17-entity logical data model and `/v1` endpoint list | contracts §2, §5, §6; master §5.4, §10 |
| Live-lease fencing and restart recovery | backend guide "Job Lifecycle"; contracts §6.3 |
| Server-enforced blinding | backend guide BE-OBJ-06; contracts §4.4 |
| No Electron; no pneumatic sorting | ADR-1; `REC-2` |

### A.3 Conflicts observed while building this understanding

These are recorded, not resolved. Each needs the named decision owner.

| ID | Conflict | Sources | Decision owner |
|---|---|---|---|
| **PC-ORG** | `DEC-REPO-01` names organization `PhilRice-Group-N-CITU` and a repository called `documentation`. The actual Git remotes in the active workspace are `PhilRice-Group-N/{api-server, web-dashboard, edge-client, ai-model, documentation-and-architecture, project-blueprint}` — six repositories, under a different organization name. | `docs/project/decisions.md` DEC-REPO-01 vs. verified remotes | Project Owner |
| **PC-MASK** | The contracts page says "Persistence stores content-addressed mask references", while the logical ERD and master §5.4 show inline JSON RLE columns (`mask_rle_json`, `clipped_chalk_rle_json`). | contracts §3 vs. contracts §5 / master §5.4 | L1 (contract owner) + Backend Developer — see `002` OD-03 |
| **PC-SUMMARY** | Contract examples call per-run figures "sample summaries", but a physical sample spans several sessions and pairs, and research statistics are aggregated per physical sample. How per-pair runs are pooled into one sample-level result is not defined. | contracts §4 summary vs. master §7.4 | L2 + Research Adviser — see `002` OD-06 |
| **PC-ELIG** | Truncated or degenerate `milled_grain` masks are "excluded" in master §7.3 but `measurement_validity` has no "excluded_truncated" value; `excluded_class` reads as a class exclusion and `invalid_geometry` reads as invalid-but-eligible. | master §7.3 vs. contracts field 31 | L1 (contract owner); `REC-4` — see `002` OD-05 |

None of these block Gate 0 schema drafting, because the schema plan isolates each one behind a decision.

---

## Part B — Sources Inspected

### B.1 GrainVision sources

- Blueprint: `AGENTS.md`; `docs/project/objectives.md`, `objective-matrix.md`, `gates.md`, `decisions.md`; `docs/adr/index.md`; `docs/architecture/index.md`; `docs/backend/index.md`; `docs/reference/contracts.md`; role guides for AI, frontend, edge and QA (consulted for interfaces).
- Frozen master plan §§2, 5.4, 7, 9, 10, 12 (checksum verified).
- Research documents (private; cited by section only, not reproduced): Concept Proposal (§§2–3, 5, 6.0), Research Design (§§6–9), Approval Sheet, Synthesized RRL, the exploratory Colab notebook (treated as non-evidence per conflict `C-07`), and the predecessor research paper (treated as historical literature per `C-08`).
- This repository's `AGENTS.md`, `CONTRIBUTING.md`, `api-server/*/README.md` and `templates/implementation-plan.md`.

### B.2 Predecessor sources (fork, read-only)

| Repository | Files inspected |
|---|---|
| `docs-and-architecture` | `schema.sql`, `seed.sql`, `migrations/2026-05-09_grading_pipeline.sql`, `migrations/2026-05-10_remove_mqtt_tables.sql`, `migrations/2026-05-12_add_annotated_ir_camera_type.sql`, `api-server/database-schema.md`, `api-server/metrics-contract.md`, `api-server/grading-pipeline.md` |
| `api-server` | `app/config.py`, `app/dependencies.py`, `app/main.py`, `app/routers/edge/{deps,devices,scans,sessions}.py`, `app/repositories/*` (table usage inventory), `app/repositories/{results_repo,storage_repo,device_secrets_repo}.py`, `app/services/{scan_service,grading_service,device_auth_service,device_provisioning_service}.py`, `app/utils/{auth_roles,scoping,device_auth}.py`, `app/grading/constants.py` |
| `web-dashboard` | Supabase client usage (`src/shared/lib/supabase.ts`, `src/features/auth/hooks/useCurrentUser.ts`, `src/pages/CompleteProfilePage.tsx`) |
| `edge-client` | Local queue references (`electron-app/src/main/index.ts`) |

Not found anywhere in the fork: a `supabase/` CLI project directory, `config.toml`, storage policy SQL, or a migration runner. The predecessor documentation states that all DDL was pasted into the Supabase SQL Editor by hand (`api-server/database-schema.md` "Approach").

---

## Part C — Predecessor Schema Inventory

**Evidence level:** every row below is verified from version-controlled files at the revisions above. Whether the deployed Supabase database matches is **unverified** (see Part E).

### C.1 Table-by-table inventory

#### `regions`
| Aspect | Finding |
|---|---|
| Purpose | Philippine administrative regions; scoping unit for admins and devices. |
| Columns | `id UUID`, `name TEXT NOT NULL`, `code TEXT NOT NULL UNIQUE`, `created_at`, `updated_at` |
| PK / FK | PK `id`; referenced by `users.region_id`, `devices.region_id` |
| Constraints / indexes | `UNIQUE(code)`; `updated_at` trigger |
| RLS | Enabled, **no policies** (deny-all to `anon`/`authenticated`; service role bypasses) |
| Used by | `regions_repo` (4 call sites), public `GET /edge/v1/regions`, provisioning |
| Seed | 17 PSA regions (`seed.sql`) |
| GrainVision verdict | **Remove from proposed design** (not applicable to MVP). No GrainVision requirement scopes users or devices by region. Sample *provenance* (origin) may matter for the cultivar protocol — recorded as open decision OD-12 in `002`. |

#### `users`
| Aspect | Finding |
|---|---|
| Purpose | Profile row mirroring Supabase `auth.users`. |
| Columns | `id UUID` (FK `auth.users(id) ON DELETE CASCADE`), `first_name`, `last_name`, `role TEXT CHECK IN ('superadmin','admin')`, `region_id` (FK `regions ON DELETE SET NULL`), timestamps |
| Indexes | `idx_users_region_id` |
| RLS | Enabled. Three policies in `schema.sql`: select/insert/update **own row** for `authenticated`. The update policy does not restrict which columns change. |
| Trigger | `handle_new_auth_user()` (`SECURITY DEFINER`) inserts a profile on sign-up, taking `role` from client-supplied `raw_user_meta_data`, and swallows all errors (`EXCEPTION WHEN OTHERS THEN RETURN NEW`). |
| Used by | `dependencies.resolve_current_user_from_token` (role lookup); frontend `useCurrentUser` and `CompleteProfilePage` read/upsert this table **directly** with the anon key. |
| GrainVision verdict | **Replace.** GrainVision needs roles the predecessor lacks (operator, researcher, evaluator, admin) and must not let a client choose its own role. See finding P-07. |

#### `devices`
| Aspect | Finding |
|---|---|
| Purpose | Edge device registry plus latest telemetry and credential hash. |
| Columns | `id UUID`, `display_name`, `status CHECK IN ('active','maintenance','offline')`, `region_id NOT NULL` (FK `regions ON DELETE RESTRICT`), `cpu_percent`, `memory_percent`, `storage_percent`, `temperature_celsius`, `queue_depth`, `device_secret_hash`, `device_secret_rotated_at`, timestamps |
| Indexes | `idx_devices_region_id` |
| RLS | Enabled, no policies |
| Used by | `devices_repo` (10 call sites), provisioning, edge `require_device`, dashboard device views |
| GrainVision verdict | **Adapt.** Keep the registry and hashed secret concept. Drop region scoping. Move telemetry out of the identity row (it is overwritten on every report, so it has no history). Add `hardware_profile` and `hal_mode` (contracts ERD A). Credentials must actually be verified (P-06). |

#### `results`
| Aspect | Finding |
|---|---|
| Purpose | One grading result per scan; holds **all** AI output in `metrics JSONB`. |
| Columns | `id`, `device_id NOT NULL` (FK `devices ON DELETE RESTRICT`), `session_id TEXT` (no FK), `operator_name`, `rice_variety TEXT`, `metrics JSONB NOT NULL DEFAULT '{}'`, `batch_name`, `status CHECK IN ('pending','processing','graded','failed','corrected')`, `grading_error`, `graded_at`, `stub_mode BOOLEAN`, `callback_url`, timestamps |
| Indexes | `idx_results_device_id`, `idx_results_session_id` |
| RLS | Enabled, no policies |
| Used by | `results_repo` (13 call sites): `insert_pending`, `mark_graded`, `mark_corrected`, `mark_failed`, list/filter |
| GrainVision verdict | **Replace.** The concept "an analysis result" survives as immutable `analysis_runs`, but almost every property differs: no model/artifact/config provenance, per-grain data trapped in JSON, in-place overwrite, capture and analysis conflated, and a `stub_mode` flag showing that the schema could mark synthetic output as a result (the inspected grading paths pass `false`). |

#### `result_images`
| Aspect | Finding |
|---|---|
| Purpose | Storage paths of images belonging to a result. |
| Columns | `id`, `result_id NOT NULL` (FK `results ON DELETE CASCADE`), `camera_type CHECK IN ('noir','led','annotated','annotated_ir')`, `storage_url TEXT NOT NULL`, `batch_number INT DEFAULT 1`, `created_at` |
| Indexes | `idx_result_images_result_id` |
| Used by | `result_images_repo` (14 call sites); signed-URL generation in `result_service` |
| Storage | Supabase Storage bucket `result-images` (private), paths `results/<result_id>/raw.jpg`, `results/<result_id>/ir.jpg`, `results/<result_id>/batch_<n>/{raw,ir}.jpg` (`scan_service.py`) |
| GrainVision verdict | **Adapt.** Keep the idea of private storage referenced by key and served through short-lived authorized access. Replace result-ownership with capture-ownership (originals belong to an image pair, not to an analysis), add SHA-256, size, dimensions and media type, and never cascade-delete originals. Rendered "annotated" images become unnecessary because the dashboard renders masks from RLE. |

#### `result_corrections`
| Aspect | Finding |
|---|---|
| Purpose | Audit log of manual grade/class edits with before/after `metrics` snapshots. |
| Columns | `id`, `result_id` (FK `ON DELETE CASCADE`), `corrected_by` (FK `users`, no `ON DELETE` action), `correction_type CHECK IN ('grain_class','grade_override')`, `payload`, `metrics_before`, `metrics_after`, `created_at` |
| GrainVision verdict | **Retain concept, replace mechanism.** Recording who changed what, and the before state, is good practice. In GrainVision, AI outputs are never edited; a different answer is a new run. Human judgments are separate immutable `evaluator_submissions` and `adjudications` rows. A general `audit_events` table covers security-relevant actions. |

#### `device_commands`
| Aspect | Finding |
|---|---|
| Purpose | MQTT-era command queue to devices. |
| Status | Defined in `schema.sql`; **dropped** by migration `2026-05-10`; **not referenced** by api-server code. |
| GrainVision verdict | **Not applicable.** GrainVision devices push via `/v1/edge/sync`; the server does not command devices. |

#### `device_events`
| Aspect | Finding |
|---|---|
| Purpose | Device log/telemetry events (`level`, `message`, `meta JSONB`). |
| Status | Defined in `schema.sql`; **dropped** by migration `2026-05-10`; still **used** by `device_events_repo`, `device_event_service` and `routers/dashboard/events.py`. The predecessor's own docs flag this as a known inconsistency. |
| GrainVision verdict | **Requires further verification / defer.** Device telemetry history (temperature, RAM, latency) matters for SO4 and Gate 2/4 evidence, but `G-03` says no task owns it yet. Not part of the MVP schema; revisit with `GV-EDGE-03`. |

#### `suggestions`
| Aspect | Finding |
|---|---|
| Purpose | User feedback box. |
| GrainVision verdict | **Remove from proposed design.** No requirement. |

#### `edge_sessions`
| Aspect | Finding |
|---|---|
| Purpose | Capture-session state on the Pi; batches stored as `JSONB` array of `{batch_number, ir_path, white_path, captured_at}`. |
| Columns | `id`, `device_id NOT NULL` (FK `ON DELETE CASCADE`), `mode CHECK IN ('grade','train')`, `operator_name`, `session_name`, `rice_variety TEXT`, `status CHECK IN ('capturing','submitted','failed')`, `batches JSONB`, timestamps |
| Indexes | `edge_sessions_device_id_idx`, `edge_sessions_status_idx` |
| GrainVision verdict | **Adapt.** The session concept maps to `capture_sessions`. The JSON batch list becomes normalized `image_pairs` rows with checksums and QC. Rice variety becomes an FK to `cultivars` on the physical `samples` record. Deleting a device must never cascade into captures. |

### C.2 Functions, triggers, storage and auth

| Object | Finding | Verdict |
|---|---|---|
| `update_updated_at_column()` / `touch_edge_sessions_updated_at()` | Two equivalent `updated_at` triggers (duplicate implementations). | Not needed: GrainVision's scientific tables are append-only; the few mutable tables set `updated_at` in the ORM, which is portable to SQLite. |
| `handle_new_auth_user()` | `SECURITY DEFINER`, reads role from client metadata, swallows every exception. | Replace (P-07). |
| Supabase Storage bucket `result-images` | Private; backend uploads with service role and serves signed URLs. Uploads use fixed paths; no checksum recorded. | Adapt concept (private store, authorized access). |
| Supabase Storage bucket `models` | `config.py` names `model_bucket = "models"` with fixed object names `normal-image-model.onnx`, `ir-image-model.onnx`. | Replace with SHA-256-verified, versioned model artifacts (`model_artifacts`). |
| Supabase Auth | Frontend signs in with Supabase JS; backend validates the bearer token by calling `supabase.auth.get_user(token)` per request. | Evaluated in `002` §3 and `003`; not adopted by default. |
| Row Level Security | Enabled on all ten tables; policies exist only for `users`. Backend uses the `service_role` key, which bypasses RLS. | The *effective* posture (deny direct client access to data tables; only the API reads/writes) is worth keeping; GrainVision achieves it without PostgREST. |

### C.3 Relationships (predecessor)

```mermaid
erDiagram
    REGIONS ||--o{ USERS : "scopes"
    REGIONS ||--o{ DEVICES : "houses"
    DEVICES ||--o{ RESULTS : "produces"
    DEVICES ||--o{ EDGE_SESSIONS : "owns (cascade)"
    RESULTS ||--o{ RESULT_IMAGES : "owns (cascade)"
    RESULTS ||--o{ RESULT_CORRECTIONS : "audited by (cascade)"
    USERS ||--o{ RESULT_CORRECTIONS : "corrects"
    DEVICES ||--o{ DEVICE_EVENTS : "emits (dropped by migration, still used)"
    DEVICES ||--o{ DEVICE_COMMANDS : "receives (dropped, unused)"
```

**Text equivalent.** Regions scope users and devices. A device produces results and owns edge sessions; deleting a device would cascade-delete its sessions. A result owns its images and corrections, both cascade-deleted with it. `results.session_id` is free text with **no foreign key** to `edge_sessions.id`. There is no entity for a physical rice sample, a cultivar, an image pair, a model version, a kernel or a measurement.

---

## Part D — Migration Findings

The predecessor has no migration runner or version table. `schema.sql` is described as "current state", and three dated SQL files are "apply to existing databases" patches.

| # | Finding | Evidence |
|---|---|---|
| M-1 | **Base schema and migrations disagree.** Applying `schema.sql` then all migrations drops `device_events`, which the application still uses. Applying `schema.sql` alone keeps `device_commands`, which nothing uses. There is no single reproducible database state. | `migrations/2026-05-10_remove_mqtt_tables.sql`; `api-server/database-schema.md` "Known Inconsistency" |
| M-2 | **Code writes a column the schema does not define.** Device provisioning inserts `mac_address` into `devices`; no file defines that column. Either the deployed table differs from `schema.sql` or provisioning with a MAC address fails. | `services/device_provisioning_service.py`; `schema.sql` `devices` |
| M-3 | **Invalid DDL.** `schema.sql` uses `CREATE POLICY IF NOT EXISTS`. PostgreSQL's `CREATE POLICY` synopsis has no `IF NOT EXISTS` clause ([PostgreSQL docs, CREATE POLICY](https://www.postgresql.org/docs/current/sql-createpolicy.html)), so the "safe to re-run" claim does not hold and the three `users` policies may never have been created. The deployed policy state is therefore unknown. | `schema.sql` lines for the three `users` policies |
| M-4 | **Order-sensitive CHECK rewrites.** `2026-05-09` rewrites `result_images.camera_type` to three values and `2026-05-12` rewrites it to four. Running `2026-05-09` against a database created from today's `schema.sql` temporarily removes `annotated_ir` and can fail if such rows exist. | migrations `2026-05-09`, `2026-05-12` |
| M-5 | **Undeclared FK delete behaviour.** `result_corrections.corrected_by` references `users(id)` with no `ON DELETE` clause, while `users.id` cascades from `auth.users`. Deleting an auth user who made a correction fails. | `schema.sql`, `2026-05-09` |
| M-6 | **Hand-applied DDL.** Setup is "paste into the SQL Editor" with no record of which statements ran. | `api-server/database-schema.md` |

**Lesson for GrainVision:** one migration history (Alembic in `api-server`), applied automatically in CI to empty SQLite and PostgreSQL databases, with a test that the ORM metadata matches the migrated schema. No hand-edited "current state" SQL file alongside it.

---

## Part E — Application Usage and Behaviour Findings

| # | Finding | Evidence | Consequence for GrainVision |
|---|---|---|---|
| P-01 | **Per-grain results live only inside `results.metrics.perGrain` (JSONB array).** There is no kernel table and no constraints. Each grain does carry a whole-grain `area_px` (from `to_enriched_grains` in `app/grading/features.py`), but there is **no nested chalk numerator over a parent-grain denominator**, no reusable masks and no validity state, so per-kernel `R_chalk` cannot be reproduced. *(Revision 2: revision 1 wrongly said "no pixel counts"; corrected per CX-17.)* | `metrics-contract.md`; `app/utils/metrics.py` (`build_metrics`); `app/grading/features.py` | Kernel measurements need their own typed, constrained rows with integer numerator and denominator evidence. |
| P-02 | **"% by weight" is area share.** Mass = area × a constant `0.0022 g/mm²` that is identical for every class, so the weight percentage equals the area percentage. | `app/grading/constants.py`; `grading-pipeline.md` "Calibrated weight-%" | GrainVision must store count, area and gravimetric quantities separately and must never label an area ratio as weight. |
| P-03 | **Results are overwritten in place.** `mark_graded` and `mark_corrected` `UPDATE results SET metrics = …`; a re-grade script rewrites a specific historical scan. Only corrections keep a before/after copy. | `repositories/results_repo.py`; `scripts/regrade_scan_dffd510b.py` | Runs, kernels and masks must be append-only; a re-analysis creates a new run. |
| P-04 | **No model provenance.** A result does not record which model file, version, checksum, threshold or code version produced it. The `stub_mode` column shows the schema *can* mark synthetic output, but the inspected grading paths in `grading_service.py` always pass `stub_mode=False`; this is evidence of representability, **not** of an active fallback. *(Revision 2 wording, CX-17.)* | `schema.sql` `results`; `grading_service.py` | Every run records artifact SHA-256 (primary and secondary), core version, config hash; no mock fallback. |
| P-05 | **Capture and analysis are conflated.** Images are stored under `results/<result_id>/…`, so analysing the same pair with another model means duplicating images or overwriting the result. No checksum is computed. | `services/scan_service.py`; `storage_repo.upload_jpeg` | Originals belong to an immutable image pair keyed by SHA-256; many runs may reference one pair. |
| P-06 | **Device authentication is not enforced.** `require_device` only checks that the `X-Device-ID` exists. `verify_edge_device_secret` exists but is never called. Device provisioning is deliberately public (no token), and the device status and training-upload routes take no credentials. | `routers/edge/deps.py`; `services/device_auth_service.py`; `routers/edge/devices.py`; fork commit message "make device provisioning public, remove provision token" | Device registration must require an authenticated admin; every device route verifies the secret. |
| P-07 | **Clients can choose their own role.** The sign-up trigger copies `role` from client-supplied metadata, the documented sign-up call passes `role: "admin"`, the profile page upserts `role` directly through the anon key, and the update-own-row policy does not restrict the `role` column. Whether this is exploitable on the deployed project depends on whether the policies exist (M-3), which is unverified. | `schema.sql`; `database-schema.md` §3; web-dashboard `CompleteProfilePage.tsx` | Roles are assigned only by an admin through the API; clients never write identity tables directly. |
| P-08 | **Grading runs as an in-process FastAPI `BackgroundTasks` call.** A process restart loses the job and leaves the row `processing`. | `routers/edge/scans.py`; `routers/edge/sessions.py` | Durable `job_queue` with leases (ADR-2). |
| P-09 | **Shared mutable predictor across threads** (`asyncio.to_thread` workers sharing one YOLO predictor) — reported in master §2.2. | `services/grading_service.py`; master §2.2 | Single inference worker process; no shared mutable predictor. |
| P-10 | **Cloud dependency at startup.** `create_client` with `supabase_url` and service-role key is required to boot. | `app/main.py`; `app/config.py` | GrainVision must run fully offline on SQLite WAL (edge) and a local PostgreSQL (central dev). |
| P-11 | **Rice variety is free text** on both `results` and `edge_sessions`. | `schema.sql` | Normalized `cultivars` table with NSIC codes. |
| P-12 | **Telemetry overwrites.** CPU/RAM/temperature columns on `devices` keep only the latest value. | `schema.sql` `devices` | Telemetry history, if needed, is a separate append-only table (deferred; `G-03`). |
| P-13 | **Edge offline queue is incomplete.** `upload_queue.json` is read but never written; local JPEGs are deleted on submit (master §2.2). | edge-client `electron-app/src/main/index.ts`; master §2.2 | Server sync must be idempotent and acknowledge only after durable commit. |

---

## Part F — Useful Predecessor Concepts

| Concept | Where | How GrainVision reuses it |
|---|---|---|
| UUID primary keys, `TIMESTAMPTZ` creation times | all tables | Keep (SQLAlchemy `Uuid`, `DateTime(timezone=True)`). |
| `CHECK`-constrained status vocabularies | `results.status`, `devices.status`, etc. | Keep for state machines; portable to SQLite. |
| Hashed device secrets with constant-time compare | `utils/device_auth.py` | Keep the idea; actually enforce it; add rotation and revocation. |
| Before/after audit of human changes | `result_corrections` | Keep the principle in `audit_events`; science corrections become new runs or new adjudication versions. |
| Private object storage + short-lived authorized access | `result-images` bucket, signed URLs | Keep the principle via API-mediated asset streaming. |
| Default-deny for direct client access | RLS with no policies | Keep the outcome: only `api-server` touches the database. |
| Layered `routers → services → repositories` with a static layering test | `tests/test_layering.py`, Ruff `TID251` | Keep; the blueprint already adopts it. |
| Separate audience routers (`dashboard/`, `edge/`) | `app/routers/` | Keep as separate routers for user and device principals. |

---

## Part G — GrainVision Gap Analysis

### G.1 Entity classification

| Predecessor entity | Classification | Reason | GrainVision counterpart (see `002`) |
|---|---|---|---|
| `regions` | Remove from proposed design | No region-scoped authorization requirement | — (OD-12 for sample provenance) |
| `users` | Replace | Wrong roles; client-controlled role; Supabase-coupled | `users`, `user_sessions`, `evaluators` |
| `devices` | Adapt | Registry + hashed secret is right; region coupling, telemetry overwrite and unenforced auth are not | `devices`, `device_credentials` |
| `results` | Replace | JSON blob, overwrite, no provenance, capture/analysis conflated | `job_queue`, `analysis_runs`, `predicted_instances`, `kernel_measurements` |
| `result_images` | Adapt | Storage concept fine; ownership, checksum, immutability wrong | `assets`, `image_pairs` |
| `result_corrections` | Retain concept (replace mechanism) | Audit is valuable; editing AI output is not allowed | `audit_events`, `evaluator_submissions`, `adjudications` |
| `device_commands` | Not applicable | No server-to-device command channel | — |
| `device_events` | Requires further verification | Telemetry history may be needed for SO4/Gate 4 evidence; no owner (`G-03`) | Deferred |
| `suggestions` | Remove from proposed design | No requirement | — |
| `edge_sessions` | Adapt | Session concept fine; JSON batch list and text variety are not | `capture_sessions`, `image_pairs`, `samples`, `cultivars` |
| Supabase Auth | Requires further verification (decision) | Works, but cloud-only and not usable on an offline edge station | OD-02 in `002` |
| Supabase Storage | Requires further verification (decision) | Usable as an optional remote blob backend; cannot be the only store (offline edge) | `002` §9 |

### G.2 Answers to the specific gap questions

| Question | Predecessor | GrainVision requirement |
|---|---|---|
| Do individual kernels have persistent measurement records? | **No** — JSON array entries only | Yes: one `kernel_measurements` row per run, parent instance and paradigm |
| Is chalky-region segmentation separate from whole-grain segmentation? | **No** — "chalky" is a whole-grain class | Yes: `chalky_region` child instances nested under `milled_grain` parents |
| Are pixel-based measurements preserved? | **No** — only percentages and `length_mm` | Yes: integer `grain_pixels`, `chalky_pixels`, component count |
| Can projected chalky-area ratios be reproduced? | **No** — no masks, no pixel counts | Yes: lossless RLE masks plus counts; DB checks counts against ratio and label |
| Are results linked to model versions? | **No** | Yes: artifact SHA-256 (two for Model C), version, core version, config hash |
| Can multiple inference configurations analyse the same sample? | **No** — images owned by one result | Yes: many immutable runs per image pair |
| Are invalid measurements distinguishable from zero? | **No** — defaults to `0.0` (`params.get("chalky", 0.0)`) | Yes: `measurement_validity`, `invalid_reason`, `null` ratio, DB `CHECK`s |
| Are count, area and weight results distinguishable? | **No** — area relabelled as weight | Yes: separate typed fields; gravimetric never computed |
| Are original paired RGB/NIR captures preserved? | Partly — JPEGs kept under result paths; no checksum; `upsert` option exists | Yes: immutable, SHA-256-addressed originals |
| Can human evaluation and experiments be represented? | **No** | Yes (Gate 3A tables) |
| Can offline devices synchronise safely? | **No** — unwritten queue, no idempotency | Yes: idempotency key + payload digest, `200` replay / `409` quarantine |
| Are schema and migrations internally consistent? | **No** (M-1 to M-4) | One Alembic history tested on both engines |
| Is database security appropriate? | **No** (P-06, P-07, M-3) | API-only access; admin-assigned roles; enforced device auth |
| Can historical results be overwritten? | **Yes** (P-03) | No: append-only tables enforced by triggers and grants |

### G.3 Summary

The predecessor database is a small Supabase schema built for **categorical grading with a cloud backend**. Its useful parts are conventions (UUIDs, timestamps, constrained statuses, hashed device secrets, private storage, default-deny access, layering tests), not tables. Its central design — one mutable JSON blob per scan, owned by the analysis rather than the capture — cannot support GrainVision's per-kernel measurement, reproducibility, immutability, blinded evaluation or offline operation. The proposed GrainVision schema in [`002-database-schema-plan.md`](002-database-schema-plan.md) therefore starts from the blueprint's own 17-entity logical model and borrows only the conventions listed in Part F.
