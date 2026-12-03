# Shared — Integration & Handoffs

Cross-repository integration plans, interface change notices, dependency handoffs, and integration verification notes.

- **Scope:** Cross-repository (`web-dashboard`, `api-server`, `ai-model`, `edge-client`)
- **Responsible Contributors:** All developers and QA Tester
- **Template to Use:** [`../../templates/integration-handoff.md`](../../templates/integration-handoff.md)
- **Recommended Filenames:** `INT-NNN-short-name.md` or `HANDOFF-NNN-from-to-topic.md` (e.g., `INT-001-core-wheel-to-api.md`, `HANDOFF-002-kiosk-ui-to-edge.md`)

## What Belongs Here

- Cross-repository integration plans and checklists
- Handoffs between teams (e.g., publishing a new `grainvision_core` wheel from `ai-model` for `api-server`/`edge-client`, or handing off a static kiosk UI bundle from `web-dashboard` to `edge-client`)
- Breaking or additive interface change notices
- Dependency tracking and unresolved cross-repo integration issues
- Integration verification notes linking commit SHAs across participating repositories
