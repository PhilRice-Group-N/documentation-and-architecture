# 009 — Backend Implementation Readiness

> **Status: PROPOSED — AWAITING HUMAN APPROVAL. Nothing here authorizes implementation.**
> This plan explains **what** would be built first and **in which order** once the decisions in [`008`](008-gate-0-decision-guide.md) are approved. It is based on revision `8a012f2`. Codex's final verification of that revision ([`007`](007-codex-final-verification.md)) is **pending**, so the database details below may still change.

> **Supabase revision notice (2026-12-03).** The owner has asked for a Supabase-first platform. [`010-supabase-integration-plan.md`](010-supabase-integration-plan.md) proposes the resulting changes to the identity table review (§2: `user_sessions` removed), migration step M1 and the implementation order (`010` §10). Until the owner approves `010`, the text below is the earlier proposal, unchanged; where they conflict, `010` is the current proposal.

## 1. Plain-English Summary

- The full design keeps **20 Gate 1 tables** and **10 Gate 3A tables**. A table-by-table review (§2) found each one tied to a real feature, so none is removed.
- They do not all have to be built at once. The plan builds them in **four small database steps** (§3):
  1. an empty foundation;
  2. identity (3 tables);
  3. capture (6 tables);
  4. analysis (8 tables).

  Those **17 tables** already support the first complete workflow: upload a pair, run analysis, view results, export. The last 3 tables (device credentials and sync) follow for edge integration.
- The **first implementation task** is repository scaffolding only (work group WG-1, `GV-ARCH-03`). It needs no unresolved database decision (§6).

## 2. Gate 1 Table Review

Legend:
- **First workflow**: needed for the first end-to-end staff workflow (sample → pair upload → analysis job → run → kernels → export).
- **Later?**: whether the table can arrive in a later migration without rebuilding existing tables.

| # | Table | Purpose | Feature / GV task | Why it must exist | FK dependencies | First workflow | Later? |
|---|---|---|---|---|---|---|---|
| 1 | `users` | Accounts and one role each | Auth, roles (`GV-API-01`) | Every request is attributed; roles must be server-assigned (`001` P-07) | — | Yes | No (referenced by most tables) |
| 2 | `user_sessions` | Revocable login sessions | Login (`GV-API-01`) | Opaque session cookies need server records (`OD-02`) | users | Yes | Only if `OD-02` changes |
| 3 | `audit_events` | Security log | Auth failures, role changes, exports, blinding denials (`GV-API-01`, `GV-API-03`) | `QA-API-06`/`08` need evidence of denials | — (no FKs) | Useful, not essential | **Yes**, freely (no FKs); kept early because it is tiny |
| 4 | `devices` | Registered capture devices | Session provenance (`GV-API-01`) | Sessions and pairs record which device captured them | users | Only as a nullable reference | No: adding it later would force SQLite rebuilds of `capture_sessions` and `image_pairs` to add the FK |
| 5 | `cultivars` | Reference list of NSIC cultivars | Sample metadata | Cultivar is a contract field (6) and a research stratum | — | Yes (nullable for pilots) | No (FK from samples) |
| 6 | `samples` | Physical rice lot, the statistical unit | Sample management (`GV-WEB-01` consumer) | Master §7.4: the sample is the independent unit | cultivars, users | Yes | No |
| 7 | `assets` | Registry of every stored file by SHA-256 | Content-addressed store (`GV-API-01`) | Originals, weights, manifests and exports are referenced by hash | — | Yes | No |
| 8 | `capture_sessions` | One capture sitting | `POST /v1/sessions` (canonical) | Canonical endpoint; groups pairs | samples, devices, users | Yes | No |
| 9 | `image_pairs` | Genuine RGB + NIR originals | `POST /v1/sessions/{id}/pairs` (canonical) | Core research input; immutable evidence | capture_sessions, assets, users, devices | Yes | No |
| 10 | `calibration_profiles` | Scale, polarity, residuals | Calibration provenance (`GV-API-01` storage) | Runs record calibration validity and `px_per_mm` | devices, assets | Referenced as nullable | No: runs reference it; adding later would rebuild append-only run tables on SQLite |
| 11 | `model_artifacts` | Frozen model identity | `POST /v1/runs` needs an artifact (`GV-API-02`) | Provenance; Model C's two weight files (PCH-14) | assets, users | Yes | No |
| 12 | `job_queue` | Durable, lease-fenced jobs | `POST /v1/runs` → `202` (`GV-API-01`) | ADR-2 durable queue; `QA-API-02`/`03` | image_pairs, model_artifacts, calibration_profiles, users, devices | Yes | No |
| 13 | `job_attempts` | One row per claim | Restart evidence (`GV-API-01`) | `BE-OBJ-03` requires attempt history | job_queue | Yes | Technically yes, but the lease logic writes it in the same transaction, so it is cheapest built with the queue |
| 14 | `analysis_runs` | Immutable published result | Results (`GV-API-02`) | Core output; contract fields 1–26 | job_queue, image_pairs, model_artifacts, calibration_profiles, samples, assets | Yes | No |
| 15 | `predicted_instances` | Every grain and chalk mask | Kernels, inspector (`GV-API-02`) | Parent grain masks and chalk children are the evidence behind `R_chalk` | analysis_runs | Yes | No |
| 16 | `kernel_measurements` | Per-kernel pixels, ratio, label, validity | Kernels, sweep, export (`GV-API-02`) | Research target (DO-2.3) | analysis_runs, predicted_instances | Yes | No |
| 17 | `run_seals` | Freezes a run and its export bytes | Exports (`GV-API-02`) | Exports must be byte-stable (CX-05, PCH-13) | analysis_runs, assets | Yes | No: the seal triggers protect the child tables from the start |
| 18 | `device_credentials` | Rotatable device secrets | Device auth (`GV-API-01`) | `QA-API-06`; contract requires signed device credentials | devices, users | No | **Yes** (new table, nothing references it) |
| 19 | `sync_inbox` | Receipt log for edge uploads | `POST /v1/edge/sync` (canonical) | `QA-API-04` replay `200` | devices, image_pairs, analysis_runs | No | **Yes** |
| 20 | `sync_conflicts` | Quarantine | `409` on digest mismatch (canonical) | `QA-API-04` conflict path | devices, assets, users | No | **Yes** |

**Conclusion.**
- No table is redundant. The table count reflects separate evidence obligations, not over-normalization; Codex reached the same view for the 19 revision-1 tables in `005` (MVP readiness, CX-20); `run_seals` was added afterwards to fix CX-05.
- The smallest coherent foundation for a working analysis workflow is tables 1–17.
- Tables 18–20 are the only ones that can safely come later, and they are needed for Gate 1 edge sync.

**Gate 3A tables** (later research extensions; not needed for Gate 1):
- **R6 (evaluation):** `evaluators`, `evaluator_assignments`, `reference_kernels`, `evaluator_submissions`, `adjudications`, `adjudication_inputs`, `instance_reference_matches`.
- **R7 (benchmarks):** `dataset_versions`, `evaluation_reports`, `evaluation_metrics`.

## 3. Incremental Migration Strategy

### 3.1 Steps

| Step | Alembic revision (proposed name) | Tables | Delivers | Decisions it needs |
|---|---|---|---|---|
| **M0** | `0000_baseline` | none (Alembic version table only) | Migration tooling, dual-engine CI, health check | Category A of `008` |
| **M1** | `0001_identity` | `users`, `user_sessions`, `audit_events` | Login, roles, audit | `OD-02`, `PD-04` |
| **M2** | `0002_capture` | `devices`, `cultivars`, `samples`, `assets`, `capture_sessions`, `image_pairs` | Samples, sessions, pair upload | `PD-03`, `PD-05`, `OD-08`, `OD-15` (PCH-15/16) |
| **M3** | `0003_analysis` | `calibration_profiles`, `model_artifacts`, `job_queue`, `job_attempts`, `analysis_runs`, `predicted_instances`, `kernel_measurements`, `run_seals` | Durable jobs, results, sweep, export | `OD-03`, `OD-04`, `OD-05`, `OD-14`, `OD-15` (PCH-13/14); `gv-kernel-v1.0` frozen (`GV-ARCH-02`) |
| **M4** | `0004_device_sync` | `device_credentials`, `sync_inbox`, `sync_conflicts` | Device auth and idempotent sync | `OD-16`, `OD-17` |
| M5 | `0101_evaluation` | R6 tables | Blinded evaluation | `OD-09`, `OD-18`, `OD-B05` |
| M6 | `0102_benchmarks` | R7 tables | `/v1/benchmarks` | Report format from `ai-model` |

**Two changes from `002` §16:**

1. **`devices` moves from R0 to M2 and `device_credentials` to M4**, so identity (M1) needs only the authentication decision.
2. **Each step creates its tables' append-only and seal triggers in the same revision**, instead of one separate trigger revision (R5). That way no table ever exists unprotected, and each step's tests can verify its own triggers.

The table set, columns and constraints are unchanged. These are **sequencing proposals**. They will be written into `002` §16 only after `007` completes, so that the revision under verification does not move.

### 3.2 Dependency diagram

```mermaid
flowchart LR
    M0["M0 baseline\n(no tables)"] --> M1["M1 identity\nusers, user_sessions,\naudit_events"]
    M1 --> M2["M2 capture\ndevices, cultivars, samples,\nassets, capture_sessions, image_pairs"]
    M2 --> M3["M3 analysis\ncalibration, models, jobs, attempts,\nruns, instances, kernels, seals"]
    M2 --> M4["M4 device and sync\ndevice_credentials,\nsync_inbox, sync_conflicts"]
    M3 --> M4
    M3 --> M5["M5 evaluation (Gate 3A)"]
    M3 --> M6["M6 benchmarks (Gate 3A)"]
```

**Text equivalent.** Each step only references tables from earlier steps. M4 needs M3 because a sync receipt can reference an imported run. The evaluation and benchmark steps come after Gate 1.

### 3.3 Milestones

| Milestone | Steps | What works | Gate |
|---|---|---|---|
| **Initial backend foundation** | M0 | App starts; health check; CI on SQLite and PostgreSQL | Gate 0 |
| **First functional analysis workflow** | M0–M3 | Staff log in, create a sample, upload a pair, queue analysis, see kernels, sweep, export (with fixture core at first, real core when delivered) | Gate 0 → Gate 1 |
| **Complete Gate 1 MVP** | M0–M4 + WG-9/10/11 | Plus device authentication, edge sync and quarantine, frontend integration, recovery evidence (`QA-INT-01`) | Gate 1 |
| **Later research extensions** | M5–M6 | Blinded evaluation, adjudication, agreement, benchmarks | Gate 3A |

### 3.4 Safety rules for every migration

- One linear Alembic history, only in `api-server`.
- Each revision is tested `upgrade` and `downgrade` on empty and populated SQLite (with foreign keys on) and PostgreSQL.
- After each revision, the trigger and index catalog is checked.
- No destructive downgrade once real research data exists: recovery is restore plus roll-forward.
- Test data is synthetic golden fixtures only.

## 4. Work Groups and GV Tasks

Work groups are the ones defined in `004`. No new backlog is created.

| Group | Work groups (`004`) | GV task | Can start independently? | Needs another developer's deliverable |
|---|---|---|---|---|
| **Backend foundation** | WG-1 repository, Python environment, FastAPI app, configuration, Docker PostgreSQL, SQLAlchemy, Alembic, test infrastructure, health, CI | `GV-ARCH-03` | **Yes** | — |
| | WG-2 approved migrations M1–M3 | `GV-ARCH-03` | M1–M2 yes | M3: `gv-kernel-v1.0` types (`GV-ARCH-02`, AI Engineer) |
| | WG-3 OpenAPI freeze | `GV-ARCH-03` | Yes | FE and Edge review the spec |
| **Core backend functionality** | WG-4 auth, users, devices | `GV-API-01` | Yes | — |
| | WG-5 samples, capture and asset ingestion | `GV-API-01` | Transport: yes | Real Capture QC from the core (`GV-AI-01`) |
| | WG-6 durable inference jobs and recovery | `GV-API-01` | **Yes** (with a test-only fake core) | — |
| | WG-7 AI core integration boundary | `GV-API-02` | No | Core runtime wheel + compatible ONNX artifact (`GV-AI-02`) |
| | WG-8 immutable persistence, result retrieval, sweep, exports | `GV-API-02` | Yes (fixture runs) | Core serializers and sweep for final behaviour |
| **Subsequent integration** | WG-10 frontend integration | `GV-WEB-02` (integration) | — | Frontend Developer |
| | WG-9 edge sync; WG-9b Hybrid Bridge | `GV-API-02`; supports `GV-EDGE-02` | Server side yes | Shared Edge client; `OD-16`, `OD-17` |
| | WG-11 Gate 1 hardening and evidence | `GV-TEST-01` | — | QA Tester; genuine paired data; real core |
| | WG-12 evaluator workflows | `GV-API-03` | No | Frozen evaluator protocol (`OD-18`) |
| | WG-13 research experiment access | `GV-API-03` | No | Report format (`GV-AI-04`/`05`) |
| | WG-14 edge run import | supports `GV-EDGE-04` | No | Gate 4 prerequisites |

**Developed independently by the backend:** WG-1, WG-3, WG-4, WG-6, and most of WG-2, WG-5 and WG-8.

**Waits on others:**

| Waits on | Work groups |
|---|---|
| AI Engineer | M3 contract types, real QC, runtime (WG-7) |
| Frontend | WG-10 |
| Shared Edge | WG-9 client |
| QA | WG-11 |
| Research protocol | WG-12/13 |

## 5. Handoffs Needed From Other Roles

| Handoff | From → To | Needed for |
|---|---|---|
| H-AI-01a | AI → Backend | `gv-kernel-v1.0` Pydantic types, RLE codec, canonical JSON/digest, golden fixtures (M3, WG-3) |
| H-AI-01b | AI → Backend | Capture QC function (WG-5 real QC) |
| H-AI-01c | AI → Backend | Runtime wheel + one frozen compatible artifact and manifest (WG-7) |
| H-BE-01 | Backend → Frontend | Provisional fixtures, then the frozen `openapi/v1.json` (WG-3, WG-10) |
| H-BE-02 | Backend → Edge | Device provisioning and sync protocol (WG-9) |
| H-BE-03 | Backend → QA | Dual-engine test commands and evidence template (WG-11) |

## 6. Recommended First Implementation Task (after approval)

**WG-1 — repository foundation (`GV-ARCH-03`), migration step M0 only.**

| Item | Content |
|---|---|
| Scope | `api-server` skeleton per `003` §5.1/§5.4: `pyproject.toml` and hash-locked requirements; `app/main.py`, `config.py` (validated settings), `errors.py`; `db/` (engine, SQLite pragmas, unit of work); Alembic configured with an **empty** baseline revision; `GET /v1/health`; Ruff with import-boundary rules and a layering test; pytest running on SQLite and a PostgreSQL CI service; `Dockerfile` (no PyTorch); `compose.yaml` (PostgreSQL + API); `.env.example` (names only); `README.md`; `AGENTS.md` |
| Out of scope | Any domain table; authentication; jobs; the AI core |
| Needs approval of | `APP-01` (WG-1 scope), `PD-01`, `PD-02`, `PD-05`, `PD-06`, `OD-B07` |
| Definition of Done | CI green on both engines; `alembic upgrade head` / `downgrade base` run on both engines; the health check reports database and file-store status; a deliberate bad import fails the layering test; the image contains no `torch`; no secrets in the repository |
| QA check | Gate 0 structure and CI evidence; QA re-runs the commands |
| AGY handoff | AGY implements on a branch in `api-server`. Codex reviews the diff. The human approves the merge. A development update in `api-server/updates/` cites the commit SHAs. |

**Next handoffs, each only after its decisions are approved:**

| Order | Handoff | Decisions it needs |
|---|---|---|
| 1 | M1 + WG-4 user auth | `OD-02` |
| 2 | M2 + WG-5 transport | `PD-03`, `OD-08`, `OD-15`, `OD-07`, `OD-B03` |
| 3 | WG-6 durable jobs | `OD-B06` |
| 4 | WG-3 OpenAPI freeze | `OD-B01`, `OD-13` |
| 5 | M3 + WG-8 | `OD-03`, `OD-04`, `OD-05`, `OD-14`, H-AI-01a |
| 6 | WG-7 | H-AI-01c |
| 7 | M4 + WG-9 | `OD-16`, `OD-17` |

## 7. Readiness Conditions

| Condition | Status |
|---|---|
| Plans `002`–`004` independently reviewed and reconciled | Done for revision 2; revision 3 verification pending (`007`) |
| Human approval of the plan package at a named revision (`APP-01`) | Awaiting |
| Category A decisions (`008` §3) | Awaiting |
| Named Backend Developer to review AGY output (`G-02`) | Pending in blueprint register |
| `api-server` repository branch and CI policy agreed | Repository exists with no commits; policy not yet set |
| `gv-kernel-v1.0` frozen (needed for M3, not for WG-1) | Pending (`GV-ARCH-02`) |
