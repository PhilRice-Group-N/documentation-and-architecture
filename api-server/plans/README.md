# API Server — Implementation Plans

Lightweight technical plans supplementing GitHub Issues for `api-server`.

- **Source Repository:** `PhilRice-Group-N/api-server`
- **Responsible Contributors:** Backend Developer (and AI planning/implementation agents)
- **Template to Use:** [`../../templates/implementation-plan.md`](../../templates/implementation-plan.md)
- **Recommended Filenames:** `NNN-short-feature-name.md` or `issue-<number>-short-name.md` (e.g., `001-fastapi-scaffold-and-alembic.md`, `002-durable-inference-job-queue.md`)

## What Belongs Here

- Feature implementation plans (e.g., `GV-ARCH-03`, `GV-API-01`, `GV-API-02`, `GV-API-03`)
- Database schema and migration change plans
- API endpoint and security design proposals
- Backend bug-fix and failure-recovery plans
- Integration plans for `grainvision_core` updates or `edge-client` sync

## Notes

- GitHub Issues in `api-server` remain the primary task tracker. Link every plan to its GitHub issue, `project-blueprint` objective, and `GV-*` task ID.

## Plan Index

| Plan | Status |
|---|---|
| [`001-predecessor-schema-analysis.md`](001-predecessor-schema-analysis.md) — predecessor Supabase schema inventory and GrainVision gap analysis | PROPOSED — AWAITING INDEPENDENT REVIEW |
| [`002-database-schema-plan.md`](002-database-schema-plan.md) — proposed GrainVision database schema, ERDs and migration roadmap | PROPOSED — AWAITING INDEPENDENT REVIEW |
| [`003-backend-architecture-plan.md`](003-backend-architecture-plan.md) — proposed `api-server` architecture, API design, durable jobs, edge sync and security | PROPOSED — AWAITING INDEPENDENT REVIEW |
| [`004-backend-implementation-roadmap.md`](004-backend-implementation-roadmap.md) — dependency-ordered work groups mapped to existing `GV-*` tasks | PROPOSED — AWAITING INDEPENDENT REVIEW |
