# 004 — Backend Implementation Roadmap (`api-server`)

> **Status: PROPOSED — INDEPENDENTLY REVIEWED AND REVISED; AWAITING HUMAN APPROVAL.**
> Revision 2 applies the accepted corrections from [`005`](005-codex-viability-review.md); revision 3 applies the re-verification corrections (005 addendum). See [`006`](006-planning-reconciliation.md). Corrections are tagged `[CX-nn]` / `[CX-Rnn]`.
> Planning document only. Nothing here is implemented. This roadmap does **not** create a new project backlog: every work group below is a slice of an existing `GV-*` task from the blueprint's [Acceptance Gates & Backlog](https://github.com/PhilRice-Group-N/project-blueprint) page, ordered by dependency. No calendar dates or durations are given.

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-03 |
| **Author** | Claude (Planner role) |
| **Source Repository** | `api-server` |
| **Project Blueprint Objective** | `DO-3.1`, `DO-3.2` (`BE-OBJ-01` … `BE-OBJ-06`); `DO-4.1` |
| **Related GV Task IDs** | `GV-ARCH-03`, `GV-API-01`, `GV-API-02`, `GV-API-03`, `GV-TEST-01` (backend share) |
| **Inputs** | [`002-database-schema-plan.md`](002-database-schema-plan.md), [`003-backend-architecture-plan.md`](003-backend-architecture-plan.md) |
| **Status** | PROPOSED — REVISED AFTER INDEPENDENT REVIEW AND RE-VERIFICATION (r3); AWAITING HUMAN APPROVAL |

Role names follow the blueprint: Backend Developer (`L3`), AI Engineer (`L1` core / `L2` research), Frontend Developer (`L4`), Shared Edge Integration contact (`L5`), QA Tester. Named people are still pending (`G-02`).

---

## 1. Dependency Order at a Glance

```mermaid
flowchart TD
    WG0["WG-0 Pre-start decisions\n(GV-ARCH-01)"] --> WG1["WG-1 Repository foundation\n(GV-ARCH-03)"]
    WG1 --> WG2["WG-2 Gate 1 schema + migrations\n(GV-ARCH-03)"]
    CORE["GV-ARCH-02\ngrainvision_core v0.1 + gv-kernel-v1.0"] --> WG2
    WG2 --> WG3["WG-3 OpenAPI /v1 freeze\n(GV-ARCH-03)"]
    WG3 --> WG4["WG-4 Auth, users, devices\n(GV-API-01)"]
    WG3 --> WG5["WG-5 Samples, sessions, pairs, blob store\n(GV-API-01)"]
    WG2 --> WG6["WG-6 Durable job queue + leases\n(GV-API-01)"]
    WG5 --> WG7["WG-7 Core integration + worker\n(GV-API-02)"]
    WG6 --> WG7
    AI2["GV-AI-02 runtime + paradigms\n+ compatible ONNX artifact"] --> WG7
    WG7 --> WG8["WG-8 Runs, kernels, sweep, exports\n(GV-API-02)"]
    WG4 --> WG9["WG-9 Edge samples, assets + capture sync\n(GV-API-02, Gate 1)"]
    WG5 --> WG9
    WG9 --> WG9B["WG-9b Hybrid Bridge runs\n(Gate 2)"]
    WG7 --> WG9B
    WG8 --> WG10["WG-10 Frontend integration handoff\n(GV-WEB-02 integration)"]
    WG8 --> WG11["WG-11 Gate 1 hardening + evidence\n(GV-TEST-01, QA-INT-01)"]
    WG9 --> WG11
    WG11 --> WG12["WG-12 Evaluator services\n(GV-API-03, Gate 3A)"]
    WG11 --> WG13["WG-13 Benchmarks + research data\n(GV-API-03, Gate 3A)"]
    WG9B --> WG14["WG-14 Edge run import\n(Gate 4, deferred)"]
```

**Text equivalent.** Decisions come first, then the repository skeleton, then the Gate 1 schema (which also needs the frozen `gv-kernel-v1.0` contract from `GV-ARCH-02`), then the frozen OpenAPI contract. Auth, capture ingestion and the job queue can then proceed in parallel. The real worker needs ingestion, the queue and the AI Engineer's runtime (`GV-AI-02`). Results, exports and capture sync follow; Gate 1 hardening closes the MVP and depends only on the **Gate 1 part** of WG-9, so Pi hardware stays off the software path `[CX-18]`. Hybrid Bridge runs (WG-9b) are Gate 2. Evaluator and benchmark services are Gate 3A. Edge run import is Gate 4 and deferred.

---

## 2. Work Groups

Each work group lists: related objective, existing GV task, responsible role, dependencies, deliverable, Definition of Done (DoD), QA verification and gate.

### WG-0 — Pre-start decisions and contract alignment
| Field | Value |
|---|---|
| Objective | `DO-3.1` / `BE-OBJ-01` |
| GV task | `GV-ARCH-01` (decision record) |
| Responsible | Project Owner (decides); Planner prepares; Backend, AI Engineer, Frontend, Shared Edge consulted |
| Dependencies | Independent review of plans 001–004 reconciled |
| Deliverable | Recorded decisions for the items that block WG-1 to WG-3: OD-02 (user auth), OD-03 (mask storage), OD-04 (Paradigm 2 parent-mask source), OD-05 (truncated-kernel validity and the 002 §8.2a truth table), OD-07 (accepted formats/limits), OD-13 (`409` on key reuse), OD-14 (`inference_location` vocabulary), OD-15 (seals, artifact identity, role-free assets, FK cycles), OD-17 (device token semantics), OD-B01 (endpoint additions), OD-B02 (core interface), PCH-01…PCH-16 accept/reject, OD-11 (org naming). OD-16 (offline sample provisioning) must be decided before WG-9. `[CX-02, CX-09, CX-10, CX-18]` |
| DoD | Each decision has an owner, a recorded outcome, and a link from the blueprint decision register or this repository's `shared/decisions/` |
| QA verification | QA confirms every decision referenced by WG-2/WG-3 exists |
| Gate | Pre-start readiness |

### WG-1 — Repository foundation
| Field | Value |
|---|---|
| Objective | `BE-OBJ-01` |
| GV task | `GV-ARCH-03` |
| Responsible | Backend Developer |
| Dependencies | WG-0 (OD-02 only affects WG-4; WG-1 may start once plans are approved) |
| Deliverable | `api-server` skeleton per `003` §5.4: `pyproject.toml`, hash-locked requirements, `app/main.py`, `config.py`, `errors.py`, `db/` (engine, SQLite pragmas, `db_now_ms()`, `BEGIN IMMEDIATE` hook), `storage/` interface, `GET /v1/health`, Ruff with `TID251` rules, `tests/test_layering.py`, CI running on SQLite and a PostgreSQL service container, `Dockerfile` (no PyTorch), `compose.yaml` for dev, `.env.example`, `README.md`, `AGENTS.md` |
| DoD | CI green on both engines; layering test fails on a deliberately bad import (demonstrated once); health endpoint reports DB and blob store status; image contains no `torch` |
| QA verification | Gate 0 backward checklist (structure and CI evidence) |
| Gate | Gate 0 |

### WG-2 — Gate 1 schema and migrations
| Field | Value |
|---|---|
| Objective | `BE-OBJ-01`, `DO-2.3` (persistence of measurements) |
| GV task | `GV-ARCH-03` |
| Responsible | Backend Developer; AI Engineer reviews scientific `CHECK`s |
| Dependencies | WG-1; `GV-ARCH-02` (`gv-kernel-v1.0` frozen); OD-03, OD-04, OD-05, OD-14, OD-15 `[CX-18]` |
| Deliverable | ORM models and Alembic revisions R0–R5 from `002` §16 (20 tables incl. `run_seals`, scientific `CHECK`s with presence-first guards, partial indexes, append-only, column-limited and seal triggers for both engines, `db_now_ms()`, PostgreSQL role-grant script) |
| DoD | `upgrade head` and `downgrade base` succeed on empty **and populated** SQLite (FKs on) and PostgreSQL; metadata/DB comparison clean; trigger and partial-index catalog matches the expected list after every revision; golden fixtures (`0%`, exact `50%`, `100%`, multi-spot, overlapping children at exactly 5/10, valid zero with an empty clipped mask, invalid/null, missing NIR, failed ECC, truncated kernel) insert through the publish path; each contradictory variant is rejected, including **one missing field at a time** on a valid row, valid with `chalky > grain`, invalid with `r_chalk = 0.0`, label disagreeing with `2*c >= g`, non-hex hash, matched row without IoU; `UPDATE`/`DELETE`/`REPLACE` on append-only tables (including `run_seals`), transitions outside the per-table allowed list, and child inserts after a seal are rejected on both engines; a conditioned Paradigm 2 fixture with a reused parent and a new chalk mask persists and summarizes correctly `[CX-02, CX-03, CX-05, CX-15, CX-R03, CX-R04, CX-R08]` |
| QA verification | Gate 0: `QA-SCI-01`–`06` persistence side; migration logs |
| Gate | Gate 0 |

### WG-3 — OpenAPI `/v1` freeze
| Field | Value |
|---|---|
| Objective | `BE-OBJ-01`; consumed by `FE-OBJ-01`, `EDGE-OBJ-03` |
| GV task | `GV-ARCH-03` |
| Responsible | Backend Developer with AI Engineer (L1) |
| Dependencies | WG-2; OD-B01 |
| Deliverable | Pydantic DTOs for **all 11 canonical routes** (including Gate 3A shapes) and the approved additions; later-gate routes return `501 not_available_until_gate`; separate projection DTOs (e.g. `KernelSummary`); entity UUIDs distinguished from scientific record IDs (`kernel_id`); generated `openapi/v1.json` committed with a version tag, error envelope, synthetic examples `[CX-13]` |
| DoD | Spec generated from code without manual edits; canonical routes and field names match the blueprint contracts page; kernel records reuse `grainvision_core.contracts` types; dashboard **and** edge clients generate from it; spec handed off (integration note in `shared/integration/`). **Provisional wire fixtures** may be shared with Frontend and Shared Edge before the freeze, clearly labelled provisional, so consumer work is not blocked on the full physical schema `[CX-20]` |
| QA verification | Contract review against `docs/reference/contracts.md`; Frontend generates its client successfully |
| Gate | Gate 0 |

### WG-4 — Authentication, users and devices
| Field | Value |
|---|---|
| Objective | `BE-OBJ-02`, `BE-OBJ-05` |
| GV task | `GV-API-01` (signed device token auth, strict CORS) |
| Responsible | Backend Developer |
| Dependencies | WG-3; OD-02 |
| Deliverable | Login/logout/me; admin user management; per-operation role dependencies and deny-by-default route inventory test; device registration, revocation and **server-side credential provisioning** (`scripts/provision_device.py`; no secret in any HTTP response to a browser); device header authentication with expiry, applied to `/v1/edge/*` and to device calls of `POST /v1/sessions`; CORS allowlist; `Origin` check; `audit_events` for auth events; `scripts/create_admin.py` `[CX-10]` |
| DoD | Missing, invalid, expired, revoked or spoofed device credentials → `401`/`403`; a device cannot create a session for another `device_id`; a non-admin cannot change roles or register devices; evaluator role receives `403` on every non-evaluator route in the inventory test; no device secret appears in any HTTP response, log or browser bundle |
| QA verification | `QA-API-06` (auth portion) |
| Gate | Gate 1 |

### WG-5 — Samples, sessions, pairs and the content-addressed store
| Field | Value |
|---|---|
| Objective | `BE-OBJ-02` |
| GV task | `GV-API-01` (SHA-256 media store) |
| Responsible | Backend Developer; AI Engineer supplies Capture QC function |
| Dependencies | WG-3; OD-07. **Transport** (store, validation, rows) can be built and tested against fixtures; **real Capture QC** requires the QC/registration capability from `GV-AI-01` in the core wheel, and WG-5 is not done for Gate 1 evidence until it is integrated (a test fake is allowed only in tests) `[CX-18]` |
| Deliverable | Local filesystem blob store (staging → fsync file → rename → fsync directory, re-hash on read, single-run GC with grace period); media sniffing, size, pixel and decode checks; cultivars, samples (cultivar write-once after first use), sessions, pairs, image-pair detail and staff asset streaming `[CX-05, CX-14]` |
| DoD | Invalid media type, oversize file, decompression-bomb image and traversal filename are rejected with no file written outside the store; re-uploading identical content is idempotent; originals cannot be overwritten |
| QA verification | `QA-API-06` (upload portion) |
| Gate | Gate 1 |

### WG-6 — Durable job queue with live-lease fencing
| Field | Value |
|---|---|
| Objective | `BE-OBJ-03` |
| GV task | `GV-API-01` (durable `JOB_QUEUE` with live-lease recovery fencing) |
| Responsible | Backend Developer |
| Dependencies | WG-2 |
| Deliverable | `POST /v1/runs` enqueue with idempotency, request hashing and source-run validation; `db_now_ms()`; lock-then-fence claim, heartbeat, failure, sweeper and publish (`003` §8.3, `002` §10.3), each with its attempt mutation in the same transaction; worker loop exercised with `tests/fakes/fake_core.py` only `[CX-01, CX-07]` |
| DoD | On **both** engines, the full test list in `002` §10.3 passes (equality at expiry, contention delays, stale generation, concurrent claims, old-worker failure racing a new claim, crash at every transition, `CHECK` violation after the fence, lost connection during `COMMIT`); a zero-row fenced update never mutates an attempt `[CX-R02]`; killing the worker mid-run and restarting yields exactly one sealed run with the same `run_id` and one closed outcome per finished attempt; reanalysis with a new key creates a new `run_id`; the fake core cannot be enabled outside tests |
| QA verification | `QA-API-02`, `QA-API-03` (fixture level) |
| Gate | Gate 1 |

### WG-7 — `grainvision_core` integration and the real worker
| Field | Value |
|---|---|
| Objective | `BE-OBJ-03`, `DO-2.4` |
| GV task | `GV-API-02` (single inference worker invoking pinned `grainvision_core[runtime]`) |
| Responsible | Backend Developer; AI Engineer provides wheel, artifact and manifest |
| Dependencies | WG-5, WG-6; `GV-AI-02`; a compatible frozen ONNX artifact; OD-B02 |
| Deliverable | `app/core_adapter/` (model load from the arm manifest with SHA-256 verification of every weight file, cache keyed by `artifact_identity_sha256`, pipeline call, result → ORM mapping); model artifact registration endpoint and script; derived artifact, manifest and export storage; publish with summary verification, publication guards and seal `[CX-04, CX-05, CX-06]` |
| DoD | A missing or checksum-mismatched artifact ends the job `failed` with `last_error`, no run and no fallback; a genuine pair produces a run whose stored counts, ratios and labels equal the core's output; run records schema version, core version, artifact identity and both ordered weight hashes for Model C, config hash, calibration and registration provenance; registering A, B and a C that shares A's RGB-branch bytes succeeds and each selects its own cached predictor; swapping two same-size pairs or reusing a foreign source run is rejected |
| QA verification | `QA-API-01`; contributes to `QA-INT-01` |
| Gate | Gate 1 |

### WG-8 — Run retrieval, kernels, sweep, manifest and exports
| Field | Value |
|---|---|
| Objective | `BE-OBJ-04`, `DO-2.3` |
| GV task | `GV-API-02` (immutable `ANALYSIS_RUNS`, read-only sweep, JSON/CSV exports) |
| Responsible | Backend Developer; AI Engineer supplies serializers and sweep function |
| Dependencies | WG-7 (WG-8 can be built earlier against fixture runs inserted through the publish path) |
| Deliverable | `GET /v1/runs`, `/v1/runs/{id}`, `/kernels` (full records and `KernelSummary` projection), `/sweep`, `/manifest`, `/export?format=json\|csv` streaming the sealed bytes; audit of exports |
| DoD | Sweep returns 21 points and leaves stored labels unchanged (verified by DB read before/after and by the append-only trigger); JSON keeps `null`, CSV uses blanks plus validity/reason; RLE round-trips; export equals API responses and is byte-identical across downloads, a cultivar edit and a core upgrade; zero-denominator summaries are `null`; `official_gravimetric_chalky_pct` is always `null` |
| QA verification | `QA-SCI-07`, `QA-API-07` |
| Gate | Gate 1 |

### WG-9 — Edge assets, sync, quarantine and Hybrid Bridge runs
| Field | Value |
|---|---|
| Objective | `BE-OBJ-05`, `DO-3.4` (server side) |
| GV task | `GV-API-02` (idempotent `/v1/edge/sync`); Gate 2 support for `GV-EDGE-02` |
| Responsible | Backend Developer; Shared Edge contact builds the client side |
| Dependencies | WG-4, WG-5; OD-16 (sample provisioning); WG-7 for bridge runs (WG-9b) |
| Deliverable | **Gate 1:** `GET /v1/edge/samples`, `PUT /v1/edge/assets/{sha256}`, `POST /v1/edge/sync` (`capture_pair_upload` only; other event types `422`) with server-recomputed canonical digest, ownership checks, race-safe receipt insert, committed quarantine, echoing acknowledgement; `sync_conflicts` admin review routes. **WG-9b, Gate 2:** `POST /v1/edge/runs` and `GET /v1/edge/runs/{id}` with `inference_location = 'hybrid_host_api'` `[CX-08, CX-09]` |
| DoD | Identical replay `200` with no new rows; different digest under the same key `409` with the quarantine committed; simultaneous identical submissions of the same new pair → one receipt and matching acknowledgements; simultaneous conflicting submissions → one receipt + one committed quarantine (on both engines, with per-device serialization) `[CX-R05]`; a staff-created session and a second device cannot be used through device routes `[CX-R07]`; declared-vs-recomputed digest mismatch and altered asset list `422`; unknown sample `422 missing_dependency`; capture accepted before any run exists; asset hash mismatch `422`; a device cannot create sessions for, or add pairs to sessions of, another device, nor read runs for pairs it did not upload; acknowledgement only after commit and directory fsync |
| QA verification | `QA-API-04`; server side of `QA-API-05`; Gate 2 `QA-HW-01` provenance display |
| Gate | Gate 1 (WG-9); Gate 2 (WG-9b) |

### WG-10 — Frontend integration handoff
| Field | Value |
|---|---|
| Objective | `FE-OBJ-01`, `FE-OBJ-02`, `FE-OBJ-03` (consumer side) |
| GV task | Integration part of `GV-WEB-02` (`GV-API-02` dependency) |
| Responsible | Frontend Developer with Backend Developer |
| Dependencies | WG-3 (fixtures), WG-8 (integration) |
| Deliverable | Same-origin dev setup (Vite proxy or reverse proxy), seeded synthetic fixture runs (`scripts/load_synthetic_fixtures.py`), handoff note in `shared/integration/` |
| DoD | Dashboard renders a fixture run end to end through the real API (masks, null-not-zero display, sweep, exports) |
| QA verification | `QA-UI-01` (frontend), with API logs |
| Gate | Gate 1 |

### WG-11 — Gate 1 hardening and evidence
| Field | Value |
|---|---|
| Objective | `DO-4.1`, `DO-4.4` |
| GV task | `GV-TEST-01` (backend share); evidence for `QA-INT-01` |
| Responsible | Backend Developer; QA Tester verifies independently |
| Dependencies | WG-4 … WG-8, the Gate 1 part of WG-9, WG-10 (not WG-9b) `[CX-18]` |
| Deliverable | Complete dual-engine suites (`003` §13); restart-mid-run demonstration with a genuine pair and real artifact; backup/restore procedure (database snapshot first, then store, under the maintenance lock shared with purge; restore re-hashed and missing files reconciled against `purged_at`) tested once `[CX-R09]`; development update in `api-server/updates/` with exact SHAs |
| DoD | All `QA-API-01`–`07`, `QA-SCI-07` suites pass on both engines; `QA-INT-01` evidence recorded with repo SHAs, wheel and model SHA-256, restart log, observed counts and ratios, `inference_location`, export checksums; fixtures alone are **not** reported as a Gate 1 pass |
| QA verification | QA Tester reproduces and records in `qa/test-reports/` |
| Gate | Gate 1 |

### WG-12 — Evaluator services (blinded)
| Field | Value |
|---|---|
| Objective | `BE-OBJ-06`, `DO-4.3` |
| GV task | `GV-API-03` |
| Responsible | Backend Developer; AI Engineer (L2) owns the protocol and matching; Frontend builds `GV-WEB-03` |
| Dependencies | WG-11; frozen evaluator and cultivar protocol; OD-09, OD-18, OD-B05; R6 migration |
| Deliverable | Staff routes under `/v1/evaluation/*` (reference kernels, rating and adjudication assignments, agreement, matches import); evaluator routes under `/v1/evaluator/*` (blinded task and assets, submissions with `chalk_mask_status`, blinded adjudication bound to its input submissions) `[CX-11, CX-12]` |
| DoD | Assigned blinded read contains zero AI fields; every unassigned read, asset and write → `403` with no disclosure and no write; every prediction-bearing route → `403` for raters and adjudicators (route inventory test); an adjudicator cannot adjudicate a kernel they rated; an assigned adjudicator can read the pair's originals and nothing else; evaluators receive `403` (not `501`) on unimplemented prediction routes `[CX-R06]`; an adjudication requires its eligible original submissions in `adjudication_inputs`; submissions and adjudications are immutable and versioned; replaying a disagreement with a third rater, an abstention and a later revision reproduces the original pre-adjudication kappa |
| QA verification | `QA-API-08` (two synthetic evaluators) |
| Gate | Gate 3A |

### WG-13 — Benchmarks and research data access
| Field | Value |
|---|---|
| Objective | `BE-OBJ-06`, `DO-4.2` |
| GV task | `GV-API-03` (benchmark summary API) |
| Responsible | Backend Developer; AI Engineer (L2) defines the report format |
| Dependencies | WG-11; report format from `GV-AI-04`/`GV-AI-05`; R7 migration |
| Deliverable | Dataset versions, evaluation report import (with reference snapshot), `GET /v1/benchmarks` returning each metric's `population` and denominator `[CX-22]` |
| DoD | Imported metrics are traceable to report hash, dataset version, reference snapshot and producer commit; two F1 values with the same model, seed, stratum and unit but different populations import and display as distinct labelled results; Gate 3B families appear without blocking 3A |
| QA verification | `QA-RES-01`/`QA-RES-02` data access portion |
| Gate | Gate 3A / 3B |

### WG-14 — Edge run import (deferred)
| Field | Value |
|---|---|
| Objective | `DO-3.4`, `DO-4.4` |
| GV task | Server support for `GV-EDGE-04` |
| Responsible | Backend Developer with Shared Edge |
| Dependencies | WG-9, WG-9b; Gate 4 prerequisites (`REC-1`, `REC-3`); OD-19 if legacy-direct import is wanted earlier `[CX-13]` |
| Deliverable | `analysis_run_upload` sync event; validation through core contracts, publication guards and seal; `origin = 'edge_import'` runs |
| DoD | Imported runs pass the same `CHECK`s and summary verification as server runs; provenance shows `local_edge_pi5`; replay and conflict behave as for captures |
| QA verification | `QA-HW-03` data path |
| Gate | Gate 4 (outside current MVP) |

---

## 3. Integration Handoffs

| ID | From → To | Content | Needed by |
|---|---|---|---|
| H-AI-01 | AI Engineer → Backend | `grainvision_core` interface (`003` §8.1), v0.1 wheel + SHA-256, golden fixtures, one frozen compatible artifact + manifest | WG-2 (contract), WG-5 (QC), WG-7, WG-8 |
| H-BE-01 | Backend → Frontend | Frozen `openapi/v1.json`, synthetic fixture loader, same-origin dev setup | WG-3, WG-10 |
| H-BE-02 | Backend → Shared Edge | Device registration procedure, sync protocol (`003` §9), error codes | WG-9 |
| H-BE-03 | Backend → QA | Test commands for both engines, fixture descriptions, evidence template | WG-11, WG-12 |
| H-AI-02 | AI Engineer → Backend | Evaluation report format and matching output | WG-12, WG-13 |

Each handoff is recorded in `shared/integration/` using `templates/integration-handoff.md`.

---

## 4. MVP Priorities and Deferred Capabilities

| Priority | Work groups |
|---|---|
| **Must have for Gate 0** | WG-1, WG-2, WG-3 |
| **Must have for Gate 1** | WG-4, WG-5, WG-6, WG-7, WG-8, WG-9, WG-10, WG-11 |
| **Gate 2** | WG-9b (bridge runs) |
| **Gate 3A / 3B** | WG-12, WG-13 |
| **Deferred** | WG-14; S3-compatible blob backend; device telemetry history; sample-level aggregate snapshots; future defect and mass tables; multi-worker scaling |

**Can start before `GV-AI-02` is ready:** WG-1 to WG-4, WG-5 transport, WG-6, WG-8 (against fixture runs), WG-9, WG-10 (fixtures). Waiting for the real core: WG-5's integrated Capture QC (`GV-AI-01`), WG-7 and the genuine-integration part of WG-11 (`GV-AI-02` and a compatible artifact) `[CX-18]`. **Suggested demonstration order** `[CX-20]`: a captured pair stored and re-hashed → a durable run surviving a restart → a replayed sync receipt.

---

## 5. Implementation Readiness Conditions (before AGY starts)

1. Independent review (Codex) of plans 001–004 completed and reconciled in `006` ✔; focused re-verification recorded in the `005` addendum ✔; revision-3 corrections are **not yet independently re-verified** (the human may request one more focused pass).
2. **Human approval** of the database plan (`002`) and backend architecture (`003`), recorded with the approving revision.
3. WG-0 decisions that block WG-1 to WG-3 are recorded, or the human explicitly accepts the recommended defaults.
4. `GV-ARCH-02` contract version for `gv-kernel-v1.0` is frozen or explicitly provisional (WG-2's R3 revision depends on it).
5. The `api-server` repository's branch and CI policy is agreed (the repository currently exists with no commits).
6. A named Backend Developer is assigned (`G-02`), so AGY's output has a human reviewer.

## 6. Acceptance Criteria for this Roadmap

- [ ] Every work group maps to an existing `GV-*` task and gate; no new backlog IDs are introduced.
- [ ] Dependencies on `ai-model` and `edge-client` are explicit handoffs.
- [ ] Gate 1 can be reached without Gate 3A tables or features.
- [ ] Every DoD is verifiable by a named QA oracle.
- [ ] No dates, durations or completion claims.
