# Development Update — `/local` v0.5.0 genuine replay source and kiosk sample ID (#11 blocker, #36)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-13 |
| **Source Repository** | `edge-client` (`PhilRice-Group-N/edge-client`) |
| **Contributor** | Codex GPT-6 Sol (implementation), Claude (planning, review, review correction); authorized by the Project Owner |
| **GitHub Issue / PR** | [edge-client#36](https://github.com/PhilRice-Group-N/edge-client/issues/36) (closed), blocker of [edge-client#11](https://github.com/PhilRice-Group-N/edge-client/issues/11); [PR #37](https://github.com/PhilRice-Group-N/edge-client/pull/37) (merged 2026-12-13 03:51 UTC by @everything73211) |
| **Branch** | `jones21312321313213/Issue-36` → `main` |
| **Source Commit SHA(s)** | Contract revision: `d5337cc`<br>Kiosk sample ID: `abc6763`<br>Review correction: `8e1ba24` |
| **Final Head SHA** | `8e1ba245f7be0bf28474ebffd0c9c9ecca6036e2` |
| **Merge SHA** | `fe98e1fbf5c467f91a346f51b45892f6bfe3c395` |
| **Review Evidence** | Claude focused review (one finding: usage-rights wording, fixed in `8e1ba24`); peer approval by @everything73211 |
| **Post-merge Verification** | At merge `fe98e1f`, Python 3.12.3 hash-locked venv: `pytest` 294 passed, 11 skipped; `python -m edge.api.local.openapi --check` matched; Vitest 121 passed; `npm run build && npm run e2e:http` 67 passed, 108 skipped. No CI workflow runs on `main`; verification was local. |
| **Related Blueprint Objective** | `DO-4.4` / `EDGE-OBJ-01`, `EDGE-OBJ-03` |
| **Related GV Task** | `GV-EDGE-01` |
| **Status** | `Self-validated` (Software Fixtures). Contract v0.5.0 is **proposed**, not accepted. |

## Summary of Changes

- **`/local` v0.5.0 (proposed).** `CapturePair.source` is `"synthetic"` or `"genuine"`, mapped from each replay-manifest pair's mandatory `synthetic` flag. The guards that refused genuine replay are removed. Captures keep `capture_source = dataset_replay`, pass Capture QC before storage, and carry `is_synthetic` in the sync payload. The kiosk preview shows the pair's real source.
- **Kiosk sample ID (#36).** The session details screen has an optional "Sample ID" field, validated as a UUID (empty → `null`), passed as `sampleId` (proposed v0.4.0) to `sessions.create`. Manual entry is an interim MVP solution; offline sample registration (OD-16) stays deferred.

## Owner Decisions (2026-12-13)

1. Additive `/local` revision allowing `"genuine"` alongside `"synthetic"`.
2. Use of the proposed v0.4.0 `sampleId` for #36.
3. Manual sample UUID entry as interim; OD-16 deferred.

These authorize implementation only. Contract-reviewer acceptance of v0.2.0–v0.5.0 and QA approval are still required. Replaying genuine pairs still needs the owner's usage rights for the dataset (granted for the legacy-pilot pairs on 2026-12-13).

## Testing Results

- Mixed synthetic/genuine manifest stores each pair's source with `capture_source = dataset_replay`; the API returns `"genuine"` for genuine pairs. These tests use test images flagged genuine and are **not** genuine-pair evidence.
- Regression: a session created through the kiosk with a sample ID captures, submits and reaches `acknowledged` at the fake sync server with no database edit (`kiosk-ui/e2e/sync.spec.ts`). The form check failed on the base form and passed with the change.
- Initial JS 110.92 KB gzip (target 130 KB).

## Known Issues

None found in review beyond the corrected wording.

## Remaining Work

- Contract-reviewer acceptance of `/local` v0.2.0–v0.5.0.
- #11: genuine stored-pair Standalone Edge Run, independent QA reviewer, LAN (unauthorized, pending).

## Related Architecture Documents

`edge-client/edge/api/local/README.md`; [update 005](005-edge-m1-06-kiosk-http-client.md).
