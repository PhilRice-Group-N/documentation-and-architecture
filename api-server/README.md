# API Server Documentation

Technical documentation, database design references, feature plans, and development updates for the GrainVision backend service.

- **Source Repository:** `PhilRice-Group-N/api-server` *(WG-1 / M0 **merged & closed** on `main` at `a79432e7a680da297793b37fd967c46793bbfd98` via PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), containing owner-approved commit `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`; independently verified by Codex [`019`](plans/019-wg1-independently-verified-closures.md) with non-blocking findings, owner-approved in [`020`](plans/020-wg1-final-human-approval-record.md), `main` CI [`47050627578`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578) passed)*
- **Approval & Verification Index:** [`APPROVALS.md`](APPROVALS.md) (authoritative decisions in [`plans/011`](plans/011-platform-and-wg1-approval-record.md), [`plans/020`](plans/020-wg1-final-human-approval-record.md), and [`plans/021`](plans/021-wg1-local-postgres-fallback-clarification.md); **M1 is not authorized**)
- **Primary Contributor:** Backend Developer (with support from AI Engineer, Frontend Developer, and Shared Edge for integration)
- **Related Blueprint Objectives:** `GO-03` (`DO-3.1`, `DO-3.2`), `BE-OBJ-01`–`BE-OBJ-06`, `GV-ARCH-03`, `GV-API-01`–`GV-API-03`

## Subdirectories

| Directory | Purpose | Template |
|---|---|---|
| [`APPROVALS.md`](APPROVALS.md) | Central approval and verification index linking to [`plans/011`](plans/011-platform-and-wg1-approval-record.md), independent Codex reports, and implementation updates | — |
| [`architecture/`](architecture/README.md) | **Consolidated backend specification and AGY entry point**: layers, endpoints, auth, Supabase, durable jobs, `grainvision_core` integration, status of approvals | [`architecture-document.md`](../templates/architecture-document.md) |
| [`database/`](database/README.md) | **Consolidated database specification**: design, ERDs, data dictionary, integrity rules, migration strategy, storage and access control | [`architecture-document.md`](../templates/architecture-document.md) |
| [`plans/`](plans/README.md) | Historical plans, investigations, reviews, decision guides and approval records | [`implementation-plan.md`](../templates/implementation-plan.md) |
| [`updates/`](updates/README.md) | Commit-linked records of actual implementation and its verification | [`development-update.md`](../templates/development-update.md) |

## Ownership Note

Operational SQLAlchemy models, executable OpenAPI schemas, and Alembic migrations live in `api-server`, not in this repository.
