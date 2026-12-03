# Documentation Templates

Reusable Markdown templates for GrainVision documentation. Copy the appropriate template into the target directory and replace all `<placeholder>` fields with real information.

| Template | Use For | Target Directories |
|---|---|---|
| [`development-update.md`](development-update.md) | Commit-linked progress records for meaningful code changes | `<component>/updates/`, `ai-model/experiments/` |
| [`implementation-plan.md`](implementation-plan.md) | Lightweight technical plans supplementing GitHub Issues | `<component>/plans/`, `qa/test-plans/` |
| [`architecture-document.md`](architecture-document.md) | Component architecture, database references, datasets, hardware, contracts | `<component>/architecture/`, `api-server/database/`, `ai-model/datasets/`, `edge-client/hardware/`, `shared/architecture/`, `shared/contracts/` |
| [`architecture-decision.md`](architecture-decision.md) | Cross-repository Architecture Decision Records (ADRs) | `shared/decisions/` |
| [`test-report.md`](test-report.md) | Executed QA verification evidence and gate reports | `qa/test-reports/` |
| [`bug-report.md`](bug-report.md) | Detailed defect investigation records linked to GitHub Issues | `qa/bug-reports/` |
| [`integration-handoff.md`](integration-handoff.md) | Cross-repository handoffs, interface changes, and blockers | `shared/integration/` |

## Template Usage Tips

- Keep entries concise and factual.
- Replace every placeholder before committing; remove unused optional sections rather than leaving fake data.
- Never mark unexecuted tests as passed or claim planned work is implemented.
