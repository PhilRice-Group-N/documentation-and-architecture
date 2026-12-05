# Implementation Plan — Electron-Free Touchscreen Kiosk UI (UI-First, Phase 1)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-05 |
| **Author** | Claude (Planner), approved by the Project Owner |
| **Source Repository** | `edge-client` |
| **Related GitHub Issue** | [PhilRice-Group-N/edge-client#1](https://github.com/PhilRice-Group-N/edge-client/issues/1) (EDGE-UI-01) |
| **Project Blueprint Objective** | `GO-03` / `DO-3.4` / `EDGE-OBJ-01`, `FE-OBJ-06` (as amended) |
| **Related GV Task ID** | `GV-EDGE-01` (Electron-free static operator UI part only) |
| **Architecture Decision** | `ADR-1` Amendment A1 and `DEC-EDGE-UI-01` (`project-blueprint`) |
| **Status** | Ready for Review: Project Owner approved; affected-team review pending |

---

## Problem Statement

`edge-client` needs a touchscreen operator UI for the 1024 × 600 Raspberry Pi display. The predecessor UI is an Electron application, which `ADR-1` prohibits. The baseline also assumed that `web-dashboard` would supply the kiosk bundle, but the operator workflow (device onboarding, paired capture, submission and training data capture) does not exist there. Phase 1 delivers a complete, interactive UI against typed mock services, so the workflow can be reviewed before any hardware or backend integration.

## Predecessor Assessment (read-only: `PhilRice-CITU-Group-N/edge-client`, last commit `6b51710`)

| Area | Predecessor stack |
|---|---|
| Shell | Electron 39, electron-vite 5, electron-builder 26 (arm64 `.deb`), electron-updater |
| Renderer | React 19.2, TypeScript 5.9, Vite 7.2, Tailwind CSS 4.2 (plus an unused v3 config), shadcn 4, `radix-ui`, tw-animate-css, framer-motion, lucide-react, qrcode.react, Poppins and Inter |
| State and data | TanStack Router (code-based, hash history, 7 routes) and TanStack Query polling the cloud API |
| Hardware boundary | 13 IPC channels. Capture runs a bash script per shot; GPIO polls `pinctrl` with a blocking `execSync`; a Python sidecar |
| Tests | Vitest 4, jsdom, React Testing Library (8 test files); no end-to-end tests |

**Strengths:** a clear screen flow (reflected in the Figma PDF), hash routing that works from any static server, hooks split by concern, locally bundled Poppins, a capture lock and component tests.

**Limitations:**
- **Weight.** Electron ships its own Chromium and Node runtime alongside the app. Its memory and startup cost on a Raspberry Pi 3 has not been measured; Electron is excluded by ADR-1 regardless of that result.
- **Secret exposure.** The preload bridge passes the device secret and the dataset-service API key to the renderer.
- **Over-broad IPC.** The file-delete and open-URL channels accept any argument.
- **Config in version control.** An environment file with device configuration is tracked in git.
- **Data loss on upload.** The renderer uploads directly to the cloud and deletes captures when the upload succeeds, with no local outbox (conflicts with `EDGE-OBJ-03`).
- **Theme mismatch.** The default theme is orange and does not match the green PDF.
- **Scope.** The UI is framed around official grading.

| Retain | Replace | Defer |
|---|---|---|
| Screen flow; React 19, strict TypeScript, Vite 7, Tailwind CSS 4; TanStack Router with hash history; Vitest and React Testing Library; Lucide; Poppins via fontsource | Electron, IPC and preload → typed service interfaces with mock implementations; framer-motion and tw-animate → CSS transitions; shadcn CLI → a few hand-written primitives; orange tokens → green PDF tokens | TanStack Query (until the real edge-service client exists); QR library; MQTT; updater; Inter |

## Approved Decisions

1. Keep an independent kiosk UI source tree in `edge-client/kiosk-ui/` under `ADR-1` Amendment A1. `web-dashboard` remains the separate research and administration dashboard, and the two trees must not duplicate screens.
2. Keep system Chromium `--kiosk` as the baseline runtime. No Electron.
3. Stack: React 19.3, TypeScript 5.9 strict, Vite 7.3, Tailwind CSS 4.3, TanStack Router 1.170 (hash history), Zustand 5, `radix-ui` (Select and Dialog only), Lucide, locally bundled Poppins, Vitest + React Testing Library, and Playwright (Chromium). Versions follow `web-dashboard`.
4. Ports: dev `5180` and preview `4180`, both with `strictPort: true`. Ports `3000`, `5173`, `4170`, `4173`, `4189`, `8000`, `5432`, `55432` and `6543` are already used or reserved elsewhere in the project.
5. Apply the terminology corrections in the issue so the UI matches the chalkiness research scope: no claims of official PNS grades or unsupported scientific results (legitimate references and disclaimers stay), paired RGB-NIR samples, "queued for sync" rather than results, and no on-device inference claims.
6. Use the PDF's green design and layouts with every color, gradient, type and spacing value held in CSS variables. The visual redesign is a separate Phase 2.

## Proposed Implementation

The full screen inventory, required states, acceptance checklist and exclusions are in [edge-client#1](https://github.com/PhilRice-Group-N/edge-client/issues/1).

```text
kiosk-ui/
  src/
    services/types.ts   EdgeServices interface (device, capture, sessions, submission, training, settings)
    services/mock/      the only Phase 1 implementation; synthetic data; ?scenario= failure flags
    store/kiosk.ts      Zustand: device, theme, active session, batches
    styles/tokens.css   all design tokens (dark and light)
    components/         UI primitives and layout
    screens/            splash, setup, home, settings, session, training
  e2e/                  Playwright flows at 1024 × 600 with touch
```

Screens call only the `EdgeServices` interface. A later phase replaces the mock with an HTTP client for the local Python edge service, which uses same-origin relative paths and keeps secrets out of the browser. No screen changes should be needed.

**Sequence:**
1. Scaffold and tokens.
2. Services, mocks and store.
3. Onboarding.
4. Home and Settings.
5. Session, capture, batch history and preview.
6. Submission.
7. Training data capture.
8. End-to-end tests and checks.

## Dependencies

- **Upstream:** approval of `ADR-1` Amendment A1 and of this plan.
- **Cross-repository:** none for Phase 1. Later phases depend on the edge daemon (`GV-EDGE-01`) and `/v1/edge/sync` (`GV-API-02`).
- **Repository bootstrap:** done. `edge-client` `main` was initialized at `5ea4857` with a README and `.gitignore` only.

## Expected Deliverables

- `edge-client/kiosk-ui/` application, unit tests and Playwright tests
- Development update in `edge-client/updates/` that cites the exact commit SHAs and the observed test results

## Acceptance Criteria

- [ ] All criteria in [edge-client#1](https://github.com/PhilRice-Group-N/edge-client/issues/1) are met
- [ ] Runs on an Ubuntu workstation with no hardware, backend or credentials
- [ ] Initial JavaScript is reported against a target of ≤ 130 KB gzipped. This is an optimization target, not a reason to redesign working code
- [ ] Development update recorded with exact source commit SHAs

## Testing Approach

- **Automated tests:** Vitest for services, store and components; Playwright for complete touchscreen workflows, including every failure scenario; automated checks that touch targets are at least 56 px and that no requests leave the app's origin.
- **Manual / integration verification:** reviewer walk-through at 1024 × 600 in Chromium, in both themes. Evidence class: synthetic fixtures only.
- **Related QA test IDs:** contributes to `QA-EDGE-01`. Phase 1 alone does not satisfy it.

## Runtime Alternatives (deferred evaluation)

These are **hypotheses for the deferred Raspberry Pi 3 benchmark**, not findings. Nothing here has been measured on GrainVision hardware. System Chromium remains the baseline under ADR-1 Amendment A1.

| Criterion | Chromium `--kiosk` (baseline) | Tauri 2 (WebKitGTK) | WPE WebKit + Cog |
|---|---|---|---|
| Memory and CPU (hypothesis, to be measured) | To be measured (baseline) | To be measured | To be measured; WPE is designed for embedded devices |
| Pi availability | Packaged with Raspberry Pi OS | Needs a Rust build for ARM | Distribution packages; version on Raspberry Pi OS to be confirmed |
| Web platform | Current | Depends on the WebKitGTK version (Tailwind CSS 4 needs a recent engine) | Same as Tauri |
| Deployment and maintenance | Lowest; matches `ADR-1` | Adds Rust and a second application shell | Adds compositor and backend tuning |
| Fit with the Python edge service | Loads the same local URL | Duplicates the daemon's shell role | Loads the same local URL |

**Future benchmark (not part of Phase 1; nothing installed now):**
- Run the same compiled `kiosk-ui` build on the borrowed Raspberry Pi 3 under Chromium, Tauri 2 and WPE/Cog, 5 runs each.
- Measure cold start to first paint, idle and in-workflow process-tree memory, idle CPU, tap-to-paint latency, SoC temperature and throttling flags.
- The benchmark does not by itself authorize a runtime change. ADR-1's existing revisit condition is unchanged: measured Chromium `--kiosk` swap thrashing or out-of-memory failures during target Pi inference. Any latency-based runtime change, or any adoption of Tauri 2 or WPE WebKit/Cog, requires a separate architecture decision.
- Future Pi 5 direct and hybrid inference modes are unaffected, because the UI depends only on the service interface.

## Risks & Open Questions

- The PDF has no page for the image preview, the submission failure state or the QC failure state. These are built from existing PDF components without new visual design.
- Light mode is shown on only one PDF page; the remaining light tokens come from the style-guide page.
- The `api-server` and the future edge daemon both use port `8000`. This must be resolved before local integration (not part of Phase 1).
