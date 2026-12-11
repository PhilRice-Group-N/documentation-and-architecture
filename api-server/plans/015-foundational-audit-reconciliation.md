# 015 — Foundational Audit Reconciliation Register

> **Status: RECONCILIATION REGISTER.** Maintained by Claude (Planner). Tracks every finding in the Codex independent reports [`012`](012-wg1-independent-audit.md), [`013`](013-database-final-verification.md) and [`014`](014-supabase-and-m1-readiness-audit.md), which are preserved verbatim and are authored by **Codex**. A finding is **Closed** only after Codex verifies the correction; nothing in this file closes a finding on its own. Gate 0 and Gate 1 remain **not passed**.

## 1. Report provenance

| Report | Codex verdict | Reviewed revisions (per report) | SHA-256 of report file |
|---|---|---|---|
| 012 WG-1 implementation audit | **REQUIRED CORRECTIONS BEFORE APPROVAL** | `api-server` `5ec198d`; blueprint `4cc303d`; docs `d50cb94` (cached `origin/main` `705402a`) | `6207a35c7b8abe6f18222c12ff0f4c594de75a8dbc304465d931af214c3a7ab1` |
| 013 Database revision 3 final verification | **VIABLE WITH REQUIRED REVISIONS** | docs `8a012f2` (r3), compared with `fc77448`, `ee34107`, `0fed6d1`, `705402a`, `d50cb94` | `0228ccc0861c92001cb14dbcfd2bfa956fb0749b36ebe9ed6803c6a9e8eb5eb3` |
| 014 Supabase and M1 readiness | **NOT READY** | `ee34107`, `0fed6d1`, `705402a`, `d50cb94`; backend `5ec198d` | `33e8a5c6102003cc78a3ac581a831ae23a70b45c570b15a85ac77d6baf3fa3e1` |

### Reviewed versus current repository state (checked 2026-12-03, after `git fetch`)

| Repository | Reviewed by Codex | Current | Difference |
|---|---|---|---|
| `project-blueprint` | `main` `4cc303d` | `main` `4cc303d8baee68ce56d3505f91c78cf3b560929d` | None |
| `api-server` | `5ec198d` (local `feat/backend-foundation`) | `origin/main` = `origin/feat/backend-foundation` = `5ec198db24d1dd245147d02e2e2bd4f93b223edc`; no open PRs | None |
| `documentation-and-architecture` | `d50cb94` on `docs/wg1-backend-foundation-update`; cached `origin/main` `705402a` | PR #1 **merged** 2026-12-03T04:36Z as `33e6e46390d20383307d7727cf00c0cbd68ddf35`; branch deleted | Merge tree is identical to `d50cb94` (`git diff d50cb94 33e6e46` is empty). No content difference |

Codex could not reach GitHub. CI evidence that Codex recorded as "reported, not authenticated" can now be checked with `gh`. Runs [47035957035](https://github.com/PhilRice-Group-N/api-server/actions/runs/47035957035) (`main`) and [47035957475](https://github.com/PhilRice-Group-N/api-server/actions/runs/47035957475) (`feat/backend-foundation`) both have `headSha` `5ec198d…` and conclusion `success`, with jobs `lint-and-test` and `docker-build` both `success`. Claude inspected this; Codex did not reproduce it.

## 2. Classification key

| Class | Must be fixed before |
|---|---|
| **A** | WG-1 approval |
| **B** | M1 authorization (dispatch of the identity slice) |
| **C** | M2 (capture schema) |
| **D** | M3 (analysis schema and worker) |
| **E** | Later: M4 device sync, Gate 3A research, hosted integration, hardware |

Status values: **Open** → **Correction in progress** → **Correction drafted** (awaiting Codex) → **Closed** (Codex verified) / **Awaiting human decision**.

## 3. Register

### A. Must fix before WG-1 approval

| ID · sev. | Affected | Responsible | Required correction | Milestone | Acceptance criteria | Status | Verification |
|---|---|---|---|---|---|---|---|
| **GV-A01** · MAJOR (012) | `api-server` `tests/conftest.py`, `compose.yaml`, README | AGY | Tests create, own and drop a per-run disposable PostgreSQL database on an explicitly configured, loopback-only test server. They refuse unsafe targets **before connecting**. Teardown never runs DDL on any database the run did not create | WG-1 approval; M1 validation | Developer DB `alembic_version` and data unchanged after the full suite; adjacent sentinel DB unchanged; refusal (no connection attempted) for Supabase hosts, non-loopback hosts, the dev URL and missing config; regression tests in CI | Handed to AGY | Codex reproduces sentinel and refusal tests; CI run at the corrected SHA |
| **GV-A02** · MAJOR (012) | `api-server` `tests/test_layering.py` | AGY | Resolve relative imports against the file's package. Treat `from X import Y` as importing both `X` and `X.Y`. Cover `import X as Z` and `from . import db` forms | WG-1 approval | The two router→DB bypass forms Codex demonstrated are detected; all existing fixtures still detected; legitimate sibling imports allowed; the real app still passes | Handed to AGY | Codex runs the focused tests and its own bypass probes |
| **GV-A03** · MINOR (012) | `api-server` `tests/test_secret_hygiene.py` | AGY | NUL-delimited `git ls-files -z`. Scan **index** content (`git cat-file --batch` on staged blobs) as well as the working tree. Include lockfiles. Reject tracked non-template dotenv files. Report file name and rule label only. Describe it as a limited hygiene sample | Codex: non-blocking for WG-1. Fixed in this cycle on the owner's instruction | Synthetic tests: non-ASCII path, staged/worktree mismatch, force-added ignored file, lockfile; no secret value in failure output | Handed to AGY | Codex runs the synthetic cases |
| **E-012-1** evidence gap (012) | WG-1 evidence | AGY | Clean hash-locked install in a fresh venv; local PostgreSQL 17 outage/recovery 200→503→200; image effective UID; `torch` absent | WG-1 approval | Real command output recorded in update 002 | Handed to AGY | Codex reproduces what its sandbox allows and labels the rest as inspected |
| **E-012-2** evidence gap (012) | `.github/workflows/ci.yml` | AGY | Assert the container's effective UID ≠ 0 in the `docker-build` job | WG-1 approval (recommended) | CI log shows the UID assertion passing | Handed to AGY | CI run URL |

### B. Must fix before M1 authorization

| ID · sev. | Affected | Responsible | Required correction | Milestone | Acceptance criteria | Status | Verification |
|---|---|---|---|---|---|---|---|
| **GV-C01** · BLOCKER (014) | `database/security-and-asset-storage.md`, `database/migration-strategy.md`, 010 §7 | Claude | Login principal plus group role, explicit operation-specific RLS policies, minimal grants including `alembic_version` read, no ownership or bypass for runtime, audit protection, verification against real principals | M1 design | [`016`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/f588089c595004cca6b171b81f24f8ea6c51f6d8/api-server/plans/016-corrected-m1-implementation-readiness.md) §3 matrix and §3.6 cases (preserved on `docs/foundational-audit-reconciliation`, PR #2); consolidated specs updated | Correction drafted | Codex re-verification; then M1 implementation tests (016 §11.2) |
| **GV-C02** · BLOCKER (014) | 010 §5.2, `architecture/authentication-and-authorization.md` §6.1b | Claude | Durable provisioning: operation identity, provider correlation, roll-forward, no compensation after ambiguity, terminal/pending/recovery paths, access only after verified mapping | M1 design | 016 §§2.3, 4, 5. **New table requires M1-D4** | Correction drafted. Awaiting human decision (M1-D4, M1-D5) | Codex re-verification; fault-injection tests (016 §11.4) |
| **GV-C03** · MAJOR (014) | auth spec §§6.1a–b/6.2, data dictionary §7.A, 010 §5.3 | Claude | Lifecycle (local-first deactivation, provider-only drift, logout vs token lifetime), bootstrap with provider verification and serialization, last-admin recovery | M1 design | 016 §6 | Correction drafted. Awaiting M1-D8 | Codex re-verification; tests 016 §11.5–6 |
| **GV-C04** · MAJOR (014) | `architecture/api-design.md` §7.3, auth spec §§6.1–6.2/10, data dictionary §7.K | Claude (contract); Frontend + QA (fixtures) | Pin M1 routes, DTOs, errors, idempotency, replay, field mutability, failure-audit semantics | M1 contract | 016 §§2.2, 9 | Correction drafted. Awaiting M1-D6. Frontend/QA fixture agreement **not yet obtained** | Codex re-verification; frontend fixture sign-off |
| **GV-C05** · MAJOR (014) | auth spec §6.1a | Claude | Explicit claims, algorithms, `kid`, cache and refresh bounds, failure rules, revocation latency, test matrix | M1 verifier | 016 §7 | Correction drafted | Codex re-verification; test matrix (016 §11.3) |
| **GV-A04** · MINOR (012) | `api-server` `app/config.py`; `architecture/configuration-and-environments.md` | AGY (code, this cycle); Claude (spec) | Never emit Pydantic input values in diagnostics; scope the redaction claim to tested paths | Before M1 credential-bearing settings | Synthetic-secret test over startup stderr and structured diagnostics | Handed to AGY (small, existing WG-1 code); spec wording updated | Codex |
| **GV-C06** · MINOR (014), part 1 | 010 §§9–11, 009, `migration-strategy.md`, `supabase-integration.md` | Claude | One dispatch baseline: existing project, M1-only scope, role setup in M1, `verify-full` TLS | M1 dispatch (documentation) | Consolidated specs updated; 010 marked superseded where it conflicts | Correction drafted | Codex re-verification |

### C. Must fix before M2

| ID · sev. | Affected | Responsible | Required correction | Acceptance criteria | Status |
|---|---|---|---|---|---|
| **GV-B01** · MAJOR (013); residual of CX-R07 | 002 §7.C, `data-dictionary.md` §7.C `capture_sessions` | Claude (spec), then AGY | Add an explicit `CHECK (created_by_device_id IS NULL OR (device_id IS NOT NULL AND device_id = created_by_device_id))` presence requirement | Both engines reject NULL and mismatched device IDs for device-created sessions; staff replay allowed; staff and second-device access denied | Resolved in the M2 design ([`027`](027-m2-capture-decision-record.md) D5); implemented as `ck_capture_sessions_device_creator` in api-server#38 (`0002_capture`) |

### D. Must fix before M3

| ID · sev. | Affected | Responsible | Required correction | Acceptance criteria | Status |
|---|---|---|---|---|---|
| **GV-B02** · MAJOR (013); residual of CX-R08, CX-15 | 002 §§7.D/10.3/11.2, 003 §§8.3–8.5, `constraints-and-scientific-integrity.md` §11.2 | Claude (spec), then AGY | Outcome-specific `error_message` nullability. Each attempt closes atomically exactly once (success and lease expiry without a message); later mutation rejected | All outcomes close exactly one attempt on both engines; second edits fail; a lost fence has no effect | Open, deferred |
| CX-R02 note (013) | 003 §8.3 SQL sketches | AGY at M3 | Implement the prose transaction control flow, not the successive-statement sketches | WG-6 fault tests | Open (implementation note) |
| CX-21 (013) | Conditioned masks / eligibility | Owner + AI Engineer | OD-04, OD-05/REC-4 | Decisions recorded | Awaiting human decision |
| OD-03, OD-14 (013 milestone list) | Mask storage, provenance enums | Owner + AI Engineer | Decide before M3 | Decisions recorded | Awaiting human decision |

### E. Later milestones and gates

| ID | Affected | Required correction or decision | Milestone | Status |
|---|---|---|---|---|
| **GV-B03** · MAJOR (013); residual of CX-06 | 002 §7.I `instance_reference_matches` | Bind `predicted_instance_id` to the evaluated sealed run's admissible set (or the OD-04 conditioned source) | M5 / Gate 3A match import | Open, deferred |
| CX-09 (013) | Offline new lots, calibration events | OD-16 | M4 | Awaiting human decision |
| CX-10 (013) | Device token semantics | OD-17 (device authentication) | M4 (WG-4b) | Awaiting human decision |
| CX-12 (013) | Abstention and mask protocol | OD-18 (adviser) | Gate 3A | Awaiting human decision |
| CX-R09 / CX-14 (013) note | Hosted backup lock and bucket restore | Shared maintenance lock across entry points; DB + bucket restore evidence; OD-10 | Before purge / research backups | Open (later evidence) |
| GV-C06 part 2 (014) | Hosted initialization | Sanitized hosted evidence (014 "Evidence required before hosted integration" items 1–4) | Hosted initialization (separate written authorization) | Open |
| SB-05 | Research data rights and plan | Owner + adviser | Before any real research upload | Awaiting human decision |
| SB-06 | Offline human authentication (Hybrid Bridge lab host) | Decision | Before the relevant Gate 2 integration | Awaiting human decision |
| Mask reuse, kernel eligibility | OD-04, OD-05, REC-4 | — | M3 / Gate 3A | Awaiting human decision |
| Hardware qualification | Blueprint gates (optics, Pi) | Hardware/adviser sign-off | Hardware gates | Open (outside backend) |
| 012 observation | Blueprint README names `PhilRice-Group-N-CITU` | Blueprint owner to align the org name | Any time (blueprint change; not made here) | Open, reported |

## 4. Documentation inconsistencies corrected in this cycle

| Item | Correction |
|---|---|
| `architecture/README.md` status said "`api-server` no commits yet" and WG-1 "not yet implemented"; independent review row was stale | Updated to: WG-1 implemented and self-validated at `5ec198d`; Codex 012 required corrections; corrections in progress |
| `database/migration-strategy.md` M1 row (`gv_app NOLOGIN` + password) and hosted step 3 | Replaced by the `gv_runtime` / `gv_api` design (016 §3) |
| `database/security-and-asset-storage.md` "RLS on with no policies" | Replaced by explicit runtime policies (016 §3.3) |
| `architecture/authentication-and-authorization.md` §§6.1a–6.1b, §10 rows | Point to 016 §§5–7; "rejected tokens recorded in `audit_events`" corrected to logs only |
| `architecture/supabase-integration.md` §7.1 `sslmode=require`; §11 step 11 | `verify-full` + root certificate; role creation per 016 §3.4 |
| `architecture/api-design.md` §7.3, §11 | M1 identity routes and error codes per 016 §9 |
| `data-dictionary.md` §§7.A, 7.K | Revised `users`, `audit_events` rules, proposed `account_provisioning` (pending M1-D4) |

Plans 002–011 are historical and are not rewritten.

## 5. Decisions required for M1 (summary; full cards in the cycle's final report)

M1-D1 corrected tables · M1-D2 PD-04 (M1 portion) · M1-D3 restricted role, RLS, `gv` schema · M1-D4 `account_provisioning` table (+1 table) · M1-D5 server-side account creation · M1-D6 identity routes (OD-B01 M1 portion) · M1-D7 WG-4 split · M1-D8 bootstrap and recovery · M1-D9 local-only M1 scope. Details: [`016`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/f588089c595004cca6b171b81f24f8ea6c51f6d8/api-server/plans/016-corrected-m1-implementation-readiness.md) §12 (preserved on `docs/foundational-audit-reconciliation`, PR #2).

No M2, M3 or research-stage decision is needed for M1.

## 6. Handoffs

- **AGY:** WG-1 corrections on `api-server` branch `fix/wg1-audit-findings` from `5ec198d`: GV-A01, A02, A03, A04, E-012-1/2. Push, open a PR to `main`, **do not merge**. Record evidence in `api-server/updates/002-wg1-audit-corrections.md` on a separate documentation branch. The handoff text is kept with the coordinator's local orchestration files.
- **Codex:** one focused re-verification of (A) the corrected WG-1 commit, (B) this documentation revision, and (C) finding resolution, after AGY reports. It returns three separate verdicts.
