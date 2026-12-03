# API Server — Central Approval and Verification Index

> **Navigation index only — not a competing source of truth.** Authoritative owner decisions live in [`plans/011-platform-and-wg1-approval-record.md`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1a9f2ea82267ec2bb74417f271e4e4cfa9`); independent review findings live in Codex reports [`012`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/99d4b8504c671d7703f973aa5fe4671f60b6b2af/api-server/plans/012-wg1-independent-audit.md), [`017`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16/api-server/plans/017-codex-focused-reverification.md), and [`018`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16/api-server/plans/018-wg1-final-targeted-reverification.md); implementation evidence lives in [`updates/`](updates/README.md).

**Hard boundary:** **M1 is NOT authorized.** No domain tables, Auth/JWT verification, Supabase Storage backend, hosted Supabase operations, or worker/science integrations are authorized for implementation. **Gate 0 and Gate 1 are NOT passed.**

## 1. Approved Platform Decisions (`011` at `0fed6d1`, snapshot `ee34107`)

| Decision ID | Approved Direction / Scope | Approval Reference | Notes / Exclusions |
|---|---|---|---|
| `PD-01` | PostgreSQL centrally + SQLite WAL on edge/local stations | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Local engine/session plumbing in WG-1; domain ORM remains proposed |
| `PD-05` | Producer-generated UUIDs for offline sync | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Prospective; no domain IDs implemented in WG-1 |
| `PD-06` | Scientific calculations live exclusively in `grainvision_core` (ADR-3 context) | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Enforced via Ruff `TID251` and AST layering; no `torch` in `api-server` |
| `OD-B07` | Local Docker PostgreSQL for development and testing | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Narrowed by `SB-01` for shared dev; tests must use disposable local DBs |
| `SB-01` | Hosted Supabase as shared development PostgreSQL | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Direction approved only; hosted connection/migrations NOT authorized |
| `SB-02` | Supabase Auth for human identity with FastAPI-owned roles/authorization | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Direction approved only; auth/JWT/role code NOT authorized |
| `SB-03` | Private central Supabase Storage | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Direction approved only; storage backend/bucket setup NOT authorized |
| `SB-04` | No direct browser access to protected tables or files | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Direction approved only; RLS/grants/Data API config remain proposed |
| `SB-07` | Alembic in `api-server` is the sole authoritative migration mechanism | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Empty local M0 only in WG-1; hosted migrations NOT authorized |
| `SB-08` | Modern Supabase API keys and asymmetric JWT signing | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`) | Direction approved only; inactive placeholders only in WG-1 |

## 2. WG-1 Authorized Implementation Scope (`APP-01`)

| Dimension | Recorded Status |
|---|---|
| **Authorization status** | Implementation-authorized for **WG-1 backend scaffolding and empty local M0 (`0000_baseline`) only** |
| **Approval reference** | [`011`](plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`, `APP-01`), anchored to blueprint `4cc303d` and planning snapshot `ee34107` |
| **Authorized deliverables** | FastAPI app factory & error envelope, hash-locked Python 3.12 dependencies, SQLAlchemy 2.0 sync engine/UoW (SQLite WAL + local Docker PostgreSQL), Alembic empty M0 (`0000_baseline`, `alembic_version` only), local `GET /v1/health`, validated `GV_*` settings + inert Supabase placeholders, Ruff `TID251` + AST layering tests, limited-pattern secret-hygiene test, slim PyTorch-free `Dockerfile` (non-root UID), `compose.yaml`, and GitHub Actions CI |
| **Explicit exclusions** | Zero domain tables/models, zero Auth/JWT/Storage implementations, zero hosted Supabase connections or DDL, zero `grainvision_core` runtime integration, zero `torch` |
| **Implementation status** | Baseline `5ec198d` on `api-server` `main`; correction PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1) (`fix/wg1-audit-findings`) at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` (**Self-validated**, unmerged; CI run [`47048406328`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328) passed) |
| **Independent verification status** | Codex [`017`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16/api-server/plans/017-codex-focused-reverification.md) confirmed all 14 WG-1 components have a recorded approval basis. Codex [`018`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16/api-server/plans/018-wg1-final-targeted-reverification.md) at `17afe36` closed **GV-A02**, **GV-A04** (tested settings-validation paths), **E-012-1** (delivered evidence), and **E-012-2**, and returned `REQUIRED CORRECTIONS BEFORE APPROVAL` for **GV-A01** and **GV-A03**. Independent Codex re-verification of `d0db14d` is **pending** |

## 3. Pending Owner Decisions

1. **WG-1 final merge approval:** Owner approval of `api-server` PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1) at the final verified SHA after Codex completes independent re-verification of `d0db14d`.
2. **Legacy WG-1 acceptance clarification (pending):** Confirm that WG-1 `/v1/health` is DB/Alembic-only and that the storage interface, storage readiness check, and `db_now_ms()` lease clock helper from earlier plans (`003`/`004`/`009`) are deferred to their consuming work groups (per Codex [`017`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16/api-server/plans/017-codex-focused-reverification.md) §5–§6 and [`018`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16/api-server/plans/018-wg1-final-targeted-reverification.md)).
3. **Local PostgreSQL test default fallback (pending):** Confirm whether local non-CI test runs may retain the loopback Compose maintenance default (`127.0.0.1:55432/postgres`) or must require explicit `GV_TEST_POSTGRES_ADMIN_URL` locally as in CI.
4. **Deferred platform & later-milestone decisions (all open):** `SB-05` (real research data / paid resources), `SB-06` (offline human authentication), `OD-B01` (OpenAPI additions freeze), `OD-03`/`OD-04`/`OD-05`/`OD-10`/`OD-14`/`OD-16`–`OD-18`, and all M1 identity/RLS/provisioning decisions (`M1-D1`–`M1-D9` in proposed plan `016`).

## 4. Proposed Later Milestones (Not Authorized)

| Milestone / Work Group | Status | Authoritative Spec / Proposal |
|---|---|---|
| **M1 (Identity & Audit Schema / Auth)** | **Proposed — NOT authorized** | [`database/`](database/README.md), [`architecture/authentication-and-authorization.md`](architecture/authentication-and-authorization.md), proposed plan `016` (PR #2) |
| **M2–M6 (Capture, Analysis, Sync, Evaluation, Retention)** | **Proposed — NOT authorized** | [`database/`](database/README.md), [`architecture/`](architecture/README.md) |
| **Hosted Supabase Initialization & Migrations** | **Not authorized** (requires separate written owner authorization) | [`architecture/supabase-integration.md`](architecture/supabase-integration.md), [`database/migration-strategy.md`](database/migration-strategy.md) |
