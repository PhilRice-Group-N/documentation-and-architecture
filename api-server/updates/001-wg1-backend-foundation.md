# Development Update — WG-1 Backend Foundation (`api-server`)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-03 |
| **Source Repository** | `PhilRice-Group-N/api-server` |
| **Contributor** | AGY (Implementer) |
| **GitHub Issue / PR** | None |
| **Branch** | `feat/backend-foundation` (published; the same commits also form the initial history of `main`) |
| **Source Commit SHA(s)** | `3f389451d6163dd9d27da066d5d62883427d68b4` (`3f38945`), `1e0d760a5ac7cf8676b58d4c74a934bd8a465ac3` (`1e0d760`), `5ec198db24d1dd245147d02e2e2bd4f93b223edc` (`5ec198d`, **final**) |
| **Related Blueprint Objective** | `DO-3.1` / `BE-OBJ-01` |
| **Related GV Task / Work Group** | `GV-ARCH-03` — WG-1 (Repository Foundation, backend portion) |
| **Approved Specification Revision** | `documentation-and-architecture` `705402a`; approval record [`011-platform-and-wg1-approval-record.md`](../plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`); requirements baseline `project-blueprint` `4cc303d` |
| **Publication Status** | **Published 2026-12-03** with owner approval: the remote had no branches, so `3f38945`..`5ec198d` were pushed as the initial history of `main` and as `feat/backend-foundation` (no pull request was possible for the first commit; no force-push). [`main`](https://github.com/PhilRice-Group-N/api-server/tree/main), [`feat/backend-foundation`](https://github.com/PhilRice-Group-N/api-server/tree/feat/backend-foundation), final commit [`5ec198d`](https://github.com/PhilRice-Group-N/api-server/commit/5ec198db24d1dd245147d02e2e2bd4f93b223edc) |
| **Status** | `Self-validated` (AGY) and `Planner-rechecked` (Claude re-ran the checks on `3f38945`). Independent Codex review: **pending**. |

---

## Summary of Changes

Implemented the authorized **WG-1 backend foundation** (`GV-ARCH-03`, backend portion) in `PhilRice-Group-N/api-server` on branch `feat/backend-foundation`. The repository now contains a Python 3.12 FastAPI scaffold with hash-pinned dependencies, validated `GV_*` settings (with unused Supabase placeholders), synchronous SQLAlchemy 2.0 engines for SQLite WAL and PostgreSQL via psycopg 3, an Alembic setup with a single empty `0000_baseline` revision, `GET /v1/health`, dual-engine `pytest` and architectural layering tests, a local Docker PostgreSQL 17 `compose.yaml`, a slim PyTorch-free `Dockerfile`, and a GitHub Actions CI definition. No domain tables, authentication logic, Supabase connections, or `grainvision_core` integrations were implemented.

## Technical Implementation Changes

### Modules, Endpoints, Migrations, and Configuration Created (39 files)

- **Packaging & Hash-Pinned Dependencies:**
  - `pyproject.toml` (Python 3.12 metadata, pytest config, Ruff config with `TID251` banned-API rules for `torch`, `supabase`, `argon2`, `jwt`, and `grainvision_core`)
  - `requirements.in`, `requirements-dev.in`, `requirements.lock`, `requirements-dev.lock` (compiled with `pip-compile --generate-hashes --strip-extras` inside `.venv`; installed with `pip install --require-hashes`)
- **Application Core (`app/`):**
  - `app/__init__.py` (`__version__ = "0.1.0"`)
  - `app/main.py` (`create_app()` FastAPI app factory, lifespan engine disposal, explicit CORS allowlist middleware, `X-Request-ID` middleware)
  - `app/config.py` (`Settings` via `pydantic-settings` for WG-1 and placeholder `GV_*` variables; secrets typed as `SecretStr`; unsafe `prod` settings refused; starts without Supabase values in `dev`/`test`)
  - `app/errors.py` (domain exception hierarchy and canonical JSON `ErrorEnvelope` handlers)
  - `app/db/engine.py`, `app/db/session.py`, `app/db/health.py`, `app/db/migrations.py`, `app/db/__init__.py` (SQLAlchemy 2.0 sync engine for SQLite and PostgreSQL via `psycopg` 3; SQLite pragmas `journal_mode=WAL`, `foreign_keys=ON`, `busy_timeout=5000`, `synchronous=FULL`, `recursive_triggers=ON` plus `BEGIN IMMEDIATE`; `UnitOfWork`; DB/Alembic health checker; `include_object` schema filter)
  - `app/services/health.py`, `app/services/__init__.py` (health check service bridging router to `app/db/`)
  - `app/schemas/health.py`, `app/schemas/__init__.py` (`HealthResponse` DTO only)
  - `app/routers/v1/health.py`, `app/routers/v1/__init__.py`, `app/routers/__init__.py` (`GET /v1/health` returning `200` when DB reachable and `503` degraded when DB is down; no secrets or local paths exposed)
- **Alembic Migrations:**
  - `alembic.ini`, `alembic/env.py`, `alembic/script.py.mako` (reads `GV_DATABASE_MIGRATION_URL` or `GV_DATABASE_URL`, enables `render_as_batch` on SQLite, filters out non-GrainVision schemas such as `auth`, `storage`, `extensions`, etc.)
  - `alembic/versions/0000_baseline.py` — Alembic revision ID **`0000_baseline`** (empty M0 no-op; creates `alembic_version` only; no domain tables, roles, grants, or RLS)
- **Tests (`tests/`):**
  - `tests/conftest.py` (parametrizes DB tests over SQLite WAL and local Docker PostgreSQL)
  - `tests/test_settings.py` (default startup without Supabase, CORS parsing, unsafe `prod` rejection, `SecretStr` redaction, error envelope)
  - `tests/test_health.py` (`GET /v1/health` on migrated SQLite and PostgreSQL `200`, and unreachable DB `503`)
  - `tests/test_migrations.py` (`alembic upgrade head` + `downgrade base` asserting only `alembic_version`, SQLite pragmas, `include_object` filter, `UnitOfWork`)
  - `tests/test_layering.py` (AST layering checks + deliberate forbidden-import detection for both AST rules and Ruff `TID251`)
  - `tests/test_secret_hygiene.py` (secret pattern scan + `.env` `.gitignore` verification)
- **Containers, CI, and Repository Hygiene:**
  - `compose.yaml` (`postgres:17-alpine`, project-unique `gv-api-` container/volume/network names, host port `127.0.0.1:55432`, local-only throwaway credentials, optional `api` profile)
  - `Dockerfile` (`python:3.12-slim`, non-root `gvuser`, hash-verified install from `requirements.lock`, no PyTorch), `.dockerignore`
  - `.github/workflows/ci.yml` (Ruff, dual-engine pytest with PostgreSQL 17 service container, Docker build + `torch`-absence check)
  - `.env.example` (placeholders only), `.gitignore`, `README.md`, `AGENTS.md`

## Environment Versions

| Component | Version |
|---|---|
| Host OS | Linux 7.0.0-44-generic |
| Python | 3.12.3 (host `.venv`); 3.12.16 (`python:3.12-slim` image) |
| FastAPI / Starlette / Uvicorn | `0.165.0` / `1.10.0` / `0.55.0` |
| Pydantic / pydantic-settings | `2.14.4` / `2.16.3` |
| SQLAlchemy / Alembic / psycopg | `2.0.58` / `1.20.1` / `3.3.9` (`psycopg-binary` `3.3.9`) |
| pytest / httpx / Ruff | `8.4.2` / `0.29.0` / `0.17.6` |
| Docker / Docker Compose | `29.8.0` / `v5.5.0` |
| PostgreSQL image | `postgres:17-alpine` |

## Integration Impact

- **Affected Repositories:** `api-server` only (no cross-repository contract freeze yet; OpenAPI `/v1` freeze is WG-3).
- **Contract / Interface Changes:** Added `GET /v1/health` only. None of the 11 canonical `/v1` domain routes or domain tables exist yet.
- **Required Action by Other Developers:** None for WG-1. Independent Codex review and human approval of `feat/backend-foundation` are required before pushing/merging or starting WG-2.

## Testing Results

- **Evidence Class:** `Software Fixtures`
- **Hosted Supabase Operations:** Not executed (forbidden in WG-1; all DB tests ran against disposable local SQLite and local Docker PostgreSQL only).
- **Remote GitHub Actions CI:** Not executed (branch has not been pushed; requires human authorization).

### Commands Run and Actual Observed Results

1. **Fresh `.venv` hash-locked install:**
   - Command: `python3.12 -m venv .venv && .venv/bin/pip install --require-hashes -r requirements-dev.lock`
   - Result: Exit `0`; all 32 packages installed with verified SHA-256 hashes. No `torch`, `supabase`, `grainvision_core`, `PyJWT`, or `argon2` installed.
2. **Local Docker PostgreSQL startup:**
   - Command: `docker compose up -d --wait && docker compose ps`
   - Result: Exit `0`; container `gv-api-postgres` (`postgres:17-alpine`) healthy on `127.0.0.1:55432->5432/tcp`.
3. **Alembic `upgrade head` and `downgrade base` (SQLite and PostgreSQL):**
   - Commands:
     - `GV_DATABASE_URL="sqlite:///./var/val3_sqlite.db" .venv/bin/alembic upgrade head` / `downgrade base`
     - `GV_DATABASE_URL="postgresql+psycopg://gv_dev:<local-only>@127.0.0.1:55432/grainvision_dev" .venv/bin/alembic upgrade head` / `downgrade base`
   - Result: Exit `0` on both engines. After `upgrade head`, table listing on both SQLite and PostgreSQL contained **only** `alembic_version` with `version_num = 0000_baseline`. After `downgrade base`, `alembic_version` was empty and zero domain tables existed.
4. **Live `uvicorn` + `curl GET /v1/health` (DB up vs. DB stopped):**
   - Command: started `.venv/bin/uvicorn app.main:create_app --factory --host 127.0.0.1 --port 18000` against local Docker PostgreSQL (`0000_baseline`), curled `/v1/health`, stopped `postgres` with `docker compose stop postgres`, curled `/v1/health` again, then restarted `postgres`.
   - Observed response (DB up — `HTTP 200`):
     ```json
     {"status":"ok","app_version":"0.1.0","database_reachable":true,"alembic_current_revision":"0000_baseline","alembic_head_revision":"0000_baseline","alembic_up_to_date":true}
     ```
   - Observed response (DB stopped — `HTTP 503`):
     ```json
     {"status":"degraded","app_version":"0.1.0","database_reachable":false,"alembic_current_revision":null,"alembic_head_revision":"0000_baseline","alembic_up_to_date":false}
     ```
5. **Ruff lint and full `pytest` suite:**
   - Command: `.venv/bin/ruff check . && .venv/bin/pytest -v`
   - Result:
     - Ruff: `All checks passed!` (exit `0`).
     - Pytest: **`25 passed, 1 warning in 0.89s`** (exit `0`). All dual-engine tests passed on both `sqlite` and `postgres`; layering test confirmed deliberate forbidden imports are caught by both AST checks and Ruff `TID251`. (The single warning is a Starlette deprecation notice recommending `httpx2` with `TestClient`.)
6. **Docker image build and `torch`-absence verification:**
   - Command: `docker build -t gv-api-server:wg1 .` and `docker run --rm gv-api-server:wg1 python -c "import importlib.util, sys; assert importlib.util.find_spec('torch') is None; ..."` and `docker run --rm gv-api-server:wg1 id`
   - Result: Exit `0`; `python: 3.12.16 torch_spec: None user_check: ok`; container runs as non-root `uid=999(gvuser) gid=999(gvuser)`.
7. **Secret scan of staged/tracked files:**
   - Command: `git ls-files | grep -vE '\.lock$|test_secret_hygiene\.py$' | xargs grep -nE 'sb_secret_|sb_publishable_|eyJhbGci|-----BEGIN .*PRIVATE KEY-----|AKIA[0-9A-Z]{16}|rorrrqisjaaskztsdcdx'`
   - Result: `0` matches (`Secret scan clean: 0 matches`), plus `test_secret_hygiene.py` confirmed `.env`, `.env.local`, and `.env.prod` are ignored by `.gitignore` while `.env.example` is tracked.

## Finalization (2026-12-03)

### Follow-up Changes (`1e0d760`, `5ec198d` on `feat/backend-foundation`)

- **Formatting & CI enforcement (`1e0d760`):** Ran `ruff format app/errors.py` (1 file reformatted; 26 files formatted) and added `ruff format --check .` next to `ruff check .` in `.github/workflows/ci.yml`.
- **PostgreSQL 17.12 alignment (`1e0d760`):** The project owner confirmed that the hosted Supabase dev project reports `SHOW server_version` = **`17.12`** (2026-12-03). Updated `compose.yaml`, `.github/workflows/ci.yml`, and `README.md` to record this confirmation while keeping `postgres:17-alpine`. Measured local container version via `docker exec gv-api-postgres psql -U gv_dev -d grainvision_dev -Atc 'SHOW server_version'` → **`17.12`** (exact match).
- **Secret-hygiene test scoping (`5ec198d`):** Scoped `tests/test_secret_hygiene.py` to scan `git ls-files` (and skip `.venv*` directories) after B1/B3 caught a false positive on the compiled binary `.venv-verify/bin/ruff` when running pytest from a temporary `.venv-verify` inside the repo.
- **Publication status (at the time of this section):** not yet published. Superseded by "Publication and Remote CI" below.

### Final Validation Results (Part B, executed against `5ec198d`)

1. **B1 — Fresh temporary venv hash-locked install:**
   - Command: `python3.12 -m venv .venv-verify && .venv-verify/bin/pip install -q --require-hashes -r requirements-dev.lock` (deleted `.venv-verify` after B2–B6)
   - Result: Exit `0`; 33 installed packages (`pip list --format=freeze | wc -l`), `.venv-verify` deleted afterwards (`VENV_VERIFY_DELETED: yes`).
2. **B2 — Ruff lint and format check:**
   - Command: `.venv-verify/bin/ruff check . && .venv-verify/bin/ruff format --check .`
   - Result: Exit `0`; `All checks passed!` and `26 files already formatted`.
3. **B3 — Full dual-engine `pytest` suite:**
   - Command: `.venv-verify/bin/pytest -v`
   - Result: Exit `0`; **`25 passed, 0 failed, 0 skipped, 1 warning in 0.91s`** (Starlette `TestClient` `httpx`/`httpx2` deprecation warning).
4. **B4 — Alembic `upgrade head` → table check → `downgrade base` (SQLite & PostgreSQL):**
   - Commands: `alembic upgrade head` / `downgrade base` on temporary SQLite file and local `gv-api-postgres` (`127.0.0.1:55432`).
   - Result: Exit `0` on both engines. SQLite after upgrade: `['alembic_version']` (`0000_baseline`); after downgrade: `[]`. PostgreSQL after upgrade: `alembic_version` (`0000_baseline`); after downgrade: empty.
5. **B5 — Live `uvicorn` `/v1/health` (DB up → stopped → restarted → DB downgraded):**
   - Command: `.venv-verify/bin/uvicorn app.main:create_app --factory --host 127.0.0.1 --port 18001` against local Docker PostgreSQL (`0000_baseline`), followed by `docker compose stop postgres` and `docker compose start postgres`, then `alembic downgrade base`.
   - Observed responses:
     - DB up (initial): `HTTP 200` — `{"status":"ok","app_version":"0.1.0","database_reachable":true,"alembic_current_revision":"0000_baseline","alembic_head_revision":"0000_baseline","alembic_up_to_date":true}`
     - DB stopped: `HTTP 503` — `{"status":"degraded","app_version":"0.1.0","database_reachable":false,"alembic_current_revision":null,"alembic_head_revision":"0000_baseline","alembic_up_to_date":false}`
     - DB restarted: `HTTP 200` — `{"status":"ok","app_version":"0.1.0","database_reachable":true,"alembic_current_revision":"0000_baseline","alembic_head_revision":"0000_baseline","alembic_up_to_date":true}`
     - Final PostgreSQL state: `alembic downgrade base` completed (empty `alembic_version`).
6. **B6 — Layering forbidden-import detection test:**
   - Test: `tests/test_layering.py::test_deliberate_forbidden_import_is_detected`
   - Result: `PASSED` (verified in B3).
7. **B7 — Docker image build, `torch` absence, and non-root user:**
   - Command: `docker build -t gv-api-server:wg1 .`, `torch` spec check, and `id`.
   - Result: Exit `0`; `python: 3.12.16 torch_spec: None`; `uid=999(gvuser) gid=999(gvuser) groups=999(gvuser)`.
8. **B8 — Secret scan of tracked files and `.env` ignore check:**
   - Command: `git ls-files | grep -vE '\.lock$|test_secret_hygiene\.py$' | xargs grep -nE ...` and `git check-ignore -v .env`.
   - Result: Exit `0`; `SECRET_SCAN_MATCHES=0`; `.gitignore:6:.env	.env`.

## Known Issues and Limitations

- **PostgreSQL 17.12 alignment (confirmed):** Hosted Supabase dev project confirmed on PostgreSQL **17.12** (2026-12-03); local `compose.yaml` (`postgres:17-alpine`, measured `17.12`) and `.github/workflows/ci.yml` match major version 17.
- **Remote CI:** ran after publication and succeeded on both branches (see "Publication and Remote CI").
- **Independent Codex review pending:** AGY self-validation and Claude planner recheck on `3f38945` are complete; independent Codex review has not yet been performed.
- **Starlette TestClient warning:** Starlette `1.10.0` emitted one `StarletteDeprecationWarning` regarding `httpx` vs `httpx2` during `pytest`; all 25 tests passed.

## Publication and Remote CI (2026-12-03, recorded by Claude)

- **Owner decision:** publish the reviewed WG-1 commits as the initial history of `main` (the remote repository was empty, so no pull request target existed), and also as `feat/backend-foundation`. No artificial commits, no force-push, no visibility or permission changes.
- **Planner recheck on `5ec198d` before push:** `ruff check .` passed; `ruff format --check .` reported 26 files already formatted; `pytest` gave 25 passed, 1 warning; Alembic upgrade on SQLite and local PostgreSQL left only `alembic_version`, and downgrade succeeded; local `SHOW server_version` = `17.12`; image `gv-api-server:wg1` has no `torch` and runs as uid 999. The live `/v1/health` up/stopped/restarted check was re-run by the Planner on `3f38945` and by AGY on `5ec198d` (B5); the only application-code change after `3f38945` is formatting in `app/errors.py`.
- **Remote branches:** `main` → `5ec198d`, `feat/backend-foundation` → `5ec198d`.
- **GitHub Actions** (workflow `CI`, both jobs `lint-and-test` and `docker-build` successful):
  - `main` push: [run 47035957035](https://github.com/PhilRice-Group-N/api-server/actions/runs/47035957035) — success; Ruff lint and format check passed; `25 passed, 1 warning`; `torch_absent=ok`.
  - `feat/backend-foundation` push: [run 47035957475](https://github.com/PhilRice-Group-N/api-server/actions/runs/47035957475) — success.
- **Review status:** Self-validated (AGY) and Planner-rechecked (Claude). **Independent Codex review: pending.** Gate 0 and Gate 1 are **not** passed.

## Remaining Work

1. Independent Codex review/audit of `api-server` `feat/backend-foundation` (`3f38945`..`5ec198d`).
2. Owner review of the published WG-1 code. Later milestones (M1 onward) go through pull requests into `main`; WG-1 itself was published directly as the repository's initial history by owner decision.
3. Resolution of pending Gate 0 database decisions before authorizing WG-2 (`M1`–`M3`).

## Related Architecture Documents

- [`../architecture/README.md`](../architecture/README.md)
- [`../architecture/system-architecture.md`](../architecture/system-architecture.md)
- [`../architecture/backend-structure.md`](../architecture/backend-structure.md)
- [`../architecture/configuration-and-environments.md`](../architecture/configuration-and-environments.md)
- [`../architecture/testing-strategy.md`](../architecture/testing-strategy.md)
- [`../database/migration-strategy.md`](../database/migration-strategy.md)
- [`../plans/011-platform-and-wg1-approval-record.md`](../plans/011-platform-and-wg1-approval-record.md)
