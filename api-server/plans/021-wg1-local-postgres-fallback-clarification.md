# 021 — WG-1 Local PostgreSQL Fallback Clarification (Addendum to `020`)

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-03` |
| **Authority** | Project Owner (explicit written clarification recorded verbatim below) |
| **Type** | Narrow clarification / dated addendum to [`020-wg1-final-human-approval-record.md`](020-wg1-final-human-approval-record.md) (original `020` and `011` preserved untouched) |
| **Clarified Scope** | **WG-1 / M0 only** — non-CI local PostgreSQL Compose maintenance fallback (`127.0.0.1:55432/postgres` when `GV_TEST_POSTGRES_ADMIN_URL` is unset) in `PhilRice-Group-N/api-server` @ `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8` (merged to `main` at `a79432e7a680da297793b37fd967c46793bbfd98`) |
| **Independent Verification Basis** | Codex [`019`](019-wg1-independently-verified-closures.md) (**PASS WITH NON-BLOCKING FINDINGS** at `d0db14db7a141fc16cd7e25f8bfe87725d2dc9e8`) |
| **Explicit Exclusions** | **Does NOT authorize additional remote PostgreSQL destinations.** **Does NOT reopen WG-1 implementation or modify backend code.** **M1 implementation NOT authorized.** **Hosted Supabase operations NOT authorized.** **Gate 0 and Gate 1 NOT passed.** |

---

## Verbatim Owner Clarification

> # GRAINVISION — FINAL WG-1 OWNER DECISION AND DOCUMENTATION CLOSURE
>
> I acknowledge the completed post-merge synchronization report.
>
> I explicitly approve retaining the existing audited local PostgreSQL Compose fallback at 127.0.0.1:55432/postgres when GV_TEST_POSTGRES_ADMIN_URL is unset during non-CI local testing.
>
> This is a narrow clarification of owner approval record 020.
>
> The following requirements remain mandatory:
>
> - Strict loopback-only PostgreSQL destination policy.
> - Disposable test database ownership verification.
> - Protection of ordinary developer databases.
> - Protection of hosted Supabase.
> - Existing connection override restrictions.
> - Existing cleanup protections.
> - Explicit PostgreSQL configuration in CI.
> - No silent substitution of SQLite for required PostgreSQL tests.
>
> This decision does not authorize additional remote PostgreSQL destinations.
>
> Do not modify backend application code or reopen WG-1 implementation.

---

## Linked Approval & Audit Trail

- **Historical Platform & WG-1 Grant (Preserved Untouched):** [`011-platform-and-wg1-approval-record.md`](011-platform-and-wg1-approval-record.md) (`0fed6d1a9f2ea82267ec2bb74417f271e4e4cfa9`)
- **Final WG-1 Human Approval Record (Preserved Untouched):** [`020-wg1-final-human-approval-record.md`](020-wg1-final-human-approval-record.md)
- **Central Approval Index:** [`../APPROVALS.md`](../APPROVALS.md)
- **Final Independent Verification Report (Preserved Verbatim):** [`019-wg1-independently-verified-closures.md`](019-wg1-independently-verified-closures.md)
- **Implementation & Closure Record:** [`../updates/002-wg1-audit-corrections.md`](../updates/002-wg1-audit-corrections.md)
