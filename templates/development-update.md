# Development Update — `<Short Feature or Milestone Title>`

> Copy this template into `<component>/updates/NNN-short-name.md` and replace all placeholders.
> Do not create a separate file for trivial formatting or typo commits; group related commits into one update.
> For routine work, publish this update only after the implementation PR is merged (see [Documentation Timing](../AGENTS.md#documentation-timing)).

## Metadata

| Field | Value |
|---|---|
| **Date** | `<YYYY-MM-DD>` |
| **Source Repository** | `<web-dashboard \| api-server \| ai-model \| edge-client>` |
| **Contributor** | `<Name / GitHub handle>` |
| **GitHub Issue / PR** | `<e.g., PhilRice-Group-N/api-server#12, PR #15>` |
| **Branch** | `<branch-name>` |
| **Source Commit SHA(s)** | `<exact 7–40 char SHA, or bulleted list of related SHAs>` |
| **Final Head SHA** | `<last reviewed head commit of the implementation PR>` |
| **Merge SHA** | `<merge commit on the default branch>` |
| **Review Evidence** | `<links to technical reviews and human approvals on the implementation PR>` |
| **Post-merge Verification** | `<observed post-merge results, or "Not applicable">` |
| **Related Blueprint Objective** | `<e.g., GO-03 / DO-3.2 / BE-OBJ-02>` |
| **Related GV Task** | `<e.g., GV-API-01>` |
| **Status** | `<Planned \| In progress \| Implemented \| Self-validated \| Independently verified>` |

---

## Summary of Changes

`<2–4 sentences explaining what changed and why.>`

## Technical Implementation Changes

- `<Key module, endpoint, component, schema, or algorithm change>`
- `<Key change 2>`

## Integration Impact

- **Affected Repositories:** `<None | web-dashboard | api-server | ai-model | edge-client>`
- **Contract / Interface Changes:** `<None, or describe breaking/additive changes and link to shared/integration/ handoff>`
- **Required Action by Other Developers:** `<None, or list specific follow-up steps>`

## Testing Results

- **Commands / Suites Run:** `<e.g., pytest tests/unit, npm test — or "Not yet executed">`
- **Observed Outcome:** `<Exact pass/fail counts or observed behavior; do not fabricate results>`
- **Evidence Class:** `<Software Fixtures \| Genuine AI Integration \| Offline Research \| Physical Hardware>`

## Known Issues

- `<List any open limitations, edge cases, or bugs; write "None known" if none>`

## Remaining Work

- `<Next steps or follow-up GitHub issues>`

## Related Architecture Documents

- `<Relative links to updated or relevant docs in architecture/, database/, or shared/>`
