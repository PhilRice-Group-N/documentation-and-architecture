# M1 identity finalization record

> **Corrected (2026-12-05), [ADR-007](../../shared/decisions/ADR-007-frontend-backend-alignment.md) §2.** §4's frontend and QA "Agreed" rows are private-message reports, not approval evidence. Frontend approval is now on GitHub on documentation PR #15; QA approval is not yet recorded. Therefore the D6 route freeze in §4 is **not final**, GV-D12 in §3 and §7 is **not resolved**, and §11 item 2 is **not done**. Nothing else here changes. The text below is kept unchanged as the historical record.

> **Proposed. No owner decision, frontend agreement or QA agreement is recorded here.**
> This record closes the technical loose ends from
> [targeted review 6173432869](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#pullrequestreview-6173432869).
> It also assembles the owner decision packet for [`api-server#2`](https://github.com/PhilRice-Group-N/api-server/issues/2).
> It does not authorize M1 implementation, migrations or any hosted Supabase operation.
> Gate 0 and Gate 1 keep their existing status.
> Author: Claude (planner of [022](022-m1-identity-design-reconciliation.md)).
>
> **Update 2026-12-04:** the owner decided §6 and Q-FE-1 to Q-FE-3 as recorded verbatim in [026](026-m1-owner-decision-record.md). The tables in §4 and §11 items 1–3 remain pending.
>
> **Update (owner report):** the frontend developer and QA tester agreed to the M1 identity contract through private messages, as reported by the project owner (§4). GV-D12 is resolved and the D6 route freeze is final.

| Repository | Revision read |
|---|---|
| `project-blueprint` | `4cc303d8baee68ce56d3505f91c78cf3b560929d` |
| `documentation-and-architecture` `main` | `4b89e0840cc814f2bf482467bf075bf16ecadbd6` |
| PR #7 head before this record | `281332b8be3dada56b1d596fe96a0c714cb83a13` |
| PR #8 head (open) | `91f507cee30124c86bc2a0b6d94e87290ffae528` |
| `api-server` `main` (PR #27 merged) | `3de74420a5ddae6c9910209bc6118ec7e53f5534` |
| `web-dashboard` `main` | `852991fb60e64b748c7a3f69d520d3aa2b2209b3` |

## 1. GV-D06: safe `extra_forbidden` 422 against the merged backend

I exercised `app.errors.register_error_handlers` from `api-server@3de7442` (FastAPI 0.165.0) with a stand-in `extra="forbid"` model. The model had the proposed link fields `display_name` (max 120) and `role` (four-value literal). I submitted the synthetic body from fixture `users-create-422-validation-safe`.

| Input | Merged response `details.errors` |
|---|---|
| Name 121 chars, `role: "superuser"`, extra `is_admin: "SYNTHETIC-SENSITIVE-VALUE"` | `string_too_long` `["body","display_name"]`; `literal_error` `["body","role"]`; `extra_forbidden` `["body"]`. Item for item identical to the fixture |
| Valid fields plus extra `synthetic-malformed-property` | One `extra_forbidden` item, `loc: ["body"]` |

No submitted key, value, `input`, `ctx` or `url` appears in the responses.
**Disposition:** the GV-D06 design correction matches the merged backend.
M1 DTO regression tests remain implementation evidence under #5 and #7.

## 2. Malformed JSON normalization stays with issue #5 (N-02)

At `3de7442`, malformed JSON returns
`{"type":"json_invalid","loc":["body",21],"msg":"JSON decode error"}`. The value `21` is a character offset into the body. The M1 contract (022 §11, fixture `users-post-422-malformed-json`) requires `{"type":"json_invalid","loc":["body"],"msg":"Malformed JSON."}`.

**Requirement for #5:**

- In `app/errors.py`, `_safe_validation_errors` maps every `json_invalid` item to `loc: ["body"]` and the fixed message `Malformed JSON.`.
- Add a regression test that the offset and decoder text never reach the response.

This changes behaviour for every route, so #5 states that in its PR. Precedence stays as 022 §11 defines it: malformed JSON fails before authentication.

## 3. GV-D12: frontend and backend contract alignment

`web-dashboard` `docs/BACKEND_PLAN.md` and `docs/IMPLEMENTATION_PLAN.md` at `852991f` predate this contract. The blueprint ([frontend guide](https://github.com/PhilRice-Group-N/project-blueprint/blob/4cc303d8baee68ce56d3505f91c78cf3b560929d/docs/frontend/index.md), GV-WEB-01 generated `openapi-fetch` client; [contracts](https://github.com/PhilRice-Group-N/project-blueprint/blob/4cc303d8baee68ce56d3505f91c78cf3b560929d/docs/reference/contracts.md) `/v1`) is the authoritative requirement. The proposed alignment is:

| `web-dashboard` plan | Approved requirement | M1 contract | Frontend change |
|---|---|---|---|
| `Authorization: Bearer <supabase jwt>`, FastAPI verifies locally via JWKS | SB-02 | Same | **Already aligned** |
| `/api/me`, `/api/*` | `/v1` only | `GET /v1/auth/me`, `/v1/users*` | Use generated `/v1` client |
| Roles `admin`/`superadmin`, admins region-scoped | No region scoping or superadmin in the blueprint | `admin`, `researcher`, `operator`, `evaluator`; no regions in M1 | Map screens to the four roles. Region scoping needs an owner requirements change (Q-FE-2) |
| `users.id = auth.users.id` | Zero-disclosure, server-owned identity | App-owned UUID `id`; provider UID never in browser DTOs | Key UI state on `id` from `/v1/auth/me` |
| Public three-step register wizard | No self-registration requirement | No public sign-up; admins link invited accounts (Package L) | Replace with invited sign-in plus `403 account_not_provisioned` screen (Q-FE-1) |
| Google button plus email/password login | Sign-in method not specified | Method-agnostic; any verified, non-anonymous Supabase session | Enabling Google is a hosted Auth setting needing separate authorization (Q-FE-3) |
| `/edge/v1`, devices, results, regions tables | Outside M1 (D7) | — | Not covered here |

**Questions for frontend and owner:**

- **Q-FE-1:** Accept invitation-only onboarding (no public register)?
- **Q-FE-2:** Drop region scoping and `superadmin` for the MVP, or raise a requirements change?
- **Q-FE-3:** Which Supabase sign-in methods should the MVP enable?

GV-D12 closes only when the frontend owner confirms the `/v1` contract or the owner amends requirements. **Status: resolved.** The owner answered Q-FE-1 to Q-FE-3 in [026](026-m1-owner-decision-record.md), and the frontend developer's agreement is recorded in §4.

## 4. Frontend and QA agreement

Reviewers check the contract `m1-identity/0.3.0-proposed` at the PR #7 head named in their sign-off:

- **Frontend:** can `web-dashboard` build sign-in, the `/v1/auth/me` session state, the user list, link and edit flows, and the error screens from `shared/contracts/m1-identity/fixtures` alone? They also answer Q-FE-1 to Q-FE-3.
- **QA (blueprint "QA Tester" role):**
  - Are the 19 error codes, the zero-disclosure 403 pair, retry and replay fixtures, and CORS examples testable as written?
  - Is the [acceptance mapping](022-m1-identity-design-reconciliation.md#14a-acceptance-mapping) sufficient for #7?

| Role | GitHub login | Decision | Source |
|---|---|---|---|
| Frontend developer | @Pakibabes | **Agreed** to the M1 identity contract | Private message, reported by the project owner |
| QA tester | @sphynxxx | **Agreed** to the M1 identity contract | Private message, reported by the project owner |

The agreement was obtained through private messages and reported by the project owner on 2026-12-04. It is not a GitHub approval. The exact wording, the confirmation dates, and any specific commit reviewed were not provided, so none is recorded. The contract in force is `m1-identity/0.3.0-proposed` on `main` (Package L and common fixtures).

On this basis the D6 route freeze for the five `/v1` identity routes is final.

## 5. Package recommendation

**Recommended candidate: Package L (link-only), pending the owner's explicit approval.**

L meets the blueprint for a known-user research MVP. It covers invited accounts, verified provider identity, local roles, bootstrap, deactivation, recovery and safe retries, using 2 M1 tables (19 at Gate 1).

Package P (application-created accounts, 3 M1 tables, 20 at Gate 1) is not required by any approved objective. It can be added later as an additive revision. Its findings GV-D04 and GV-D08 do not apply to L.

## 6. Owner decision packet

Decide **D4, D5, D6 and TP-3 together**. Each other row can be decided on its own.

| Decision | Question | Recommendation | Consequence | Evidence produced after dispatch |
|---|---|---|---|---|
| **D1** + PD-03 (M1) | Adopt the corrected `users` and `audit_events` tables? | Yes | Honest creator and recovery provenance; versioned edits | Constraint, FK and UTC tests on SQLite and PostgreSQL |
| **D2** + PD-04 (M1) | Protect audit rows in the database? | Yes: append-only triggers plus restricted grants | Bugs and manual SQL cannot rewrite history | Update, delete and truncate refused when connected as the runtime login |
| **D3** + TP-4 | Where do tables live and who creates the shared `gv_runtime` role? | Schema `gv` with restricted login. Role options: (a) operator pre-creates it, as currently written; (b) migration `0001` creates it idempotently. Planner prefers (b) to keep role creation in Alembic (SB-07) | (a) needs a named local and CI step (§7 N-01); (b) needs migration rights to create roles | Two-database setup and cleanup; catalog ACL checks |
| **D4–D6** + TP-3 | Which onboarding model, and freeze the five `/v1` routes? | Package L; defer P | Supabase operator invites people; admins link them | Link retry and fault tests; FE agreement (§3–4) before the route freeze |
| **D7** | Human sign-in in M1, devices in M4? | Yes | No device routes in M1 | Route inventory |
| **D8** | Audited break-glass recovery CLI with 60 s verification window? | Yes | Avoids admin lockout and false attribution | API/CLI race tests |
| **D9** | Local-only M1 (SQLite, local PostgreSQL, fake issuer)? | Yes | Hosted work needs its own authorization (#8) | `021` guards in CI |
| **TP-1** | JWKS stale grace during an outage? | 1800 s | Longer availability versus a longer window for removed keys | Controlled-clock tests |
| **TP-2** | JWT clock leeway? | 30 s | — | Boundary tests |
| **TP-5** | Production app refuses migration credentials? | Yes, in a separate scope | Least privilege | Startup tests |
| **TP-6** | Server-generated request IDs only? | Yes | Audit correlation cannot be spoofed | Middleware and preflight tests |

## 7. Remaining finding dispositions

| Finding | Disposition |
|---|---|
| GV-D06 | Verified against merged code (§1). Thread may be resolved |
| GV-D12 | Resolved: owner decisions in 026 and frontend agreement in §4 |
| N-01 local `gv_runtime` setup | If D3 option (a): #4 delivers the local Compose and CI step that creates the group before `alembic upgrade` ([024](024-m1-identity-implementation-interface.md#ownership-and-concurrent-delivery)). If (b): no step needed |
| N-02 malformed JSON | Assigned to #5 (§2) |
| N-03 CORS harness outside repo | Fixed: tracked as `tools/m1-identity/check_cors.py` |
| N-04 validator `assert` | Accepted. README forbids `python -O`; final PASS now prints last |
| N-05 tooling in docs repo | Owner choice: keep here (current) or move to a separate PR |

## 8. Coordination with PR #8

PR #8 (`docs/3-gv-a04-closure`) edits `APPROVALS.md`, `api-design.md` and `configuration-and-environments.md`.

A trial merge with PR #7 conflicts in `APPROVALS.md` and `configuration-and-environments.md`; `api-design.md` merges cleanly. PR #8's validation statement (`extra_forbidden` has `loc: ["body"]`) agrees with this contract.

**After PR #8 merges:**

1. Merge `origin/main` into `docs/2-m1-identity-design`, without rebase or force-push.
2. Keep PR #8's GV-A04 status text and add PR #7's M1 proposal lines.
3. Rerun the [tracked validation](../../tools/m1-identity/README.md) with `M1_DOCS_BASE` set to the new base.

## 9. Final shared interface handoff for #4–#6

[Plan 024](024-m1-identity-implementation-interface.md) is the handoff. Changes since review:

- Issue #3 is merged (`3de7442`), so the #3 prerequisite for credential-bearing integration is met in code. Its closure record is PR #8.
- #5 owns the N-02 change.
- #4 owns the N-01 step if D3 option (a) is chosen.

**Dispatch order after written authorization:**

1. All three owners agree the interface stub.
2. The stub merges first.
3. #4, #5 and #6 develop in parallel against fakes.
4. #5's gate and error imports land before #6 wires routes.
5. #7 integrates.

Issue #4 is the sole owner of the migration chain; issue #5 is the sole owner of the lockfile.

## 10. Independent review still required

No reviewer independent of both the planning and the corrections has reviewed this design:

- Claude wrote 022 and this record.
- Codex wrote `281332b` and the fixtures.

The owner should name a reviewer (a backend peer or an agent session with no authorship here). That reviewer reviews the final PR #7 head after the §8 reconciliation.

## 11. PR #7 merge prerequisites

1. PR #8 merged and reconciled into this branch (§8).
2. Frontend and QA sign-off recorded in §4, closing GV-D12. Done by owner report; no exact head was confirmed.
3. Independent review of that head (§10) with no open blocking findings.
4. Owner decisions D1–D9, PD-03/04 (M1) and TP-1–TP-6 recorded verbatim in a new approval record.
5. A human merges. Merging PR #7 records the design; it does not authorize #4–#6, which need written dispatch.
