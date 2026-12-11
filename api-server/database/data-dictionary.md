# Data Dictionary

> **Status: PROPOSED — not approved for implementation unless listed as authorized in the README status table. Nothing described here is implemented. Table design is pending approval (APP-01 covers WG-1 only); scientific columns also depend on OD-03, OD-04, OD-05 and OD-14.**
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); owner decisions recorded in [`026`](../plans/026-m1-owner-decision-record.md) (Package L); not implementation-authorized.
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/002`](../plans/002-database-schema-plan.md) (revision 3, `8a012f2`) §7; `users`/`user_sessions`/`assets.storage_backend` revised by [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03); M1 identity tables reconciled by [`plans/022`](../plans/022-m1-identity-design-reconciliation.md#7-proposed-m1-schema). Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

Every proposed table, column by column. **No GrainVision domain table exists yet** in any database. Gate 1 has **19** proposed tables (**20** with `account_provisioning` if M1-D4 is approved; see [`022` §7.5](../plans/022-m1-identity-design-reconciliation.md#75-table-counts)) and Gate 3A **10**; see [`migration-strategy.md`](migration-strategy.md) for build order.

## 7. Data Dictionary

Each table lists: purpose, owner, objectives/tasks, columns, keys, constraints, indexes, lifecycle, access patterns, security and priority. Types are SQLAlchemy-level. `PK` primary key, `FK` foreign key, `UK` unique.

### 7.A Identity and Access

**Common rules for M1 identity tables — PROPOSED ([`022` §7](../plans/022-m1-identity-design-reconciliation.md#7-proposed-m1-schema)):**

- **Location:** PostgreSQL schema `gv` (M1-D3); SQLite main database via SQLAlchemy `schema_translate_map={"gv": None}`.
- **Keys:** `Uuid` primary keys generated in the application with `uuid.uuid4()` (PD-05). No database default for IDs; no sequences.
- **Time:** `UtcDateTime` type (`timestamptz` on PostgreSQL; fixed-width `YYYY-MM-DDTHH:MM:SS.ffffff+00:00` text on SQLite). Naive datetimes are rejected on write. Values come from one application clock function `utc_now()`; no database `now()` defaults, so both engines store identical values.
- **API serialization:** RFC 3339 UTC with `Z` (e.g. `2026-12-03T08:15:30.123456Z`); clients must accept 0–6 fractional digits.
- **Deletion:** none. `DELETE` and `TRUNCATE` are refused by triggers and absent from runtime grants.

#### `users` — Gate 1 (P0, M1) — PROPOSED, mutable (column-limited; [`022` §7.1](../plans/022-m1-identity-design-reconciliation.md#71-users--authorization-and-provenance-anchor-m1-d1))

- **Purpose:** GrainVision's authorization and provenance anchor for each person who may use the dashboard or API, holding their **one** role. Login itself is handled by Supabase Auth (SB-02, approved); this table holds authorization only. Proposed under M1-D1.
- **Owner:** `api-server`. **Objectives:** DO-3.1, DO-3.2, BE-OBJ-01, BE-OBJ-02, BE-OBJ-06. **Tasks:** `GV-ARCH-03`, `GV-API-01`.

| Column | Type | Null | Default | Constraints / notes |
|---|---|---|---|---|
| `id` | Uuid | No | app `uuid4` | PK. Referenced by evidence tables; never the Supabase UID |
| `auth_user_id` | Uuid | No | — | UK `uq_users_auth_user_id`. Supabase `sub`. Immutable. No FK to `auth.users` |
| `display_name` | Text | No | — | `CHECK (length(display_name) BETWEEN 1 AND 120 AND display_name = trim(display_name))` |
| `role` | Text | No | — | `CHECK (role IN ('admin','researcher','operator','evaluator'))` — one role per user so evaluator accounts cannot hold prediction-reading roles |
| `is_active` | Boolean | No | `true` | Checked on every request; `CHECK (is_active = (deactivated_at IS NULL))` |
| `creation_source` | Text | No | — | **Proposed (`022` X-05).** `CHECK (creation_source IN ('bootstrap','admin','recovery'))`. Immutable |
| `bootstrap_slot` | SmallInteger | Yes | — | UK. `CHECK (bootstrap_slot = 1)`. `CHECK ((bootstrap_slot IS NOT NULL) = (creation_source = 'bootstrap'))`. Immutable |
| `created_by_user_id` | Uuid | Yes | — | FK `users(id)` `ON DELETE RESTRICT`. `CHECK ((created_by_user_id IS NULL) = (creation_source IN ('bootstrap','recovery')))`. `CHECK (created_by_user_id IS NULL OR created_by_user_id <> id)`. Immutable |
| `created_at` | UtcDateTime | No | app | Immutable |
| `updated_at` | UtcDateTime | No | app | `CHECK (updated_at >= created_at)` |
| `deactivated_at` | UtcDateTime | Yes | — | Set on deactivation, cleared on reactivation |
| `deactivated_by_user_id` | Uuid | Yes | — | FK `users(id)` `ON DELETE RESTRICT`. `CHECK (is_active = false OR deactivated_by_user_id IS NULL)`. NULL for system deactivation (audit says which) |
| `version` | Integer | No | `1` | `CHECK (version >= 1)`. Incremented by exactly 1 on every update (trigger on both engines rejects any other change) |

- **Indexes:** UK `auth_user_id` (`uq_users_auth_user_id`); UK `bootstrap_slot`; `ix_users_role_active (role, is_active)` (last-admin count, list filter); `ix_users_created_at_id (created_at, id)` (cursor pagination).
- **Mutation:** runtime may change only `display_name`, `role`, `is_active`, `updated_at`, `deactivated_at`, `deactivated_by_user_id`, `version` (trigger on both engines + PostgreSQL column-level `UPDATE` grant). Re-linking is not allowed: a new provider identity gets a new row and the old row stays deactivated.
- **Retention:** rows kept for ever (OD-10 decides any later pseudonymization; audit and evidence rows are not edited).
- **RLS & grants:** PostgreSQL schema `gv` with RLS enabled and explicit `gv_runtime` policies (`users_rt_select`, `users_rt_insert`, `users_rt_update`); see [`022` §6.2](../plans/022-m1-identity-design-reconciliation.md#62-permission-matrix-postgresql) and [`security-and-asset-storage.md`](security-and-asset-storage.md).
- **Audit:** every insert or update has a same-transaction `audit_events` row (`§7.K`).
- **Personal data held:** `display_name` only. No email, password or session token is stored in `users` (`username`, `password_hash`, and `user_sessions` were removed by `010`; roles are never read from Supabase metadata or the browser, fixing predecessor P-07).

#### `account_provisioning` — PROPOSED, exists only if M1-D4 is approved (Package P)

- **Purpose:** Durable workflow record of each admin request to create a provider identity and link it (`POST /v1/users` under Package P), for fenced recovery and manual attention after ambiguous provider outcomes ([`016` §2.3](../plans/016-corrected-m1-implementation-readiness.md#23-account_provisioning-new-table-proposed-needs-m1-d4), amended by [`022` §7.3](../plans/022-m1-identity-design-reconciliation.md#73-account_provisioning--only-if-m1-d4--approve-package-p) and [`§8.3`](../plans/022-m1-identity-design-reconciliation.md#83-package-p--fenced-provisioning-and-first-sign-in)). Not created if M1-D4 is declined (Package L).
- **Owner:** `api-server`. **Objectives:** DO-3.1, BE-OBJ-01. **Tasks:** `GV-ARCH-03`, `GV-API-01`.

| Column | Type | Null | Default | Constraints / notes |
|---|---|---|---|---|
| `id` | Uuid | No | app `uuid4` | PK = `operation_id` returned to the client |
| `requested_by_user_id` | Uuid | No | — | FK `users(id)` `ON DELETE RESTRICT` |
| `idempotency_key` | Uuid | No | — | **Amended (`022` §7.3, X-10):** `Uuid` taken from the request **body** (matching `/v1` convention). UK `(requested_by_user_id, idempotency_key)` |
| `request_sha256` | Text | No | — | SHA-256 of canonical JSON `{"display_name","email","role"}` (keys sorted, email trimmed and lower-cased, display name trimmed), excluding `idempotency_key`. Same key + different body → `409 idempotency_key_reuse` |
| `email_normalized` | Text | No | — | Trimmed and lower-cased. Immutable and retained in M1. Later OD-10 changes need a separately approved schema and maintenance decision |
| `display_name` | Text | No | — | Validated (`length BETWEEN 1 AND 120`, trimmed) |
| `requested_role` | Text | No | — | `CHECK (requested_role IN ('admin','researcher','operator','evaluator'))` |
| `state` | Text | No | — | `CHECK (state IN ('requested','auth_created','completed','failed','needs_attention','abandoned'))` |
| `auth_user_id` | Uuid | Yes | — | Set once when the Auth identity is known and verified as created by this operation |
| `user_id` | Uuid | Yes | — | Restricted FK. Set once on completion or a terminal already-linked conflict. Completed requires both user and provider IDs |
| `attempt_count` | Integer | No | `0` | `CHECK (attempt_count >= 0)` |
| `last_error_class` | Text | Yes | — | Enumerated class only (e.g. `provider_timeout`, `provider_rejected`, `already_linked`, `foreign_identity`, `db_error`, `lookup_cap_exceeded`) |
| `created_at` | UtcDateTime | No | app | Immutable |
| `updated_at` | UtcDateTime | No | app | `CHECK (updated_at >= created_at)` |
| `completed_at` | UtcDateTime | Yes | — | Set on a terminal state |
| `version` | Integer | No | `1` | Positive fencing generation, incremented on every write |
| `lease_expires_at` | UtcDateTime | Yes | — | Live only in requested/auth_created; terminal and attention rows have no lease |
| `create_dispatched` | Boolean | No | false | One-way dispatch permission. A committed true value is never reset |

- **Dialect mapping:** PostgreSQL metadata owns the explicit `gv` schema.
  SQLite comparison normalizes the M1 tables and foreign keys to main.
  Version/internal tables are excluded. [Migration and drift strategy](migration-strategy.md).
- **Indexes & constraints:** UK `(requested_by_user_id, idempotency_key)`; partial UK `uq_prov_open_email (email_normalized) WHERE state IN ('requested','auth_created','needs_attention')` (supported by PostgreSQL and SQLite ≥ 3.8).
- **Mutation & RLS:** Proposed [state transitions](../plans/022-m1-identity-design-reconciliation.md#83-package-p--fenced-provisioning-and-first-sign-in), set-once IDs, monotonic dispatch flag, write fencing and column grants in 022 §6.2. No deletes. M1 retains the name, email, digest and replay outcome. Later purge requires OD-10 and an approved schema/maintenance change.
- **Classification:** mutable workflow state, **not** scientific evidence. Its audit trail lives in `audit_events`.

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

- **Indexes:** `(device_id) WHERE revoked_at IS NULL` (partial; portable). **Access:** one lookup per device request. **Security:** the plaintext secret is generated by a **server-side provisioning command** (`scripts/provision_device.py`, run by an admin on the API host) and written once to the operator's terminal or a file for transfer to the device; it is **never returned to a browser** (blueprint backend guide: never expose device tokens to browser clients). The pepper lives in server configuration, never in the database. Whether "signed device tokens" requires per-request signatures rather than a hashed bearer secret is OD-17. `[CX-10]`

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
| `cultivar_id` | Uuid | Yes | FK `cultivars`; `NULL` = untagged pilot sample (contracts field 6). `CHECK (is_pilot OR cultivar_id IS NOT NULL)` ([`027`](../plans/027-m2-capture-decision-record.md) D6) |
| `is_pilot` | Boolean | No | Pilot vs research-qualified material |
| `provenance_note` | Text | Yes | Free-text origin (OD-12 may replace with structured fields) |
| `created_by_user_id` | Uuid | No | FK `users` |
| `created_at` | DateTime | No | |
| `archived_at` | DateTime | Yes | Hidden from default lists; never deleted |

- **Offline capture `[CX-09]`:** an edge device can only reference a sample that already exists centrally. The proposed default is that samples are registered on the server and pulled to the device before it goes offline (`GET /v1/edge/samples`, proposed in `003`). Whether a device may create a new physical lot while offline, and how it is reconciled, is **OD-16** (Shared Edge + L2).
- **History `[CX-05]`:** `cultivar_id` becomes write-once after the first session references the sample (trigger); a correction is a new sample record, never an edit. Runs also snapshot the cultivar code at publication.

### 7.C Image Acquisition

#### `assets` — Gate 1 (P0) — append-only
- **Purpose:** Registry of every immutable binary in the content-addressed store (PCH-01).
- **Objectives:** DO-3.2, BE-OBJ-02. **Task:** `GV-API-01`.

| Column | Type | Null | Notes |
|---|---|---|---|
| `sha256` | Char(64) | No | **PK**; lowercase hex of the exact stored bytes |
| `first_registered_role` | Text | No | Informational only (the role in which the bytes were first stored). The authoritative role of a file is the column that references it (PCH-15). `[CX-19]` |
| `media_type` | Text | No | Sniffed from content, not trusted from the client |
| `byte_size` | BigInteger | No | `CHECK (byte_size > 0)` |
| `width_px`, `height_px` | Integer | Yes | Images only; `CHECK (> 0)` |
| `storage_backend` | Text | No | `CHECK IN ('local_fs','supabase_storage')` — `supabase_storage` on the central server (SB-03), `local_fs` for edge, tests and offline stations |
| `created_at` | DateTime | No | |
| `purged_at` | DateTime | Yes | Set only by the rights-withdrawal procedure (OD-10); row kept as evidence the file existed |

- **No `storage_key` column:** the on-disk path or bucket object key is derived from the hash (`sha256/ab/cd/<hash>`), which makes path traversal impossible by construction.
- **Access:** lookup by hash; existence check before accepting references. **Security:** bytes are served only through authorized API routes.

#### `capture_sessions` — Gate 1 (P0) — write-once
- **Purpose:** One sitting in which a sample is captured on one device (or replayed).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK (`session_id`); may be generated on the edge device |
| `sample_id` | Uuid | No | FK `samples` |
| `device_id` | Uuid | Yes | FK `devices`; `CHECK (device_id IS NOT NULL OR capture_source = 'dataset_replay')` |
| `capture_source` | Text | No | `CHECK IN ('dataset_replay','legacy_rpi_noir','pi5_conveyor_v2')` (contracts field 8) |
| `operator_user_id` | Uuid | Yes | FK `users`; descriptive (who operated the capture) |
| `created_by_user_id` | Uuid | Yes | FK `users`; authenticated creator when registered by staff `[CX-R07]` |
| `created_by_device_id` | Uuid | Yes | FK `devices`; authenticated creator when registered by a device (online or via sync). `CHECK ((created_by_user_id IS NULL) <> (created_by_device_id IS NULL))`; `CHECK (created_by_device_id IS NULL OR (device_id IS NOT NULL AND created_by_device_id = device_id))`. The `device_id IS NOT NULL` term is the GV-B01 correction ([`027`](../plans/027-m2-capture-decision-record.md) D5); without it a `NULL` `device_id` made the comparison unknown, so the check passed |
| `started_at` | DateTime | No | |
| `notes` | Text | Yes | |
| `created_at` | DateTime | No | |

- **Indexes:** `(sample_id)`, `(device_id, started_at)`.
- **Creator rule `[CX-R07]`:** a device may re-register, look up or add pairs to a session **only** when `created_by_device_id` is that device; a staff-created session is never usable through device routes, even if it names the device as its capture device. Identical re-registration (`200`) also requires the same creator.

#### `image_pairs` — Gate 1 (P0) — append-only
- **Purpose:** One paired RGB + NIR capture. Holds **originals only**; registered NIR and warp belong to runs.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK (`image_pair_id`) |
| `session_id` | Uuid | No | FK `capture_sessions` |
| `frame_index` | Integer | No | `CHECK (frame_index >= 0)` |
| `rgb_sha256` | Char(64) | No | FK `assets` |
| `nir_sha256` | Char(64) | Yes | FK `assets`. Nullable only to *record* a missing-NIR capture honestly; NIR-dependent runs then yield `invalid_missing_nir`. `CHECK (nir_sha256 IS NULL OR nir_sha256 <> rgb_sha256)` |
| `width_px`, `height_px` | Integer | No | RGB frame = canonical coordinate frame |
| `captured_at` | DateTime | Yes | Device clock; may be unknown for archival data |
| `pairing_method` | Text | No | `CHECK IN ('sequential_capture','archival_timestamp_match','manual_pairing')` — records *how* the pair was formed (archival pairs were matched by timestamp, master §2.3) |
| `camera_telemetry_json` | JSON | Yes | Exposure, gain, LED state; diagnostic |
| `qc_status` | Text | No | `CHECK IN ('passed','flagged','failed')` from Capture QC |
| `qc_report_json` | JSON | Yes | Blur variance, clipping fraction, channel checks; produced by `grainvision_core.registration` QC |
| `source_manifest_sha256` | Char(64) | Yes | FK `assets`; original file names and provenance for replayed or archival data |
| `ingested_via` | Text | No | `CHECK IN ('api_upload','edge_sync')` |
| `ingested_by_user_id` | Uuid | Yes | FK `users` |
| `ingested_by_device_id` | Uuid | Yes | FK `devices`; `CHECK ((ingested_via = 'api_upload') = (ingested_by_user_id IS NOT NULL) AND (ingested_via = 'edge_sync') = (ingested_by_device_id IS NOT NULL))`. The receipt (`sync_inbox.image_pair_id`) points to the pair, not the reverse (PCH-16). `[CX-02]` |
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

- **Constraints:** UK `(device_id, version_tag) WHERE device_id IS NOT NULL` and UK `(version_tag) WHERE device_id IS NULL` (partial unique indexes, so archival tags are also unique; a plain composite UK would allow duplicate NULL-device rows). `[CX-15]` **Lifecycle:** permanent; a new calibration is a new row.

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
| `sha256` | Char(64) | No | FK `assets`; primary (or only) weight file. **Not unique** (PCH-14) `[CX-04]` |
| `secondary_sha256` | Char(64) | Yes | FK `assets`; `CHECK ((arm_code = 'C_dual_branch') = (secondary_sha256 IS NOT NULL))` |
| `artifact_manifest_sha256` | Char(64) | No | FK `assets`; the arm manifest produced by `ai-model` (ordered weight hashes, class map, input specification, export settings) |
| `artifact_identity_sha256` | Char(64) | No | **UK**; computed by `grainvision_core` from the canonical manifest. The worker's model cache key; recorded on every run. `[CX-04]` |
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
| `parent_masks_source_run_id` | Uuid | Yes | | **No FK** (PCH-16): validated at enqueue (published, same `image_pair_id`, compatible Stage-1 paradigm and artifact; OD-04) and enforced again by `analysis_runs`' FK at publication `[CX-02, CX-06]` |
| `inference_location` | Text | No | | Fixed at enqueue (`host_api`, or `hybrid_host_api` when a device requested inference on its own synced capture) and copied to the run |
| `requested_by_user_id` | Uuid | Yes | | FK `users` |
| `requested_by_device_id` | Uuid | Yes | | FK `devices`; `CHECK` exactly one requester |
| `status` | Text | No | `queued` | `CHECK IN ('queued','running','succeeded','failed','cancelled')` |
| `attempt_count` | Integer | No | 0 | `CHECK (>= 0)` |
| `max_attempts` | Integer | No | 3 | Proposed; configurable |
| `worker_lease_id` | Text | Yes | | |
| `lease_generation` | Integer | No | 0 | `CHECK (>= 0)`; incremented on every claim |
| `lease_expires_at_ms` | BigInteger | Yes | | UTC epoch ms, written only as `db_now_ms() + :ttl_ms` `[CX-01]` |
| `next_attempt_at_ms` | BigInteger | No | `db_now_ms()` | Back-off: `db_now_ms() + :backoff_ms` |
| `last_error` | Text | Yes | | Truncated, no secrets or paths |
| `last_error_class` | Text | Yes | | `CHECK IN ('transient','permanent')` |
| `created_at`, `updated_at` | DateTime | No | | |
| `finished_at` | DateTime | Yes | | |

- **Constraints:** `CHECK (status <> 'running' OR (worker_lease_id IS NOT NULL AND lease_expires_at_ms IS NOT NULL))`; `CHECK (status = 'running' OR lease_expires_at_ms IS NULL)`; `CHECK (status NOT IN ('succeeded','failed','cancelled') OR finished_at IS NOT NULL)`.
- **Indexes:** partial `(next_attempt_at_ms) WHERE status = 'queued'`; partial `(lease_expires_at_ms) WHERE status = 'running'`; `(image_pair_id)`.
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

- **Constraints `[CX-07]`:** UK `(job_id, lease_generation)`; `CHECK ((ended_at IS NULL) = (outcome IS NULL))`. The attempt row is inserted in the **same transaction** as the claim, and closed in the **same transaction** as the job's success, failure, retry or expiry transition (fenced by `lease_generation`), so a crash can never leave a succeeded or requeued job with an open attempt. `ended_at`/`outcome` may change once, from `NULL` (column-limited trigger, Section 11.2).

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
| `schema_version` | Text | No | Contract version used at publication, e.g. `gv-kernel-v1.0` (field 1) `[CX-05]` |
| `sample_id` | Uuid | No | Snapshot of the pair's sample at publication; service verifies it equals the pair's session sample `[CX-05]` |
| `cultivar_code_at_publish` | Text | Yes | Snapshot of the cultivar code (field 6); `NULL` = untagged pilot `[CX-05]` |
| `artifact_identity_sha256` | Char(64) | No | Copied from the artifact; with `model_artifact_id` gives both ordered weight hashes `[CX-04]` |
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
| `px_per_mm` | Float | Yes | Field 26; `CHECK ((calibration_valid AND px_per_mm IS NOT NULL AND px_per_mm > 0) OR (NOT calibration_valid AND px_per_mm IS NULL))` `[CX-03]` |
| `detected_count` | Integer | No | Number of this run's `kernel_measurements` rows (one per top-level instance measured, whether the instance is local or reused from the Stage-1 source run) `[CX-R04]` |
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
| `published_at` | DateTime | No | |

- **Summary consistency `CHECK`s (proposed):**
  - `eligible_kernel_count = eligible_valid_kernel_count + invalid_kernel_count`
  - `detected_count = eligible_kernel_count + excluded_kernel_count`
  - `chalky_kernel_count <= eligible_valid_kernel_count`
  - `sum_valid_chalky_pixels <= sum_valid_grain_pixels`
  - `(eligible_valid_kernel_count = 0) = (count_chalky_pct IS NULL)`, and likewise for `mean_r_chalk` and `area_weighted_chalky_pct` (zero denominator → null, `QA-SCI-06`)
  - all counts `>= 0`; percentages within `[0,100]`; `mean_r_chalk` within `[0,1]`
- **Cross-row consistency** (summaries vs kernel rows) cannot be a `CHECK`; the publish service verifies it inside the publish transaction and a test asserts it.
- **Indexes:** `(image_pair_id, published_at)`, `(model_artifact_id)`, `(config_sha256)`, UK `job_id`, UK `(id, quantification_paradigm)` (target of the composite FK from `kernel_measurements`), UK `(id, image_pair_id)` (target of the source-run guard).
- **Publication guards `[CX-06]`** (service, inside the publish/import transaction, each with a test): `id` equals the job's reserved `run_id`; `image_pair_id`, `model_artifact_id`, `config_sha256`, paradigm and calibration equal the job's; a `parent_masks_source_run_id` names a sealed run on the **same pair** with a compatible Stage-1 paradigm and artifact (OD-04).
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
| `parent_instance_run_id` | Uuid | Yes | Run that owns the parent; equals `run_id`, or the run's `parent_masks_source_run_id` for a conditioned Paradigm 2 run (service-verified) `[CX-R04]`. `CHECK ((parent_instance_id IS NULL) = (parent_instance_run_id IS NULL))` |
| `parent_instance_id` | Uuid | Yes | Composite FK `(parent_instance_id, parent_instance_run_id)` → `predicted_instances(id, run_id)`, so a child can only point to a parent in its own run or its declared Stage-1 source `[CX-06, CX-R04]`; set only for `chalky_region` children that were **assigned** to a parent. `CHECK (parent_instance_id IS NULL OR class_name = 'chalky_region')`; parent class `milled_grain` checked by the publish service |
| `association_status` | Text | Yes | For `chalky_region` only: `CHECK IN ('assigned','rejected_noise','ambiguous')` — keeps rejected and ambiguous children as evidence (master §7.3) |
| `confidence` | Float | Yes | `[0,1]` |
| `area_px` | BigInteger | No | Raw mask pixel count, `CHECK (>= 0)` |
| `bbox_x_min`, `bbox_y_min`, `bbox_x_max`, `bbox_y_max` | Integer | No | Half-open, original RGB frame; `CHECK (x_min < x_max AND y_min < y_max AND x_min >= 0 AND y_min >= 0)`; the service also checks `x_max <= width_px`, `y_max <= height_px`. This is the **detector box**, so it stays positive even if the decoded mask is empty (that kernel is then `invalid_geometry`, Section 8.2a). `[CX-21]` |
| `mask_rle` | Text | No | COCO compressed RLE `counts`; size taken from the image pair. `CHECK (length(mask_rle) <= 65536)`; the cap is provisional until measured on dense real trays (OD-03); an over-cap mask makes publication fail with a permanent `mask_too_large` error, never a silent truncation `[CX-19]` |
| `mask_rle_sha256` | Char(64) | No | SHA-256 of the **canonical RLE object** `{"size":[h,w],"counts":"…"}` (canonical JSON from `grainvision_core`), so mask identity includes its dimensions `[CX-19]` |

- **Indexes:** UK `(run_id, instance_index)`; UK `(id, run_id)` (target of the composite FKs); `(parent_instance_id)`.
- **Publication checks (service, via the core codec):** every RLE decodes to the pair's `height_px × width_px`; `area_px` equals the decoded pixel count.
- **Note:** For Paradigm 2 runs conditioned on a Stage-1 run, parent masks are *not* copied; measurements reference the source run's instances (OD-04).

#### `kernel_measurements` — Gate 1 (P0) — **append-only**; the scientific core
- **Purpose:** One measurement per (run, top-level instance, paradigm). Holds contract fields 27–48 that are kernel-specific.
- **Objectives:** DO-2.3. **Tasks:** `GV-AI-02` (computation), `GV-API-02` (persistence).

| Column | Type | Null | Contract field / notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `run_id` | Uuid | No | FK `analysis_runs` |
| `instance_id` | Uuid | No | The parent or excluded object |
| `instance_run_id` | Uuid | No | Composite FK `(instance_id, instance_run_id)` → `predicted_instances(id, run_id)`. Equals `run_id`, or the run's `parent_masks_source_run_id` for a conditioned Paradigm 2 run (verified by the publish service) — an instance from an unrelated run or pair cannot be measured `[CX-06]` |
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
| `clipped_chalk_rle_sha256` | Char(64) | Yes | Canonical RLE object hash (as above) |

Fields 1–26 come from the joined run; 27 (`kernel_id`) is derived as `<run_id>:k<kernel_index>`; 37 from the run; 42 (`confidence_grain`), 46 (`bbox_xyxy_px`) and 47 (`grain_mask_rle`) from the joined instance. Nothing is stored twice.

- **Constraints:** UK `(run_id, instance_id, quantification_paradigm)` (contracts §6.2); UK `(run_id, kernel_index)`. Scientific `CHECK`s in Section 8.2.
- **Indexes:** `(run_id, measurement_validity)` for summaries and sweeps; `(instance_id)`.
- **Access:** paginated by `(run_id, kernel_index)`; sweep scans `(run_id)` valid rows only.

#### `run_seals` — Gate 1 (P0) — **append-only**; the last row of every publication (PCH-13) `[CX-05]`
- **Purpose:** Marks a run as complete and freezes what it exports. Written as the **final** statement of the publish (or edge-import) transaction.

| Column | Type | Null | Notes |
|---|---|---|---|
| `run_id` | Uuid | No | PK; FK `analysis_runs` |
| `instance_count`, `kernel_count` | Integer | No | Must equal the rows inserted (service-verified before insert) |
| `run_manifest_sha256` | Char(64) | No | FK `assets`; provenance, denominators, exclusions, scale, serializer version, row counts |
| `export_json_sha256` | Char(64) | No | FK `assets`; canonical JSON export bytes produced by the core serializer at publication |
| `export_csv_sha256` | Char(64) | No | FK `assets`; canonical CSV export bytes |
| `sealed_at` | DateTime | No | |

- **Seal triggers (both engines):** `BEFORE INSERT` on `predicted_instances` and `kernel_measurements` rejects the row if a `run_seals` row already exists for its `run_id`. Children can therefore be inserted only inside the publication transaction that later writes the seal.
- **Reads:** a run without a seal is never served (it cannot exist after commit, because the seal is in the same transaction; the rule is defence in depth). Exports stream the sealed bytes, so an export is **byte-identical** across cultivar edits, core upgrades and retries; reanalysis creates a new run and new seal.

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
| `manifest_sha256` | Char(64) | No | FK `assets`; the split manifest from `ai-model` |
| `split_strategy` | Text | No | e.g. `sample_grouped_70_20_10` |
| `rights_confirmation_ref` | Text | Yes | Reference to the written rights decision (dataset-rights sign-off) |
| `frozen_at` | DateTime | Yes | |
| `created_at` | DateTime | No | |

#### `evaluation_reports` — append-only
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `report_sha256` | Char(64) | No | FK `assets`, UK |
| `dataset_version_id` | Uuid | No | FK `dataset_versions` |
| `gate` | Text | No | `CHECK IN ('3A','3B')` |
| `experiment_label` | Text | No | |
| `producer_git_sha` | Char(40) | No | `ai-model` commit |
| `ai_core_version` | Text | No | |
| `reference_snapshot_sha256` | Char(64) | No | FK `assets`; manifest listing the exact run IDs, configuration hashes, submission and adjudication IDs and reference versions used. Required for every report (revision 3) `[CX-12, CX-22]` |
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
| `population` | Text | No | `CHECK IN ('matched_kernels','end_to_end_reference','end_to_end_predictions','all_samples')` — which denominator the value uses, so conditional matched-kernel metrics can never be confused with end-to-end coverage `[CX-22]` |
| `n_denominator` | Integer | No | Size of that population |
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
| `assignment_kind` | Text | No | `CHECK IN ('rating','adjudication')`; an adjudication assignment authorizes the adjudication routes only `[CX-11]` |
| `protocol_version` | Text | No | Frozen evaluator protocol |
| `status` | Text | No | `CHECK IN ('assigned','submitted','withdrawn')` |
| `assigned_by_user_id` | Uuid | No | FK `users` |
| `assigned_at` | DateTime | No | |
| `submitted_at` | DateTime | Yes | |

- **Constraints:** UK `(evaluator_id, image_pair_id, assignment_kind)`. **Security:** the authorization key for every `/v1/evaluator/*` route; the service refuses an adjudication assignment for a person who holds a rating assignment on the same pair `[CX-11]`.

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
| `chalk_mask_status` | Text | No | `CHECK IN ('provided','empty_valid','not_required','cannot_judge')`; with `CHECK ((chalk_mask_status = 'provided') = (chalk_mask_rle IS NOT NULL))` and `CHECK ((judgment = 'cannot_judge') = (chalk_mask_status = 'cannot_judge'))`. Distinguishes "no chalk" from "not drawn". Whether a mask is **required** for a given judgment is set by the frozen protocol (OD-18) `[CX-12]` |
| `chalk_mask_rle`, `chalk_mask_rle_sha256` | Text, Char(64) | Yes | Independent region-level reference mask (the redundant `human_is_chalky` column of revision 1 is removed; the label is `judgment`) |
| `grain_mask_rle`, `grain_mask_rle_sha256` | Text, Char(64) | Yes | Optional independent footprint |
| `annotation_version` | Text | No | |
| `ai_labels_hidden` | Boolean | No | `CHECK (ai_labels_hidden)` — always true; records the blinding condition |
| `submitted_at` | DateTime | No | |

- **Constraints:** UK `(evaluator_id, reference_kernel_id, annotation_version)`.
- **Which version feeds agreement `[CX-12]`:** proposed default — the **first** submission per `(evaluator, reference_kernel)` under the assignment's `protocol_version` is the independent rating used for pre-adjudication kappa; later versions are retained but never replace it. To be confirmed with L2 (OD-18).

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

#### `adjudication_inputs` — append-only `[CX-12]`
| Column | Type | Null | Notes |
|---|---|---|---|
| `adjudication_id` | Uuid | No | FK `adjudications` |
| `submission_id` | Uuid | No | FK `evaluator_submissions`; service checks the same `reference_kernel_id` |

- **Constraints:** PK `(adjudication_id, submission_id)`. Binds each adjudication to the exact independent submissions it resolved, so historical results can be reproduced even after later revisions. The service requires the eligible **original** (first-version, per OD-18) submissions from at least two distinct raters for that reference kernel, all inserted in the adjudication's own transaction `[CX-12]`.

#### `instance_reference_matches` — append-only
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `run_id` | Uuid | No | FK `analysis_runs` |
| `matching_algorithm_version` | Text | No | |
| `predicted_instance_id` | Uuid | Yes | FK `predicted_instances` |
| `reference_kernel_id` | Uuid | Yes | FK `reference_kernels` |
| `match_status` | Text | No | `CHECK IN ('matched','unmatched_prediction','unmatched_reference')` with matching nullability `CHECK`s |
| `mask_iou` | Float | Yes | `[0,1]`; `CHECK (match_status <> 'matched' OR (mask_iou IS NOT NULL AND mask_iou >= 0.5))` (proposed threshold, pending sign-off) `[CX-03]`. Service checks that the reference kernel's `image_pair_id` equals the run's `[CX-06]` |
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
| `payload_sha256` | Char(64) | No | **Recomputed by the server** from the canonical payload (core canonical-JSON function over metadata, asset list and IDs); a mismatch with the declared digest is `422` `[CX-08]` |
| `event_type` | Text | No | `CHECK IN ('capture_pair_upload','analysis_run_upload','calibration_profile_upload')`. **Gate 1 accepts only `capture_pair_upload`**; the others return `422 unsupported_event_type` until enabled (calibration: Gate 2 with OD-16; runs: Gate 4) `[CX-09, CX-13]` |
| `image_pair_id` | Uuid | Yes | FK `image_pairs` |
| `run_id` | Uuid | Yes | FK `analysis_runs` |
| `committed_at` | DateTime | No | Only rows that were durably committed exist |

- **Indexes:** UK `(image_pair_id) WHERE image_pair_id IS NOT NULL` and UK `(run_id) WHERE run_id IS NOT NULL` — reverse lookup, and a pair or run is delivered by at most one receipt (PCH-16) `[CX-16]`.

#### `sync_conflicts` — Gate 1 (P0) — mutable resolution fields only
| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | Uuid | No | PK |
| `device_id` | Uuid | No | FK `devices` |
| `idempotency_key` | Text | No | |
| `expected_payload_sha256` | Char(64) | No | From the existing inbox row |
| `received_payload_sha256` | Char(64) | No | |
| `received_payload_asset_sha256` | Char(64) | Yes | FK `assets`; quarantined copy for review |
| `received_at` | DateTime | No | |
| `resolution` | Text | No | `CHECK IN ('pending','rejected','accepted_as_new_key')`, default `pending`; may change once from `pending` (Section 11.2) |
| `resolved_by_user_id` | Uuid | Yes | FK `users` |
| `resolved_at` | DateTime | Yes | |

### 7.K Reporting and Traceability

#### `audit_events` — Gate 1 (P0, M1) — PROPOSED, append-only ([`022` §7.2](../plans/022-m1-identity-design-reconciliation.md#72-audit_events--append-only-m1-d1-m1-d2))

- **Purpose:** Append-only security and lifecycle audit log (proposed under M1-D1, M1-D2). Common M1 rules in `§7.A` apply.

| Column | Type | Null | Default | Constraints / notes |
|---|---|---|---|---|
| `id` | Uuid | No | app `uuid4` | PK |
| `occurred_at` | UtcDateTime | No | app | |
| `actor_type` | Text | No | — | `CHECK (actor_type IN ('user','device','system'))` |
| `actor_id` | Uuid | Yes | — | `users.id` for `user`; NULL for `system`; NULL for a valid token without a row. `CHECK (actor_type <> 'system' OR actor_id IS NULL)`. No FK (polymorphic) |
| `action` | Text | No | — | `CHECK (length(action) BETWEEN 3 AND 64)`. Application allowlist below |
| `entity_type` | Text | Yes | — | `CHECK ((entity_type IS NULL) = (entity_id IS NULL))` |
| `entity_id` | Text | Yes | — | Text, because later entities include non-UUID keys (`kernel_id`) |
| `outcome` | Text | No | — | `CHECK (outcome IN ('success','denied','error'))` |
| `request_id` | Text | Yes | — | Server-generated `req_<32 hex>` (`022` R-02); NULL for CLI events |
| `detail_json` | JSON (JSONB on PostgreSQL) | Yes | — | Per-action key allowlist, ≤ 4 KiB serialized (application check) |

- **Indexes:** `ix_audit_occurred_at (occurred_at)`; `ix_audit_entity (entity_type, entity_id)`; `ix_audit_actor (actor_type, actor_id)`.
- **M1 action allowlist (proposed, replaces earlier examples per [`022` X-15](../plans/022-m1-identity-design-reconciliation.md#4-contradiction-register-every-conflicting-passage-has-a-disposition)):** `user.created`, `user.updated`, `user.role_changed`, `user.deactivated`, `user.reactivated`, `user.link_failed` (Package L), `user.provisioning_requested`, `user.provisioning_failed`, `user.provisioning_needs_attention`, `user.provisioning_abandoned`, `user.auth_identity_deleted` (Package P), `system.bootstrap_admin`, `system.admin_recovered`, `system.admin_deactivated_by_recovery`, `auth.account_not_provisioned`, `auth.account_inactive`, `authz.forbidden`. Later milestones extend this allowlist via reviewed changes; invalid/expired/malformed tokens are logged only and never written to `audit_events` (`022` X-07).
- **Detail allowlist:** UUIDs, role names, state names, error *classes*, `version` numbers, `authorization_ref` (CLI), and for denials `auth_subject`, `method`, `route_template`. Never tokens, passwords, keys, emails, provider error text, request bodies or validation inputs.
- **Transactions:** success mutation + audit in one transaction (audit failure rolls back → `500`). Denials and provider/link failures: separate short transaction after the request transaction, best-effort (failure → `error` log + counter; response unchanged).
- **Protection (PD-04 M1 portion, proposed):** row triggers refuse `UPDATE`/`DELETE` (both engines); statement trigger refuses `TRUNCATE` (PostgreSQL); `SELECT`/`INSERT` only with explicit `gv_runtime` policies (`audit_rt_select`, `audit_rt_insert`), and no grant or policy for `UPDATE`/`DELETE`/`TRUNCATE` ([`022` §6.2](../plans/022-m1-identity-design-reconciliation.md#62-permission-matrix-postgresql)). Stated limit: a compromised runtime can still insert false rows.
- **Retention:** never deleted in M1; OD-10 governs any future purge via the owner-only maintenance exception ([`016` §8](../plans/016-corrected-m1-implementation-readiness.md#8-audit-evidence-protection--pd-04-m1-portion-recommendation-owner-decision)).
