# QA — Bug Reports

Detailed bug investigation records for complex or cross-repository defects, supplementing GitHub Issues.

- **Scope:** Cross-repository (`web-dashboard`, `api-server`, `ai-model`, `edge-client`)
- **Responsible Contributors:** QA Tester (and developers investigating root cause)
- **Template to Use:** [`../../templates/bug-report.md`](../../templates/bug-report.md)
- **Recommended Filenames:** `BUG-NNN-short-name.md` (e.g., `BUG-001-sync-outbox-duplicate-retry.md`, `BUG-002-nir-mask-offset-alignment.md`)

## What Belongs Here

- Reproducible bug investigation records for cross-repo, scientific, or hard-to-reproduce defects
- Root-cause analysis, reproduction steps, affected commit SHAs, and retest verification notes

## Notes

- **Every bug report must link to an actual GitHub Issue** in the affected implementation repository.
- Simple, single-repo bugs can be tracked directly in GitHub Issues without creating a duplicate file here.
- Do not fabricate placeholder bug reports.
