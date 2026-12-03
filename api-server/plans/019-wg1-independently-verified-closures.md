# 019 — WG-1 independent closure of GV-A01 and GV-A03

**Reviewer** Codex · **Date** 2026-12-03  
**WG-1 technical verdict — PASS WITH NON-BLOCKING FINDINGS.** Both failures identified in report 018 are closed at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`. Backend PR #1 is ready for human review of the final SHA and the outstanding scope decisions.

## Reviewed revisions

| Item | Evidence |
|---|---|
| Backend PR #1 | Head `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` on `fix/wg1-audit-findings`, base `5ec198db24d1dd245147d02e2e2bd4f93b223edc`. GitHub reported open, unmerged and mergeable |
| Review delta | `17afe36bbe673ca7f24b0d69c991dba71e005efd` → `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`. Three test files and the backend README changed |
| Documentation | Update 002 at `dd869d97c8f727079768d866fcc0411b80816add` (PR #3), approval reconciliation at `6f99b785f3aaae23d37bd20cfe53c58717e706e3` (PR #5), and audit preservation at `9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16` (PR #4). All were open and unmerged |
| Previous independent verdict | [018](018-wg1-final-targeted-reverification.md) at `9e9e9cb`, **REQUIRED CORRECTIONS BEFORE APPROVAL** for the prior SHA |

## Independent reproduction and CI

- **GV-A01.** Using a reserved hostname, documentation IP and simulated driver metadata, I reproduced the old acceptance of non-loopback maintenance and disposable URLs through the legacy allowlist. At the correction SHA, the same input was refused in all three CI modes tested, before lookup or engine creation. Mixed DNS results containing a non-loopback address were refused. Simulated non-loopback live metadata was refused before SQL and the loopback control passed. The shared URL guard now enforces loopback for both URL types. The existing query/environment restrictions and ownership checks are intact. No database connection or DDL was needed for the independent probes. The committed cases for the legacy allowlist, DNS refusal and live-metadata checks also passed.
- **GV-A03.** In temporary synthetic directories, I reproduced the earlier external-byte read by replacing the parent directory at the leaf-open boundary. At the correction SHA, substitution before opening the parent returned no bytes. Substitution after opening the parent returned only the original synthetic file through the pinned directory descriptor. Traversal opens each child relative to its verified parent with no-follow flags and checks that the leaf descriptor is a regular file. Both committed timing cases and the raw Git index symlink test passed.
- **Local regression suite.** Ruff lint passed and 28 files were correctly formatted. The non-PostgreSQL suite passed **74 tests**, with six deselected and one Starlette warning. As in report 018, an external periodic asyncio timer allowed TestClient to complete inside the sandbox without changing the checkout or its assertions.
- **Remote CI.** Retrieved [run 47048406328](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328) by the exact correction head. Both jobs checked out synthetic merge `79b40851e3f2d25465a0e13f5aaa91edb4514932` with the cited head and base. The local merge calculation yielded the same tree as the correction head. The lint/test log shows hash-locked installation and **80 passed** on the dual-engine run, including six PostgreSQL tests on 17.12 and the new regression cases. The image job measured UID 999 and confirmed PyTorch was absent. [Lint/test job](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328/job/144053846076) · [Docker job](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328/job/144053845737)

## Closure table

| Finding | Final status | Basis |
|---|---|---|
| GV-A01 · PostgreSQL test isolation | **CLOSED** | The original non-loopback allowlist reproduction is refused before engine creation. DNS and live checks enforce loopback. CI verified the normal disposable lifecycle, sentinel preservation and cleanup |
| GV-A02 · Import boundaries | **CLOSED** | Prior classification retained. The layering checks passed |
| GV-A03 · Secret-hygiene isolation | **CLOSED** | Neither timing of the parent substitution read external bytes. Update 002 now states the exact dotenv naming rule and limited signature scope |
| GV-A04 · Settings diagnostics | **CLOSED for tested settings-validation paths** | Prior classification retained. The engine-parsing caveat remains separate |
| E-012-1 · Delivered evidence | **CLOSED** | Prior classification retained. The historical live outage/recovery result is AGY self-validation |
| E-012-2 · Image runtime evidence | **CLOSED** | Prior classification retained. Latest CI again confirmed UID 999 and no PyTorch |

## Limitations and approval records

- The local Compose maintenance fallback remains when local configuration is absent. CI requires an explicit URL. The approval index correctly leaves the local fallback policy pending. This is an owner policy decision separate from the closed non-loopback defect. CI exercised its disposable service, including the developer-shaped database preservation test around one fixture lifecycle. No independent live PostgreSQL or Docker run was performed locally, and no developer or hosted database was contacted.
- The scanner remains a five-signature hygiene sample. Its dotenv predicate covers `.env` and `.env.*` with the `.env.example` exception. The historical broader wording is reconciled in update 002. The targeted filesystem result concerns the reviewed Linux descriptor traversal and symlink substitutions inside the checkout.
- Update 002 keeps AGY self-validation separate from prior independent verdicts and links the preserved reports at exact revisions. PR #4 contains the original report 017, its validation addendum, the separate focused traceability assessment and report 018. Their historical verdicts remain intact. [Update 002 PR](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/3) · [Audit preservation PR](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/4)
- The approval index correctly treats [011](011-platform-and-wg1-approval-record.md) as the existing authority for the local WG-1 scaffold and empty M0. Its source bytes match `0fed6d1`. The index separates that authorization from implementation, verification and merge approval. No separate explicit owner resolution was supplied in the reviewed records or PR discussions for DB/Alembic-only health, deferral of the storage interface, storage readiness and lease clock helper, or the local PostgreSQL default. The index correctly marks those items and the final merge decision pending. M1, the broader designs and the gates have no new approval. [Approval reconciliation PR](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/5)
- Before documentation integration, link this report from the index and update 002 without superseding the historical verdict text. A local merge simulation of PR #2’s reconciliation branch and PR #5 reproduced a content conflict in `api-server/architecture/README.md`. Preserve both the existing reconciliation references and the new approval metadata when integrating the branches. For PR #3, the connector reported `mergeable=false` while the pinned branch merged cleanly in a local simulation. Verify the current remote state before integration.

There are no remaining technical corrections required for the two reproduced WG-1 blockers. Final owner scope and merge decisions are separate from this independent verification.
