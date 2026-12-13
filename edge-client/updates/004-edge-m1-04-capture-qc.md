# Development Update — Capture QC through the pinned `grainvision_core` (`EDGE-M1-04`)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-13 |
| **Source Repository** | `edge-client` (`PhilRice-Group-N/edge-client`) |
| **Contributor** | @Pakibabes (author); Claude (this update) |
| **GitHub Issue / PR** | [edge-client#7](https://github.com/PhilRice-Group-N/edge-client/issues/7), [PR #27](https://github.com/PhilRice-Group-N/edge-client/pull/27) (merged 2026-12-12 07:54 UTC) |
| **Branch** | `feat/edge-m1-04-capture-qc` → `main` |
| **Source Commit SHA(s)** | `ff118c7`, `92a36dd`, `786a226`, `517f988`, `bebe194`, `e459119`, `6280c97` |
| **Final Head SHA** | `6280c97cb8f5d8c35bd9d2f8366efcbbcd5f9b5c` |
| **Merge SHA** | `e0f00ba4a72d7abd9c001aaa982274933601e95c` |
| **Review Evidence** | Peer approval by @Lyster-A (2026-12-12 07:54 UTC). Merged by the PR author. |
| **Post-merge Verification** | At `main` `68e1829` (includes this merge), Python 3.12.3 hash-locked venv: `pytest` 294 passed, 11 skipped, including `tests/test_qc.py`. Wheel `grainvision_core-0.1.0` SHA-256 `8f8544c5…042c344f` matches the lock. Logs: ~/grainvision/handoffs/EDGE-M1-08/evidence/software-fixtures (local, EDGE-M1-08 run). |
| **Related Blueprint Objective** | `DO-4.4` / `EDGE-OBJ-02` |
| **Related GV Task** | `GV-EDGE-01` |
| **Status** | `Self-validated` (Software Fixtures) |

## Summary of Changes

Every capture runs Capture QC in the pinned `grainvision_core[runtime]==0.1.0` before any blob, row or outbox entry is written. A failed pair returns `422 capture_qc_failed` and is not stored; a flagged pair keeps its verdict in the database and the outbox payload. The edge adds no QC math or thresholds (ADR-3).

## Technical Implementation Changes

- QC runs inside the capture lock, after `grab()`, before storage.
- The wheel is pinned with its SHA-256 in both locks; `pip install --require-hashes` checks it. `vendor/` is git-ignored.

## Integration Impact

The outbox `qc` field stays provisional until EDGE-M2-02 (#13). No `/local` contract change: the v0.1.0 error envelope is reused.

## Testing Results

- Parity: on 8 frames derived from the core's own QC test (plus missing-NIR, blurry, blank, overexposed, 3-channel NIR and dimension-mismatch variants), edge results equal a direct core call: status, flags and every metric, at wheel 0.1.0.
- Failure paths with a fake adapter: failed captures store nothing and release the lock.
- Wheel version and lock hash are asserted by a test.

## Known Issues

- **Golden fixtures.** Issue #7 asks for parity on the core's golden fixtures; the core publishes no QC golden fixtures, so parity uses test-derived frames. This criterion is therefore not met as written.
- ai-model#3 (GV-AI-01 confirmation, thresholds, 16-bit NIR method) is open. It is not listed as a formal blocker of #7.
- Not tested on a Raspberry Pi. Pillow (api-server) and OpenCV (edge) JPEG decoding may differ slightly.

## Remaining Work

Published core QC golden fixtures, then parity against them, before #7 closes.

## Related Architecture Documents

[ADR-007](../../shared/decisions/ADR-007-frontend-backend-alignment.md); blueprint `docs/edge/index.md` EDGE-OBJ-02.
