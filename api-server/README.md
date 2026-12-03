# API Server Documentation

Technical documentation, database design references, feature plans, and development updates for the GrainVision backend service.

- **Source Repository:** `PhilRice-Group-N/api-server` *(repository creation pending)*
- **Primary Contributor:** Backend Developer (with support from AI Engineer, Frontend Developer, and Shared Edge for integration)
- **Related Blueprint Objectives:** `GO-03` (`DO-3.1`, `DO-3.2`), `BE-OBJ-01`–`BE-OBJ-06`, `GV-ARCH-03`, `GV-API-01`–`GV-API-03`

## Subdirectories

| Directory | Purpose | Template |
|---|---|---|
| [`architecture/`](architecture/README.md) | API layers, endpoints, auth, durable jobs, and `grainvision_core` integration | [`architecture-document.md`](../templates/architecture-document.md) |
| [`database/`](database/README.md) | ERDs, table references, schema change summaries, and migration pointers | [`architecture-document.md`](../templates/architecture-document.md) |
| [`plans/`](plans/README.md) | Feature implementation plans, backend design proposals, and bug-fix plans | [`implementation-plan.md`](../templates/implementation-plan.md) |
| [`updates/`](updates/README.md) | Commit-linked development updates for meaningful backend changes | [`development-update.md`](../templates/development-update.md) |

## Ownership Note

Operational SQLAlchemy models, executable OpenAPI schemas, and Alembic migrations live in `api-server`, not in this repository.
