# API Server — Development Updates

Chronological, commit-linked records of **actual** backend implementation. Specifications live in [`../architecture/`](../architecture/README.md) and [`../database/`](../database/README.md); plans and reviews in [`../plans/`](../plans/README.md).

- **Source Repository:** [`PhilRice-Group-N/api-server`](https://github.com/PhilRice-Group-N/api-server)
- **Responsible Contributors:** Backend Developer and AI implementation agents (AGY)
- **Template:** [`../../templates/development-update.md`](../../templates/development-update.md)
- **Filenames:** sequential kebab-case, e.g. `001-wg1-backend-foundation.md`

## Index

| Update | Date | Scope | `api-server` Commit SHA(s) | Review Status |
|---|---|---|---|---|
| [`001-wg1-backend-foundation.md`](001-wg1-backend-foundation.md) | 2026-12-03 | WG-1 backend foundation (`GV-ARCH-03`) | `3f38945`, `1e0d760`, `5ec198d` | Self-validated (Codex 012 required corrections) |
| [`002-wg1-audit-corrections.md`](002-wg1-audit-corrections.md) | 2026-12-03 | WG-1 Codex audit corrections (`GV-A01`–`GV-A04`, `E-012-2`) | `86fe43a`, `17afe36`, `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` (merged at `a79432e`) | **Merged & Closed for WG-1 / M0** (Independently verified by Codex [`019`](../plans/019-wg1-independently-verified-closures.md): PASS WITH NON-BLOCKING FINDINGS; Owner-approved [`020`](../plans/020-wg1-final-human-approval-record.md); `main` CI [`47050627578`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47050627578) passed) |
| [`003-gv-a04-diagnostic-closure.md`](003-gv-a04-diagnostic-closure.md) | 2026-12-04 | GV-A04 database URL and HTTP 422 diagnostics (`BE-M1-02`, issue #3) | `43fbed6776bf171e046ef975b518e811a98bb4fc` (merged at `3de74420a5ddae6c9910209bc6118ec7e53f5534`) | **Independently verified and merged** in the backend under a one-time owner exception for PR #27. Documentation review pending. [Post-merge CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/47147096070) passed. |
| [`004-m1-identity-schema.md`](004-m1-identity-schema.md) | 2026-12-05 | M1 Package L identity and audit schema, Alembic `0001_identity` (`BE-M1-03`, issue #4) | `d30a1d1`, `e0a32dd` (merged at `8e671ff`); `d00c58f`, `7eea889c75b14699b5914dd426e3304079252d73` (merged at `40e2e43f9d1afdd05683c2d6ec3048a35807c48b`) | **Independently verified (Codex) and merged**. No human peer approval review. [Post-merge CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/47492786255) passed (214 tests) |
| [`005-hosted-schema-initialization.md`](005-hosted-schema-initialization.md) | 2026-12-05 | Hosted Supabase dev schema-only initialization through `0001_identity` (`BE-M1-07`, issue #8, remains open) | `85ac4b9` (PR #30 merged at `1c98b81`, PR #31 merged at `85ac4b9`) | **Implemented and verified** on hosted dev under the owner's written authorization. Not M1 hosted acceptance. PR #31 had no AI review verdict and no human peer approval. |
| [`006-m1-integration-and-pending-accounts.md`](006-m1-integration-and-pending-accounts.md) | 2026-12-06 | M1 integration verification, `GET /v1/pending-accounts` and `m1-identity` fixture conformance (`BE-M1-06`, issue #7) | PR #35 `867413d` (merged at `11521db`); PR #37 `4d441e2` (merged at `279a134`) | **Independently verified (AI) and merged with human peer approval** (`curlyliii` on #35, `everything73211` on #37). [Post-merge CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/47642008123) passed (516 tests). Local backend M1 accepted by the owner under the revised #7 boundary; FE/QA verification, ADR-007 approvals and D6 freeze deferred |
| [`007-be-m2-01-capture-schema-registries.md`](007-be-m2-01-capture-schema-registries.md) | 2026-12-07 | BE-M2-01 capture schema `0002_capture` and sample/cultivar/session registries (`GV-ARCH-03`, `GV-API-01`, issue #9) | `881dbc0`, `aedf8f2`, `7dac3c1`, `1be33f6` (merged at `50d2618`) | **Independently verified (AI) and merged with human peer approval** (`everything73211` on #38). [Post-merge CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/47680020553) passed (594 tests). **D7 frontend agreement pending**; Tier B routes are provisional |
| [`008-be-m2-02-blob-storage-protected-reads.md`](008-be-m2-02-blob-storage-protected-reads.md) | 2026-12-08 | BE-M2-02 content-addressed blob store, asset registry, health readiness and `GET /v1/assets/{sha256}` (`GV-API-01`, issue #10) | Tier A `17313e3`, `e723d95`, `93dffa8` (merged at `cb6cfa8`); Tier B `83d83e5`, `ed42b83` (merged at `5017133`) | **Independently verified (AI) and merged with human peer approval** (`everything73211` on #39 and #40; #40 merged by the author account). Post-merge CI [Tier A](https://github.com/PhilRice-Group-N/api-server/actions/runs/47859416031) (669) and [Tier B](https://github.com/PhilRice-Group-N/api-server/actions/runs/47871173762) (701) passed. **A1 frontend agreement owner-reported**; asset route provisional. Published without docs review (owner instruction) |
| [`009-be-m1-07-hosted-identity-release.md`](009-be-m1-07-hosted-identity-release.md) | 2026-12-08 | BE-M1-07 Supabase Auth Admin adapter, hosted M1 release (bootstrap admin) and Gate C hosted Auth settings (`GV-ARCH-03`, `GV-API-01`, issue #8) | `2a4d41c`, `ee9fb72`, `61fd054` (merged at `7dd6409`) | **Independently verified (AI) and merged with human peer approval** (`everything73211` on #41). [Post-merge CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/47885344945) passed (790 tests). Hosted release accepted under the owner boundary; **QA Part B deferred** |
| [`010-be-m2-03-pair-ingestion.md`](010-be-m2-03-pair-ingestion.md) | 2026-12-08 | BE-M2-03 pair ingestion, server-side validation, replay provenance and the Capture QC port (`GV-API-01`, issue #11; historical PR #45 state) | `a8db8c5`, `971885e` (merged at `f12c16a`) | **Independently verified (AI) and merged with human peer approval** (`everything73211` on #45). [Post-merge CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/48025141598) passed (809 tests). **QC fixture-only in PR #45; see update 012 for genuine integration**; routes provisional (frontend agreement outstanding) |
| [`011-be-m3-02-durable-job-queue.md`](011-be-m3-02-durable-job-queue.md) | 2026-12-08 | BE-M3-02 durable job queue, `db_now_ms()`, lease-fenced transitions and idempotent enqueue (`GV-API-01`, issue #13, D8 boundary) | `0cf05e2` (merged at `d7441a1`) | **Independently verified (AI) and merged with human peer approval** (`everything73211` on #46). [Post-merge CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/48036899419) passed (834 tests, 1 skipped). **QA-API-03 not passed**: integrated `analysis_runs` checks transferred to #15; `model_artifacts` provisional (L1 → #14) |
| [`012-be-m2-03-genuine-capture-qc.md`](012-be-m2-03-genuine-capture-qc.md) | 2026-12-10 | BE-M2-03 genuine Capture QC adapter (`GV-AI-01` component, issue #11) | `b1ae8f72674aea11486b0ac00393c06a6c0856b2` (merged at `4b66281df3f80d50a64431f64407d68f93faa99a`) | **Independently verified and merged with human peer approval** (`everything73211` on #47). [Post-merge CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/48485361842) passed (842 tests, 1 skipped). #11 closed by owner direction; real-pair evidence and frontend agreement remain unverified |

## What every update must record

| Item | Requirement |
|---|---|
| Source repository and branch | `PhilRice-Group-N/api-server`, exact branch name |
| Implementation commit SHA(s) | Exact SHAs of the code described; group related commits into one update |
| Related issue / PR | GitHub issue or PR number, or "none" |
| Related GV task and work group | e.g. `GV-ARCH-03`, WG-1 |
| Approved specification revision | The `documentation-and-architecture` commit of the specification followed, and the approval it relied on (e.g. [`011`](../plans/011-platform-and-wg1-approval-record.md)) |
| Changes implemented | Modules, endpoints, migrations (with **Alembic revision IDs**), configuration |
| Environment versions | Python, key packages, PostgreSQL image, OS |
| Commands and actual results | The exact commands run and their real pass/fail counts. **Never** report a test, CI run, hosted connection or migration that did not actually happen; write "not executed" instead |
| Integration impact | Affected repositories, contract changes, required actions by others |
| Known limitations | Open issues, skipped checks, deviations from the specification (with reason) |
| Review status | One of `Implemented`, `Self-validated` (by the implementer, including AGY), `Independently verified` (Codex or QA, with their report linked). Self-validation is never presented as independent review |

## Rules

- Hosted Supabase work (migrations, roles, uploads) is recorded only when it was **explicitly authorized** and actually performed; cite the authorization.
- Do not paste credentials, connection strings with passwords, keys, tokens or local machine paths (this repository is public).
- If an implementation deviates from a consolidated specification, record it here and update the specification through a reviewed planning change; do not silently edit the specification to match the code.
