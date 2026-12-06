# AI Agent Instructions (`AGENTS.md`)

Instructions for **Claude**, **AGY**, **Codex**, and any other AI agents operating in `PhilRice-Group-N/documentation-and-architecture`.

---

## Official AI Development Workflow

GrainVision follows a structured role separation:

```text
Claude (Planning) → AGY (Implementation) → Codex (Review and Audit) → Human Approval
```

- **Claude** plans architecture, feature breakdowns, and traceability against the approved baseline.
- **AGY** implements approved tasks and documentation updates.
- **Codex** independently reviews and audits submissions against evidence and requirements.
- **Orca** coordinates multi-agent handoffs when used (not required for human contributors).
- **Humans** approve plans, architectural/scientific decisions, and external actions (such as pushing or merging).

For minor or bootstrapping tasks, a human-authorized simplified workflow may be used.

---

## Mandatory Reading Order

Before creating or editing documents in this repository, agents must:

1. **Read `project-blueprint`** to confirm approved objectives (`GO-*`, `DO-*`), `GV-*` tasks, scientific specifications, contracts, and acceptance gates.
2. **Inspect the relevant implementation repository** (`web-dashboard`, `api-server`, `ai-model`, or `edge-client`) and its Git history.
3. **Read existing architecture documents** in `<component>/architecture/` and [`shared/`](shared/README.md).
4. **Read applicable plans and development updates** in `<component>/plans/` and `<component>/updates/` to understand current state and open dependencies.

---

## Operating Rules

- **Preserve source-of-truth boundaries.**
  - `project-blueprint` defines approved requirements and governance. Do not silently override it.
  - Implementation repositories own application code, executable schemas, and operational Alembic database migrations.
  - This repository documents designs, plans, commit-linked updates, contracts summaries, decisions, and QA evidence.
- **Reference exact source commit SHAs.**
  Every development update and QA verification report must cite the exact repository name and commit SHA(s) of the code it describes.
- **Record meaningful implementation changes.**
  Update `<component>/updates/` and affected architecture, database, or integration docs whenever meaningful code changes land. Do not spam separate files for trivial formatting commits.
- **Never invent implementation evidence.**
  Do not fabricate features, benchmarks, test results, dataset metrics, hardware measurements, or passed acceptance gates. Clearly distinguish between `Planned`, `In progress`, `Implemented`, `Self-validated`, and `Independently verified`.
- **Preserve scientific methodology.**
  Do not modify approved dual-spectrum RGB-NIR registration, 4-channel tensor construction, nested mask quantification (`2 * chalky_pixels >= grain_pixels`), or statistical validation rules without formal decision approval.
- **Respect repository ownership.**
  Do not place application code, operational SQL migrations, model weights, or private datasets in this repository. Keep predecessor repositories and original research documents read-only.
- **Report unresolved integration issues.**
  When cross-repository dependencies, contract mismatches, or blockers appear, document them explicitly in [`shared/integration/`](shared/integration/README.md) or the relevant GitHub Issue rather than papering over them.
- **Protect public repository hygiene.**
  This repository is **public**. Never write secrets, tokens, private dataset contents, or local machine paths into tracked files.
- **Keep work local until approved.**
  Do not push to remote branches or modify repository settings without explicit human authorization.
- **Post one summary comment per pushed revision.**
  After pushing changes to an existing PR, post one concise consolidated comment on that PR giving the commit SHA, what changed and why, which reviewer requests it addresses, the validation results and any remaining issues, and request re-review when appropriate. Include trivial edits in the revision summary and keep all file-level details in that same comment.

---

## Documentation Timing

This policy applies to all GrainVision repositories.

- **The implementation PR is primary.** For routine implementation tasks, development progress, technical reviews, correction commits, test results and human approvals live on the implementation PR.
- **No parallel companion PRs.** Do not open a companion documentation PR here while the implementation PR is still under technical review or correction. Prepare routine plans, handoffs and development updates locally in the meantime.
- **Publish once, after merge.** Open one consolidated documentation PR only after the implementation PR has completed technical review, all required findings are resolved, required human approvals are obtained, the PR is merged, and applicable post-merge verification results are available. It must cite the final head and merge SHAs, the original issue and PR, links to review evidence, the actual validation results and remaining limitations.
- **Lightweight documentation review.** A documentation PR recording an already reviewed implementation needs only an accuracy and traceability review. Do not repeat the code audit, security review or implementation testing unless the documentation exposes a genuine discrepancy. Human peer approval and the no-self-merging rule still apply.
- **Missing documentation does not block technical approval** of a routine implementation PR when the documentation will be published after merge under this policy.
- **Exceptions: approve before implementation.** Architecture decisions, scientific methodology changes, shared contract decisions, scope changes and plans requiring formal pre-implementation approval must still be published and approved before the affected implementation begins. This policy does not bypass architecture, owner, consumer or scientific approval gates.
