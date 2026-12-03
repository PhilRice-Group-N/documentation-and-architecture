# API Server — Development Updates

Chronological, commit-linked records of meaningful backend development progress.

- **Source Repository:** `PhilRice-Group-N/api-server`
- **Responsible Contributors:** Backend Developer (and AI implementation agents)
- **Template to Use:** [`../../templates/development-update.md`](../../templates/development-update.md)
- **Recommended Filenames:** Sequential numbered kebab-case (e.g., `001-sample-management.md`, `002-inference-job-recovery.md`, `003-edge-sync-endpoint.md`)

## What Belongs Here

- Meaningful backend feature milestones linked to exact `api-server` commit SHAs
- Database migration updates (referencing Alembic revision IDs and commit SHAs)
- API contract, authentication, job queue, or export implementation summaries
- Backend test results (e.g., `pytest`, `httpx`, SQLite/PostgreSQL crash-recovery tests) and known issues

## Notes

- Cite exact commit SHAs from `api-server`. Group related commits into one meaningful update rather than creating files for trivial formatting fixes.
- Clearly distinguish `Planned`, `In progress`, `Implemented`, `Self-validated`, and `Independently verified`.
