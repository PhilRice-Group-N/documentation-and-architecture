# Implementation Plan — Local Edge Service Scaffold and `/local` API Contract (`EDGE-M1-01`)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-06 (final record 2026-12-07) |
| **Author** | Claude (Planner), authorized by the Project Owner; implemented by Codex |
| **Source Repository** | `edge-client` |
| **Related GitHub Issue** | [PhilRice-Group-N/edge-client#4](https://github.com/PhilRice-Group-N/edge-client/issues/4) (`EDGE-M1-01`); implementation [PR #21](https://github.com/PhilRice-Group-N/edge-client/pull/21) |
| **Project Blueprint Objective** | `DO-1.1`, `DO-3.4` / `EDGE-OBJ-01`, `EDGE-OBJ-03` (`project-blueprint@6c53229`) |
| **Related GV Task ID** | `GV-EDGE-01` (local FastAPI edge daemon foundation) |
| **Status** | Completed. This plan records the design as implemented, approved at `e772f31` and merged as `4988bb0fc428212738e408f7aa774eff2b9af7ab`; see [development update 002](../updates/002-edge-m1-01-local-service-scaffold.md) |

---

## Problem Statement

The Phase 1 kiosk UI ([plan 001](001-edge-ui-01-kiosk-ui-first-plan.md)) calls only the typed `EdgeServices` interface, backed by mocks. Later issues need a local Python edge service with a stable `/local` HTTP contract to build on:

- persistence (#5);
- HAL and capture (#6);
- the kiosk HTTP client (#9);
- `systemd` and LAN configuration (#10).

`EDGE-M1-01` delivers only that foundation. It must start on an Ubuntu workstation without hardware, network or secrets, and it must not pretend that persistence, capture, QC, inference or sync exist.

## Baselines

| Repository | SHA |
|---|---|
| `edge-client` | `a47d3ac852b461601f33fdb2b5f58b90a4366299` |
| `project-blueprint` | `6c5322970307e7b88d1fb1df65f99524f632caa7` |
| `documentation-and-architecture` | `d1235df0be3b4bbfe51ea5af9d51fed93bd0117d` |
| `api-server` (conventions reference only) | `279a1344e0af53f85ca9ed13ed1297e79a16cde5` |

## Design Decisions (as implemented)

1. **Layout.** The service follows the issue's module ownership (`edge/app`, `edge/api/local`, `edge/settings`) within the blueprint layout. No empty packages are created for future modules.
2. **Python and tooling:**
   - Python `>=3.12,<3.13`, matching `api-server`.
   - Dependencies are FastAPI, Pydantic v2, `pydantic-settings` and Uvicorn, plus httpx, pytest and Ruff for development.
   - Lockfiles are hash-pinned with `pip-compile --generate-hashes`, as in `api-server`.
3. **Settings** use the `GV_EDGE_` prefix and contain no secret settings.
4. **Binding:**
   - The default bind is loopback `127.0.0.1:8000`, as the issue specifies.
   - **`GV_EDGE_PORT=8010`** is the documented workstation port when `api-server` uses 8000. No other repository's ports changed.
   - The LAN listener is off. `GV_EDGE_LAN_ENABLED=true` and non-loopback hosts are refused at startup; LAN access belongs to #10 and needs separate owner authorization.
5. **Same-origin kiosk.** The service serves `kiosk-ui/dist` at `/` through a router fallback, so unknown `/local/*` paths always return a JSON 404 and wrong methods return a JSON 405.
6. **Security:**
   - There is no CORS middleware.
   - `TrustedHostMiddleware` admits loopback names only, as protection against DNS rebinding.
   - Swagger UI is disabled because it would load from a CDN; the schema is served at `/local/openapi.json`.
   - `deviceSecret` is write-only and never echoed.
7. **Fixture mode.** Every operation returns a stateless, canned synthetic fixture with `X-GrainVision-Fixture: synthetic`. Health reports `dataSource: "fixture"`, `contractStatus: "accepted"`, `kioskUi` (`available` or `missing`) and `lanListener: "disabled"`. Mutations validate their input and then discard it. Pair media are synthetic SVG placeholders.

## Architecture Summary

The application runs in a browser, with no Electron, Tauri or other desktop shell (ADR-1, Amendment A1). On the device the pieces are:

- **Edge daemon:** a local Python FastAPI service.
- **Kiosk:** the static `kiosk-ui` bundle, served by that daemon from the same origin and shown in system Chromium `--kiosk` at `http://127.0.0.1:8000`. The Chromium launcher and `systemd` units come in #10.
- **Data path:** the kiosk calls `/local/*` through relative paths. #9 replaces the current mocks with this HTTP client.

The daemon is the future home of these modules, none of which are implemented yet:

- the HAL (#6);
- Capture QC (#7);
- SQLite WAL and the outbox (#5, #8);
- sync to the central `api-server` `/v1` API (#8, #13).

The local `/local` contract and the central `/v1` contract are separate.

## Configuration and Development Setup

| Variable | Default | Rule |
|---|---|---|
| `GV_EDGE_ENV` | `dev` | `dev`, `test` or `prod` |
| `GV_EDGE_LOG_LEVEL` | `INFO` | Standard level names |
| `GV_EDGE_HOST` | `127.0.0.1` | Must be loopback (`127.0.0.0/8`, `::1` or `localhost`); anything else is refused at startup |
| `GV_EDGE_PORT` | `8000` | 1–65535. Use **`8010`** on a workstation where `api-server` uses 8000 |
| `GV_EDGE_LAN_ENABLED` | `false` | `true` is refused: LAN access needs separate authorization (#10) |
| `GV_EDGE_KIOSK_DIST_DIR` | `kiosk-ui/dist` in the repository | If the bundle is missing, non-API paths return 503 with a build hint |
| `GV_EDGE_ALLOWED_HOSTS` | `["127.0.0.1","localhost","[::1]"]` | Admitted `Host` names |

On Ubuntu, from the repository root:

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements-dev.lock && pip install --no-deps -e .
(cd kiosk-ui && npm ci && npm run build)
GV_EDGE_PORT=8010 python -m edge
```

Then open `http://127.0.0.1:8010/` for the kiosk, or `/local/health` for the health check.

Checks: `ruff check .`, `ruff format --check .`, `pytest`, and `python -m edge.api.local.openapi --check`.

The Ruff rules follow `api-server` (`E,F,I,UP,B,TID`, line length 100, `py312`), and `torch` is banned under ADR-3.

## Accepted Local API Contract (`/local` v0.1.0)

The source of truth is the committed snapshot `edge/api/local/openapi.json` and the mapping in `edge/api/local/README.md` in `edge-client`. They are not duplicated here.

- **Status.** The contract was **accepted by Project Owner decision on 2026-12-07 UTC+8 (2026-12-06 17:12 UTC)** ([record](https://github.com/PhilRice-Group-N/edge-client/pull/21#issuecomment-7461403948)), under an explicit owner exception. The Shared Edge and kiosk-ui reviewer agreement that #4 requires was requested and not received, and is waived for v0.1.0; no teammate agreement is attributed. Later changes need a new contract version.
- **Mapping.** All 18 `EdgeServices` methods are covered:
  - `device`: `GET /local/device/registration`, `GET /local/regions`, `POST /local/device/register`, `POST /local/device/claim`, `DELETE /local/device/registration`.
  - `capture`: `POST /local/sessions/{sessionId}/pairs` (explicit session id, the follow-up deferred on edge-client PR #2), and `GET /local/capture/button-events?after=` for the button. The button endpoint is the provisional polling transport.
  - `sessions` and `submission`: `POST /local/sessions`, `DELETE /local/sessions/{sessionId}/pairs/{pairId}`, `DELETE /local/sessions/{sessionId}`, `POST /local/sessions/{sessionId}/submit`.
  - `training`: `POST /local/training/pairs`, `GET /local/training/stats`.
  - `settings`: `GET`/`PATCH /local/settings/config`, `GET /local/settings/local-stats`. `settings.getTheme` and `setTheme` stay in the browser (`localStorage`) and have no endpoint.
  - Supporting routes: `GET /local/health` and `GET /local/media/pairs/{pairId}/{rgb|nir}`, which returns synthetic SVGs.
- **Wire format.** DTOs are camelCase and mirror `kiosk-ui/src/services/types.ts`. A response body is the TypeScript method's resolved value; void methods return 204, and `getRegistration` returns `{device}`.
- **Errors.** Only the existing `ServiceErrorCode` values are used (`unreachable`, `not_found`, `capture_timeout`, `capture_qc_failed`, `submit_failed`, `save_failed`, `invalid`), in the envelope `{error: {code, message}}`. Clients map by `code`. Validation errors never echo input, and unhandled errors are sanitized.

## Explicit Exclusions

The following stay with the issues shown:

- SQLite, the content store (#5);
- the HAL and capture (#6);
- QC (#7);
- the outbox and sync (#8);
- the kiosk HTTP client (#9);
- `systemd` units and LAN (#10);
- device credentials (#12);
- the Phase 2 UI (#3).

Also excluded: inference, Supabase, and any `kiosk-ui` change.

## Deferred Decisions

- **Button events:** polling vs. SSE, decided in #9. If #9 chooses SSE, the contract needs a revision.
- **Capture signature:** the TypeScript `capturePair(sessionId, replacePairId?)` signature change (#9).
- **Python 3.12 on Raspberry Pi OS:** to be checked in EDGE-M3-01/02.
- **New error codes:** any new code, such as a capture-busy code for #6, needs a contract revision.
- **CI workflows:** not yet added.
