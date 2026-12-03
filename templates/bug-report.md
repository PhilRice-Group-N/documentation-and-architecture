# Bug Report — `<Short Descriptive Bug Title>`

> Copy this template into `qa/bug-reports/BUG-NNN-short-name.md` for complex or cross-repository defects.
> Every bug report must reference an actual GitHub Issue in the affected implementation repository.

## Metadata

| Field | Value |
|---|---|
| **Bug ID** | `<BUG-NNN>` |
| **Date Reported** | `<YYYY-MM-DD>` |
| **Reporter** | `<Name / GitHub handle>` |
| **GitHub Issue** | `<Required: e.g., PhilRice-Group-N/api-server#23>` |
| **Affected Repository** | `<web-dashboard \| api-server \| ai-model \| edge-client \| Multiple>` |
| **Affected Commit SHA(s)** | `<exact repo@sha>` |
| **Severity** | `<Critical \| High \| Medium \| Low>` |
| **Related Gate / QA Test ID** | `<e.g., Gate 1 / QA-API-05, or N/A>` |
| **Status** | `<Open \| Investigating \| Fix Implemented \| Retested & Verified \| Closed>` |

---

## Summary

`<Clear 1–3 sentence description of the defect and its impact.>`

## Environment

- **OS / Hardware:** `<e.g., Ubuntu 24.04 / Raspberry Pi 4B>`
- **Runtime / Versions:** `<Python/Node/browser/DB dialect>`
- **Related Package Versions:** `<e.g., grainvision_core version & SHA-256, if relevant>`

## Steps to Reproduce

1. `<Step 1>`
2. `<Step 2>`
3. `<Step 3>`

## Expected Behavior

`<What should have happened according to project-blueprint, contracts, or specs.>`

## Actual Behavior

`<What actually happened, including exact error messages, HTTP status codes, or numeric discrepancies.>`

## Root Cause Analysis *(fill in once investigated)*

`<Summary of the underlying cause and affected files/functions.>`

## Fix & Retest Verification *(fill in once fixed)*

- **Fix Commit SHA(s):** `<repo@sha>`
- **Fix PR / Issue:** `<PR link>`
- **Retest Result:** `<Not yet retested \| Verified fixed on <YYYY-MM-DD> against <repo@sha>>`
