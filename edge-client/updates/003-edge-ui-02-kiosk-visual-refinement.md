# Development Update — Kiosk UI Phase 2 Visual Refinement (`EDGE-UI-02`)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-07 |
| **Source Repository** | `edge-client` (`PhilRice-Group-N/edge-client`) |
| **Contributor** | AGY (implementation, Gemini 4 Carbon Medium); Claude (planning and coordination); Codex (independent review); authorized by the Project Owner |
| **GitHub Issue / PR** | [PhilRice-Group-N/edge-client#3](https://github.com/PhilRice-Group-N/edge-client/issues/3), [PR #22](https://github.com/PhilRice-Group-N/edge-client/pull/22) (merged 2026-12-07 08:53 UTC by @everything73211) |
| **Branch** | `jones21312321313213/Issue-3` → `main` |
| **Source Commit SHA(s)** | `8a03527`, `525b2c3`, `8134db6`, `57cbf95`, `ba2e58d`, `a1a68d4`, `d8d462f` |
| **Final Head SHA** | `d8d462fa5fcc9175e9d65bb457bdb151dd7a9d65` |
| **Merge SHA** | `52ee45419c3b3e5e271beff297532a401b89bb30` |
| **Post-merge Verification** | Passed on a clean `git archive` of merge `52ee454` (Node v24.20.0, `npm ci`): typecheck, lint and Prettier on the source paths passed; `npm test` reported **99 passed** in 5 files; `npm run build` passed (CSS 24.99 kB / 5.86 kB gzip, `dist/theme-boot.js` 252 B); `npm run size` reported **112.36 KB** initial JS gzip in 1 file (24 chunks); `npm run e2e` reported **105 passed** and 66 skipped (the opt-in screenshot tests). The merge tree is identical to the approved head `d8d462f` (tree `2762390`) |
| **Related Blueprint Objective** | `DO-3.4` / `EDGE-OBJ-01`, `FE-OBJ-06` |
| **Related GV Task** | `GV-EDGE-01` (`EDGE-UI-02`, static operator UI Phase 2) |
| **Status** | `Independently verified` (Software Fixtures) |

---

## Summary of Changes

The work applied the owner-approved Phase 2 visual refinement to `edge-client/kiosk-ui/`, following [plan 003](../plans/003-edge-ui-02-kiosk-visual-refinement.md); its *Planned vs. Delivered* section records how the delivered changes differ from the plan. It covers:

- semantic emerald and forest-green tokens for the light and dark themes, measured at WCAG AA;
- token-driven shared primitives;
- a minimum text size of 13 px;
- removal of the dark flash that appeared at startup when the light theme was stored.

No screens, workflows, service contracts or dependencies changed.

This resolves the startup theme flash that [development update 001](001-edge-ui-01-kiosk-ui-phase-1.md) listed under Remaining Work ("Remove the dark flash before the light theme applies at startup"), and the Phase 2 visual refinement listed there. Update 001 is left unchanged as the historical record. The other Phase 1 follow-ups listed there are not part of this work; they belong to EDGE-M1-06 (#9).

## Technical Implementation Changes

- **Startup theme (`8a03527` test first, then `525b2c3`):** `kiosk-ui/public/theme-boot.js` is loaded in `<head>` before the app module. `src/services/mock/settings.ts` gained a one-line comment that links the shared `gv.theme` key to that script.
- **Tokens (`8134db6`):** `src/styles/tokens.css` and `src/styles/app.css` gained the new semantic tokens and their `@theme` mappings, the global 3 px `--focus-ring` outline, `--text-xs: 13px` and the per-theme `color-scheme`.
- **Contrast suite (`57cbf95`):** `src/styles/contrast.ts` and `contrast.test.ts`, which gate 29 pairs per theme (62 tests).
- **Primitives and screens (`ba2e58d`):**
  - Primitives: `Button`, `Field`, `Select`, `Switch`, `Badge`, `Banner`, `StatCard`, `Dialog` and `Stepper`, plus `DemoBadge` and `Logo`.
  - Hard-coded colors replaced with tokens in `Splash` and `Claim`.
  - The capture captions in `Capture` raised from 10 px to 13 px.
- **Focus test (`a1a68d4`):** `e2e/focus.spec.ts`.
- **Screenshots (`d8d462f`):** the 66 committed screenshots in `kiosk-ui/screenshots/` were regenerated.

## Visual Evidence

- **Before:** `kiosk-ui/screenshots/*.png` at [`4988bb0`](https://github.com/PhilRice-Group-N/edge-client/tree/4988bb0fc428212738e408f7aa774eff2b9af7ab/kiosk-ui/screenshots).
- **After:** the same paths at [`d8d462f`](https://github.com/PhilRice-Group-N/edge-client/tree/d8d462fa5fcc9175e9d65bb457bdb151dd7a9d65/kiosk-ui/screenshots). Both sets cover 33 scenes × light and dark at 1024 × 600 with synthetic fixtures.
- **Side by side:** [PR #22, Screenshots section](https://github.com/PhilRice-Group-N/edge-client/pull/22).

## Contrast Measurements (WCAG 2.x)

The full 62-row table for both themes is in PR #22 and is reproducible with `CONTRAST_TABLE=1 npx vitest run src/styles/contrast.test.ts`. **58 of 58 gated pairs pass.**

The eight Phase 1 failures, before and after:

| Theme | Pair | Before | After |
|---|---|---:|---:|
| light | input boundary (`--border` → `--border-strong`) on surface | 1.40:1 | 4.29:1 |
| light | warning text on surface | 3.72:1 | 6.33:1 |
| light | danger text on bg | 4.36:1 | 5.81:1 |
| light | primary-fg on primary-hover | 4.47:1 | 10.27:1 |
| light | accent text on bg | 4.47:1 | 4.84:1 |
| dark | input boundary on surface | 1.51:1 | 4.37:1 |
| dark | primary-fg on primary-hover | 4.47:1 | 10.62:1 |
| dark | primary fill on bg | 2.21:1 | 9.61:1 |

The lowest gated ratios after the change are `--border-strong` on `--surface-2` (3.65:1 in light, 3.77:1 in dark) against a 3:1 requirement, and accent text on the light bg (4.84:1) against 4.5:1. The decorative `--border` (1.40:1 / 1.49:1) and the disabled pairs are reported as exempt.

## Testing Results

These are local workstation runs (Node v24.20.0, Ubuntu). `edge-client` has no CI, so none of them are GitHub CI results. They were measured at head `d8d462f`, recorded by AGY and rerun independently by Codex.

| Check | Result |
|---|---|
| typecheck | pass |
| lint | pass |
| Prettier on the source paths | pass |
| Vitest | **99 passed** in 5 files (37 existing + 62 contrast) |
| Playwright `npm run e2e` | **105 passed**: 33 workflow tests, 66 ui-rules audits, 4 theme-boot tests, 2 focus tests. The 66 opt-in screenshot tests were skipped in this run |
| `SCREENSHOTS=1` screenshot run | **66 passed** |
| Theme-boot spec at `8a03527`, before the fix | cases (a) stored light and (d) toggle-then-reload **failed**, as intended; (b) and (c) passed |
| Theme-boot spec at `525b2c3` and later | all 4 passed |

**Performance (workstation):**

| Metric | Before (`4988bb0`) | After (`d8d462f`) |
|---|---:|---:|
| Initial JS gzip (`npm run size`) | 112.31 KB | **112.36 KB** (target ≤ 130 KB) |
| JS chunks | 24 | 24 |
| CSS raw / gzip | 21.99 / 5.23 kB | 24.99 / 5.86 kB |
| `theme-boot.js` | none | 252 B |

`package.json` and `package-lock.json` are unchanged. No Raspberry Pi measurement was made.

**Post-merge:** Passed on a clean `git archive` of merge `52ee454` (Node v24.20.0, `npm ci`): typecheck, lint and Prettier on the source paths passed; `npm test` reported **99 passed** in 5 files; `npm run build` passed (CSS 24.99 kB / 5.86 kB gzip, `dist/theme-boot.js` 252 B); `npm run size` reported **112.36 KB** initial JS gzip in 1 file (24 chunks); `npm run e2e` reported **105 passed** and 66 skipped (the opt-in screenshot tests). The merge tree is identical to the approved head `d8d462f` (tree `2762390`).

## Integration Impact

None. `EdgeServices`, the `/local` v0.1.0 contract and the `edge/` service are unchanged. The theme stays browser-local. EDGE-M1-06 (#9) may touch `Capture.tsx` and `Claim.tsx`; this PR changed one class in each.

## Known Issues and Limitations

- These are Software Fixtures only: no physical touchscreen, Raspberry Pi rendering or performance was measured.
- There is no automated test for blocked `localStorage`. The owner deferred it; a Codex browser probe showed a dark first paint and no error.
- `vite build` prints the expected notice that `<script src="./theme-boot.js">` cannot be bundled without `type="module"`. This is intended: the file is copied verbatim from `public/` and runs before the first paint.
- The theme key `gv.theme` is now written in two places, `theme-boot.js` and `settings.ts`. A comment links them.
- The Settings "Edge Mode" label stays muted, and Save Configuration stays below the fold in its scroll card. The owner kept both unchanged.
- The affected-team approvals for `DEC-EDGE-UI-01` are still incomplete (see update 001).

## Remaining Work

- The Phase 1 functional follow-ups belong to EDGE-M1-06 (#9).
- The CI and screenshot-storage decisions remain with the owner.
- A Raspberry Pi touchscreen walkthrough is part of `QA-EDGE-01`.

## Review Evidence

- **Owner implementation authorization:** [Issue #3 comment](https://github.com/PhilRice-Group-N/edge-client/issues/3#issuecomment-7475584385). It includes the Option A choice for the dark primary.
- **Codex independent review at `d8d462f`:** [LGTM](https://github.com/PhilRice-Group-N/edge-client/pull/22#issuecomment-7476218625), with 0 blocking findings and 0 required corrections. This is an AI review, not human approval.
- **Owner screenshot approval:** [PR #22 comment](https://github.com/PhilRice-Group-N/edge-client/pull/22#issuecomment-7476567659).
- **PR author's technical review comment at `d8d462f`:** [no blocking findings](https://github.com/PhilRice-Group-N/edge-client/pull/22#pullrequestreview-6218126219). GitHub does not let the author approve their own PR, so this is a comment, not an approval.
- **Human peer review:** [**Approved** by @everything73211 at `d8d462f`](https://github.com/PhilRice-Group-N/edge-client/pull/22#pullrequestreview-6218144862). The reviewer found no blocking issues and reran Vitest (99 passed), typecheck and lint. @everything73211 also merged the PR as a non-author.
