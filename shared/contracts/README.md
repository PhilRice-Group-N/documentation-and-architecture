# Shared — Contracts

Cross-repository interface documentation covering APIs, shared data structures, AI inference outputs, edge sync payloads, and error formats.

> **M1 identity: PROPOSED** — see [`022`](../../api-server/plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../../api-server/plans/016-corrected-m1-implementation-readiness.md)); not approved, not implementation-authorized.

- **Scope:** Cross-repository (`web-dashboard`, `api-server`, `ai-model`, `edge-client`)
- **Responsible Contributors:** Backend Developer, AI Engineer, Frontend Developer, Shared Edge & Hardware
- **Template to Use:** [`../../templates/architecture-document.md`](../../templates/architecture-document.md)
- **Recommended Filenames:** Lowercase kebab-case topic names (e.g., `openapi-v1-overview.md`, `gv-kernel-v1-schema-reference.md`, `edge-sync-contract.md`, `error-response-contract.md`)

## What Belongs Here

- Summaries and usage guides for API interfaces and request/response formats
- Shared data structures and versioning rules
- AI inference output contracts (`gv-kernel-v1.0` from `grainvision_core`)
- Edge synchronization and idempotency contracts (`/v1/edge/sync`, `idempotency_key`, `payload_sha256`)
- Standard error contracts and status codes
- [`m1-identity/`](m1-identity/README.md) — provisional M1 human-identity HTTP contract fixtures and OpenAPI compatibility notes (`m1-identity/0.2.0-proposed`; **PROPOSED**, not frozen)

## Source-of-Truth Rule

- **Do not create conflicting duplicate schema definitions.** Reference the canonical executable schemas in the implementation repositories (e.g., OpenAPI `/v1` in `api-server`, `gv-kernel-v1.0` models in `ai-model`) and the approved contracts in `project-blueprint`.
