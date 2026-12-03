# API Server Documentation

Technical documentation, database design references, feature plans, and development updates for the GrainVision backend service.

- **Source Repository:** `PhilRice-Group-N/api-server` *(created; no commits yet as of 2026-12-03)*
- **Primary Contributor:** Backend Developer (with support from AI Engineer, Frontend Developer, and Shared Edge for integration)
- **Related Blueprint Objectives:** `GO-03` (`DO-3.1`, `DO-3.2`), `BE-OBJ-01`–`BE-OBJ-06`, `GV-ARCH-03`, `GV-API-01`–`GV-API-03`

## Subdirectories

| Directory | Purpose | Template |
|---|---|---|
| [`architecture/`](architecture/README.md) | **Consolidated backend specification and AGY entry point**: layers, endpoints, auth, Supabase, durable jobs, `grainvision_core` integration, status of approvals | [`architecture-document.md`](../templates/architecture-document.md) |
| [`database/`](database/README.md) | **Consolidated database specification**: design, ERDs, data dictionary, integrity rules, migration strategy, storage and access control | [`architecture-document.md`](../templates/architecture-document.md) |
| [`plans/`](plans/README.md) | Historical plans, investigations, reviews, decision guides and approval records | [`implementation-plan.md`](../templates/implementation-plan.md) |
| [`updates/`](updates/README.md) | Commit-linked records of actual implementation and its verification | [`development-update.md`](../templates/development-update.md) |

## Ownership Note

Operational SQLAlchemy models, executable OpenAPI schemas, and Alembic migrations live in `api-server`, not in this repository.
