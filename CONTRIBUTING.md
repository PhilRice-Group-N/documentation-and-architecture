# Contributing to GrainVision Documentation & Architecture

Thank you for helping keep GrainVision's technical documentation accurate, traceable, and useful for the whole team.

This guide describes a lightweight workflow designed for student developers and AI assistants working across multiple repositories.

---

## Developer Workflow

1. **Identify the objective and task.**
   Check `project-blueprint` for the relevant General/Specific Development Objective (`GO-*`, `DO-*`), role objective (`FE-OBJ-*`, `BE-OBJ-*`, `AI-OBJ-*`, `QA-OBJ-*`, `EDGE-OBJ-*`), and `GV-*` task ID.
2. **Create or locate the GitHub Issue.**
   GitHub Issues in the implementation repository (`web-dashboard`, `api-server`, `ai-model`, or `edge-client`) remain the primary task and bug tracker.
3. **Write a lightweight implementation plan (when appropriate).**
   For non-trivial features, refactors, or cross-repository changes, create a plan in `<component>/plans/` using [`templates/implementation-plan.md`](templates/implementation-plan.md).
4. **Implement the change in the source repository.**
   Write application code, database migrations, training scripts, or hardware code in its designated implementation repository—never here.
5. **Run applicable tests.**
   Run unit, contract, integration, or hardware checks relevant to your change and record the actual observed results.
6. **Commit your source-code changes.**
   Commit cleanly in the implementation repository and note the resulting commit SHA(s).
7. **Record a development update after merge.**
   Prepare it locally during implementation, then publish it in one consolidated documentation PR after the implementation PR is reviewed, approved and merged (see [Documentation Timing](AGENTS.md#documentation-timing)). Add a file in `<component>/updates/` using [`templates/development-update.md`](templates/development-update.md), linking the final head and merge SHAs, GitHub issue/PR, review evidence and test results. Such PRs need only a lightweight accuracy and traceability review. Decisions, scientific methodology changes, shared contracts, scope changes and plans requiring formal approval are exceptions and must be approved before implementation begins.
8. **Update affected architecture or integration docs.**
   If your change alters component structure, database tables, API endpoints, contracts, or cross-repo interfaces, update the relevant files in `<component>/architecture/`, `<component>/database/`, or `shared/`.
9. **Notify dependent developers.**
   When a change impacts another component (for example, an API contract change affecting `web-dashboard` or `edge-client`), add a handoff note in [`shared/integration/`](shared/integration/README.md) using [`templates/integration-handoff.md`](templates/integration-handoff.md) and mention affected teammates in the PR or issue.
10. **Record QA verification evidence.**
    QA verifies completed work independently and records test reports or bug reports in [`qa/`](qa/README.md).

---

## Practical Guidelines

### Keep Documentation Proportional to the Change
- **Meaningful changes** (new features, API/schema updates, architectural shifts, bug fixes affecting behavior, completed experiments) should be accompanied by a development update and any necessary architecture doc updates.
- **Trivial commits** (typos, formatting, lint fixes, minor comment edits) do **not** need their own development update file. Group related commits into one meaningful update and list all relevant commit SHAs.

### Branching & Pull Requests
- For shared changes (`shared/`, `templates/`, root governance files, or updates affecting multiple components), use a scoped branch (e.g., `docs/api-sync-contract` or `docs/web-001-upload-update`) and open a Pull Request for review.
- Keep commits focused and use clear commit messages (e.g., `docs(api-server): add 001-sample-management update`).
- Do **not** force-push to `main`.

### Tooling Freedom
- Teammates are **not** required to install or use Orca or any specific AI orchestration tool to contribute.
- Standard Git, GitHub, and any Markdown editor are all you need.

### Source-of-Truth Rules
- **Requirements & scientific methodology:** Owned by `project-blueprint`. Do not silently alter approved objectives, scientific formulas, or acceptance gates here; propose changes through the project decision process.
- **Source code & operational migrations:** Owned by the implementation repositories (`web-dashboard`, `api-server`, `ai-model`, `edge-client`).
- **Commit history:** Always authoritative for exact code changes.
- **Honest status reporting:** Never claim a feature is implemented, self-validated, or independently verified without citing the exact commit SHA and observed evidence. Never mark unexecuted QA tests as passed.

### Privacy & Hygiene
Because this repository is **public**, never commit:
- API keys, tokens, passwords, or `.env` files.
- Private research datasets, raw images, or unpublished research manuscripts.
- Model weights, database dumps, or large binaries.
- Personal local machine paths (e.g., `/home/<username>/...` or `C:\Users\<name>\...`).
