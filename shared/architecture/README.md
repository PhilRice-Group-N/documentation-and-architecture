# Shared — System Architecture

System-level architecture documentation spanning multiple GrainVision repositories.

- **Scope:** Cross-repository (`web-dashboard`, `api-server`, `ai-model`, `edge-client`)
- **Responsible Contributors:** All developers (coordinated with project architecture lead)
- **Template to Use:** [`../../templates/architecture-document.md`](../../templates/architecture-document.md)
- **Recommended Filenames:** Lowercase kebab-case topic names (e.g., `system-overview.md`, `end-to-end-data-flow.md`, `deployment-topologies.md`, `provenance-and-traceability.md`)

## What Belongs Here

- System-level component diagrams (with plain-text descriptions alongside Mermaid diagrams)
- Cross-repository boundaries and ownership maps
- End-to-end request, inference, and synchronization flows
- Deployment topologies (local dev, combined MVP, Hybrid Bridge legacy Pi, standalone Pi 5)

## Notes

- Keep system-level architecture consistent with `project-blueprint`. Propose changes to approved architecture through [`../decisions/`](../decisions/README.md) and the project decision process.
