# Development Update — Kiosk same-origin local API client (`EDGE-M1-06`)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-13 |
| **Source Repository** | `edge-client` (`PhilRice-Group-N/edge-client`) |
| **Contributor** | @Pakibabes (author); Claude (this update) |
| **GitHub Issue / PR** | [edge-client#9](https://github.com/PhilRice-Group-N/edge-client/issues/9), [PR #29](https://github.com/PhilRice-Group-N/edge-client/pull/29) (merged 2026-12-12 12:21 UTC) |
| **Branch** | `feat/9-edge-m1-06-http-client` → `main` |
| **Source Commit SHA(s)** | `50bf57b` … `6d368cb` (10 commits) |
| **Final Head SHA** | `6d368cb6c69ffae2e1e122ccbc615d0deeee30cb` |
| **Merge SHA** | `99058a3fc8ebf42cb15fc187d64d1cc88daaf106` |
| **Review Evidence** | Peer approval by @Lyster-A (2026-12-12 12:20 UTC). Merged by the PR author. |
| **Post-merge Verification** | At `main` `68e1829`: Vitest 118 passed; `npm run build:mock && npm run e2e` 108 passed, 66 skipped; `npm run build && npm run e2e:http` 66 passed, 108 skipped. Logs: ~/grainvision/handoffs/EDGE-M1-08/evidence/software-fixtures (local, EDGE-M1-08 run). |
| **Related Blueprint Objective** | `DO-4.4` / `EDGE-OBJ-03` |
| **Related GV Task** | `GV-EDGE-01` |
| **Status** | `Self-validated` (Software Fixtures) |

## Summary of Changes

The kiosk mocks are replaced in production builds by `EdgeServices` over relative `/local/...` paths. Dev, Vitest and `build:mock` keep the mocks. Settings shows the real sync queue via `GET /local/sync/status`. The physical button is polled every 300 ms (accepted v0.1.0 route; SSE would need a contract revision).

## Technical Implementation Changes

- `kiosk-ui/src/services/http/`: error envelope → `ServiceError`; network and unknown failures → `unreachable`.
- Phase 1 follow-ups from #2: `capturePair` replace, button e2e, shared storage-label rule, selector-based store reads.
- Edge: bounded button history (last 100 presses).

## Integration Impact

No `/local` path or schema change. Uses the proposed v0.3.0 `sync.status`.

## Testing Results

| Criterion | Result |
|---|---|
| Playwright against mocks | Pass (108 passed, 66 skipped screenshot spec) |
| Playwright against Mode A service + fake sync | Pass (66 passed; mock-only and transient-state checks skipped with reasons) |
| No request leaves the origin | ui-rules suite, both modes |
| No secret in the bundle | `npm run size` check |
| Initial JS vs 130 KB | 110.91 KB gzip (PR #29) |

## Known Issues

Sessions created in the kiosk carry no api-server `sampleId` (field added later by proposed v0.4.0, #13), so their pairs cannot sync. Fixed by PR #37 under [edge-client#36](https://github.com/PhilRice-Group-N/edge-client/issues/36); outside #9's v0.1.0 criteria.

## Remaining Work

#36, resolved by PR #37 (see [update 006](006-local-v0-5-0-genuine-replay-and-kiosk-sample-id.md)).

## Related Architecture Documents

[ADR-007](../../shared/decisions/ADR-007-frontend-backend-alignment.md); `edge-client/edge/api/local/README.md`.
