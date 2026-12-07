# Implementation Plan — Kiosk UI Phase 2 Visual Refinement (`EDGE-UI-02`)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-07 |
| **Author** | Claude (Planner), authorized by the Project Owner; implemented by AGY (Gemini 4 Carbon, Medium) |
| **Source Repository** | `edge-client` |
| **Related GitHub Issue** | [PhilRice-Group-N/edge-client#3](https://github.com/PhilRice-Group-N/edge-client/issues/3) (`EDGE-UI-02`); implementation [PR #22](https://github.com/PhilRice-Group-N/edge-client/pull/22) |
| **Project Blueprint Objective** | `DO-3.4` / `EDGE-OBJ-01`, `FE-OBJ-06` (`project-blueprint@6c53229`) |
| **Related GV Task ID** | `GV-EDGE-01` (static operator UI) |
| **Status** | Completed. This plan records the design as implemented, approved at `d8d462f` and merged as `52ee45419c3b3e5e271beff297532a401b89bb30`; see [development update 003](../updates/003-edge-ui-02-kiosk-visual-refinement.md) |

---

## Problem Statement

Phase 1 ([plan 001](001-edge-ui-01-kiosk-ui-first-plan.md)) delivered the operator workflow with the PDF's green tokens and deferred the visual pass. The Phase 1 tokens failed WCAG AA in eight measured places. In light, input boundaries measured 1.40:1, warning text 3.72:1, error text on the page background 4.36:1, primary-hover text 4.47:1 and accent text on the page background 4.47:1. In dark, input boundaries measured 1.51:1, primary-hover text 4.47:1 and the primary fill against the background 2.21:1.

There were also two further problems:

- **Startup flash.** The light theme flashed dark at startup ([update 001](../updates/001-edge-ui-01-kiosk-ui-phase-1.md), Remaining Work). `index.html` hard-coded `class="dark"`, and the stored theme was applied only after the app's async boot.
- **Hard-coded colors.** Several color literals sat outside the tokens.

## Baselines

| Repository | SHA |
|---|---|
| `edge-client` | `4988bb0fc428212738e408f7aa774eff2b9af7ab` (`kiosk-ui/` identical to the PR #2 merge `a47d3ac`) |
| `documentation-and-architecture` | `b121bb9489b2c21928c0992f9683ae946aae2dbc` |
| `project-blueprint` | `6c5322970307e7b88d1fb1df65f99524f632caa7` |

## Requirements Applied

Sources: `documentation-and-architecture@b121bb9` (plans 001 and 002, update 001) and `project-blueprint@6c53229` (`docs/adr/index.md` ADR-1 and A1; `docs/frontend/index.md` FE-OBJ-06 and the Accessibility & UI State Matrix; `docs/project/objectives.md` DO-3.4; `docs/edge/index.md` EDGE-OBJ-01).


- **Issue #3 scope and acceptance criteria:**
  - Emerald and forest-green token refinement.
  - WCAG AA in both themes: 4.5:1 for text and 3:1 for controls and meaningful graphics.
  - Refined cards, buttons and fields, plus typography and spacing.
  - No theme flash at startup.
  - No new runtime dependency.
  - Initial JS reported against the 130 KB gzipped target.
- **Plan 001, Approved Decisions 3, 4 and 6:** the stack is unchanged, and every visual value stays in CSS variables.
- **Plan 002 `/local` contract:** `settings.getTheme/setTheme` stay browser-local (`localStorage['gv.theme']`), with no endpoint.
- **`ADR-1` and Amendment A1:** no Electron or Tauri, and design-token naming stays aligned with `web-dashboard`, which already uses `--info` and a light primary fill with dark text in its dark theme.
- **Frontend guide, Accessibility & UI State Matrix:** visible `:focus-visible`, and color is never the only signal.
- **AA level for the kiosk:** blueprint `G-08` records that the dashboard's AA level is pending a human decision. Issue #3 requires AA for the kiosk explicitly, so no new gate was created.

## Design Decisions (owner-approved, [Issue #3](https://github.com/PhilRice-Group-N/edge-client/issues/3#issuecomment-7475584385))

1. **Semantic tokens** in `kiosk-ui/src/styles/tokens.css`. The existing names are kept, and new names are added for:
   - stronger control borders: `--border-strong`;
   - the focus ring: `--focus-ring`;
   - tinted status backgrounds: `--accent-subtle`, `--accent-subtle-fg`, `--success-subtle`, `--warning-subtle`, `--danger-subtle`, and `--info` with `--info-subtle`;
   - disabled controls: `--disabled-bg`, `--disabled-fg`;
   - the onboarding gradient: `--on-gradient`, `--progress-track`, `--progress-fill`;
   - the dialog scrim and shadows: `--overlay`, `--shadow-2`;
   - `color-scheme` set per theme.

   `--border` remains decorative only. Every boundary that identifies a control uses `--border-strong`.
2. **Light theme:** forest primary `#1b5e3b` with white text, and emerald `#047857` for accents and focus.
3. **Dark theme (Option A, chosen by the owner):** emerald primary `#34d399` with dark text `#04261a`, giving 8.42:1 for the text and 9.61:1 against the background. Accents use `#34d399` and the focus ring uses `#6ee7b7`.
4. **Typography:** Poppins is unchanged.
   - `--text-xs` raises the smallest text from 12 px to 13 px, and the 10 px capture captions are now 13 px with no wrapping.
   - Field labels use `--fg`.
   - Metrics use `tabular-nums`.
   - Spacing, radii and the 56 px touch minimum are unchanged.
5. **Primitives:** `Button`, `Field`, `Select`, `Switch`, `Badge`, `Banner`, `StatCard`, `Dialog`, `Stepper`, `DemoBadge` and `Logo` take the new tokens.
   - Disabled controls use explicit disabled tokens instead of `opacity-50`.
   - The focus ring is a global 3 px `--focus-ring` outline.
   - No component props or APIs changed.
6. **Startup theme:** a classic external script, `kiosk-ui/public/theme-boot.js` (252 B), is loaded in `<head>` before the app module.
   - It removes `dark` only when `localStorage['gv.theme'] === 'light'`, the same rule as `getTheme()`.
   - A missing value, an invalid value or a storage exception keeps dark.
   - There is no inline script, so a future `script-src 'self'` policy still works.
   - The edge service's `StaticFiles` fallback serves the file from `kiosk-ui/dist/`.
   - `main.tsx`, the store and `EdgeServices` are unchanged.
7. **Color literals moved into tokens** in `Splash`, `Claim`, `Logo` and `Dialog`.
8. **Automated contrast test:** `src/styles/contrast.ts` and `contrast.test.ts` parse the real `tokens.css` for both themes and gate 29 pairs per theme. Disabled and decorative pairs are reported as exempt. The test is not part of the production bundle.

## Final Semantic Tokens (as merged, `kiosk-ui/src/styles/tokens.css`)

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#f3f1e7` | `#0b1611` | app background |
| `--surface` | `#ffffff` | `#12211a` | cards, inputs, dialogs |
| `--surface-2` | `#e7efe5` | `#1a2e23` | secondary button, rows, Switch track when off |
| `--border` | `#d5dccf` | `#29402f` | decorative separators only |
| `--border-strong` | `#6b7f70` | `#6a8a74` | input, Select, Switch, secondary button and inactive Stepper boundaries |
| `--fg` / `--fg-muted` | `#0e1a13` / `#4d5f53` | `#f1f0e6` / `#a8b9ad` | text hierarchy |
| `--primary` / `--primary-hover` / `--primary-fg` | `#1b5e3b` / `#134a2d` / `#ffffff` | **`#34d399` / `#6ee7b7` / `#04261a`** | primary action (dark is Option A) |
| `--accent` / `--focus-ring` | `#047857` / `#047857` | `#34d399` / `#6ee7b7` | icons, active steps, focus outline |
| `--accent-subtle` / `--accent-subtle-fg` | `#e3f4ec` / `#065f46` | `#123526` / `#6ee7b7` | accent badge |
| `--success` / `--success-subtle` | `#15703d` / `#e6f4ea` | `#4ade80` / `#12301d` | success |
| `--warning` / `--warning-subtle` | `#8a5300` / `#fbf1dc` | `#f0b54a` / `#33270d` | warning, demo badge |
| `--danger` / `--danger-subtle` | `#b42318` / `#fdecea` | `#ff8f80` / `#3a1714` | errors |
| `--info` / `--info-subtle` | `#1f5e78` / `#e5f1f6` | `#7cc6dd` / `#10293a` | info banner |
| `--disabled-bg` / `--disabled-fg` | `#e4e8e1` / `#69756c` | `#1a2a21` / `#7f9184` | disabled controls |
| `--on-gradient`, `--progress-track`, `--progress-fill` | `#f3f1e7`, `rgb(0 0 0 / 0.3)`, `#a5d66b` | same | onboarding gradient, splash bar |
| `--overlay` | `rgb(4 12 8 / 0.6)` | `rgb(0 0 0 / 0.7)` | dialog scrim |
| `--shadow-1` / `--shadow-2` | `0 1px 2px rgb(0 0 0/.12)` / `0 8px 24px rgb(0 0 0/.18)` | `…/.4` / `…/.5` | cards / dialogs and popovers (box-shadow only) |

`--lime`, `--gradient-onboarding`, spacing, radii, `--touch-min` and durations are unchanged.

## Planned vs. Delivered

The plan was approved on [Issue #3](https://github.com/PhilRice-Group-N/edge-client/issues/3#issuecomment-7475584385) at baseline `4988bb0`. It was delivered in [PR #22](https://github.com/PhilRice-Group-N/edge-client/pull/22), head `d8d462f`, merge `52ee454`.

| Planned | Delivered |
|---|---|
| Token values and new token names | As planned; values identical (Codex verified) |
| `Card.tsx` shadow update | Not edited: `shadow-[var(--shadow-1)]` already resolves per theme |
| `Banner` `info` variant using `--info` | The existing `info` variant was restyled to `--info`/`--info-subtle`; the API is unchanged |
| `Switch` track and thumb tokens | As planned, plus `border-primary` on the track when on |
| Disabled tokens replacing `opacity-50` | As planned; ghost buttons stay transparent when disabled |
| Theme-boot spec cases (a)–(d), written before the fix | As planned: (a) and (d) failed at `8a03527` and pass from `525b2c3` |
| Blocked-`localStorage` handling | Implemented in `theme-boot.js` (`try/catch`). No automated test: the owner deferred Codex's non-blocking finding |
| Formatting | `Dialog.tsx` props signature reflowed by Prettier only |
| Bundle | `theme-boot.js` is copied verbatim from `public/`. Vite prints the expected notice that a non-module `<script>` is not bundled |

## Explicit Exclusions

- No new screens, workflows or behavior.
- No changes to `services/`, `store/`, `router`, `main.tsx` or the `edge/` Python service, and no `/local` contract change.
- No animation, `backdrop-filter`, blur or glassmorphism.
- No new dependencies.
- The Phase 1 functional follow-ups (backlog items 5–7, 9 and 10) stay with EDGE-M1-06 (#9).
- The CI and screenshot-storage decisions stay deferred to the owner.

## Testing Approach

- **Existing suites unchanged:** Vitest (37) and Playwright (99, including the 56 px, overflow, same-origin and forbidden-terms audits).
- **New tests:**
  - `e2e/theme-boot.spec.ts` holds all `/assets/*.js` and asserts the theme before the app's JavaScript runs.
  - `e2e/focus.spec.ts` checks the focus ring in both themes.
  - The Vitest contrast suite.
- **Screenshots:** the before and after sets come from the same 33 scenes × 2 themes at 1024 × 600, generated with `SCREENSHOTS=1`.
- **Evidence class:** Software Fixtures, from local workstation runs.

## Deferred

- An automated test for blocked `localStorage`. This was Codex's non-blocking finding; the owner deferred it, and the behavior was verified with a browser probe.
- The grey "Edge Mode" label in Settings and the Save Configuration layout below the fold. The owner kept both unchanged.
