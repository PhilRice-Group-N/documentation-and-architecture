# 018 — WG-1 final targeted independent re-verification

**Reviewer** Codex · **Date** 2026-12-03

**Verdict — REQUIRED CORRECTIONS BEFORE APPROVAL.** The correction rejects the original PostgreSQL URL override and skips existing symlinks. Two targeted checks still fail the boundaries under review. The PostgreSQL test harness permits a non-loopback allowlist outside CI, and the hygiene scanner can read outside the checkout if an intermediate directory changes between validation and opening. Both results were reproduced with synthetic inputs.

## Reviewed revisions and PRs

| Item | Verified revision and status |
|---|---|
| [Backend PR #1](https://github.com/PhilRice-Group-N/api-server/pull/1) | Open, unmerged. Head `17afe36bbe673ca7f24b0d69c991dba71e005efd` on `fix/wg1-audit-findings`, base `5ec198db24d1dd245147d02e2e2bd4f93b223edc` on `main`. GitHub reported mergeable |
| Backend review delta | `86fe43a207d30db8ed676f675a77b99854909fb1` → `17afe36bbe673ca7f24b0d69c991dba71e005efd`. Changed only `tests/pg_isolation.py`, `tests/test_postgres_isolation.py` and `tests/test_secret_hygiene.py` |
| [Documentation PR #3](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/3) | Open, unmerged. Head `5f348d43fc9c6b8314fcd465ac41ecbc23863ecd` on `docs/wg1-audit-corrections-update`, base `33e6e46390d20383307d7727cf00c0cbd68ddf35` on `main`. The connector returned `mergeable=false` even though the named base is an ancestor locally. Recheck remote mergeability before integration |
| [Actions run 47045845144](https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144) | Retrieved by the exact backend PR head SHA. Both job logs show the PR merge revision `23fe52e` with the expected head and base. The local merge produces the exact correction-head tree |

## Targeted findings

### GV-A01 — Partially closed, merge blocker

**Original connection override closed.** In an isolated checkout of `86fe43a`, the URL guard accepted synthetic loopback and maintenance database fields even though SQLAlchemy’s psycopg arguments selected a different hostname and database. At `17afe36`, the same input and each of the nine listed libpq environment overrides raised `pytest.UsageError` before engine creation. The probe used a reserved hostname, and no connection was opened. The correction constructs query-free canonical maintenance and test URLs, revalidates the disposable name, checks the effective host, port and database before fixture DDL, and verifies the run’s ownership comment before reset and drop. The committed mock tests for rejected live destinations passed locally. The normal lifecycle, sentinel and cleanup tests passed against the disposable CI service.

**Remaining supported external target.** In `tests/pg_isolation.py:163–185`, `GV_TEST_POSTGRES_ALLOWED_HOSTS` permits non-loopback targets without requiring CI. In `_verify_effective_connection` at lines 274–333, the loopback branch checks the resolved IP, while the allowlisted branch checks the hostname string and leaves the resolved IP unrestricted. With `CI=false`, a reserved hostname on the allowlist passed URL validation. Simulated driver metadata with that same hostname, a non-loopback documentation IP, and the expected port and maintenance database also passed the live check. No endpoint was contacted and no DDL ran. An accepted configuration with reachable credentials can therefore direct the fixture's create/comment/drop cycle to a non-disposable server. Ownership checks still protect the database name during ordinary reset and drop, but do not establish that the server was authorized. The literal Supabase hostname filter does not prove where an allowed alias resolves.

**Required correction.** Enforce the recorded disposable-local destination policy. The current Actions workflow uses loopback, so it requires no off-loopback exception. If an exception is retained, require corresponding human authorization and bind it to an explicitly provisioned disposable CI destination rather than an unrestricted hostname supplied in the environment. Add a regression for refusal outside the approved destination policy and verify the same policy on maintenance and disposable connections. The previous report also identified the local fallback to the developer Compose server. The fallback still exists, and the original handoff and reconciliation register differ on whether local setup must be explicit. Use an explicit disposable test endpoint, or record the owner’s decision on the intended fallback policy.

### GV-A03 — Partially closed, path substitution reproduced

**Existing symlinks handled.** In a synthetic Git checkout, `86fe43a` read a tracked symlink’s external target and classified the synthetic data. `17afe36` skipped the same leaf link and an intermediate directory link already present when scanning began. The committed tests passed for absolute paths, parent traversal, existing leaf and directory symlinks, force-added files and index blobs. The Git mode `120000` test confirmed that the scanner inspects raw symlink target text without dereferencing it or emitting the synthetic matched value.

**Parent directory substitution remains material.** In `tests/test_secret_hygiene.py:105–148`, the scanner checks each component with `lstat` and resolves the path, then opens the full path. `O_NOFOLLOW` protects the final component on Linux. A deterministic test double changed only the immediate parent between the last check and the real open, inside a temporary synthetic repository. The final component remained a regular file, so the descriptor check passed and the function returned the external fixture bytes. This reaches the working-tree read boundary despite the earlier containment check. The failure affects checkouts whose paths can change during scanning. The normal Actions checkout did not exercise this case.

**Required correction.** Anchor traversal at an open repository directory descriptor and open each intermediate component relative to the verified parent with no-follow directory semantics. Open the leaf relative to that parent and retain the regular-file descriptor check. Add a regression for substitution during opening. Keep the current limited signature scope. The previous minor dotenv discrepancy remains separate: the predicate recognizes `.env` and `.env.*` except `.env.example`. Update 002 describes all `.env*`; use the exact predicate in the documentation or align the check with the recorded policy.

## Consolidated closure

| Original item | Disposition at `17afe36` | Evidence |
|---|---|---|
| GV-A01 | **PARTIALLY CLOSED** | Original query override, named environment options and ordinary ownership lifecycle verified. The unrestricted non-loopback allowlist remains a merge blocker |
| GV-A02 | **CLOSED** | Static import-boundary tests passed locally and in CI. No relevant code changed |
| GV-A03 | **PARTIALLY CLOSED** | Existing symlink and raw-index cases pass. The parent-substitution read was reproduced locally. The limited dotenv naming discrepancy remains minor |
| GV-A04 | **CLOSED for tested settings-validation paths** | Startup validation diagnostics regression passed locally and in CI. The historical engine-parsing caveat remains outside this scoped closure. No settings code changed |
| E-012-1 | **CLOSED for delivered evidence** | CI logs confirm hash-locked install, PostgreSQL fixtures and image results. Live PostgreSQL outage/recovery remains AGY self-validation |
| E-012-2 | **CLOSED** | GitHub image job recorded `container_uid=999` and `torch_absent=ok`. Workflow unchanged in the second cycle |

## Verification evidence and limitations

- **Reproduced locally.** At the exact correction SHA, Ruff lint passed and all 28 files were correctly formatted. The full non-PostgreSQL suite passed **68 tests**, with six deselected and one upstream Starlette warning. As in the 017 addendum, a periodic asyncio timer let the existing TestClient suite complete inside the sandbox without changing assertions or repository files. A direct targeted selection passed **65 tests**, with the HTTP TestClient cases omitted. The comparison and boundary probes above used disposable Git directories, synthetic file content and mocked connection metadata.
- **Independently inspected in CI.** The lint/test job installed the hash-pinned dependencies, ran Ruff and reported **74 passed, one warning**, including all six PostgreSQL cases on PostgreSQL 17.12, both baseline migrations, current health cases, adjacent sentinel, the CI-created developer-shaped database and teardown. The developer-shaped test covers one fixture lifecycle with read-only comparisons. CI does not establish that an existing workstation developer database was preserved across a full run. The image job built the image and measured UID 999 and no PyTorch. [Lint/test log](https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144/job/144045285806) · [Docker log](https://github.com/PhilRice-Group-N/api-server/actions/runs/47045845144/job/144045286111)
- **AGY self-validation and local limits.** Update 002 reports a local clean install, the separate six-case PostgreSQL lane, developer-database preservation, live PostgreSQL health 200 → 503 → 200 in a disposable container, and Docker results. This sandbox denied the Docker socket and the temporary PostgreSQL TCP bind. CI covered the live database lifecycle, migrations and image findings, so no elevated access was needed for the remaining targeted probes. The existing developer database, container and volume were untouched. No hosted Supabase connection was made.

## Approval traceability and merge recommendations

The [approval traceability assessment](017-codex-focused-reverification.md) stands. All 14 components have a recorded authorization basis, and no unauthorized product feature was identified. [Record 011](011-platform-and-wg1-approval-record.md) records the limited WG-1 grant. Full architecture and database designs remain proposed, and the metadata distinctions in 017 still need clarification. The standalone original owner approval was unavailable. If primary evidence still leaves the legacy acceptance wording unresolved, record whether WG-1 health is DB/Alembic only and whether the storage interface, storage readiness and lease clock helper are deferred. Treat the PostgreSQL local-default clarification above separately from any expansion to external infrastructure.

- **Backend PR #1 — hold.** Resolve the two reproduced boundary failures and verify the final head. The project owner must still approve that exact revision for merge.
- **Documentation PR #3 — hold for targeted evidence corrections.** Preserve both AGY self-validation runs. Qualify the claim that the scanner never opens external paths, state the effective PostgreSQL allowlist and dotenv behavior, and link the independent audit with its actual verdict. Resolve the missing references to reports 012 and 015 from this PR tree, and use `testing-strategy.md` for the broken testing link. Confirm remote mergeability when the documentation PR is updated. No specification status change is part of these corrections.

## Preserved audit records

The original [report 017](017-wg1-audit-corrections-reverification.md) and [validation addendum](017-wg1-audit-corrections-reverification-addendum.md) were restored from their saved session responses. The [separate focused report and approval traceability assessment](017-codex-focused-reverification.md) was recovered from the local documentation checkout and preserved byte-for-byte. Their historical verdicts and evidence limitations are retained. This report records the newer evidence separately. The files are saved on `review/wg1-final-targeted-reverification`, based on `99d4b8504c671d7703f973aa5fe4671f60b6b2af`, where the original audit register and traceability references are available. M1 and later work remain outside this review.
