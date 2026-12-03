# QA Test Report — `<Short Test Scope Title>`

> Copy this template into `qa/test-reports/TR-NNN-short-name.md` and replace all placeholders.
> Never mark unexecuted tests as passed. Keep all four Evidence Classes strictly separate.

## Metadata

| Field | Value |
|---|---|
| **Report ID** | `<TR-NNN>` |
| **Execution Date** | `<YYYY-MM-DD>` |
| **Tester** | `<Name / GitHub handle>` |
| **Target Acceptance Gate** | `<Gate 0 \| Standalone Edge MVP \| Gate 1 \| Gate 2 \| Gate 3A \| Gate 3B \| Gate 4 \| Non-Gate>` |
| **Evidence Class** | `<Software Fixtures \| Genuine AI Integration \| Offline Research & Blinded Human Evaluation \| Physical Hardware Qualification>` |
| **Overall Result** | `<Unexecuted \| Pass \| Fail \| Blocked \| Partial>` |

---

## Repositories & Revisions Tested

| Repository | Branch | Exact Commit SHA | Artifact / Wheel Hash (if applicable) |
|---|---|---|---|
| `<e.g., api-server>` | `<branch>` | `<commit-sha>` | `<e.g., grainvision_core wheel SHA-256 or N/A>` |

## Test Environment & Inputs

- **Environment:** `<OS, Python/Node versions, DB dialect (SQLite WAL / PostgreSQL), or hardware unit>`
- **Input Dataset / Fixtures:** `<Synthetic fixture IDs, pilot pair IDs, or dataset manifest hash>`

## Test Execution Results

| QA Test ID | Related GV Task / DO | Verification Method | Expected Oracle | Observed Output | Status |
|---|---|---|---|---|---|
| `<e.g., QA-SCI-01>` | `<e.g., GV-AI-02 / DO-2.3>` | `<e.g., pytest>` | `<Expected value>` | `<Actual observed value>` | `<Pass \| Fail \| Blocked \| Unexecuted>` |

## Defects Found

- `<Link to GitHub Issue and qa/bug-reports/BUG-NNN-*.md, or "None">`

## Limitations & Scope Guard

- `<Explicitly state what this run does NOT prove (e.g., "Software fixtures verify math/contracts only; does not establish Gate 1 genuine inference or Gate 3A research accuracy.")>`

## Sign-Off / Next Steps

- `<Recommended follow-up or gate readiness note>`
