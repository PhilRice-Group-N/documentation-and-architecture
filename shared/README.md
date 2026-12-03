# Shared Architecture, Contracts & Integration

Cross-repository technical documentation affecting two or more GrainVision repositories.

- **Scope:** Cross-repository (`web-dashboard`, `api-server`, `ai-model`, `edge-client`)
- **Primary Contributors:** All developers and QA Tester (use scoped branches and PRs for shared changes)

## Subdirectories

| Directory | Purpose | Template |
|---|---|---|
| [`architecture/`](architecture/README.md) | System-level diagrams, component boundaries, and end-to-end data flows | [`architecture-document.md`](../templates/architecture-document.md) |
| [`contracts/`](contracts/README.md) | API interfaces, data schemas, AI outputs, edge sync, and error contracts | [`architecture-document.md`](../templates/architecture-document.md) |
| [`decisions/`](decisions/README.md) | Cross-repository Architecture Decision Records (ADRs) | [`architecture-decision.md`](../templates/architecture-decision.md) |
| [`integration/`](integration/README.md) | Cross-repo integration plans, handoffs, interface changes, and verification | [`integration-handoff.md`](../templates/integration-handoff.md) |
