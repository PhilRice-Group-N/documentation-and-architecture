**WG-1 verdict remains REQUIRED CORRECTIONS BEFORE APPROVAL. Hold backend PR #1.** The isolated rerun confirmed AGY’s non-PostgreSQL test count and Ruff results. The GV-A01 blocker remains: connection overrides can redirect the fixture away from the endpoint and database its guard validated.

### Report 017 addendum

Backend `86fe43a207d30db8ed676f675a77b99854909fb1` was tested from a disposable Git snapshot. The reviewed documentation revision remains `ceb1a5c5c08c1b8f7041e598cb866d04323b1c2a`.

| Check | Independent result |
|---|---|
| Non-PostgreSQL suite | **44 passed, 6 deselected**, with one Starlette deprecation warning. The plain runner timed out in the sandbox. A runner with a periodic asyncio timer completed using the existing project dependencies and unchanged assertions. |
| Ruff | Lint passed. **28 files already formatted.** This supersedes the earlier per-file result from the baseline checkout context. |
| SQLite migrations | CLI upgrade left only `alembic_version` at `0000_baseline`. Downgrade left no current revision or domain tables. |
| Secret hygiene | A disposable Git repository confirmed index and worktree coverage, unusual filenames, forced dotenv detection, and omission of matched content values. It also confirmed **GV-A03**: a tracked symlink caused the scanner to read a synthetic file outside the repository. |
| PostgreSQL | All six PostgreSQL cases collected. The sandbox denied socket creation for the disposable cluster, so those cases, including sentinel preservation, remain independently unverified. |
| Docker and dependencies | Docker socket access was denied. The offline hash-locked install could not obtain `alembic==1.20.1`. Image build, effective UID, in-image PyTorch absence, and fresh installation remain independently unverified. |

Closure classifications remain unchanged. GitHub CI remains unverified, and documentation PR #3 should remain on hold for the corrections identified in report 017. The disposable workspace was removed. The developer database and volume were untouched, and no hosted Supabase operations were performed.

This addendum is for `documentation-and-architecture/api-server/plans/017-wg1-audit-corrections-reverification.md`. No repository files were changed. M1 remains a separate, proposed package awaiting independent review and human authorization.
