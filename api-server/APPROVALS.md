# API Server — Central Approval and Verification Index

> **Navigation index only — not a competing source of truth.** Authoritative owner decisions live in [`plans/011-platform-and-wg1-approval-record.md`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1a9f2ea82267ec2bb74417f271e4e4cfa9`, historical grant preserved) and [`plans/020-wg1-final-human-approval-record.md`](plans/020-wg1-final-human-approval-record.md) (explicit WG-1 final owner approval at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`); independent review findings live in Codex reports [`012`](plans/012-wg1-independent-audit.md), [`013`](plans/013-database-final-verification.md), [`014`](plans/014-supabase-and-m1-readiness-audit.md), [`017`](plans/017-wg1-audit-corrections-reverification.md) ([focused](plans/017-codex-focused-reverification.md), [addendum](plans/017-wg1-audit-corrections-reverification-addendum.md)), [`018`](plans/018-wg1-final-targeted-reverification.md), and [`019`](plans/019-wg1-independently-verified-closures.md) (reconciliation register [`015`](plans/015-foundational-audit-reconciliation.md)); implementation evidence lives in [`updates/`](updates/README.md).

**Hard boundary:** **M1 is NOT authorized.** No domain tables, Auth/JWT verification, Supabase Storage backend, hosted Supabase operations, or worker/science integrations are authorized for implementation. **Gate 0 and Gate 1 are NOT passed.**

## 1. Approved Platform Decisions (`011` at `0fed6d1`, snapshot `ee34107`)

| Decision ID | Approved Direction / Scope | Approval Reference | Notes / Exclusions |
|---|---|---|---|
| `PD-01` | PostgreSQL centrally + SQLite WAL on edge/local stations | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Local engine/session plumbing in WG-1; domain ORM remains proposed |
| `PD-05` | Producer-generated UUIDs for offline sync | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Prospective; no domain IDs implemented in WG-1 |
| `PD-06` | Scientific calculations live exclusively in `grainvision_core` (ADR-3 context) | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Enforced via Ruff `TID251` and AST layering; no `torch` in `api-server` |
| `OD-B07` | Local Docker PostgreSQL for development and testing | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`), refined by [`020`](plans/020-wg1-final-human-approval-record.md) #4 | Narrowed by `SB-01` for shared dev; local fallback testing authorized only when explicitly configured, strictly local, isolated, disposable, and GV-A01 compliant |
| `SB-01` | Hosted Supabase as shared development PostgreSQL | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Direction approved only; hosted connection/migrations NOT authorized |
| `SB-02` | Supabase Auth for human identity with FastAPI-owned roles/authorization | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Direction approved only; auth/JWT/role code NOT authorized |
| `SB-03` | Private central Supabase Storage | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Direction approved only; storage backend/bucket setup NOT authorized |
| `SB-04` | No direct browser access to protected tables or files | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Direction approved only; RLS/grants/Data API config remain proposed |
| `SB-07` | Alembic in `api-server` is the sole authoritative migration mechanism | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Empty local M0 only in WG-1; hosted migrations NOT authorized |
| `SB-08` | Modern Supabase API keys and asymmetric JWT signing | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Direction approved only; inactive placeholders only in WG-1 |

## 2. WG-1 Authorized Implementation Scope (`APP-01` + Final Approval `020`)

| Dimension | Recorded Status |
|---|---|
| **Authorization status** | Implementation-authorized for **WG-1 backend scaffolding and empty local M0 (`0000_baseline`) only** ([`011`](plans/011-platform-and-wg1-approval-record.md) `0fed6d1`, `APP-01`); **Final Owner Approval recorded** in [`020`](plans/020-wg1-final-human-approval-record.md) for WG-1 / M0 only |
| **Authorized deliverables** | FastAPI app factory & error envelope, hash-locked Python 3.12 dependencies, SQLAlchemy 2.0 sync engine/UoW (SQLite WAL + local Docker PostgreSQL), Alembic empty M0 (`0000_baseline`, `alembic_version` only), local `GET /v1/health` (DB connectivity + Alembic migration health confirmed sufficient per `020` #1), validated `GV_*` settings + inert Supabase placeholders, Ruff `TID251` + AST layering tests, limited-pattern secret-hygiene test, slim PyTorch-free `Dockerfile` (non-root UID), `compose.yaml`, and GitHub Actions CI |
| **Explicitly deferred (`020` #2–#3)** | Storage interface & storage readiness check (deferred to asset storage milestone); `db_now_ms()` lease clock helper (deferred to durable inference job milestone) |
| **Explicit exclusions** | Zero domain tables/models, zero Auth/JWT/Storage implementations, zero hosted Supabase connections or DDL, zero `grainvision_core` runtime integration, zero `torch` |
| **Implementation & merge status** | **Merged & Closed for WG-1 / M0.** PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1) (`fix/wg1-audit-findings` → `main`) was merged by the owner on `2026-12-03T06:30:57Z` at merge commit **`a79432e7a680da297793b37fd967c46793bbfd98`**, containing approved commit **`d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`** (prior baseline `5ec198d`). Post-merge `main` CI run [`47050627578`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578) passed (`lint-and-test` [`144061350863`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578/job/144061350863): Ruff clean, 28 files formatted, 80 passed on SQLite WAL + PostgreSQL 17; `docker-build` [`144061351191`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578/job/144061351191): `container_uid=999`, `torch_absent=ok`) |
| **Independent verification status** | **Independently verified — PASS WITH NON-BLOCKING FINDINGS** by Codex [`019`](plans/019-wg1-independently-verified-closures.md) (`7365285`) at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`. All six original findings (`GV-A01`, `GV-A02`, `GV-A03`, `GV-A04` tested paths, `E-012-1`, `E-012-2`) are **CLOSED** within their stated verification scope; non-blocking limitations accepted in `020` #6 |

## 3. Pending Owner Decisions & Tracked Post-WG-1 Caveats

WG-1 / M0 is **merged and closed** on `api-server` `main` (`a79432e7a680da297793b37fd967c46793bbfd98`), with two tracked items carried forward without silently altering code or approval records:

1. **Flagged local PostgreSQL fallback policy inconsistency (owner clarification needed):** Owner Decision `020` #4 authorizes local PostgreSQL fallback testing *"only when explicitly configured"*, whereas merged commit `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` (`tests/pg_isolation.py`) retains an automatic local loopback fallback (`127.0.0.1:55432/postgres`) when `GV_TEST_POSTGRES_ADMIN_URL` is unset outside CI (CI requires explicit configuration). While `020` #5/#6 approve `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` and accept `019`'s documented non-blocking limitations, the explicit-configuration wording in `020` #4 is not cleanly aligned with an automatic default. Owner confirmation is required on whether `020` #5/#6 cover the retained default or whether a future PR should require explicit local configuration.
2. **Tracked `GV-A04` engine-parsing caveat (required before credential-bearing M1 use):** A malformed database URL with an accepted scheme (`sqlite:` / `postgresql+psycopg:`) can still reach SQLAlchemy URL parsing outside the tested Pydantic settings-validation paths (Codex `017`/`019`). Must be addressed before credential-bearing M1 use.
3. **Deferred platform & later-milestone decisions (all open):** `SB-05` (real research data / paid resources), `SB-06` (offline human authentication), `OD-B01` (OpenAPI additions freeze), `OD-03`/`OD-04`/`OD-05`/`OD-10`/`OD-14`/`OD-16`–`OD-18`, and all M1 identity/RLS/provisioning decisions (`M1-D1`–`M1-D9` in proposed plan `016`, preserved on open PR #2 / `docs/foundational-audit-reconciliation`).
4. **Gate 0 and Gate 1:** Remain **NOT passed** (`020` #10).

## 4. Proposed Later Milestones (Not Authorized)

| Milestone / Work Group | Status | Authoritative Spec / Proposal |
|---|---|---|
| **M1 (Identity & Audit Schema / Auth)** | **Proposed — NOT authorized** | [`database/`](database/README.md), [`architecture/authentication-and-authorization.md`](architecture/authentication-and-authorization.md), proposed plan `016` (PR #2) |
| **M2–M6 (Capture, Analysis, Sync, Evaluation, Retention)** | **Proposed — NOT authorized** | [`database/`](database/README.md), [`architecture/`](architecture/README.md) |
| **Hosted Supabase Initialization & Migrations** | **Not authorized** (requires separate written owner authorization) | [`architecture/supabase-integration.md`](architecture/supabase-integration.md), [`database/migration-strategy.md`](database/migration-strategy.md) |
