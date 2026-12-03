# Development Update — `WG-1 Codex Audit Corrections (GV-A01–A04, E-012-2)`

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-03` |
| **Source Repository** | `PhilRice-Group-N/api-server` |
| **Contributor** | AGY (Implementer) |
| **GitHub Issue / PR** | [`PhilRice-Group-N/api-server#1`](https://github.com/PhilRice-Group-N/api-server/pull/1) (**MERGED** `2026-12-03T06:30:57Z` into `main` at merge commit `a79432e7a680da297793b37fd967c46793bbfd98`) |
| **Branch** | `fix/wg1-audit-findings` (branched from `origin/main` `5ec198db24d1dd245147d02e2e2bd4f93b223edc`; merged into `main` at `a79432e7a680da297793b37fd967c46793bbfd98`) |
| **Source Commit SHA(s)** | `86fe43a207d30db8ed676f675a77b99854909fb1` (initial correction pass); `17afe36bbe673ca7f24b0d69c991dba71e005efd` (GV-A01 query/libpq override hardening & GV-A03 symlink isolation); `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` (GV-A01 strict loopback-only policy & GV-A03 dirfd-anchored traversal — owner-approved commit); `a79432e7a680da297793b37fd967c46793bbfd98` (PR #1 merge commit on `main`) |
| **Related Blueprint Objective** | `DO-3.1` / `BE-OBJ-01` |
| **Related GV Task** | `GV-ARCH-03` (WG-1 Foundation — targeted audit correction cycle) |
| **Authoritative Approval Records** | Historical grant [`011`](../plans/011-platform-and-wg1-approval-record.md) (`0fed6d1a9f2ea82267ec2bb74417f271e4e4cfa9`, preserved); Final WG-1 Human Approval Record [`020`](../plans/020-wg1-final-human-approval-record.md) (explicit owner approval of `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` for WG-1 / M0 only, preserved); Local PostgreSQL Fallback Clarification [`021`](../plans/021-wg1-local-postgres-fallback-clarification.md) (explicit owner approval of the audited non-CI local Compose loopback fallback at `127.0.0.1:55432/postgres`) |
| **Independent Audit References** | Codex [`012`](../plans/012-wg1-independent-audit.md) & register [`015`](../plans/015-foundational-audit-reconciliation.md); Codex [`017`](../plans/017-wg1-audit-corrections-reverification.md), [`017` focused/traceability](../plans/017-codex-focused-reverification.md), [`017` addendum](../plans/017-wg1-audit-corrections-reverification-addendum.md), [`018`](../plans/018-wg1-final-targeted-reverification.md); and Final Independent Closure Report [`019`](../plans/019-wg1-independently-verified-closures.md) |
| **Status** | **Merged & Closed for WG-1 / M0** — `Independently verified` (**PASS WITH NON-BLOCKING FINDINGS** by Codex `019` at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`), **Owner-approved** (`020`), merged to `api-server` `main` (`a79432e7a680da297793b37fd967c46793bbfd98`), and verified green on `main` CI ([`47050627578`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578)) |

---

## Summary of Changes

Implemented the targeted WG-1 audit corrections for Codex findings **GV-A01**, **GV-A02**, **GV-A03**, **GV-A04**, and CI evidence gap **E-012-2** on top of `api-server` `5ec198db24d1dd245147d02e2e2bd4f93b223edc` across three sequential commits (`86fe43a` → `17afe36` → `d0db14d`). Scope remained strictly within WG-1: no M1 or domain tables/models/migrations, no Auth/Supabase/JWT code, and no hosted Supabase connections were added or executed.

### Final Independent Closure Table (per Codex [`019`](../plans/019-wg1-independently-verified-closures.md) at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`)

Verdict: **PASS WITH NON-BLOCKING FINDINGS.**

| Finding | Final Independent Status | Basis (Codex `019`) |
|---|---|---|
| **GV-A01** · PostgreSQL test isolation | **CLOSED** | Non-loopback allowlist bypass refused before engine creation in all CI modes; DNS and live checks enforce loopback; CI verified disposable lifecycle, sentinel preservation, and cleanup |
| **GV-A02** · Import boundaries | **CLOSED** | Prior closure retained; layering checks passed |
| **GV-A03** · Secret-hygiene isolation | **CLOSED** | Neither parent-substitution timing read external bytes via dirfd traversal; update 002 states exact dotenv rule and limited signature scope |
| **GV-A04** · Settings diagnostics | **CLOSED for tested settings-validation paths** | Prior closure retained; historical engine-parsing caveat tracked separately before M1 |
| **E-012-1** · Delivered evidence | **CLOSED** | Prior closure retained; live PostgreSQL outage/recovery (`200 → 503 → 200`) remains AGY self-validation |
| **E-012-2** · Image runtime evidence | **CLOSED** | CI again confirmed `container_uid=999` and `torch_absent=ok` |

### Historical Closure Status Prior to `d0db14d` (per Codex `018` at `17afe36`, preserved)

- **GV-A01:** Partially closed (merge blocker — `GV_TEST_POSTGRES_ALLOWED_HOSTS` permitted non-loopback targets outside CI and left resolved IPs unrestricted for allowlisted hostnames).
- **GV-A02:** Closed.
- **GV-A03:** Partially closed (parent-directory substitution between `lstat`/resolution and `os.open` could still read an external regular file; minor dotenv naming discrepancy noted).
- **GV-A04:** Closed for tested Pydantic settings-validation paths (historical SQLAlchemy engine-parsing caveat noted separately for before M1 credential-bearing use).
- **E-012-1:** Closed for delivered evidence (live PostgreSQL outage/recovery remains AGY self-validation).
- **E-012-2:** Closed.

## Technical Implementation Changes

### Pass 3 — Final Targeted Two-Finding Corrections (`d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`)

Addresses the two remaining independent findings reproduced by Codex in [`018`](../plans/018-wg1-final-targeted-reverification.md) against `17afe36bbe673ca7f24b0d69c991dba71e005efd`:

- **GV-A01 — Strict local-only PostgreSQL test destination policy (`tests/pg_isolation.py`, `tests/test_postgres_isolation.py`, `README.md`):**
  - Removed `GV_TEST_POSTGRES_ALLOWED_HOSTS` completely. Only loopback TCP hosts (`127.0.0.1`, `::1`, `localhost`) are accepted for both maintenance and disposable test database URLs, regardless of `CI` or environment variables.
  - Added pre-connection DNS/IP verification (`_verify_hostname_resolves_loopback_only`) so a loopback hostname resolving to any non-loopback IP address is refused before connecting.
  - Hardened `_verify_effective_connection` to require `actual_host in LOOPBACK_HOSTS` and `ipaddress.ip_address(actual_hostaddr).is_loopback` unconditionally on both maintenance and disposable connections before any DDL.
  - Retained all existing protections: zero URL query parameters, refusal of all nine `FORBIDDEN_LIBPQ_ENV_VARS`, unconditional Supabase block, loopback-equivalent comparison against `GV_DATABASE_URL`/`GV_DATABASE_MIGRATION_URL`, ownership-comment verification, and read-only developer database preservation checks.
  - Note on local fallback: locally (when `CI` is unset/falsy), unset `GV_TEST_POSTGRES_ADMIN_URL` still defaults to the loopback Compose maintenance database `127.0.0.1:55432/postgres` (never `grainvision_dev`), while in CI it must be set explicitly; the local fallback policy remains subject to owner confirmation if an explicit-only local variable is preferred.
  - Added regression tests reproducing Codex `018`'s non-loopback allowlist bypass (`CI=false`, `CI=true`, `CI=""`), hostname resolving to a non-loopback IP (`203.0.113.10`), and live non-loopback `ConnectionInfo` rejection.
- **GV-A03 — Dirfd-anchored traversal preventing parent-directory substitution (`tests/test_secret_hygiene.py`):**
  - Replaced path-based `lstat` + full-path `os.open` in `_read_worktree_file_safely` with descriptor-relative traversal anchored to an open `repo_root` directory descriptor (`O_RDONLY | O_DIRECTORY | O_CLOEXEC`).
  - Each intermediate directory component is opened relative to its verified parent descriptor using `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`, closing prior descriptors immediately; the leaf file is opened relative to the final verified parent descriptor with `O_RDONLY | O_NOFOLLOW | O_CLOEXEC` and checked with `stat.S_ISREG`. Never falls back to absolute-path opens.
  - Added deterministic regression tests (`test_hygiene_scanner_blocks_parent_directory_substitution_during_open`) reproducing parent-directory substitution both before intermediate directory open and between intermediate directory open and leaf open.
  - Exact dotenv predicate: rejects tracked files named `.env` or `.env.*` except `.env.example` (does not match `.envrc` or `.env-example`).

### Pass 2 — Connection-Override Hardening & Initial Symlink Isolation (`17afe36bbe673ca7f24b0d69c991dba71e005efd`, preserved)

- **GV-A01 (`tests/pg_isolation.py`, `tests/test_postgres_isolation.py`):** Added fail-closed rejection of all URL query parameters (`?host`, `?hostaddr`, `?port`, `?dbname`, `?service`, `?servicefile`, `?options`, `?target_session_attrs`) and nine libpq routing environment variables (`PGHOST`, `PGHOSTADDR`, `PGPORT`, `PGDATABASE`, `PGSERVICE`, `PGSERVICEFILE`, `PGSYSCONFDIR`, `PGOPTIONS`, `PGTARGETSESSIONATTRS`), canonical `URL.create(..., query={})`, disposable target URL validation (`validate_test_postgres_target_url`), and live `psycopg` `ConnectionInfo` + `SELECT current_database()` verification before DDL. *(Codex `018` verified these overrides closed and identified the remaining non-loopback allowlist gap resolved in `d0db14d`.)*
- **GV-A03 (`tests/test_secret_hygiene.py`):** Added initial symlink skip and `O_NOFOLLOW` leaf check plus safe `120000` index-symlink text scanning. *(Codex `018` verified existing symlinks and `120000` index blobs handled, and reproduced parent-directory substitution between validation and open, resolved in `d0db14d`.)*

### Pass 1 — Initial WG-1 Audit Corrections (`86fe43a207d30db8ed676f675a77b99854909fb1`, preserved)

- **GV-A01 (`tests/pg_isolation.py`, `tests/conftest.py`, `tests/test_postgres_isolation.py`, `pyproject.toml`, `.env.example`, `README.md`):** Replaced `GV_TEST_POSTGRES_URL` with `GV_TEST_POSTGRES_ADMIN_URL`, per-session `gv_test_<pid>_<hex>` database creation and `COMMENT ON DATABASE ... IS 'gv-test-run:<token>'` ownership verification, `DROP DATABASE ... WITH (FORCE)` teardown, `postgres` pytest marker, and sentinel/preservation/cleanup/refusal tests. *(Codex `017` identified query/libpq override gaps fixed in `17afe36` and allowlist gap fixed in `d0db14d`.)*
- **GV-A02 (`tests/test_layering.py`):** Resolved relative imports (`level` 1–3) against file package paths and checked qualified imported members (`from app import db`, `from ... import db`, `from . import db`) and aliased imports while retaining Ruff `TID251`. *(Independently **CLOSED** by Codex `017`/`018`.)*
- **GV-A03 (`tests/test_secret_hygiene.py`, `README.md`):** Switched to NUL-delimited `git ls-files -z` / `git ls-files -s -z` + `git cat-file --batch` scanning both index blobs and working-tree files including `requirements*.lock`, rejected tracked `.env` / `.env.*` (except `.env.example`), removed directory/suffix exclusions that hid force-added files, reported file path and rule label only, and documented the suite as a limited-pattern repository hygiene sample.
- **GV-A04 (`app/config.py`, `app/main.py`, `tests/test_settings.py`):** Enabled `hide_input_in_errors=True` on `Settings` and added sanitized `SettingsValidationError` / diagnostic helpers so startup Pydantic validation failures expose field names and error types only. *(Independently **CLOSED for tested settings-validation paths** by Codex `017`/`018`.)*
- **CI E-012-2 (`.github/workflows/ci.yml`):** Configured `GV_TEST_POSTGRES_ADMIN_URL` explicitly in `lint-and-test` and added non-root UID (`id -u != 0`) verification in `docker-build` alongside the existing `torch`-absent check. *(Independently **CLOSED** by Codex `018`.)*
- **Migrations:** Unchanged; sole revision remains `0000_baseline` (empty M0 baseline creating `alembic_version` only).

## Environment Versions

- **OS:** Linux
- **Python:** 3.12.3
- **Key Packages (hash-pinned from `requirements-dev.lock`):** `alembic==1.20.1`, `fastapi==0.165.0`, `psycopg==3.3.9`, `pydantic==2.14.4`, `pydantic-settings==2.16.3`, `pytest==8.4.2`, `ruff==0.17.6`, `sqlalchemy==2.0.58`, `uvicorn==0.55.0`
- **PostgreSQL Image:** `postgres:17-alpine` (local disposable container and GitHub Actions service; PostgreSQL 17.12 observed in CI)

## Integration Impact

- **Affected Repositories:** `PhilRice-Group-N/api-server` (test harness, startup settings diagnostics, CI workflow, README)
- **Contract / Interface Changes:** None. `GET /v1/health` and error envelope contracts are unchanged.
- **Required Action by Other Developers:** Use `GV_TEST_POSTGRES_ADMIN_URL` (pointing to a loopback `postgres` maintenance database) instead of `GV_TEST_POSTGRES_URL`; use `pytest -m "not postgres"` to run without PostgreSQL.

## Testing Results

### Post-Merge `main` CI Verification (`a79432e7a680da297793b37fd967c46793bbfd98`)

- **GitHub Actions CI (`push` to `main`):** Run [`47050627578`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578) — **`success`** (`2026-12-03T06:31:00Z`)
  - `lint-and-test` ([`144061350863`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578/job/144061350863)): `success` — Ruff lint `All checks passed!`, Ruff format `28 files already formatted`, pytest `80 passed, 1 warning in 3.21s` (SQLite WAL + PostgreSQL 17).
  - `docker-build` ([`144061351191`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578/job/144061351191)): `success` — `container_uid=999`, `torch_absent=ok`.
- **Ancestry verification:** Confirmed `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` is an ancestor of `origin/main` (`a79432e7a680da297793b37fd967c46793bbfd98`).

### Pass 3 — Final Verification & Self-Validation (`d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`)

- **AGY Self-Validation:**
  - `ruff check .` → `All checks passed!`; `ruff format --check .` → `28 files already formatted`
  - `pytest -v` → **80 passed, 0 skipped, 0 failed** (`pytest -v -m "not postgres"` → **74 passed, 6 deselected**; `pytest -v -m postgres` → **6 passed, 74 deselected**)
  - Staged-index hygiene check (`pytest -v tests/test_secret_hygiene.py`) → **7 passed**
  - Container image build and runtime checks: `docker build` → exit 0; `id -u` → `container_uid=999`; `torch` check → `torch_absent=ok`
- **Codex Independent Verification ([`019`](../plans/019-wg1-independently-verified-closures.md), `7365285`):**
  - Independently reproduced Ruff clean (28 files), **74 non-PostgreSQL tests passed** (6 deselected, 1 Starlette warning), GV-A01 non-loopback/DNS/live-metadata refusals, and GV-A03 both parent-directory substitution timings.
  - Independently inspected GitHub Actions CI run [`47048406328`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328) at exact head `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` (`lint-and-test` [`144053846076`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328/job/144053846076): `success`, hash-locked install + **80 passed** including 6 PostgreSQL 17.12 tests; `docker-build` [`144053845737`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328/job/144053845737): `success`, UID 999, `torch` absent).
  - Final independent verdict: **PASS WITH NON-BLOCKING FINDINGS**. (Note: historical live PostgreSQL outage/recovery `200 → 503 → 200` remains AGY self-validation only.)
- **Final Human Approval:** Recorded verbatim in [`020-wg1-final-human-approval-record.md`](../plans/020-wg1-final-human-approval-record.md) for WG-1 / M0 at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` only.

### Pass 2 — Preserved Evidence (`17afe36bbe673ca7f24b0d69c991dba71e005efd`, independently reviewed in Codex `018`)

- **AGY Self-Validation:** Fresh venv hash-locked install + `pip check` (`No broken requirements found.`); `ruff check .` + `ruff format --check .` (28 files); `pytest -v` (**74 passed**: 68 non-postgres + 6 postgres); SQLite and disposable PostgreSQL `alembic upgrade head` (`['alembic_version']` only) and `downgrade base`; disposable PostgreSQL health outage/recovery (`200 → 503 → 200`, leaving `gv-api-postgres` untouched); Docker build, `container_uid=999`, `torch_absent=ok`.
- **GitHub Actions CI (independently inspected by Codex `018`):** [`https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144) — `success` (`lint-and-test` [`144045285806`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144/job/144045285806), `docker-build` [`144045286111`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144/job/144045286111)).
- **Codex `018` Independent Verdict:** `REQUIRED CORRECTIONS BEFORE APPROVAL` (GV-A01 non-loopback allowlist and GV-A03 parent-directory substitution reproduced; GV-A02, GV-A04 tested paths, E-012-1 delivered evidence, E-012-2 closed).

### Pass 1 — Preserved Evidence (`86fe43a207d30db8ed676f675a77b99854909fb1`, independently reviewed in Codex `017`)

- **AGY Self-Validation:** Fresh venv hash-locked install + `pip check`; Ruff clean (28 files); `pytest -v` (**50 passed**: 44 non-postgres + 6 postgres); SQLite and disposable PostgreSQL baseline migrations (`['alembic_version']` only); disposable PostgreSQL health `200 → 503 → 200`; Docker build, `container_uid=999`, `torch_absent=ok`.
- **GitHub Actions CI (independently inspected by Codex `017`):** [`https://github.com/PhilRice-Group-N/api-server/actions/runs/47042394397`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47042394397) — `success` (`lint-and-test` [`144033730367`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47042394397/job/144033730367), `docker-build` [`144033730770`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47042394397/job/144033730770)).
- **Codex `017` Independent Verdict:** `REQUIRED CORRECTIONS BEFORE APPROVAL` (GV-A01 query/libpq overrides and GV-A03 tracked symlinks reproduced).

- **Evidence Class:** `Software Fixtures` (independently verified by Codex `019` with non-blocking findings; live PostgreSQL outage/recovery remains AGY self-validation)

## Known Issues & Accepted Non-Blocking Limitations

- `fastapi.testclient.TestClient` emits one upstream `StarletteDeprecationWarning` (`Using httpx with starlette.testclient is deprecated; install httpx2 instead`).
- GitHub Actions logs a runner annotation regarding Node.js 20 deprecation on `actions/checkout@v4` and `actions/setup-python@v5`.
- `tests/test_secret_hygiene.py` is intentionally a limited-pattern repository hygiene sample (five signature regexes plus `.env` and `.env.*` except `.env.example`), not a comprehensive secret-scanning guarantee.
- As noted in Codex `017`/`019`, a malformed database URL with an accepted scheme (`sqlite:`/`postgresql+psycopg:`) can still reach SQLAlchemy URL parsing outside the tested Pydantic validation paths; this minor **GV-A04 engine-parsing caveat** remains tracked as a required item to address before credential-bearing M1 integration.
- **Resolved local PostgreSQL fallback policy (`021`):** Local non-CI test runs in `tests/pg_isolation.py` retain the audited loopback Compose maintenance fallback (`127.0.0.1:55432/postgres`) when `GV_TEST_POSTGRES_ADMIN_URL` is unset (CI requires explicit configuration). Owner Clarification [`021`](../plans/021-wg1-local-postgres-fallback-clarification.md) explicitly approves retaining this non-CI fallback as a narrow clarification of [`020`](../plans/020-wg1-final-human-approval-record.md), with strict loopback-only policy, disposable-DB ownership verification, ordinary dev DB and hosted Supabase protection, connection-override and cleanup restrictions, explicit CI configuration, and no silent SQLite substitution remaining mandatory (and no additional remote PostgreSQL destinations authorized).
- Live PostgreSQL outage/recovery (`200 → 503 → 200` on a disposable container) remains AGY self-validation; CI exercised the disposable PostgreSQL 17.12 lifecycle, sentinel, and cleanup tests.
- Hosted Supabase connections, M1 domain tables, and Auth/JWT verification were intentionally not executed (out of scope for WG-1).

## Remaining Work

- **WG-1 / M0 is closed** on `api-server` `main` (`a79432e7a680da297793b37fd967c46793bbfd98`, `main` CI [`47050627578`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578) passed), with all WG-1 owner decisions resolved (`011`, `020`, `021`).
- Address the tracked `GV-A04` engine-parsing caveat prior to credential-bearing M1 integration.
- M1 implementation, hosted Supabase initialization, and Gate 0 / Gate 1 remain unauthorized and open (unfinished M1 design `016` remains preserved on open PR #2 / `docs/foundational-audit-reconciliation`).

## Related Architecture Documents

- [`../architecture/README.md`](../architecture/README.md)
- [`../architecture/backend-structure.md`](../architecture/backend-structure.md)
- [`../architecture/configuration-and-environments.md`](../architecture/configuration-and-environments.md)
- [`../architecture/testing-strategy.md`](../architecture/testing-strategy.md)
- [`../database/migration-strategy.md`](../database/migration-strategy.md)
- [`../plans/011-platform-and-wg1-approval-record.md`](../plans/011-platform-and-wg1-approval-record.md)
