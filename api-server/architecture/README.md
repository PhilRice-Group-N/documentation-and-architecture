# API Server — Architecture

Consolidated backend technical specification for `api-server`, and the **entry point for AGY and human backend developers**. History, investigations and reviews stay in [`../plans/`](../plans/README.md); database detail is in [`../database/`](../database/README.md); real implementation records go in [`../updates/`](../updates/README.md).

> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); owner decisions recorded in [`026`](../plans/026-m1-owner-decision-record.md) (Package L); not implementation-authorized.

- **Source repository:** [`PhilRice-Group-N/api-server`](https://github.com/PhilRice-Group-N/api-server) (private; WG-1 / M0 **merged & closed** on `main` at `a79432e7a680da297793b37fd967c46793bbfd98` via PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), containing owner-approved commit `d0db14d`; `main` CI [`47050627578`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578) passed; independently verified by Codex [`019`](../plans/019-wg1-independently-verified-closures.md) and owner-approved in [`020`](../plans/020-wg1-final-human-approval-record.md))
- **Requirements baseline:** `project-blueprint` `4cc303d`
- **Planning & approval baseline:** `documentation-and-architecture` `ee34107` (plans 001–010) plus approval records [`011`](../plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) and [`020`](../plans/020-wg1-final-human-approval-record.md); see central index [`../APPROVALS.md`](../APPROVALS.md)

## Status (2026-12-03)

Status vocabulary, in order: **Proposed** → **Human-approved** → **Implementation-authorized** → **Implemented** → **Self-validated** → **Independently verified**. A proposed specification is **not** permission to implement it.

| Area | Status |
|---|---|
| Stack: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, PostgreSQL + SQLite, `grainvision_core` (blueprint ADR-2/ADR-3; PD-01, PD-06) | **Human-approved** |
| Producer-generated UUIDs (PD-05); Docker PostgreSQL for local work and tests (OD-B07) | **Human-approved** |
| Supabase shared dev database (SB-01), Supabase Auth with FastAPI-owned roles (SB-02), private Supabase Storage (SB-03), no direct browser data access (SB-04), Alembic-only migrations (SB-07), modern keys + asymmetric JWT (SB-08) | **Human-approved direction**; detailed designs below are proposed |
| **WG-1 backend foundation** (`GV-ARCH-03`, local scaffold + empty M0 only; [`011`](../plans/011-platform-and-wg1-approval-record.md) `APP-01` + [`020`](../plans/020-wg1-final-human-approval-record.md)) | **Merged & Closed for WG-1 / M0** — **Independently verified (PASS WITH NON-BLOCKING FINDINGS)** by Codex [`019`](../plans/019-wg1-independently-verified-closures.md) and **Human-approved** in [`020`](../plans/020-wg1-final-human-approval-record.md) at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`; merged to `main` via PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1) at `a79432e7a680da297793b37fd967c46793bbfd98` (`main` CI [`47050627578`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578) passed) |
| **M1 identity and audit** (`BE-M1-01` / [`api-server#2`](https://github.com/PhilRice-Group-N/api-server/issues/2)) | **PROPOSED** — design [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); owner decisions recorded in [`026`](../plans/026-m1-owner-decision-record.md) (Package L); FE/QA agreement and route freeze recorded in [`025` §4](../plans/025-m1-identity-finalization-record.md#4-frontend-and-qa-agreement) ([`022` §11.9](../plans/022-m1-identity-design-reconciliation.md#119-fe-and-qa-review-handoff)). **NOT authorized for implementation** |
| Everything else in this directory: module layout beyond WG-1, non-M1 `/v1` additions (`OD-B01`), role matrix, live Storage, job lifecycle, edge sync, exports, evaluator flows | **Proposed — NOT authorized for implementation** |
| Independent review | Codex [`019`](../plans/019-wg1-independently-verified-closures.md) (`7365285`) returned **PASS WITH NON-BLOCKING FINDINGS** for WG-1 at `d0db14d`, closing all six findings from [`012`](../plans/012-wg1-independent-audit.md)/[`017`](../plans/017-codex-focused-reverification.md)/[`018`](../plans/018-wg1-final-targeted-reverification.md). Full architecture, database schema, and M1 proposals remain **Proposed** and unapproved |
| Gate 0 | **Not passed** |

### Decisions still open

| Kind | Decisions | Blocks |
|---|---|---|
| Before the first domain migrations (M1–M3) | Table design approval; PD-03 (PCH-01–12), PD-04 (append-only triggers), OD-08, OD-15 (PCH-13–16), OD-03 (mask storage), OD-04 (Paradigm 2 masks), OD-05 (truncated kernels), OD-14 (`inference_location` values) | WG-2 onward |
| Before specific features | OD-B01 + OD-13 (OpenAPI freeze), OD-07 + OD-B03 (uploads), OD-B02 (core interface, AI Engineer), OD-B06 (worker timing), OD-16 + OD-17 (device sync) | WG-3 – WG-9 |
| Before research data / Gate 2 | **SB-05** (data rights and plan; adviser), **SB-06** (offline human login) | Research uploads; Gate 2 lab host |
| Scientific, adviser approval | REC-1 – REC-4, X-DEF (defect scope), OD-06, OD-09, OD-18, OD-B05, OD-10 | Gate 3A / annotation freeze |
| Deferred | OD-11, OD-12, OD-19 | — |

Full plain-English option cards: [`../plans/008-gate-0-decision-guide.md`](../plans/008-gate-0-decision-guide.md).

## Mandatory reading order (AGY and backend developers)

1. **Blueprint requirements:** `project-blueprint` [`AGENTS.md`](https://github.com/PhilRice-Group-N/project-blueprint/blob/main/AGENTS.md), [`docs/backend/index.md`](https://github.com/PhilRice-Group-N/project-blueprint/blob/main/docs/backend/index.md), [`docs/adr/index.md`](https://github.com/PhilRice-Group-N/project-blueprint/blob/main/docs/adr/index.md) (ADR-2, ADR-3), [`docs/reference/contracts.md`](https://github.com/PhilRice-Group-N/project-blueprint/blob/main/docs/reference/contracts.md), [`docs/project/gates.md`](https://github.com/PhilRice-Group-N/project-blueprint/blob/main/docs/project/gates.md) (`GV-ARCH-03`, `GV-API-01`).
2. **Current approved scope:** this page's status table and [`../plans/011-platform-and-wg1-approval-record.md`](../plans/011-platform-and-wg1-approval-record.md).
3. **Backend specifications:** the documents below, starting with those marked WG-1.
4. **Database specifications:** [`../database/README.md`](../database/README.md); for WG-1 only [`../database/migration-strategy.md`](../database/migration-strategy.md).
5. **Roadmap:** [`../plans/004-backend-implementation-roadmap.md`](../plans/004-backend-implementation-roadmap.md) (WG-1 section) and [`../plans/009-backend-implementation-readiness.md`](../plans/009-backend-implementation-readiness.md) §6.
6. **Open decisions and review limits:** the tables above; [`../plans/007-codex-final-verification.md`](../plans/007-codex-final-verification.md).

You do not need to reread every historical plan. **If a consolidated page is unclear, or conflicts with the blueprint or with a plan, inspect the cited source, stop, and report the conflict instead of choosing.**

## Documents

| Document | Contents | Needed for WG-1 |
|---|---|---|
| [`system-architecture.md`](system-architecture.md) | Summary, objectives, stack, repository boundaries and their enforcement, system diagram, end-to-end walkthrough, trade-offs, MVP boundaries | **Yes** (stack, boundaries) |
| [`backend-structure.md`](backend-structure.md) | Directory layout, module responsibilities, import rules, minimum structure, request flow and transactions | **Yes** |
| [`configuration-and-environments.md`](configuration-and-environments.md) | Local/shared/edge environments, settings, Supabase connection notes, secret management | **Yes** |
| [`testing-strategy.md`](testing-strategy.md) | WG-1 foundation tests; full test suites by gate | **Yes** |
| [`supabase-integration.md`](supabase-integration.md) | How Supabase is used and not used, predecessor lessons, project verification status, setup checklist, migration discipline | Read §"Project verification status" and "Single Migration History" |
| [`api-design.md`](api-design.md) | Canonical `/v1` routes, proposed additions, examples, error envelope, request diagrams | Only `GET /v1/health` |
| [`authentication-and-authorization.md`](authentication-and-authorization.md) | Supabase token verification, provisioning, device auth, role matrix, blinding, security measures (M1 identity reconciled in [`022`](../plans/022-m1-identity-design-reconciliation.md), proposed) | No (WG-4 / M1 proposed) |
| [`inference-jobs-and-ai-core.md`](inference-jobs-and-ai-core.md) | Core interface, job states, leases, worker, publication | No (WG-6/7) |
| [`edge-integration.md`](edge-integration.md) | Modes, sync protocol, Hybrid Bridge, consistency guarantees | No (WG-9) |

## WG-1 scope (implementation-authorized)

**Implement:** Python 3.12 project with hash-locked dependencies; FastAPI app factory; `config.py` settings with the WG-1 variables and Supabase **placeholders** ([`configuration-and-environments.md`](configuration-and-environments.md)); `errors.py`; `db/` (engine, SQLite pragmas, session/unit of work) for SQLite and PostgreSQL via psycopg 3; Alembic with an **empty** `0000_baseline`; `GET /v1/health`; pytest on SQLite and Docker PostgreSQL; layering test and Ruff rules; `compose.yaml` (PostgreSQL); `Dockerfile` (no PyTorch); GitHub Actions CI; `.env.example` (placeholders only); `.gitignore`; `README.md`; `AGENTS.md`.

**Do not implement:** any domain table or model (`users` included), Supabase Auth verification, Supabase Storage, roles/RLS/grants, job queue, worker, `grainvision_core` integration, edge sync, or any migration against the hosted Supabase project. Do not create empty placeholder packages for later work groups.

**Definition of Done:** CI green on both engines (or, if CI has not run remotely, say so); `alembic upgrade head` / `downgrade base` on both engines with **only** `alembic_version` present; health reports database status and migration head; a deliberate bad import fails the layering test; image contains no `torch`; no secrets committed; a development update in [`../updates/`](../updates/README.md) with real command output.
