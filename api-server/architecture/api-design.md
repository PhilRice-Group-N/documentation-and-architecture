# API Design and Error Handling

> **Status: MIXED — Full specification PROPOSED (not approved for implementation).** Only the WG-1 local `GET /v1/health` (DB connectivity + Alembic migration health, confirmed sufficient in [`020`](../plans/020-wg1-final-human-approval-record.md) #1) and structured error-envelope foundation (§7.3, §11) are authorized (`011` `APP-01`), independently verified (`019`), and owner-approved (`020`) at `api-server` `d0db14d` (PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), manual merge pending). Storage readiness checks (`020` #2), core/worker health signals, all other `/v1` routes, and OpenAPI contract additions (`OD-B01`) remain **PROPOSED** (see [`../APPROVALS.md`](../APPROVALS.md)).
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/003`](../plans/003-backend-architecture-plan.md) (revision 3, `8a012f2`) §7, §11, §14.3–14.4; endpoint changes from [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03) §5.4. Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

Every `/v1` route: the canonical ones from the blueprint, the proposed additions (kept separate), examples, and the error envelope. Login and logout are **not** API routes any more: the dashboard uses Supabase Auth directly and sends the token to FastAPI.

## 7. API Design

### 7.1 Conventions

- Base path `/v1`; JSON bodies; `snake_case` field names identical to `gv-kernel-v1.0` where they overlap.
- **Entity IDs** (`run_id`, `image_pair_id`, `session_id`, …) are UUID strings; the contracts page's readable IDs such as `run_syn_0001` are fixture labels. **Scientific record IDs** are strings with their own format: `kernel_id` is derived as `<run_id>:k<kernel_index>` (contract field 27) and is not a UUID `[CX-13]`.
- Pagination: cursor-based (`?after=<last key>&limit=<n>`, default 100, max 1000).
- Errors: one envelope (§11).
- Idempotency: `POST /v1/runs` and `POST /v1/edge/sync` require `idempotency_key`; asset uploads are idempotent by content hash.
- OpenAPI generated from the FastAPI app and committed as `openapi/v1.json` per release; frozen at Gate 0 (`GV-ARCH-03`). The freeze covers **all 11 canonical routes** (including Gate 3A shapes) plus approved additions; routes whose gate has not opened are present in the spec and return `501 not_available_until_gate` with a stable error body `[CX-13]`.

### 7.2 Canonical endpoints (from the blueprint contracts page — preserved)

**`POST /v1/sessions`** — Gate 1, P0, `GV-API-01`, BE-OBJ-02
- *Purpose:* register a capture session for an existing sample.
- *Request:* `{session_id?, sample_id, device_id?, capture_source, started_at, notes?}`; `cultivar_id` accepted for compatibility and must equal the sample's cultivar (PCH-03). A device may supply its own producer-generated `session_id`.
- *Response:* `201` `{session_id, …}`; identical re-registration of the same `session_id` **by the same creator** → `200`; by another principal → `403` `[CX-R07]`.
- *Auth:* admin, researcher, operator; **or a device** for its own `device_id` (contracts: "scoped operator/device auth") `[CX-10]`. Devices that are offline create the session inside the `capture_pair_upload` sync event instead; both paths store the same row.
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
- *Response:* page of full `gv-kernel-v1.0` records (serialized by `grainvision_core.contracts`), with masks inline as COCO RLE; cursor on `kernel_index`. `?view=summary` returns a **separate projection DTO** (`KernelSummary`: all scalar fields, no RLE) rather than a 48-field record with missing required masks `[CX-13]`.
- *Auth:* as above; evaluator `403`.

**`GET /v1/runs/{run_id}/sweep?min=0.40&max=0.60&step=0.01`** — Gate 1, P0, `GV-API-02`, `QA-SCI-07`
- *Behaviour:* read-only; loads `(grain_pixels, chalky_pixels)` of eligible-valid kernels and calls the core sweep function (integer threshold comparisons). Returns 21 points with `read_only: true` and `stored_operational_threshold: 0.50`.
- *Validation:* `0 ≤ min ≤ max ≤ 1`, `step` from an allowed set, at most 101 points.
- *DB:* `SELECT` only; the transaction is opened read-only.

**`GET /v1/evaluator/tasks/{pair_id}/blinded`** — Gate 3A, P1, `GV-API-03`
- *Response:* contract §4.4 shape: `assignment_id`, `evaluator_code`, `image_pair_id`, `ai_labels_hidden: true`, assignment-scoped asset refs, reference kernel outlines.
- *Auth:* evaluator with an active assignment for that pair; otherwise `403`.

**`POST /v1/evaluator/submissions`** — Gate 3A, P1, `GV-API-03`
- *Request:* `{assignment_id, reference_kernel_id, judgment, chalk_mask_status, chalk_mask_rle?, grain_mask_rle?, annotation_version}` (`chalk_mask_status` distinguishes a drawn mask, a valid empty mask, not required and cannot judge; OD-18) `[CX-12]`.
- *Validation:* assignment ownership; reference kernel belongs to the assignment's pair; RLE decodes to the pair's dimensions (core codec).
- *Response:* `201`; resubmitting the same `(evaluator, reference_kernel, annotation_version)` → `409` (immutable).

**`POST /v1/edge/sync`** — Gate 1, P0, `GV-API-02`, BE-OBJ-05
- *Request:* contract envelope `{event_type, idempotency_key, payload_sha256, image_pair_id?, run_id?, assets[], payload}` where `payload` carries the session/pair metadata (`capture_pair_upload`, Gate 1) or a run manifest plus `gv-kernel-v1.0` records (`analysis_run_upload`, Gate 4). `payload_sha256` is defined as the SHA-256 of the core's canonical JSON of `{event_type, payload, assets, image_pair_id, run_id}` and is **recomputed by the server** `[CX-08]`. Other event types return `422 unsupported_event_type` until their gate `[CX-09]`.
- *Behaviour:* see §9.
- *Responses:* `201` first commit; `200` `acknowledged_replay`; `409` `idempotency_digest_conflict` + quarantine (committed before replying); `401`/`403` credentials or ownership; `422` missing or mismatched assets, declared-vs-recomputed digest mismatch, unknown sample (`missing_dependency`).

**`GET /v1/benchmarks`** — Gate 3A, P1, `GV-API-03`
- *Response:* metrics from `evaluation_metrics` grouped by family, arm, paradigm, seed and stratum, keeping conditional matched-kernel metrics separate from end-to-end coverage.
- *Auth:* admin, researcher, operator; evaluator `403`.

**`GET /v1/runs/{run_id}/export?format=json|csv`** — Gate 1, P0, `GV-API-02`, `QA-API-07`
- *Behaviour `[CX-05]`:* streams the **sealed export bytes** written at publication (`run_seals.export_json_sha256` / `export_csv_sha256`), so an export is byte-identical on every download, across cultivar edits and core upgrades. Nothing is re-serialized on request.
- *JSON:* `{"manifest": {…}, "kernels": [ …gv-kernel-v1.0… ]}` as produced by the core serializer at publication.
- *CSV:* null → blank, complex fields JSON-encoded; the sealed run manifest is available from `GET /v1/runs/{run_id}/manifest` and its SHA-256 is sent in an `X-GV-Manifest-SHA256` header.
- *Auth:* as runs; evaluator `403`; `audit_events` row `export.generated`.

### 7.3 Proposed additions (not in the canonical list — need agreement before the OpenAPI freeze)

| Method & route | Purpose | Auth | Gate | Why it is needed |
|---|---|---|---|---|
| `GET /v1/health` | Liveness/readiness: DB reachable, migration head, blob store writable, core version, worker heartbeat age | none (no secrets in body) | 0 | Deployment and QA |
| `GET /v1/auth/me` | Current user and role (login/logout happen in Supabase Auth, SB-02) | user | 1 (M1) | The dashboard needs the application role |
| `GET /v1/users`, `GET /v1/users/{id}` | **New (M1-D6).** Admin list and detail | admin | 1 (M1) | Admin screen needs to find accounts to change or deactivate |
| `POST /v1/users`, `PATCH /v1/users/{id}` | Admin-managed accounts and roles; `POST` requires `Idempotency-Key`, creates the Supabase Auth user server-side and may return `202 provisioning_pending`; `PATCH` requires `expected_version`. Contract: [`../plans/016`](../plans/016-corrected-m1-implementation-readiness.md) §9 | admin | 1 (M1) | Roles must never be client-assigned (predecessor P-07); public sign-up is off |
| `POST /v1/samples`, `GET /v1/samples`, `GET /v1/samples/{id}` | Register and browse physical samples | admin, researcher, operator | 1 | `POST /v1/sessions` needs an existing `sample_id`; frontend `GV-WEB-01` creates samples |
| `GET /v1/cultivars`, `POST /v1/cultivars` | Cultivar reference data | read: staff; write: admin, researcher | 1 | `samples.cultivar_id` |
| `GET /v1/sessions/{id}`, `GET /v1/image-pairs/{id}` | Session and pair detail (incl. QC) | staff | 1 | Inspector and run list |
| `GET /v1/runs` | Run list with filters (sample, pair, model, status) | staff; evaluator `403` | 1 | `GV-WEB-01` Run List |
| `GET /v1/runs/{run_id}/manifest` | Run manifest (provenance, denominators, exclusions, scale, checksums) | staff | 1 | CSV exports need a companion manifest |
| `GET /v1/assets/{sha256}` | Stream an original or run-derived image to staff (inspector) | staff; evaluator `403` | 1 | Inspector must load RGB, raw NIR and registered NIR |
| `GET /v1/model-artifacts`, `POST /v1/model-artifacts` | List and register frozen artifacts (manifest + uploaded weights, verified) | list: staff; register: admin | 1 | Jobs reference `model_artifact_id` |
| `POST /v1/devices`, `GET /v1/devices`, `DELETE /v1/devices/{id}/credentials/{cred_id}` | Register device record, list, revoke a credential. **Secrets are issued only by the server-side `scripts/provision_device.py` command**, never in an HTTP response to a browser `[CX-10]` | admin | 1 | Contract requires rotatable scoped credentials; predecessor registration was public |
| `GET /v1/edge/samples` | Device pulls the active sample list before going offline | device | 1 | Offline captures must reference an existing sample (OD-16) `[CX-09]` |
| `PUT /v1/edge/assets/{sha256}` | Device uploads one blob by hash (server re-hashes; mismatch `422`) | device | 1 | The sync envelope lists asset hashes but has no byte transport |
| `GET /v1/sync/conflicts`, `POST /v1/sync/conflicts/{id}/resolve` | Review quarantined uploads | admin | 1 | Quarantine needs an operator workflow |
| `POST /v1/calibration-profiles`, `GET /v1/calibration-profiles` | Store calibration computed by the core | write: admin, researcher, device (via sync); read: staff | 1 (nullable use) / 2+ | Runs reference calibration |
| `POST /v1/edge/runs`, `GET /v1/edge/runs/{run_id}` | Device requests host inference for its own synced pair (Hybrid Bridge) and reads back the result to display `inference_location` provenance on the kiosk; device may only read runs of pairs it uploaded | device | 2 | Gate 2 requires the legacy Pi to display host-computed results with provenance |
| `GET /v1/evaluator/assets/{assignment_id}/{rgb\|nir}` | Assignment-scoped original image for any **active** assignment of the caller, rating **or** adjudication, limited to that assignment's pair `[CX-R06]` | evaluator (rater or adjudicator) | 3A | Named in contracts §4.4 and `QA-API-08` but not in the endpoint table |
| `POST /v1/evaluation/assignments`, `POST /v1/evaluation/reference-kernels` | Create rating and adjudication assignments and reference footprints (staff namespace, outside `/v1/evaluator/*`) `[CX-11]` | admin, researcher | 3A | PCH-05 |
| `GET /v1/evaluator/adjudications/{assignment_id}/{reference_kernel_id}`, `POST /v1/evaluator/adjudications` | Blinded adjudication inside the evaluator namespace, authorized by an adjudication assignment `[CX-11]` | evaluator (adjudicator) | 3A | PCH-04 |
| `GET /v1/evaluation/agreement?protocol_version=…` | Pre-adjudication Cohen's kappa (computed by a core function) from the first independent submission per rater and kernel (OD-18) `[CX-12]` | admin, researcher | 3A | BE-OBJ-06 "kappa service" |
| `POST /v1/evaluation-reports` | Import an `ai-model` evaluation report and its metrics | admin, researcher | 3A | Source data for `/v1/benchmarks` |
| `POST /v1/evaluation/matches:import` | Persist matching results computed by the core (same-pair guard) | admin, researcher | 3A | `instance_reference_matches` |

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

## 11. Error Handling

Envelope (aligned with the contracts page's `409` example):

```json
{"error": "<machine_code>", "message": "<safe human text>", "request_id": "<id>", "details": {}}
```

| HTTP | Typical codes |
|---|---|
| `400` | `unreadable_image`, `invalid_rle` |
| `401` | `not_authenticated` (missing, invalid or expired token), `invalid_device_credentials` |
| `202` | `provisioning_pending` (account creation not yet resolved; retry with the same `Idempotency-Key`) |
| `403` | `forbidden` (no detail about what exists); `account_not_provisioned` (valid Supabase token, no `users` row); `account_inactive` (row deactivated) |
| `404` | `not_found` |
| `409` | `idempotency_key_reuse`, `idempotency_digest_conflict`, `immutable_record`, `cultivar_mismatch`, `provisioning_in_progress`, `account_already_exists`, `auth_identity_exists_unlinked`, `version_conflict`, `last_admin` |
| `413` / `415` | `payload_too_large`, `unsupported_media_type` |
| `422` | Pydantic validation; `asset_hash_mismatch`; `missing_dependency` |
| `503` | `database_unavailable`, `blob_store_unavailable`, `auth_keys_unavailable` (JWKS cannot be fetched and no fresh cached keys) |

Job failures are reported in `GET /v1/runs/{run_id}` (`job_status = "failed"`, `last_error_class`, sanitized `last_error`), not as HTTP errors. Error messages never include file-system paths, SQL or secrets.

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
