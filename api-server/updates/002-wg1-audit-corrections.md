# Development Update — `WG-1 Codex Audit Corrections (GV-A01–A04, E-012-2)`

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-03` |
| **Source Repository** | `PhilRice-Group-N/api-server` |
| **Contributor** | AGY (Implementer) |
| **GitHub Issue / PR** | [`PhilRice-Group-N/api-server#1`](https://github.com/PhilRice-Group-N/api-server/pull/1) (open, not merged) |
| **Branch** | `fix/wg1-audit-findings` (branched from `origin/main` `5ec198db24d1dd245147d02e2e2bd4f93b223edc`) |
| **Source Commit SHA(s)** | `86fe43a207d30db8ed676f675a77b99854909fb1` (initial correction pass); `17afe36bbe673ca7f24b0d69c991dba71e005efd` (GV-A01 connection-override hardening and GV-A03 symlink isolation follow-up) |
| **Related Blueprint Objective** | `DO-3.1` / `BE-OBJ-01` |
| **Related GV Task** | `GV-ARCH-03` (WG-1 Foundation — targeted audit correction cycle) |
| **Approved Specification / Audit Baseline** | Codex report `012` and register `015` on `documentation-and-architecture` branch `docs/foundational-audit-reconciliation` (`99d4b85`); approval record [`011`](../plans/011-platform-and-wg1-approval-record.md) (`0fed6d1a9f2ea82267ec2bb74417f271e4e4cfa9`) |
| **Status** | `Self-validated` (awaiting Codex independent re-verification and human approval) |

---

## Summary of Changes

Implemented the targeted WG-1 audit corrections for Codex findings **GV-A01**, **GV-A02**, **GV-A03**, **GV-A04**, and CI evidence gap **E-012-2** on top of `api-server` `5ec198db24d1dd245147d02e2e2bd4f93b223edc`. Scope remained strictly within WG-1: no M1 or domain tables/models/migrations, no Auth/Supabase/JWT code, and no hosted Supabase connections were added or executed.

## Technical Implementation Changes

- **GV-A01 — PostgreSQL test database isolation (`tests/pg_isolation.py`, `tests/conftest.py`, `tests/test_postgres_isolation.py`, `pyproject.toml`, `.env.example`, `README.md`):**
  - Replaced `GV_TEST_POSTGRES_URL` (which previously targeted `grainvision_dev`) with `GV_TEST_POSTGRES_ADMIN_URL` targeting the `postgres` maintenance database (never read from `GV_DATABASE_URL` or `.env`).
  - Added pre-connection validation (`validate_test_postgres_admin_url`) raising `pytest.UsageError` before any engine creation or connection if the driver is not `postgresql+psycopg`, the host is not loopback or explicitly allowlisted in `GV_TEST_POSTGRES_ALLOWED_HOSTS`, the host matches any `supabase.co`/`supabase.com`/`pooler.supabase.com`/`*.supabase.*` host (unconditionally), the normalized URL equals `GV_DATABASE_URL` or `GV_DATABASE_MIGRATION_URL`, the database is not `postgres`, or the config is missing/empty (or unset in CI).
  - Each session creates `gv_test_<pid>_<hex>`, marks ownership via `COMMENT ON DATABASE ... IS 'gv-test-run:<token>'`, runs PostgreSQL tests exclusively against that database, and drops only that database with `DROP DATABASE ... WITH (FORCE)` after re-verifying the ownership comment.
  - Added the `postgres` pytest marker so developers can deselect PostgreSQL tests with `pytest -m "not postgres"` without silent SQLite fallback or CI skips.
  - Added regression tests covering pre-connection refusal (with engine creation patched to fail), adjacent sentinel database preservation, read-only `grainvision_dev` preservation, and teardown cleanup.
- **GV-A02 — Import boundary enforcement (`tests/test_layering.py`):**
  - Updated `_extract_imported_modules` to resolve relative imports (`level` 1–3) against each file's `app.*` package path and inspect qualified imported members (`from app import db`, `from ... import db`, `from . import db`) as well as aliased imports (`import sqlalchemy as sa`, `import app.db as database`).
  - Kept Ruff `TID251` enforcement and added regression tests for relative bypasses, member imports, aliases, parent resolution at levels 1–3, and allowed sibling imports.
- **GV-A03 — Secret-hygiene coverage (`tests/test_secret_hygiene.py`, `README.md`):**
  - Switched enumeration to NUL-delimited `git ls-files -z` and `git ls-files -s -z` with `git cat-file --batch` to scan both staged index blobs and working-tree content for tracked files, including `requirements*.lock`.
  - Removed directory/suffix exclusions that could mask force-added files (skipping only NUL-containing binary blobs), rejected any tracked `.env*` file other than `.env.example`, and ensured failure output reports file path and rule label only (never matched values).
  - Documented the test as a limited-pattern repository hygiene sample and added temporary-repo regression tests with runtime-assembled synthetic values (non-ASCII filename, staged/worktree mismatch, force-added ignored file, lockfile match, tracked `.env.local`, and non-leakage assertion).
- **GV-A04 — Settings diagnostics (`app/config.py`, `app/main.py`, `tests/test_settings.py`):**
  - Enabled `hide_input_in_errors=True` in `Settings.model_config`.
  - Added `SettingsValidationError`, `extract_safe_validation_diagnostics`, and `format_settings_validation_error`, and wrapped `Settings()` startup loading in `create_app()` (`raise SettingsValidationError(...) from None`) so startup failures expose field names and error types only, never Pydantic input values.
  - Added tests verifying non-leakage of synthetic secrets across direct `str(ValidationError)`, structured diagnostics, `SettingsValidationError`, and subprocess startup stderr.
- **CI E-012-2 (`.github/workflows/ci.yml`):**
  - Set `GV_TEST_POSTGRES_ADMIN_URL` explicitly in `lint-and-test`.
  - Added a `Verify container runs as non-root UID` step (`docker run --rm grainvision-api-server:ci id -u`, asserting non-zero) to `docker-build` alongside the existing `torch`-absent check.
- **Migrations:** Unchanged; sole revision remains `0000_baseline` (empty M0 baseline creating `alembic_version` only).

### Follow-Up Correction Pass (`17afe36bbe673ca7f24b0d69c991dba71e005efd`)

Addressed the two remaining findings identified during Codex focused re-verification of `86fe43a207d30db8ed676f675a77b99854909fb1`:

- **GV-A01 — PostgreSQL connection-override hardening (`tests/pg_isolation.py`, `tests/test_postgres_isolation.py`):**
  - Fail closed before any connection if any URL query parameter is present (`?host=`, `?hostaddr=`, `?port=`, `?dbname=`, `?service=`, `?servicefile=`, `?options=`, `?target_session_attrs=`, etc.).
  - Fail closed before any connection if any libpq connection-routing environment variable is set (`PGHOST`, `PGHOSTADDR`, `PGPORT`, `PGDATABASE`, `PGSERVICE`, `PGSERVICEFILE`, `PGSYSCONFDIR`, `PGOPTIONS`, `PGTARGETSESSIONATTRS`).
  - Canonicalize both maintenance and disposable target URLs via `URL.create(..., query={})`, reject wildcards or Supabase hosts in `GV_TEST_POSTGRES_ALLOWED_HOSTS`, normalize loopback equivalence (`localhost` / `127.0.0.1` / `::1`) and query-overridden endpoints when checking against `GV_DATABASE_URL` / `GV_DATABASE_MIGRATION_URL`, and validate disposable target URLs (`validate_test_postgres_target_url`) before `reset_owned_test_database_alembic`.
  - Verify the live `psycopg` `ConnectionInfo` (`host`, `hostaddr`, `port`, `dbname`) and server `SELECT current_database()` on both maintenance and disposable connections before executing any DDL.
  - Added 22 new regression test cases covering URL query overrides, libpq env overrides, loopback-equivalent dev-URL equality, allowlist wildcards, disposable target URL validation, and live effective-connection mismatch rejection.
- **GV-A03 — Tracked symlink and path-traversal isolation (`tests/test_secret_hygiene.py`):**
  - Explicitly defined the symlink and path-boundary policy: working-tree scanning never follows leaf or intermediate directory symlinks (enforced via per-component `os.lstat`, resolved-root `is_relative_to` containment, `os.O_RDONLY | os.O_NOFOLLOW`, and `S_ISREG` verification) and never opens paths outside `repo_root`.
  - Handled Git index symlink entries (`mode == "120000"`) safely by scanning only the raw index blob text (`index-symlink`) without dereferencing any filesystem target.
  - Added 2 new regression tests verifying that tracked relative/absolute escaping symlinks, unreadable external targets, worktree file/directory symlink swaps, and path-traversal strings never open external files, while a secret embedded in a `120000` index symlink target string is caught safely without leaking its value.

## Environment Versions

- **OS:** Linux
- **Python:** 3.12.3
- **Key Packages (hash-pinned from `requirements-dev.lock`):** `alembic==1.20.1`, `fastapi==0.165.0`, `psycopg==3.3.9`, `pydantic==2.14.4`, `pydantic-settings==2.16.3`, `pytest==8.4.2`, `ruff==0.17.6`, `sqlalchemy==2.0.58`, `uvicorn==0.55.0`
- **PostgreSQL Image:** `postgres:17-alpine` (local disposable container and GitHub Actions service)

## Integration Impact

- **Affected Repositories:** `PhilRice-Group-N/api-server` (test harness, startup error formatting, CI workflow, docs)
- **Contract / Interface Changes:** None. `GET /v1/health` and error envelope contracts are unchanged.
- **Required Action by Other Developers:** Use `GV_TEST_POSTGRES_ADMIN_URL` (pointing to the `postgres` maintenance database on loopback) instead of `GV_TEST_POSTGRES_URL` when overriding the local PostgreSQL test server; use `pytest -m "not postgres"` to run without PostgreSQL.

## Testing Results

### Local Validation (`17afe36bbe673ca7f24b0d69c991dba71e005efd`)

- **Fresh venv hash-locked install:** `python3.12 -m venv <temp-venv> && pip install --require-hashes -r requirements-dev.lock && pip check` → exit 0, `No broken requirements found.`
- **Lint and formatting:** `ruff check .` → `All checks passed!`; `ruff format --check .` → `28 files already formatted`
- **Full dual-engine test suite:** `pytest -v` → **74 passed, 0 skipped, 0 failed** (1 upstream `StarletteDeprecationWarning`)
- **Non-PostgreSQL test suite:** `pytest -v -m "not postgres"` → **68 passed, 6 deselected**
- **PostgreSQL test suite:** `pytest -v -m postgres` → **6 passed, 68 deselected** (includes sentinel preservation, read-only `grainvision_dev` preservation, and teardown cleanup)
- **SQLite baseline migration & table proof:** `alembic upgrade head` → `['alembic_version']` only; `alembic downgrade base` → exit 0
- **Disposable PostgreSQL baseline migration & table proof:** `disposable_postgres_database()` (`gv_test_*`) + `alembic upgrade head` → `['alembic_version']` only; `alembic downgrade base` → exit 0; disposable DB dropped on teardown
- **Live uvicorn + disposable PostgreSQL outage/recovery probe (separate disposable container, leaving `gv-api-postgres` untouched):** `HTTP 200` → `docker stop` → `HTTP 503` → `docker start` → `HTTP 200`
- **Container image build and runtime checks:** `docker build` → exit 0; `id -u` → `container_uid=999` (non-zero); `torch` check → `torch_absent=ok`

### Remote GitHub Actions CI (`17afe36bbe673ca7f24b0d69c991dba71e005efd`)

- **Run URL:** [`https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144)
- **Head SHA:** `17afe36bbe673ca7f24b0d69c991dba71e005efd`
- **Overall Conclusion:** `success`
- **Jobs:**
  - `lint-and-test` ([job `144045285806`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144/job/144045285806)): `success`
  - `docker-build` ([job `144045286111`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144/job/144045286111)): `success` (including `Verify container runs as non-root UID` and `Verify torch is absent in built image`)

### Previous Pass Validation (`86fe43a207d30db8ed676f675a77b99854909fb1`, preserved)

- **Fresh venv hash-locked install:** `python3.12 -m venv <temp-venv> && pip install --require-hashes -r requirements-dev.lock && pip check` → exit 0, `No broken requirements found.`
- **Lint and formatting:** `ruff check .` → `All checks passed!`; `ruff format --check .` → `28 files already formatted`
- **Full dual-engine test suite:** `pytest -v` → **50 passed, 0 skipped, 0 failed** (1 `StarletteDeprecationWarning` from `fastapi/testclient.py` regarding `httpx` vs `httpx2`)
- **Non-PostgreSQL marker deselection:** `pytest -v -m "not postgres"` → **44 passed, 6 deselected**
- **SQLite baseline migration & table proof:** `alembic upgrade head` → tables `['alembic_version']` only; `alembic downgrade base` → exit 0
- **Disposable PostgreSQL baseline migration & table proof:** `disposable_postgres_database()` (`gv_test_*`) + `alembic upgrade head` → tables `['alembic_version']` only; `alembic downgrade base` → exit 0; disposable DB dropped on teardown
- **Isolation, sentinel, preservation, refusal, layering, hygiene, and settings diagnostics:** all included in the 50/50 passing `pytest -v` run; hygiene scanner also re-verified after staging all modified/new files (`21 passed` across `test_secret_hygiene.py`, `test_layering.py`, `test_settings.py`)
- **Live uvicorn + disposable PostgreSQL outage/recovery probe (separate disposable container, leaving `gv-api-postgres` untouched):**
  - Initial `GET /v1/health` → `HTTP 200` (`status: "ok"`, `database_reachable: true`, `alembic_current_revision: "0000_baseline"`, `alembic_up_to_date: true`)
  - After `docker stop` on disposable container → `HTTP 503` (`status: "degraded"`, `database_reachable: false`, `alembic_current_revision: null`, `alembic_up_to_date: false`)
  - After `docker start` on disposable container → `HTTP 200` (`status: "ok"`, `database_reachable: true`, `alembic_current_revision: "0000_baseline"`, `alembic_up_to_date: true`)
- **Container image build and runtime checks:**
  - `docker build -t grainvision-api-server:wg1-audit-val .` → exit 0
  - `docker run --rm grainvision-api-server:wg1-audit-val id -u` → `container_uid=999` (non-zero)
  - `torch` absence check → `torch_absent=ok`

### Remote GitHub Actions CI (`86fe43a207d30db8ed676f675a77b99854909fb1`)

- **Run URL:** [`https://github.com/PhilRice-Group-N/api-server/actions/runs/47042394397`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47042394397)
- **Head SHA:** `86fe43a207d30db8ed676f675a77b99854909fb1`
- **Overall Conclusion:** `success`
- **Jobs:**
  - `lint-and-test` ([job `144033730367`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47042394397/job/144033730367)): `success`
  - `docker-build` ([job `144033730770`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47042394397/job/144033730770)): `success` (including `Verify container runs as non-root UID` and `Verify torch is absent in built image`)

- **Evidence Class:** `Software Fixtures` (self-validated)

## Known Issues

- `fastapi.testclient.TestClient` emits one upstream `StarletteDeprecationWarning` (`Using httpx with starlette.testclient is deprecated; install httpx2 instead`).
- GitHub Actions emitted a runner annotation noting Node.js 20 deprecation for `actions/checkout@v4` and `actions/setup-python@v5`.
- `tests/test_secret_hygiene.py` is intentionally a limited-pattern repository hygiene sample (five signature regexes plus tracked `.env*` rejection), not a full secret-scanning guarantee.
- Hosted Supabase connections, M1 domain tables, and Auth/JWT verification were intentionally not executed (out of scope for WG-1).
- Codex focused re-verification report `017` and its latest addendum were not yet saved in `documentation-and-architecture` or open PRs at the time of this correction pass; only `012`, `015`, `002`, and the owner's authorization brief were available locally.

## Remaining Work

- Codex independent re-verification of `api-server` PR #1 (`17afe36bbe673ca7f24b0d69c991dba71e005efd`) and closure of findings GV-A01–A04.
- Human owner approval and merge of PR #1 and this documentation update PR.

## Related Architecture Documents

- [`../architecture/README.md`](../architecture/README.md)
- [`../architecture/backend-structure.md`](../architecture/backend-structure.md)
- [`../architecture/configuration-and-environments.md`](../architecture/configuration-and-environments.md)
- [`../architecture/testing-and-verification.md`](../architecture/testing-and-verification.md)
- [`../database/migration-strategy.md`](../database/migration-strategy.md)
- [`../plans/011-platform-and-wg1-approval-record.md`](../plans/011-platform-and-wg1-approval-record.md)
