# 011 — Platform Decisions and WG-1 Authorization (Approval Record)

> **Status: RECORD OF HUMAN DECISIONS.** This file records what the project owner approved on 2026-12-03 after reviewing the Supabase integration plan at `ee34107`. It does **not** approve the full database schema or the complete backend architecture, and it does **not** mark Gate 0 as passed.

## Metadata

| Field | Value |
|---|---|
| Date | 2026-12-03 |
| Decided by | Project Owner |
| Recorded by | Claude (Planner) |
| Planning revision reviewed | `ee34107` (plans 001–010) |
| Requirements baseline | `project-blueprint` `4cc303d` |
| Independent review | Not part of this approval: revision 3 verification pending (`007`); `010` not reviewed |

## Approved

| ID | Decision | Source card |
|---|---|---|
| **SB-01** | Hosted Supabase as the shared development PostgreSQL database | [`008`](008-gate-0-decision-guide.md) §9, [`010`](010-supabase-integration-plan.md) |
| **SB-02** | Supabase Auth for human identity; GrainVision roles and authorization enforced by FastAPI | same |
| **SB-03** | Private Supabase Storage as the intended central asset storage platform | same |
| **SB-04** | No direct browser access to protected application tables and files | same |
| **SB-07** | Alembic as the authoritative application migration system | same |
| **SB-08** | Modern Supabase API keys and asymmetric JWT signing | same |
| **PD-01** | PostgreSQL centrally, SQLite on edge devices | `008` §3 |
| **PD-05** | Independently generated record identifiers compatible with offline sync | `008` §3 |
| **PD-06** | `grainvision_core` owns scientific calculations | `008` §3 |
| **OD-B07** | Docker PostgreSQL for local development and testing, consistent with SB-01 | `008` §3 |
| **APP-01** | **WG-1 backend scaffolding only** (`GV-ARCH-03`, backend part) | `008` §3 |

## Deferred

| ID | Condition |
|---|---|
| **SB-05** | Free plan for synthetic and explicitly authorized pilot data only. Real research-data uploads and paid subscriptions need separate owner **and adviser** approval. |
| **SB-06** | Offline human authentication stays pending; resolve before the relevant Gate 2 integration. |

## Still pending

All other technical and scientific decisions in [`008`](008-gate-0-decision-guide.md), including PD-02/OD-02 (superseded by SB-01/SB-02), PD-03, PD-04, OD-03 – OD-19, OD-B01 – OD-B06, REC-1 – REC-4 and X-DEF. The 19 Gate 1 and 10 Gate 3A tables remain **proposed**.

## Conditions attached to WG-1 (owner instructions, 2026-12-03)

- Supabase project: ref `rorrrqisjaaskztsdcdx` (`https://rorrrqisjaaskztsdcdx.supabase.co`) is the designated development project. Do not create another. Its name, region, plan and PostgreSQL version are **not yet verified**.
- WG-1 uses a **disposable local database** only. Not authorized: domain tables (on any database), migrations or role creation on the hosted project, changes to Supabase Auth/Storage policies, research-data uploads, paid resources, changes to Supabase-managed schemas.
- Real credentials only in git-ignored local environment files; placeholders in `.env.example`; never in chat or Git.
- Implementation on a scoped branch or Orca worktree; local commit only; no push or merge of backend code until the owner approves it.
- AGY may self-validate WG-1; self-validation is not an independent Codex audit.
- Codex is not launched with unrestricted execution; AppArmor is not changed.

## Consolidated specifications

The current proposed specifications, with this approval status applied, are in [`../architecture/`](../architecture/README.md) and [`../database/`](../database/README.md).
