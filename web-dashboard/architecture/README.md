# Web Dashboard — Architecture

Design and structural documentation describing how `web-dashboard` is organized and built.

- **Source Repository:** [`PhilRice-Group-N/web-dashboard`](https://github.com/PhilRice-Group-N/web-dashboard)
- **Responsible Contributors:** Frontend Developer
- **Template to Use:** [`../../templates/architecture-document.md`](../../templates/architecture-document.md)
- **Recommended Filenames:** Lowercase kebab-case topic names (e.g., `overview.md`, `routing-and-state.md`, `image-mask-inspector.md`, `kiosk-bundle-integration.md`)

## What Belongs Here

- Application architecture and directory structure
- Routing and navigation layout
- UI component structure and reusable patterns
- State management and server-state caching
- API client integration and generated OpenAPI typing
- RGB, registered NIR, and nested mask visualization design
- User workflows (upload/replay, per-kernel inspection, read-only threshold sweep, blinded evaluator views)
- Error handling, loading/empty states, and accessibility
- Same-origin static operator interface integration with `edge-client`

## Notes

- Document implemented or actively approved designs only; clearly mark planned sections as `Planned`.
- Do not duplicate backend OpenAPI definitions here—reference [`../../shared/contracts/`](../../shared/contracts/README.md) and the canonical spec in `api-server`.
