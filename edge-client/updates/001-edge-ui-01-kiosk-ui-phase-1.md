# Development Update — Electron-Free Touchscreen Kiosk UI (Phase 1, `EDGE-UI-01`)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-06 |
| **Source Repository** | `edge-client` (`PhilRice-Group-N/edge-client`) |
| **Contributor** | AGY (Implementation Agent), planned by Claude and authorized by the Project Owner |
| **GitHub Issue / PR** | [PhilRice-Group-N/edge-client#1](https://github.com/PhilRice-Group-N/edge-client/issues/1), [PR #2](https://github.com/PhilRice-Group-N/edge-client/pull/2) (draft) |
| **Branch** | `feat/1-kiosk-ui` |
| **Source Commit SHA(s)** | Initial Phase 1 range (`e52c522`..`36daa39`): `e52c522`, `a1cdf22`, `027b3cb`, `a018c64`, `d9a6ff3`, `3ad5908`, `36daa39`<br>Codex round-1 & round-2 corrections (`5bc370c`..`84a4cbe`, head `84a4cbe7dd27151ee1ae8bd0bbeb3fee5390d079`): `5bc370c`, `fdedf18`, `9f517f3`, `3e5f9ff`, `66467c0`, `c3ea2c4`, `674c1ce`, `328f5f4`, `9d7489f`, `84a4cbe` |
| **Related Blueprint Objective** | `GO-03` / `DO-3.4` / `EDGE-OBJ-01`, `FE-OBJ-06` (per `ADR-1` Amendment A1 and `DEC-EDGE-UI-01`) |
| **Related GV Task** | `GV-EDGE-01` (`EDGE-UI-01`, Electron-free static operator UI Phase 1) |
| **Status** | `Self-validated` |

---

## Summary of Changes

Implemented the Phase 1 Electron-free touchscreen kiosk UI in `edge-client/kiosk-ui/` for the 1024 × 600 operator display against typed mock services and synthetic fixtures (`?scenario=` one-shot failure flags), following implementation plan [`001-edge-ui-01-kiosk-ui-first-plan.md`](../plans/001-edge-ui-01-kiosk-ui-first-plan.md) and Project Owner start authorization on [Issue #1](https://github.com/PhilRice-Group-N/edge-client/issues/1#issuecomment-7440763700). Applied round-1 technical review corrections ([PR #2 review](https://github.com/PhilRice-Group-N/edge-client/pull/2#pullrequestreview-6208007145)) covering session-bound captures, explicit session discard cleanup, offline/busy claim handling, active registration device ID propagation in settings, in-place sample recapture and persistent demo badge in the inspection dialog, reduced-motion enforcement, native switch replacement, and shared UUID validation.

## Technical Implementation Changes

- **Application scaffold & tokens (`e52c522`, `c3ea2c4`):** Vite 7.3, React 19.3, strict TypeScript 5.9, Tailwind CSS 4.3, locally bundled Poppins (`@fontsource/poppins`), and dark/light CSS variable tokens (`src/styles/tokens.css`, `src/styles/app.css`) with `@media (prefers-reduced-motion: reduce)` zeroing all transition and animation durations (including inline progress styles and utility classes).
- **Typed service boundary, synthetic mocks & Zustand store (`a1cdf22`, `5bc370c`, `fdedf18`, `9f517f3`, `3e5f9ff`, `66467c0`, `328f5f4`):**
  - `src/services/types.ts` (`EdgeServices`) defines typed contracts for `device`, `capture` (`capturePair(replacePairId?: string)`), `sessions` (`create`, `deletePair`, `discard`), `submission`, `training`, and `settings`.
  - `src/services/mock/*` implements deterministic synthetic RGB/NIR SVG fixtures and `?scenario=` one-shot failures (`regions-loading-slow`, `register-offline` across both `register` and `claim`, `claim-not-found`, `capture-timeout`, `capture-qc-fail`, `submit-fail`, `save-fail`, `training-fail`).
  - Pending captures bind to their originating session before awaiting capture delay; `abandonSession()` removes discarded sessions from `sessionStore` while `discardSession()` resets UI state after submission so queued pairs stay counted; `settings.getConfig()` reads the registered device ID via `readRegistration()`.
  - `UUID_RE` and `isUuid` live in `src/lib.ts`; screens and UI components have zero imports from `services/mock/*`.
- **Operator screens & accessible primitives (`027b3cb`, `66467c0`, `674c1ce`):**
  - Hash-routed screens (`@tanstack/react-router`) for splash, region registration, existing-device claim (disabling Back and input while claiming), device ready, mode home, settings (with native `role="switch"` theme toggle and write-only secret handling), operator/session setup, paired RGB/850 nm NIR capture (disabling Back while capturing), full-screen inspection dialog (with in-place `Recapture`, error banner, busy lock, and header `DemoBadge`), submission progress/retry/done, and training capture.
  - Chalkiness research screening terminology enforced throughout (no official PNS grading claims, no Roboflow fields, no on-device inference result claims).
- **Automated unit, flow, UI-rule & screenshot suites (`a018c64`, `d9a6ff3`, `3ad5908`, `36daa39`, `9d7489f`):** Vitest + React Testing Library unit/component suites, Playwright touchscreen e2e workflows and 33-scene dark/light UI-rules audit at 1024 × 600, 66 reference screenshots in `kiosk-ui/screenshots/`, bundle size budget check (`scripts/size.mjs`), and local run documentation (`kiosk-ui/README.md`).

## Integration Impact

- **Affected Repositories:** `edge-client` only. `web-dashboard` remains separate per `ADR-1` Amendment A1.
- **Contract / Interface Changes:** Local frontend service boundary `EdgeServices` (`kiosk-ui/src/services/types.ts`) established for Phase 1 mock execution, including `capture.capturePair(replacePairId?: string)` and `sessions.discard(sessionId: string)`. No `api-server` or `ai-model` contract changes in Phase 1.
- **Required Action by Other Developers:** Frontend, Shared Edge, and QA reviews remain pending on `PhilRice-Group-N/edge-client#2`. Later integration will replace `src/services/mock/` with an HTTP client targeting the local Python edge daemon (`GV-EDGE-01`).

## Testing Results

- **Commands / Suites Run (at `edge-client@84a4cbe7dd27151ee1ae8bd0bbeb3fee5390d079`):**
  - `npm run typecheck` (`tsc --noEmit`)
  - `npm run lint` (`eslint .`)
  - `npm test` (`vitest run`)
  - `npm run build` (`tsc --noEmit && vite build`)
  - `npm run e2e` (`playwright test` against production preview on port `4180` at `1024 × 600` with touch enabled)
  - `npm run size` (`node scripts/size.mjs`)
- **Observed Outcome:**
  - `typecheck`: passed (0 errors).
  - `lint`: passed (0 errors, 0 warnings).
  - `test`: **4 test files passed, 30 tests passed** (`mocks.test.ts`: 13, `scenario.test.ts`: 3, `kiosk.test.ts`: 9, `components.test.tsx`: 5).
  - `build`: passed (`1997` modules transformed; production bundle emitted to `dist/`).
  - `e2e`: **88 passed, 0 failed, 66 skipped** (opt-in `SCREENSHOTS=1` screenshot generation tests) — comprising **22 workflow/failure/accessibility/regression tests** and **66 UI-rule audit tests** (**33 scenes × 2 themes**, verifying `>= 56 px` touch targets, `1024 × 600` viewport fit without unmarked scroll overflow, zero off-origin requests, and absence of forbidden claim phrases).
  - `size`: **112.09 KB gzipped** initial entry JS across 1 entry file (`24` JS chunks total), within the `<= 130 KB` gzipped target.
- **Evidence Class:** `Software Fixtures` (synthetic data and mock services on an Ubuntu Linux workstation; no physical Raspberry Pi hardware, camera, illumination, or live backend was executed).

## Known Issues

- All device, camera, illumination, local storage, and sync operations are synthetic mocks (`src/services/mock/`); no physical touchscreen or Raspberry Pi runtime performance was measured in Phase 1.
- Light theme tokens outside the single light-mode reference page in the design PDF are derived from the PDF style guide tokens.
- Independent re-verification of the `84a4cbe` correction head by Codex and human peer/team approvals (Frontend, Shared Edge, QA) are still pending; status is `Self-validated`.

## Remaining Work

- Independent review of the round-1 corrections on [PR #2](https://github.com/PhilRice-Group-N/edge-client/pull/2) and human team reviews (Frontend, Shared Edge, QA).
- Phase 2 visual refinement (separately scoped from Phase 1).
- Local Python edge service HTTP client integration, SQLite WAL outbox wiring (`GV-EDGE-01`), and physical Raspberry Pi touchscreen/runtime benchmarking (`QA-EDGE-01`).

## Related Architecture Documents

- [`../plans/001-edge-ui-01-kiosk-ui-first-plan.md`](../plans/001-edge-ui-01-kiosk-ui-first-plan.md)
- [`../architecture/README.md`](../architecture/README.md)
- [`../../shared/decisions/README.md`](../../shared/decisions/README.md)
