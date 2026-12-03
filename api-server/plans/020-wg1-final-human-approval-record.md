# 020 — WG-1 Final Human Approval Record

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-03` |
| **Authority** | Project Owner (explicit written approval recorded verbatim below) |
| **Approved Scope** | **WG-1 / M0 only** (`GV-ARCH-03` local backend foundation scaffold + empty local M0 `0000_baseline`) |
| **Approved Backend Repository & Commit SHA** | `PhilRice-Group-N/api-server` @ `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` (PR [`#1`](https://github.com/PhilRice-Group-N/api-server/pull/1), branch `fix/wg1-audit-findings`, base `5ec198db24d1dd245147d02e2e2bd4f93b223edc`; manual merge by owner pending) |
| **Final CI Evidence** | GitHub Actions run [`47048406328`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328) (`lint-and-test` [`144053846076`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328/job/144053846076): `success`, 80 passed including 6 PostgreSQL 17.12 tests; `docker-build` [`144053845737`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47048406328/job/144053845737): `success`, UID 999, `torch` absent) |
| **Independent Verification Basis** | Codex report [`019`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/7365285b32b3cef012831d0a50aa900e0fd719d5/api-server/plans/019-wg1-independently-verified-closures.md) (`7365285b32b3cef012831d0a50aa900e0fd719d5`, verdict: **PASS WITH NON-BLOCKING FINDINGS**) |
| **Historical Approval Record (Preserved)** | [`011-platform-and-wg1-approval-record.md`](011-platform-and-wg1-approval-record.md) (`0fed6d1a9f2ea82267ec2bb74417f271e4e4cfa9`, original platform decisions `PD-01`, `PD-05`, `PD-06`, `OD-B07`, `SB-01`–`SB-04`, `SB-07`, `SB-08`, and `APP-01`) |
| **Explicit Exclusions** | **M1 implementation NOT authorized.** **Hosted Supabase migrations NOT authorized.** **Gate 0 and Gate 1 NOT passed.** Complete backend architecture, database schema, and M1 identity design remain **PROPOSED** |

---

## Verbatim Owner Approval Record

> # GRAINVISION — WG-1 FINAL HUMAN APPROVAL RECORD
>
> I acknowledge Codex's independent report 019 and its verdict:
>
> PASS WITH NON-BLOCKING FINDINGS.
>
> ## Owner decisions
>
> 1. I explicitly confirm that database connectivity and Alembic migration health are sufficient for the WG-1 backend foundation.
>
> 2. I approve deferring the storage interface and storage readiness check to the relevant asset storage implementation milestone.
>
> 3. I approve deferring the lease clock helper to the relevant durable inference job implementation milestone.
>
> 4. I authorize local PostgreSQL fallback testing only when explicitly configured, strictly local, isolated, disposable and compliant with the independently verified GV-A01 safety requirements. Ordinary developer databases and hosted Supabase must not be used for destructive tests. Required PostgreSQL tests must not silently fall back to SQLite or be silently skipped.
>
> 5. I approve the WG-1 backend implementation at the exact independently reviewed commit:
>
> d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8
>
> 6. I accept the documented non-blocking limitations in independent report 019.
>
> 7. This approval applies only to WG-1 / M0.
>
> 8. The complete backend architecture, database schema and M1 identity design remain proposed except for previously approved decisions.
>
> 9. M1 implementation and hosted Supabase migrations are not authorized.
>
> 10. Gate 0 and Gate 1 must not be marked as passed solely because WG-1 has passed independent verification.
>
> Record this approval verbatim as an explicit owner decision.
>
> Preserve the historical approval record 011 and all previous audit findings.
>
> Do not infer approval of any additional scope.

---

## Linked Audit & Decision Trail

- **Original Platform Decisions & WG-1 Grant:** [`011-platform-and-wg1-approval-record.md`](011-platform-and-wg1-approval-record.md) (`0fed6d1a9f2ea82267ec2bb74417f271e4e4cfa9`, preserved untouched)
- **Central Approval Index:** [`../APPROVALS.md`](../APPROVALS.md)
- **Independent Audit Trail (Preserved):**
  - Codex [`012`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/99d4b8504c671d7703f973aa5fe4671f60b6b2af/api-server/plans/012-wg1-independent-audit.md) & register [`015`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/99d4b8504c671d7703f973aa5fe4671f60b6b2af/api-server/plans/015-foundational-audit-reconciliation.md) (`99d4b85`)
  - Codex [`017`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16/api-server/plans/017-wg1-audit-corrections-reverification.md), [`017` focused/traceability](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16/api-server/plans/017-codex-focused-reverification.md), [`017` addendum](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16/api-server/plans/017-wg1-audit-corrections-reverification-addendum.md), and [`018`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/9e9e9cb204e2cc80aa8e342cfcbba07d94b4ff16/api-server/plans/018-wg1-final-targeted-reverification.md) (`9e9e9cb`)
  - Codex [`019`](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/7365285b32b3cef012831d0a50aa900e0fd719d5/api-server/plans/019-wg1-independently-verified-closures.md) (`7365285`, **PASS WITH NON-BLOCKING FINDINGS**)
- **Accepted Non-Blocking Limitations (per `019`):**
  - Local Compose maintenance default when local `GV_TEST_POSTGRES_ADMIN_URL` is unset (CI requires explicit configuration; note Owner Decision #4 above authorizing local PostgreSQL fallback testing only when explicitly configured, strictly local, isolated, disposable, and GV-A01 compliant).
  - Secret-hygiene scanner remains a five-signature limited-pattern repository hygiene sample (`.env` and `.env.*` except `.env.example`), not a comprehensive secret-detection guarantee.
  - Historical minor GV-A04 engine-parsing caveat (malformed database URL with accepted scheme reaching SQLAlchemy URL parsing) remains tracked prior to credential-bearing M1 use.
  - Live PostgreSQL outage/recovery (`200 → 503 → 200` on a disposable container) remains AGY self-validation; CI exercised the disposable PostgreSQL 17.12 lifecycle, sentinel, and cleanup tests.
  - Upstream `StarletteDeprecationWarning` (`httpx` vs `httpx2`) and GitHub Actions Node.js 20 runner annotations.
