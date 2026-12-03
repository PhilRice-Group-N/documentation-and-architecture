# API Server — Architecture

Design and structural documentation describing how `api-server` is organized and operates.

- **Source Repository:** `PhilRice-Group-N/api-server`
- **Responsible Contributors:** Backend Developer
- **Template to Use:** [`../../templates/architecture-document.md`](../../templates/architecture-document.md)
- **Recommended Filenames:** Lowercase kebab-case topic names (e.g., `overview.md`, `layering-and-services.md`, `auth-and-device-tokens.md`, `durable-job-queue.md`, `edge-sync-and-exports.md`)

## What Belongs Here

- API architecture and request lifecycle
- Router, service, and persistence layer boundaries
- User authentication and signed device authorization
- Durable inference job queue, worker leases, and crash/restart recovery
- Shared `grainvision_core[runtime]` integration and version pinning
- API endpoint groups and data validation rules
- Structured JSON/CSV export functionality
- Blinded evaluator and adjudication service design
- Failure recovery and operational safeguards

## Notes

- Keep cross-repository payload specifications aligned with [`../../shared/contracts/`](../../shared/contracts/README.md) and the canonical OpenAPI `/v1` schema in `api-server`.
