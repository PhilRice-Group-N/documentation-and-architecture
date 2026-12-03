# API Server — Database Documentation

Explanatory database design documentation and migration references for `api-server`.

- **Source Repository:** `PhilRice-Group-N/api-server`
- **Responsible Contributors:** Backend Developer
- **Template to Use:** [`../../templates/architecture-document.md`](../../templates/architecture-document.md)
- **Recommended Filenames:** Lowercase kebab-case topic names (e.g., `erd-overview.md`, `table-reference.md`, `migration-history.md`, `sqlite-postgres-portability.md`)

## What Belongs Here

- Entity Relationship Diagrams (Mermaid ER diagrams with plain-text explanations)
- Database design explanations (SQLite WAL and PostgreSQL portability per `ADR-2`)
- Table and column descriptions (e.g., samples, media store references, immutable analysis runs, `JOB_QUEUE`, `SYNC_OUTBOX`, evaluator tables)
- Schema change summaries referencing exact Alembic revision IDs and `api-server` commit SHAs
- Database integration and indexing guidelines

## Ownership Boundary (Important)

> **Do NOT place operational `schema.sql`, `seed.sql`, or executable Alembic migration scripts in this repository.**
>
> Per `ADR-2`, operational SQLAlchemy 2.0 models and Alembic migrations are owned exclusively by `api-server`. This directory provides human-readable reference documentation pointing to the canonical migration files and commits in `api-server`.
