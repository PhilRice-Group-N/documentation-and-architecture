# Development Update — WG-1 Backend Foundation (`api-server`)

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-03 |
| **Source Repository** | `PhilRice-Group-N/api-server` |
| **Contributor** | AGY (Implementer) |
| **GitHub Issue / PR** | None |
| **Branch** | `feat/backend-foundation` (local commit only; not pushed) |
| **Source Commit SHA(s)** | `3f389451d6163dd9d27da066d5d62883427d68b4` (`3f38945`) |
| **Related Blueprint Objective** | `DO-3.1` / `BE-OBJ-01` |
| **Related GV Task / Work Group** | `GV-ARCH-03` — WG-1 (Repository Foundation, backend portion) |
| **Approved Specification Revision** | `documentation-and-architecture` `705402a`; approval record [`011-platform-and-wg1-approval-record.md`](../plans/011-platform-and-wg1-approval-record.md) (`0fed6d1`); requirements baseline `project-blueprint` `4cc303d` |
| **Status** | `Self-validated` (by AGY; **not** independently verified by Codex or QA) |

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

## Known Issues and Limitations

- **PostgreSQL major version pin:** `compose.yaml` and `.github/workflows/ci.yml` currently pin PostgreSQL **17** (`postgres:17-alpine`). Once the hosted Supabase development project's PostgreSQL major version is verified, both files must be updated to match it if it differs.
- **Remote CI not yet run:** `.github/workflows/ci.yml` has not executed on GitHub Actions because `feat/backend-foundation` is local-only pending review and human push authorization.
- **No independent audit yet:** Results above are AGY self-validation only; independent Codex review has not yet been performed.
- **Starlette TestClient warning:** Starlette `1.10.0` emitted one `StarletteDeprecationWarning` regarding `httpx` vs `httpx2` during `pytest`; all 25 tests passed.

## Remaining Work

1. Independent Codex review/audit of `api-server` commit `3f38945` on `feat/backend-foundation`.
2. Human approval to push `feat/backend-foundation` (and verify GitHub Actions CI runs green remotely) and merge to `main`.
3. Resolution of pending Gate 0 database decisions before authorizing WG-2 (`M1`–`M3`).

## Related Architecture Documents

- [`../architecture/README.md`](../architecture/README.md)
- [`../architecture/system-architecture.md`](../architecture/system-architecture.md)
- [`../architecture/backend-structure.md`](../architecture/backend-structure.md)
- [`../architecture/configuration-and-environments.md`](../architecture/configuration-and-environments.md)
- [`../architecture/testing-strategy.md`](../architecture/testing-strategy.md)
- [`../database/migration-strategy.md`](../database/migration-strategy.md)
- [`../plans/011-platform-and-wg1-approval-record.md`](../plans/011-platform-and-wg1-approval-record.md)
