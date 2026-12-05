# 026 — M1 identity owner decision record

> **Owner supersession (2026-12-05), [ADR-007](../../shared/decisions/ADR-007-frontend-backend-alignment.md) §2.** Q-FE-1 is superseded by public registration followed by administrator approval. Q-FE-3 is superseded by email/password and Google sign-in, subject to Gate C. Public registration and Google stay disabled on hosted Supabase until every Gate C condition is met and the owner gives separate written authorization. **Q-FE-2 stays in force**, and so do D1–D9, TP-1–TP-6 and N-01/N-02/N-05. D6's condition (frontend and QA agreement) is not yet met on GitHub. The text below is kept unchanged as the historical record.

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-04` |
| **Authority** | Project Owner (explicit written decisions recorded verbatim below) |
| **Decided design** | [`022`](022-m1-identity-design-reconciliation.md) as corrected, with [`024`](024-m1-identity-implementation-interface.md) as the shared implementation interface and [`025`](025-m1-identity-finalization-record.md) §6 as the decision packet. Documentation PR [#7](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7) at `45f7129f09b384dd5f65dfd56a9b4c848edf5163` |
| **Requirements baseline** | `project-blueprint@4cc303d8baee68ce56d3505f91c78cf3b560929d` |
| **Backend baseline** | `api-server@3de74420a5ddae6c9910209bc6118ec7e53f5534` (PR #27 merged) |
| **Still pending** | (1) Frontend developer and QA agreement on contract `m1-identity/0.3.0-proposed` before the D6 route freeze. (2) Focused review of the final PR #7 head by a reviewer who did not author or implement the design. (3) Written dispatch of issues #4, #5 and #6 |
| **Explicit exclusions** | **M1 implementation is NOT yet dispatched.** **Hosted Supabase operations NOT authorized.** **Package P deferred.** **Gate 0 and Gate 1 NOT passed.** TP-5 keeps separate implementation authorization |

## Verbatim owner decisions

> As project owner, I approve the following decisions:
>
> - D1 + PD-03: Adopt the corrected users and audit_events tables.
> - D2 + PD-04: Database-enforced append-only audit records.
> - D3 + TP-4: Dedicated gv schema, restricted runtime login, and operator-pre-provisioned gv_runtime role. Issue #4 owns the local setup command.
> - D4–D5 + TP-3: Package L for the initial MVP. Defer Package P.
> - D6: Approve the backend contract direction, with final route freeze subject to frontend and QA agreement.
> - D7: Human authentication in M1; devices in M4.
> - D8: Adopt the proposed audited recovery CLI.
> - D9: Local-only M1 implementation.
> - TP-1/2: Adopt the proposed bounded 1,800-second stale-key policy and 30-second clock skew.
> - TP-5: Production app rejects migration credentials. Preserve separate implementation authorization.
> - TP-6: Server-generated request IDs.
>
> Frontend owner decisions:
>
> - Q-FE-1: Invitation-only onboarding. No public registration.
> - Q-FE-2: Remove region scoping and superadmin from the MVP. Follow the blueprint application roles.
> - Q-FE-3: Supabase email/password authentication initially. Defer Google login.
>
> Keep the existing Node validation tooling in documentation-and-architecture.
>
> Keep the malformed-JSON normalization assigned to issue #5.

## Effect

| Item | Recorded effect |
|---|---|
| Schema | M1 has 2 tables (`users`, `audit_events`) in schema `gv`. Gate 1 has 19 tables and the MVP total is 29. No `account_provisioning` table |
| Contract | Package L fixtures and the common fixtures apply. Package P fixtures are retained as deferred reference only. Route freeze waits on frontend and QA agreement |
| GV-D12 | The owner answered Q-FE-1 to Q-FE-3 ([025 §3](025-m1-identity-finalization-record.md#3-gv-d12-frontend-and-backend-contract-alignment)). The finding closes when the frontend developer and QA record agreement on PR #7. Changing `web-dashboard` remains frontend work |
| N-01 | Issue #4 owns the local and CI command that pre-provisions `gv_runtime` |
| N-02 | Issue #5 owns malformed-JSON normalization |
| N-05 | `tools/m1-identity/` stays in this repository |
