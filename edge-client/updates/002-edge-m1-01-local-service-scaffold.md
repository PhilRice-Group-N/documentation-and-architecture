# Development Update — Local Edge Service Scaffold and `/local` API Contract (`EDGE-M1-01`)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-07 |
| **Source Repository** | `edge-client` (`PhilRice-Group-N/edge-client`) |
| **Contributor** | Codex (implementation), Claude (planning, commits on Codex's behalf, review coordination); authorized by the Project Owner |
| **GitHub Issue / PR** | [PhilRice-Group-N/edge-client#4](https://github.com/PhilRice-Group-N/edge-client/issues/4), [PR #21](https://github.com/PhilRice-Group-N/edge-client/pull/21) (merged 2026-12-06 17:35 UTC by @everything73211) |
| **Branch** | `jones21312321313213/Issue-4` → `main` |
| **Source Commit SHA(s)** | Implementation: `c202b28`, `2146700`, `e6416a9`<br>AI review corrections: `2aff2aa`, `18f6df0`, `04be2f8`, `3201aa8`<br>Contract acceptance: `e772f31` |
| **Final Head SHA** | `e772f319e0658070f02646aac7846bb375be99b8` |
| **Merge SHA** | `4988bb0fc428212738e408f7aa774eff2b9af7ab` |
| **Review Evidence** | See [Review Evidence](#review-evidence) |
| **Post-merge Verification** | Passed on a clean `git archive` of merge `4988bb0` with a fresh Python 3.12.3 venv installed with `--require-hashes` from `requirements-dev.lock`: `ruff check .` passed; `ruff format --check .` reported 27 files formatted; `pytest` reported **64 passed** with 1 warning; `python -m edge.api.local.openapi --check` matched. `GV_EDGE_PORT=8011 python -m edge` started, and `/local/health` returned 200 with `contractStatus: "accepted"`, `dataSource: "fixture"`, `lanListener: "disabled"` and `kioskUi: "missing"` (expected, because the kiosk bundle is not built in a source export) |
| **Related Blueprint Objective** | `DO-1.1`, `DO-3.4` / `EDGE-OBJ-01`, `EDGE-OBJ-03` |
| **Related GV Task** | `GV-EDGE-01` (`EDGE-M1-01`, local FastAPI edge daemon foundation) |
| **Status** | `Independently verified` (Software Fixtures) |

---

## Summary of Changes

This update adds the foundation of the Electron-free local Python edge service to `edge-client`:

- the `edge/` FastAPI package with environment settings and `GET /local/health`;
- the accepted `/local` contract v0.1.0, which maps all 18 `EdgeServices` methods;
- per-route synthetic fixtures;
- same-origin serving of the built kiosk at `/`;
- loopback-only binding.

The design and the accepted contract are recorded in [plan 002](../plans/002-edge-m1-01-local-service-scaffold.md). Every operation returns stateless synthetic fixtures. No persistence, capture, QC, inference or sync is implemented.

## Implemented vs. Future

- **Implemented:**
  - the local FastAPI service, its settings and startup checks;
  - `/local/health`;
  - the accepted `/local` v0.1.0 contract: 16 HTTP operations plus 2 browser-local theme operations, which together cover all 18 `EdgeServices` methods;
  - typed DTOs and the error envelope;
  - per-route synthetic fixtures;
  - same-origin kiosk serving;
  - loopback-only binding with the host, LAN and port checks;
  - tests and run instructions.
- **Not implemented (future issues):**
  - persistence and the content store (#5);
  - HAL and real hardware capture (#6, #15, #19);
  - Capture QC (#7);
  - inference;
  - the outbox and synchronization (#8, #13);
  - device credentials (#12);
  - the kiosk HTTP client (#9);
  - `systemd`, the Chromium launcher and LAN access (#10).

  The service returns fixtures for all of these and does not claim they exist.

## Technical Implementation Changes

- **Packaging (`c202b28`):**
  - `pyproject.toml` for Python `>=3.12,<3.13`.
  - Hash-pinned `requirements.lock` and `requirements-dev.lock`, built from `.in` files with `pip-compile`.
  - `.env.example`, containing `GV_EDGE_*` placeholders only.
- **Service and contract (`2146700`):**
  - **Settings and startup:**
    - `edge/settings` uses `GV_EDGE_` settings: the default bind is `127.0.0.1:8000`, `GV_EDGE_LAN_ENABLED=true` is refused, and non-loopback hosts are refused.
    - `python -m edge` and `grainvision-edge` validate the settings before starting Uvicorn.
  - **App factory** (`edge/app`):
    - `TrustedHostMiddleware` admits loopback names only, and there is no CORS middleware.
    - The kiosk is served through a `router.default` fallback.
    - Unknown `/local/*` paths return a JSON 404, so the kiosk can never answer them.
  - **Contract code** (`edge/api/local`):
    - camelCase DTOs and the `ServiceErrorCode` envelope;
    - an `operations.py` mapping of all 18 methods;
    - fixture JSON per route;
    - `python -m edge.api.local.openapi --write|--check` and the committed `openapi.json` snapshot.
- **Documentation (`e6416a9`):** `README.md` gained run instructions, including the documented workstation port `GV_EDGE_PORT=8010`.
- **AI review corrections:**
  - `2aff2aa`: `device.claim` trims the id and accepts only canonical UUIDs.
  - `18f6df0`: the path-traversal test now detects a real leak.
  - `04be2f8`: 405 responses keep their `Allow` header.
  - `3201aa8`: unparseable settings produce a safe exit.
- **Contract acceptance (`e772f31`):** `x-contract-status` and the health field `contractStatus` were changed to `accepted`, and the snapshot was regenerated. The button-event transport stays marked provisional.

## Integration Impact

- **Affected Repositories:** `edge-client` only. No `api-server`, `ai-model` or `web-dashboard` change was made, and no other port changed.
- **Contract / Interface Changes:**
  - The new local contract is `/local` v0.1.0, owned by `edge-client`, with its source of truth in `edge/api/local/openapi.json`.
  - It is separate from the central `api-server` `/v1` contract.
  - `kiosk-ui` is unchanged.
- **Required Action by Other Developers:**
  - #5, #6, #9 and #10 build on the accepted v0.1.0 snapshot.
  - #9 changes `capturePair` to take an explicit session id, and chooses polling or SSE for button events.
  - Any contract change needs a new contract version.

## Contract Acceptance

The Project Owner accepted `/local` v0.1.0 on 2026-12-07 UTC+8 (2026-12-06 17:12 UTC) ([decision record](https://github.com/PhilRice-Group-N/edge-client/pull/21#issuecomment-7461403948)).

- Issue #4 required Shared Edge and kiosk-ui reviewer agreement. That agreement was [requested](https://github.com/PhilRice-Group-N/edge-client/pull/21#issuecomment-7457663555) from @curlyliii and @Pakibabes, and **neither replied**.
- The agreement was waived for v0.1.0 by **explicit owner exception**. No teammate agreement is claimed.
- Implementation itself started under an earlier owner-authorized early-implementation exception ([record](https://github.com/PhilRice-Group-N/edge-client/issues/4#issuecomment-7456937176)).

## Testing Results

- **At the final head:**
  - `ruff check .`: passed.
  - `ruff format --check .`: 27 files formatted.
  - `pytest`: **64 passed**, 1 warning (a Starlette/httpx deprecation).
  - `python -m edge.api.local.openapi --check`: the snapshot matches.
  - The 64 tests cover:
    - every route and its error paths;
    - contract-snapshot equality;
    - parity of the `EdgeServices` methods and `ServiceErrorCode` values, parsed from `kiosk-ui/src/services/types.ts`;
    - static serving and encoded path traversal;
    - secret exclusion and the trusted-host check;
    - startup refusal (non-loopback host, LAN enabled, malformed settings);
    - a subprocess startup smoke test.
- **`kiosk-ui` regression at `e6416a9`** (Codex run; the later commits did not touch `kiosk-ui` or static serving):
  - `typecheck`, `lint` and `build` passed.
  - Vitest: **37 passed**.
  - Playwright: **99 passed, 66 skipped**. The skipped tests are the opt-in screenshot tests.
  - Initial JS: **112.31 KB gzipped**, against the 130 KB target.
- **Live check at `e6416a9`**, with the built kiosk on port 8010: `/` returned 200 HTML, a hashed asset returned 200, and `/local/health` returned 200.
- **Post-merge:** Passed on a clean `git archive` of merge `4988bb0` with a fresh Python 3.12.3 venv installed with `--require-hashes` from `requirements-dev.lock`: `ruff check .` passed; `ruff format --check .` reported 27 files formatted; `pytest` reported **64 passed** with 1 warning; `python -m edge.api.local.openapi --check` matched. `GV_EDGE_PORT=8011 python -m edge` started, and `/local/health` returned 200 with `contractStatus: "accepted"`, `dataSource: "fixture"`, `lanListener: "disabled"` and `kioskUi: "missing"` (expected, because the kiosk bundle is not built in a source export)
- **CI:** `edge-client` has no GitHub Actions workflows. All results above are local runs on Ubuntu with Python 3.12.3 and Node v24.20.0.
- **Evidence Class:** `Software Fixtures`. No Raspberry Pi, camera, illumination, network service or secret was used.

## Known Issues

- All operations are synthetic, stateless fixtures. Mutations validate their input and then discard it.
- The remaining optional AI-review nits are not addressed:
  - 204 responses carry a JSON content-type;
  - unused validation component schemas remain in the snapshot;
  - a bare `/local` request lacks the fixture header;
  - the `Allow` header lists only the first matching route's methods.
- Python 3.12 compatibility with Raspberry Pi OS is unverified.

## Remaining Work

- **#9:** HTTP `EdgeServices` client, `capturePair(sessionId, replacePairId?)`, and the polling-or-SSE decision.
- **#5:** SQLite WAL and the content store.
- **#6:** HAL, sessions and capture.
- **#8:** outbox and sync.
- **#10:** `systemd`, Chromium and LAN.
- **EDGE-M3-01/02:** the Python and Raspberry Pi OS check.
- **CI:** CI automation for `edge-client`.

## Related Architecture Documents

- [`../plans/002-edge-m1-01-local-service-scaffold.md`](../plans/002-edge-m1-01-local-service-scaffold.md)
- [`../plans/001-edge-ui-01-kiosk-ui-first-plan.md`](../plans/001-edge-ui-01-kiosk-ui-first-plan.md) (the kiosk UI; not repeated here)
- [`../architecture/README.md`](../architecture/README.md)

## Review Evidence

- **AI technical reviews (not human approval):**
  - [Review at `e6416a9`](https://github.com/PhilRice-Group-N/edge-client/pull/21#pullrequestreview-6210547901): changes required, 2 blocking findings.
  - [Corrections summary](https://github.com/PhilRice-Group-N/edge-client/pull/21#issuecomment-7457220873).
  - [Targeted re-review at `3201aa8`](https://github.com/PhilRice-Group-N/edge-client/pull/21#pullrequestreview-6210579229): LGTM.
- **Human review, @everything73211:**
  - [Approved at `3201aa8`](https://github.com/PhilRice-Group-N/edge-client/pull/21#pullrequestreview-6212012267). It was dismissed automatically by the stale-review rule after `e772f31`.
  - [**Approved at `e772f31`**](https://github.com/PhilRice-Group-N/edge-client/pull/21#pullrequestreview-6212099370), the final head.
- **Merge:** by @everything73211 at 2026-12-06 17:35 UTC (merge `4988bb0`; its tree is identical to the final head `e772f31`), who is not the PR author.
