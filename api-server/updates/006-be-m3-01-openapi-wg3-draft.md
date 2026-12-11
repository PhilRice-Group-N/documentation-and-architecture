# Development Update — BE-M3-01 OpenAPI and WG-3 Consumer Draft (consolidated, PRs #36 and #48)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-08 (PR #36); consolidated 2026-12-11 (PR #48) |
| **Source Repository** | `PhilRice-Group-N/api-server` |
| **Contributor** | Codex (implementation); Claude (planning, AI technical review); owner-authorized |
| **GitHub Issue / PR** | Issue [#12](https://github.com/PhilRice-Group-N/api-server/issues/12); PR [#36](https://github.com/PhilRice-Group-N/api-server/pull/36), PR [#48](https://github.com/PhilRice-Group-N/api-server/pull/48) |
| **Source Commit SHA(s)** | PR #36: `6c0bbca` … `0f117be`, `cabf50d` (final head). PR #48: `4b80210`, `b40e339` (final head) |
| **Merge SHA** | PR #36 → `270cf94` (2026-12-10). PR #48 → `15d56e8` (2026-12-11) |
| **Review Evidence** | Human: `everything73211` approved [PR #36](https://github.com/PhilRice-Group-N/api-server/pull/36) and merged it. On [PR #48](https://github.com/PhilRice-Group-N/api-server/pull/48) they requested changes ([one P2 finding](https://github.com/PhilRice-Group-N/api-server/pull/48#pullrequestreview-6294058733)), then approved `b40e339` and merged it. AI technical review (not human approval): one independent audit of `4b80210`, APPROVE |
| **Post-merge Verification** | `main` CI at `270cf94`: success. `main` CI at `15d56e8`: success (lint-and-test 891 passed, 1 skipped; docker-build passed) |
| **Related Blueprint Objective** | BE-OBJ-01; DO-3.1, DO-3.3, DO-3.4; blueprint `4cc303d` |
| **Related GV Task** | GV-ARCH-03; BE-M3-01 / WG-3 |
| **Status** | Backend implementation complete; **contract provisional, not frozen**; Gate 0 not passed |

## Summary of Changes

PR #36 delivered the pinned provisional `openapi/v1.json` (`v1-draft/0.2.0`) and the WG-3 fixtures. PR #48 completed the remaining backend deliverables: the shared capture fixture suite, embedded creator display names, the M1 fixture clarifications, and the republished OpenAPI `v1-draft/0.3.0`. Every wire contract remains `status: proposed`. Neither PR freezes `/v1` or passes Gate 0.

## Owner decisions applied (PR #48)

| ID | Decision |
|---|---|
| OD-1 | Dashboard uploads keep `capture_source: "dataset_replay"`. Each pair requires a `manifest` file and `source_manifest_sha256`. No `web_upload` source was added. |
| OD-2 | Region/station is out of scope for #12. No field was added. |
| OD-3 | `SampleResponse` and `SessionResponse` include `created_by_display_name` (`null` for device-created sessions). No new route or role grant; `/v1/users` stays admin-only. |
| OD-4 | `m1-identity/0.4.0-proposed`, which applies the clarifications from [PR #22](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/22): the outer `message` is illustrative, timestamps allow 0–6 fractional digits, and cursors are opaque. |
| OD-5 | OpenAPI `v1-draft/0.3.0`, "Not frozen; Gate 0 has not passed." |

## Technical Implementation Changes

- **PR #36:** the exporter verifies security and role metadata against router dependencies. It adds M1 `ErrorEnvelope` overrides, kernel enum vocabularies, a synthetic 48-field golden kept separate from projections, the `job_status` run discriminator, and WG-3 request/response schemas. Its final fixes added durable edge sync receipts, the canonical sync digest, paginated kernel summaries, and integer-only digest vectors (`[CX-R05]`).
- **PR #48:**
  - `app/repositories/capture.py` reads samples and sessions with an outer join to `users`.
  - `tests/contracts/capture-v1/` (`capture-v1/0.1.0-proposed`) adds 19 fixtures with a SHA-256 manifest, replayed against live routes by `tests/test_capture_contract_conformance.py`. Auth runs before body validation. Fixture QC is never `passed`.
  - The `b40e339` correction makes `pair-other-principal-403` send valid multipart as another operator, so only the session ownership check returns `403 forbidden`. The owner's identical upload then returns `201`.
- `docs/contracts/v1-consumer-handoff.md` documents the dashboard upload flow, the display-name field, the absence of region, and the freeze prerequisites still unmet.
- No Alembic migration, new endpoint, settings change, or hosted Supabase operation.

## Testing Results

- **PR #36:** exact-head CI passed at `cabf50d` (push 844 passed; PR 852 passed; both Docker builds). Post-merge `main` CI at `270cf94` succeeded.
- **PR #48:**
  - Implementer SQLite full suite at `4b80210`: 669 passed, 1 skipped, 222 PostgreSQL cases deselected. Ruff, format, `export_openapi --check` and `git diff --check` passed.
  - The audit rerun of the targeted tests passed 82 (SQLite).
  - Focused tests after the fix at `b40e339`: 23 passed. A mutation check that disabled the ownership rule made the case fail.
  - PR CI at `b40e339`: `lint-and-test` passed (PostgreSQL 17; **891 passed, 1 skipped**) and `docker-build` passed.
- **Post-merge `main` CI at `15d56e8`:** success (891 passed, 1 skipped; docker-build passed).
- **PostgreSQL:** local PostgreSQL was unavailable. PostgreSQL results come from GitHub CI only.
- **Evidence class:** Software Fixtures.

## Closure criteria (owner-revised)

The owner closed #12 as **backend implementation complete** under revised criteria:

- Separate FE/Edge/AI/QA agreements are not backend closure gates.
- Human code review by `everything73211` is required. It was given on PRs #36 and #48.
- The contract stays provisional wherever the formal freeze requirements remain unmet.

## Known Issues / Outstanding Freeze Requirements (not waived)

- GV-ARCH-02 / `grainvision_core` release alignment for scientific DTOs (kernel, sweep, export).
- Approved OD-B01 and the relevant wire decisions.
- FE/Edge/AI/QA contract agreement.
- ADR-007 confirmations, D6 M1 route freeze, final `m1-identity` publication, and ADR-007 §8 document updates.
- Owner freeze sign-off and Gate 0 evidence (a separate decision).
- Region/station (OD-2) and a dedicated web-upload source (OD-1(b)) remain unrequested future proposals.

## Related Architecture Documents

- [`api-design.md` §7 and §11](../architecture/api-design.md); [`edge-integration.md`](../architecture/edge-integration.md) `[CX-R05]`
- Blueprint [`docs/reference/contracts.md`](https://github.com/PhilRice-Group-N/project-blueprint/blob/4cc303d/docs/reference/contracts.md) at `4cc303d`
- Technical Record 004, WG-3; Issue [#12](https://github.com/PhilRice-Group-N/api-server/issues/12)
