# Development Update — Electron-Free Touchscreen Kiosk UI (Phase 1, `EDGE-UI-01`)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-06 |
| **Source Repository** | `edge-client` (`PhilRice-Group-N/edge-client`) |
| **Contributor** | AGY (Implementation Agent), planned by Claude and authorized by the Project Owner |
| **GitHub Issue / PR** | [PhilRice-Group-N/edge-client#1](https://github.com/PhilRice-Group-N/edge-client/issues/1) (closed by the merge), [PR #2](https://github.com/PhilRice-Group-N/edge-client/pull/2) (merged 2026-12-06) |
| **Branch** | `feat/1-kiosk-ui` → `main` |
| **Final Head SHA** | `b530996fc4a99b31a8dafc6a3c87905d48b4b306` |
| **Merge SHA** | `a47d3ac852b461601f33fdb2b5f58b90a4366299` (tree identical to the final head) |
| **Source Commit SHA(s)** | Initial Phase 1: `e52c522`, `a1cdf22`, `027b3cb`, `a018c64`, `d9a6ff3`, `3ad5908`, `36daa39`<br>Codex review corrections: `5bc370c`, `fdedf18`, `9f517f3`, `3e5f9ff`, `66467c0`, `c3ea2c4`, `674c1ce`, `328f5f4`, `9d7489f`, `84a4cbe`<br>Human review round 1: `bed3148`, `a0e21e8`<br>Human review round 2: `ed6255c`, `1b72836`, `6835dcf`, `ae18abf`, `b530996` |
| **Related Blueprint Objective** | `GO-03` / `DO-3.4` / `EDGE-OBJ-01`, `FE-OBJ-06` (per `ADR-1` Amendment A1 and `DEC-EDGE-UI-01`) |
| **Related GV Task** | `GV-EDGE-01` (`EDGE-UI-01`, Electron-free static operator UI Phase 1) |
| **Status** | `Independently verified` |

---

## Summary of Changes

Implemented the Phase 1 Electron-free touchscreen kiosk UI in `edge-client/kiosk-ui/`. It targets the 1024 × 600 operator display and runs against typed mock services and synthetic fixtures (`?scenario=` one-shot failure flags). The work followed implementation plan [`001-edge-ui-01-kiosk-ui-first-plan.md`](../plans/001-edge-ui-01-kiosk-ui-first-plan.md) and the Project Owner's start authorization on [Issue #1](https://github.com/PhilRice-Group-N/edge-client/issues/1#issuecomment-7440763700).

The implementation went through two Codex technical review rounds and two human review rounds by @everything73211. The final head was independently verified by Codex, approved by @everything73211 and merged into `main`.

## Technical Implementation Changes

- **Application scaffold and tokens (`e52c522`, `c3ea2c4`):**
  - Stack: Vite 7.3, React 19.3, strict TypeScript 5.9, Tailwind CSS 4.3 and locally bundled Poppins.
  - Dark and light CSS-variable tokens.
  - `prefers-reduced-motion` sets all transition and animation durations to zero.
- **Typed service boundary, synthetic mocks and Zustand store:**
  - `src/services/types.ts` (`EdgeServices`) defines the `device`, `capture` (`capturePair(replacePairId?)`), `sessions` (`create`, `deletePair`, `discard`), `submission`, `training` and `settings` contracts.
  - `src/services/mock/*` provides deterministic synthetic RGB/NIR SVG fixtures and one-shot scenario failures:
    - `regions-loading-slow`, `regions-offline`
    - `register-offline` (applies to both register and claim), `claim-not-found`
    - `session-start-fail`
    - `capture-timeout`, `capture-qc-fail`
    - `delete-fail`, `submit-fail`, `save-fail`, `training-fail`
  - `UUID_RE` and `isUuid` live in `src/lib.ts`. Screens and components do not import from `services/mock/*`.
- **Correctness corrections from review:**
  - **Captures:** pending captures bind to their originating session (`5bc370c`). The busy state is preserved across preview, and submission boundaries are guarded (`84a4cbe`).
  - **Discarded sessions** are removed from the mock store, while queued pairs stay counted (`fdedf18`).
  - **Claim screen:** offline failure and retry, with Back and the input locked while claiming (`9f517f3`).
  - **Settings** shows the registered device ID (`3e5f9ff`).
  - **Inspection dialog:** in-place recapture and the demo badge (`66467c0`). A failed sample delete keeps the dialog open with an error and keeps the pair (`b530996`).
  - **Done screen** shows success only for a queued submission of the current session (`bed3148`).
  - **Capture and Submitting** validate the URL session id and redirect home on a mismatch, without capturing or submitting (`ed6255c`).
  - **Region-list load failure** shows an error and Retry (`1b72836`).
  - **Session-start failure** is recoverable and keeps the entered details (`6835dcf`).
  - **Corrupt, invalid or unreadable saved registration** recovers to setup, clearing only `gv.device` (`ae18abf`).
- **UI copy:** the settings success message reads "Saved for this demo session. Settings reset when the app reloads." This is an owner-approved deviation from the plan 001 §6 wording, which promised changes after a restart that the in-memory mock does not keep (`a0e21e8`).
- **Operator screens:**
  - Hash-routed screens: splash, region registration, device claim, device ready, home, settings (native `role="switch"` theme toggle, write-only secret), the session wizard, paired RGB/NIR 850 nm capture, the inspection dialog, submission progress, retry and done, and training capture.
  - Chalkiness research-screening terminology is applied throughout. There are no official PNS grade claims, no Roboflow fields and no on-device inference claims.
- **Automated suites:**
  - Vitest and React Testing Library unit and component tests.
  - Playwright touchscreen workflows, plus a 33-scene dark/light UI-rules audit at 1024 × 600.
  - 66 reference screenshots in `kiosk-ui/screenshots/`, kept by owner decision.
  - The bundle-size check (`scripts/size.mjs`) and local run instructions (`kiosk-ui/README.md`).

## Integration Impact

- **Affected Repositories:** `edge-client` only. `web-dashboard` remains separate per `ADR-1` Amendment A1.
- **Contract / Interface Changes:** the local frontend service boundary `EdgeServices` (`kiosk-ui/src/services/types.ts`). There are no `api-server` or `ai-model` contract changes.
- **Required Action by Other Developers:** none for Phase 1. A later phase replaces `src/services/mock/` with an HTTP client for the local Python edge service (`GV-EDGE-01`). Before that, the capture contract should take an explicit session id (see Remaining Work).

## Testing Results

- **Post-merge verification:** a clean `git archive` of merge commit `a47d3ac` on Node v24.20.0, with `npm ci` first.
  - `npm run typecheck`: passed.
  - `npm run lint`: passed.
  - `npm test`: **4 files, 37 tests passed**: `mocks.test.ts` 17, `kiosk.test.ts` 12, `components.test.tsx` 5, `scenario.test.ts` 3.
  - `npm run build`: passed, `1997` modules transformed.
  - `npm run e2e` (Chromium, production preview on port `4180`, 1024 × 600, touch): **99 passed, 0 failed, 66 skipped**. The skipped tests are the opt-in `SCREENSHOTS=1` screenshot tests. The 99 are 33 workflow, failure and regression tests plus 66 UI-rule audits (33 scenes × 2 themes).
  - `npm run size`: **112.31 KB gzipped** initial JS in 1 entry file (24 chunks in total), within the ≤ 130 KB target.
- The same results were recorded independently by Codex at the final head `b530996`.
- **CI:** `edge-client` has no GitHub Actions workflows, and the `main` ruleset requires no status checks. All results above are local runs. The owner accepted local verification for Phase 1.
- **Evidence Class:** `Software Fixtures`. These are synthetic data and mock services on an Ubuntu workstation; no Raspberry Pi hardware, camera, illumination or live backend was run.

## Known Issues

- All device, camera, illumination, storage and sync operations are synthetic mocks. Settings other than device registration and theme are in memory only.
- No physical touchscreen or Raspberry Pi performance was measured.
- The light-theme tokens are derived from the single light-mode page in the design PDF.
- The affected-team approvals recorded for `DEC-EDGE-UI-01` are incomplete:
  - Shared Edge (@curlyliii) did not approve; their review was dismissed.
  - The Frontend review (@Pakibabes) was requested and not given.
  - No QA reviewer was confirmed.

## Remaining Work

- **Phase 2 follow-ups deferred by agreement on PR #2:**
  - `capturePair(sessionId, replacePairId?)` with an explicit session id.
  - Move the mock-only `pressButton` out of the services entry point.
  - An end-to-end test of the simulated physical button.
  - Sanitize the storage label for file names.
  - Selector-based store reads, tuned with a Raspberry Pi benchmark.
  - Remove the dark flash before the light theme applies at startup.
- **CI automation** for `kiosk-ui`, deferred by the owner.
- **Phase 2 visual refinement.**
- **Local Python edge service integration:** HTTP client, SQLite WAL outbox wiring (`GV-EDGE-01`), and physical Raspberry Pi touchscreen and runtime benchmarking (`QA-EDGE-01`).

## Related Architecture Documents

- [`../plans/001-edge-ui-01-kiosk-ui-first-plan.md`](../plans/001-edge-ui-01-kiosk-ui-first-plan.md)
- [`../architecture/README.md`](../architecture/README.md)
- [`../../shared/decisions/README.md`](../../shared/decisions/README.md)

## Review Evidence

- **Codex technical reviews:** these are AI reviews, not human approval.
  - [Round 1 at `36daa39`](https://github.com/PhilRice-Group-N/edge-client/pull/2#pullrequestreview-6208007145): changes required, 10 findings.
  - [Re-review at `9d7489f`](https://github.com/PhilRice-Group-N/edge-client/pull/2#pullrequestreview-6208176557): one regression.
  - [LGTM at `84a4cbe`](https://github.com/PhilRice-Group-N/edge-client/pull/2#pullrequestreview-6208278112).
  - [Final focused review at `b530996`](https://github.com/PhilRice-Group-N/edge-client/pull/2#pullrequestreview-6210085026): LGTM.
- **Human reviews, @everything73211:**
  - [Changes requested at `84a4cbe`](https://github.com/PhilRice-Group-N/edge-client/pull/2#pullrequestreview-6209771559): two findings.
  - [Changes requested at `a0e21e8`](https://github.com/PhilRice-Group-N/edge-client/pull/2#pullrequestreview-6209932700): items 1–4 blocking.
  - [**Approved at `b530996`**](https://github.com/PhilRice-Group-N/edge-client/pull/2#pullrequestreview-6210103239).
- **Human review, @curlyliii:** [changes requested at `9d7489f`](https://github.com/PhilRice-Group-N/edge-client/pull/2#pullrequestreview-6208209412). The capture busy-state defect it reported was fixed in `84a4cbe`. @everything73211 dismissed this review on 2026-12-06 before the merge; @curlyliii did not approve PR #2. All review threads were resolved at merge.
