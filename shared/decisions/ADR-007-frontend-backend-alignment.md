# ADR-007 — Frontend–backend alignment and identity reconciliation

> **Status: PROPOSED. Nothing in this record is approved.**
> It replaces nothing yet. Plans [`025`](../../api-server/plans/025-m1-identity-finalization-record.md) and [`026`](../../api-server/plans/026-m1-owner-decision-record.md) stay in place, with their disputed parts marked.
> Each item becomes approved only when the affected teammates approve it on this PR on GitHub (§8). AI technical reviews are not approvals.
> This record does not authorize implementation, migrations, hosted Supabase changes, public sign-up or Google sign-in.
> Author: Claude (coordination and analysis), on behalf of the backend lead.

| Repository | Revision read |
|---|---|
| `project-blueprint` | `4cc303d8baee68ce56d3505f91c78cf3b560929d` |
| `documentation-and-architecture` `main` | `b1f178f` (PR #14 merged) |
| `api-server` `main` | `85ac4b9` (PR #31 merged; PR #32 open) |
| `web-dashboard` `main` | `852991fb60e64b748c7a3f69d520d3aa2b2209b3` |
| Review corrections (2026-12-05; PR status updated 2026-12-06) | `api-server` `main` `86f7f21`; merged PRs [#34](https://github.com/PhilRice-Group-N/api-server/pull/34) (head `92710c4`, merge `196f98b`) and [#33](https://github.com/PhilRice-Group-N/api-server/pull/33) (head `a4fb129`, merge `86f7f21`); `web-dashboard` `chore/backend-connection` `74cf2ce` |

## 1. Current state

**Backend (`api-server@85ac4b9`).**

- Merged: health route `GET /v1/health`, safe error handling (#3), the M1 schema `gv.users` and `gv.audit_events` with append-only audit (#4), and hosted-compatible provisioning scripts (#8, PRs #30–#31). The hosted database has the schema only (update [005](../../api-server/updates/005-hosted-schema-initialization.md)).
- Not merged: token verification and `GET /v1/auth/me` (#5), user management routes (#6), integration (#7) and every M2+ capability (#9–#23). *Update, 2026-12-05:* after the reviews on this PR, open PRs [api-server#34](https://github.com/PhilRice-Group-N/api-server/pull/34) (#5) and [api-server#33](https://github.com/PhilRice-Group-N/api-server/pull/33) (#6, Package L link only, no pending list) appeared. *Update, 2026-12-06:* both are merged: #34 on 2026-12-06 00:35 UTC (merge `196f98b`) and #33 on 2026-12-06 03:10 UTC (merge `86f7f21`). #33 implements the Package L link only; `GET /v1/pending-accounts` (ADR7-3) is still proposed and not implemented. #5 and #6 have no written dispatch, and this record gives none.
- `gv.users` holds only approved identities. `role` is `NOT NULL` and limited to `admin`, `researcher`, `operator` and `evaluator`. A row is the only thing that grants access.

**Frontend (`web-dashboard@852991f`).** The frontend is unchanged since Plan 025 read it.

- *Update:* commit `74cf2ce` (HTTP client and `/v1` dev proxy) is on branch `chore/backend-connection`, not on `main`.
- 13 routes: `/`, `/about`, `/login`, `/register`, `/docs`, `/docs/$slug`, and, behind a guard, `/results`, `/scans/$scanId`, `/devices`, `/analytics`, `/profile`, `/test-grading` and `/suggestions`.
- Every call in `src/api/index.ts` reads in-memory mocks from `src/mocks/seed.ts`. There is no HTTP client, no Supabase client and no `/v1` call yet.
- Mock roles are `user` and `superadmin`. `login()` returns `superadmin` for any password of 8 or more characters. `register()` is a three-step wizard (email or Google, name, password) and returns role `user`.
- The domain model is a multi-factor grade: `premium`, `g1`–`g5` and `off`, from broken, chalky, brewers, discolored and red percentages, plus foreign matter and paddy. It also has grain-level corrections that change the grade, suggestions, device telemetry and regions.
- `docs/BACKEND_PLAN.md` still describes open sign-up, region-scoped admins and `superadmin`. The frontend teammate's current proposal (§3) has moved away from that plan.

**Governance.** Every merged PR in `api-server` and `documentation-and-architecture` was opened and merged by the same account. Plan 025 §4 records frontend and QA agreement as "private message, reported by the project owner". No GitHub review from either teammate exists. §2 and §7 address both gaps.

## 2. Correction of the approval record

*Revised after the [QA review](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/15#pullrequestreview-6202227678).* A missing GitHub review is an evidence gap. It does not cancel owner decisions. Only the owner supersedes them, and the owner has now done so for two of them.

**Owner decision (2026-12-05), recorded verbatim:**

> 1. Supersede Q-FE-1 in Plan 026 with public registration followed by administrator approval.
> 2. Keep Q-FE-2: admin, researcher, operator and evaluator; no superadmin or region-based authorization. Regions are filters only.
> 3. Supersede Q-FE-3 with email/password and Google sign-in, subject to Gate C.
> 4. Public registration and Google must remain disabled on hosted Supabase until all Gate C conditions and my separate written authorization are satisfied.

Source: the owner's instruction for this correction, recorded in the description of the follow-up pull request that made it. The owner confirms it in a GitHub review or comment.

| Record | Status |
|---|---|
| 026 Q-FE-1 (invitation only) | **Superseded** by owner decision 1. Hosted sign-up stays disabled (decision 4, ADR7-5) |
| 026 Q-FE-2 (four roles; no `superadmin`; no region scoping) | **In force**, unchanged. Regions are filters only (ADR7-6) |
| 026 Q-FE-3 (email/password; Google deferred) | **Superseded** by owner decision 3. Google stays disabled until Gate C (decision 4, ADR7-5) |
| 026 D1–D3, D7–D9, TP-1–TP-6, N-01, N-02, N-05 | **In force**, unchanged. Not reopened |
| 026 D4–D5 + TP-3 (Package L; Package P deferred) | **In force**, unchanged. The Package L link is the approval step. Only the way a provider identity comes to exist changes: self-registration is added beside operator invitation, behind Gate C (022 §8.1) |
| 026 D6 (backend contract direction; final route freeze subject to frontend and QA agreement) | **In force**, unchanged. Its condition is **not yet met** on GitHub. Reopened clause: only the scope of the route set to be frozen, which would add the proposed `GET /v1/pending-accounts` (ADR7-3). No existing route or DTO changes |
| [025 §4](../../api-server/plans/025-m1-identity-finalization-record.md#4-frontend-and-qa-agreement) frontend and QA "Agreed" by private message | **Corrected: not approval evidence.** Frontend and QA approval must be GitHub reviews on the final head of this PR. The frontend [review](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/15#pullrequestreview-6202140641) approved `c729a95` and was dismissed after #16; re-review pending. QA approval is not yet recorded |
| 025 §4 "the D6 route freeze … is final"; 025 §3 and §7 GV-D12 "resolved"; 025 §11 item 2 "Done" | **Corrected: not final, not resolved, not done** until the §8 approvals exist |
| [`APPROVALS.md`](../../api-server/APPROVALS.md) "route freeze final" | Corrected in its notice, pointing here |

The historical text in 025 and 026 is preserved; only notices are added.

## 3. Identity reconciliation

### 3.1 Short answer

**Supabase Auth can hold pending identities while `gv.users` stays the authoritative list of approved identities and roles. No migration is needed.**

- A *pending* account is a Supabase Auth user with no `gv.users` row. The existing gate already returns `403 account_not_provisioned` for that case ([fixture](../contracts/m1-identity/fixtures/auth-me-403-not-provisioned.json)), so a valid JWT alone grants nothing.
- *Approval* is the existing Package L link: `POST /v1/users` with `{auth_user_id, expected_email, display_name, role}`. The admin chooses the role. Provider metadata is ignored (022 §8.1).
- The only missing backend pieces are an admin-only list of pending identities and, optionally, a deny action. Both use the provider admin port that Package L already needs, so neither needs a table.

Putting a pending state in `gv.users` would need a nullable `role` or a status column, a migration, and a change to the rule "a row grants access". That is more work and weakens the security model, so it is not proposed.

### 3.2 Disagreements and minimal resolutions

| # | Topic | Frontend now / expects | Backend now / specifies | Change needed | Migration? | Security | Smallest viable approach |
|---|---|---|---|---|---|---|---|
| ID-1 | Onboarding | Public register wizard (email/password or Google); accounts wait for admin approval | Invitation only; public sign-up off (022 §8.1; 026 Q-FE-1, **superseded by the owner on 2026-12-05**, §2) | Allow public sign-up in Supabase Auth; keep linking as the approval step | No | Anyone can create a Supabase identity. It gets no data: no `gv.users` row, Data API off, no grants to `authenticated`. Require email confirmation, keep anonymous sign-in off, enable CAPTCHA or rate limits, and confirm no Storage policy grants `authenticated` | Frontend calls Supabase `signUp` / OAuth directly. Backend code is unchanged. Enabling sign-up is a hosted setting under #8 and needs separate written authorization |
| ID-2 | Pending state | A "pending" account state | No row → `403 account_not_provisioned` | None in the contract. The frontend shows "awaiting approval" for this code | No | Pending, denied and unknown identities look the same to the user, so nothing can be enumerated | Reuse `account_not_provisioned` unchanged. The frontend owns the message text |
| ID-3 | Pending list | Admin screen that lists pending registrations | Not specified. 022 §11 says browser DTOs never carry email or `auth_user_id` | New admin-only `GET /v1/pending-accounts`, **fully specified in [022 §11.10](../../api-server/plans/022-m1-identity-design-reconciliation.md#1110-pending-accounts-proposed-under-adr-007-adr7-3-not-approved)**. It returns `PendingAccountPage`: `items` of `{auth_user_id, email, provider ∈ {email, google}, created_at}` plus `next_after`. Ordering is `created_at, auth_user_id`; `limit` is 1–100 (default 50); the 022 §11.7 cursor applies | No | An explicit, admin-only exception to the 022 §11.3 omission rule. Non-admins get the generic `403 forbidden` before any provider call. Each request reads at most 1,000 provider identities. An unavailable, malformed or incomplete listing returns `503 auth_provider_unavailable` with `Retry-After`, never a partial page. `200` responses use `Cache-Control: no-store`. No emails, provider IDs, provider error text or keys reach logs | Read-only `AuthAdminPort.list_users` plus `UserRepository.linked_auth_uids`. Fixtures: `pending-accounts-200-admin`, `-403-operator`, `-503-provider-unavailable` |
| ID-4 | Approve and assign role | Admin approves and assigns the role; users never pick one | `POST /v1/users` (Package L), admin only | None. The approval screen prefills `auth_user_id` and `expected_email` from ID-3 | No | Unchanged: the link verifies the provider identity every time | Reuse #6 as specified |
| ID-5 | Deny | Admin can deny a registration | No deny action | **Option A (MVP):** no deny route; an unapproved identity stays inert and an operator removes it in Supabase. **Option B:** `POST /v1/pending-accounts/{auth_user_id}/deny` bans the provider identity and writes audit action `user.registration_denied` | No (audit `action` is free text with a length check; the allowlist is application-level) | B adds a provider **write** through the secret key. Ban, not delete, so the denial is reversible and a later link fails with `banned` | Start with A. Add B under #6 if the team wants it in M1 |
| ID-6 | Google sign-in | Google button on login and register | Deferred (026 Q-FE-3, **superseded by the owner on 2026-12-05**: email/password and Google, subject to Gate C). Token verification is method-agnostic | Configure the Google provider in Supabase Auth | No | OAuth client secret lives in Supabase only. Restrict redirect URLs to the dashboard origins. Google identities have confirmed email, so the Package L check passes | No backend code change. Hosted setting under #8 with separate written authorization |
| ID-7 | Duplicate identities | — | `auth_user_id` is unique; email is not stored in `gv` | Confirm that Supabase links Google and email/password identities with the same confirmed email into one user before enabling Google | No | Two provider users for one person could be approved twice | ID-3 shows the provider and email, and the admin approves one. Verify the linking behaviour when #8 configures Google |
| ID-8 | Roles | Mock `user` / `superadmin` | `admin`, `researcher`, `operator`, `evaluator` | Frontend replaces its mock roles. **No disagreement** with the frontend proposal | No | — | Frontend change only |
| ID-9 | Regions | Filters, not authorization (proposal); region-scoped admins in the old plan | No region scoping. No region attribute in the blueprint data model | Agree that regions are filters only, covering **all Philippine regions** (frontend correction; deployment at PhilRice CES Muñoz with pilots in Isabela, Batac, Bicol and Agusan). Take the region values from an official list rather than typing them by hand. A region filter needs a region attribute on a device or capture session | Not in M1. Possibly a column in #9's `0002_capture`, never a new table | Filters never widen access | Decide the attribute when #9's contract is drafted |
| ID-10 | Identity key and profile | `users.id = auth uid`; `firstName`, `lastName`, `email` | App-owned `id`; `Me` has `id`, `display_name`, `role`, `is_active` | Frontend keys state on `Me.id`, shows `display_name`, and reads email from its own Supabase session | No | Keeps provider IDs out of normal DTOs | Frontend change only |
| ID-11 | Deactivation | Not modelled | `PATCH /v1/users/{id}` `is_active=false` → `403 account_inactive` | None | No | Unchanged; last-admin guard applies | Reuse #6 |
| ID-12 | Bootstrap | Not modelled | One-time bootstrap CLI with written owner authorization (022 §9.3) | Order only: the first admin signs up, then the owner runs bootstrap with that UID, then registration is announced | No | Unchanged | Reuse #6 CLI |

### 3.3 Issue #5 impact

#5 (token verification and `GET /v1/auth/me`) behaves the same under every option above: a pending identity simply gets the existing `403 account_not_provisioned`. So #5 depends only on ADR7-7 (§6, Gate A), not on the registration, Google or dashboard decisions. #6 waits for Gate B.

## 4. Frontend–backend alignment matrix

"Scope check" marks features that go beyond the approved research scope (blueprint purpose: chalkiness screening, "never an official or gravimetric grade"). This record does not change scope. Those rows need a team and adviser decision (S-1 to S-4 below) before anyone builds a backend for them.

| Page or feature | Frontend status | Backend capability needed | Endpoint (existing / proposed) | Issue | Missing | Depends on | Milestone | Next |
|---|---|---|---|---|---|---|---|---|
| Login | UI done, mock `login()` | JWT verification and `Me` | `GET /v1/auth/me` (specified) | #5 | Supabase client in FE; #5 code | Gate A (ADR7-7) | M1 | FE: Supabase client and `/v1/auth/me` from fixtures. BE: #5 |
| Registration | Three-step wizard, mock | None in `api-server` (Supabase sign-up) | Supabase Auth | #8 (hosted setting) | Hosted sign-up setting | Gate C (ADR7-5) | M1 | FE: wire `signUp`; owner: authorize #8 setting |
| Pending / awaiting approval screen | Missing | Existing 403 | `403 account_not_provisioned` | #5 | FE screen | ID-2 | M1 | FE |
| Account approval | Missing | Pending list and link | `GET /v1/pending-accounts` (proposed), `POST /v1/users` | #6 | Route, port method, fixtures | ID-3, ID-4, ID-5 | M1 | BE: contract fixtures. FE: screen against fixtures |
| User management | Missing | List, detail, edit, deactivate | `GET/PATCH /v1/users*` (specified) | #6 | #6 code | §8 | M1 | FE against fixtures; BE #6 |
| Profile | Mock user fields | `Me` | `GET /v1/auth/me` | #5 | Field mapping (ID-10) | — | M1 | FE |
| Dashboard overview (`getResultsSummary`) | Mock | Summary over runs | None. Derive from `GET /v1/runs` at first | #12, #15 | Summary contract decision | S-1 | M3 | FE draft in #12 consumer fixtures |
| Scan results list | Mock | Run list | `GET /v1/runs` (proposed in api-design §7.3) | #15, #16 | Everything below the API: capture (#9–#11), jobs (#13), core (#14) | M2, `grainvision_core` | M3 | BE #12 fixtures first, so FE can proceed |
| Scan detail and grain analysis | Mock image and boxes | Run, kernels, assets | `GET /v1/runs/{id}`, `/kernels`, `/manifest`, `GET /v1/assets/{sha256}` | #15 | As above | As above | M3 | As above |
| Chalkiness quantification | Chalky % is one factor among five | Per-kernel `r_chalk`, 0.50 classification, sweep | `/v1/runs/{id}/kernels`, `/sweep` | #15 | FE inspector and sweep views (GV-WEB-02) | #12 fixtures | M3 | FE (GV-WEB-02) |
| Grain corrections | Mock edits change the grade | None approved. Runs are immutable | — | — | Scope check **S-2** | Decision | Later / none | Team decision |
| Analytics and grade distribution | Mock multi-factor grades, regions, custom charts | Aggregates over runs | None. Client-side over `GET /v1/runs` first; `GET /v1/benchmarks` for model comparison | #15, #23 | Scope check **S-1**; region attribute (ID-9) | M3 data | M3 (chalkiness), M6 (benchmarks) | Team decision, then FE |
| Suggestions and feedback | Mock | Not in blueprint | — | — | Scope check **S-3** | Decision | Later / none | Team decision |
| Device health and status | Mock telemetry, events, region map | Device registry, last sync | `GET /v1/devices` (proposed); no telemetry contract | #17, #18 | Scope check **S-4** for telemetry | M4 | M4 | Team decision; FE drafts any new issue |
| Test Grading | Upload White-LED + IR pairs, mock result | Session, pair upload, run enqueue | `POST /v1/sessions`, `/pairs`, `POST /v1/runs` | #9, #11, #13 | Rename to analysis or screening (S-1) | M2–M3 | M2–M3 (GV-WEB-01 "Pair upload & Mode A replay") | BE #9/#11; FE after #12 fixtures |
| Landing, About, Docs | Done | None | — | — | — | — | — | — |

**Scope checks (team and research adviser decision; not decided here):**

- **S-1 Grades.** The dashboard presents `premium`/`g1`–`g5` grades from five factors. The approved purpose is chalkiness screening, never a grade. Proposal: show chalkiness results (`count_chalky_pct`, `mean_r_chalk`, 0.50 classification, severity bands at Gate 3A) and drop multi-factor grades from the MVP.
  - *Frontend position ([review](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/15#pullrequestreview-6202140641), [correction](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/15#issuecomment-7436150841)), recorded as a proposal and not decided:*
    - lead with chalkiness;
    - no brewers;
    - estimate broken kernels from kernel length, which needs per-kernel class, `r_chalk`, `length_mm` and `width_mm`;
    - an "Estimated PNS grade" from those factors, labelled as an image-based estimate.
  - *Model classes.* The concept proposal lists six classes: clear, chalky, discolored, paddy, red and foreign matter. Under the dual-level method and `gv-kernel-v1.0`, the six annotation classes are:
    - `milled_grain` (parent kernel);
    - `chalky_region` (child sub-mask clipped to its parent);
    - the exclusion classes `discolored`, `red`, `paddy_admixture` and `foreign_matter`.
  - *Clear and chalky are derived.* They are per-kernel labels: `is_chalky_at_050` comes from `r_chalk`, with `2 * chalky_pixels >= grain_pixels`. The model does not predict them as classes. No GrainVision model has been trained yet. Confirming the taxonomy remains blueprint REC-4 / C-04.
  - *Already in `gv-kernel-v1.0`:* `grain_class`, `r_chalk`, `is_chalky_at_050`, `length_mm` and `width_mm`. The last two are `null` when calibration is invalid. #12 needs no new field to expose them.
  - *Needs the research adviser, and PhilRice where a standard is involved:*
    - the reference whole-grain length and threshold used for "broken";
    - whether broken kernels stay eligible for chalkiness;
    - whether any grade-like label may appear. Defect and grade factors in PNS are weight-based, while image results are count- or area-based.
- **S-2 Corrections.** Editing labels to change a result conflicts with immutable runs. Human judgement belongs in the blinded evaluator workflow (#22).
- **S-3 Suggestions.** Not in the blueprint. Keep as a later item only if the team approves it.
- **S-4 Device telemetry.** CPU, memory and temperature are not in any contract. Device status from registration and sync (#17, #18) is.
  - *Frontend position (proposal, not decided):* status (online, last sync) plus CPU and temperature reported by the Pi, through a health field in edge sync and `GET /v1/devices`.
  - *Device read access ([comment](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/15#issuecomment-7445557689), proposal, not decided):* `GET /v1/devices` readable by admin, researcher and operator; evaluator `403`, as for runs and kernels. Registration (`POST /v1/devices`), credential revocation (`DELETE /v1/devices/{id}/credentials/{cred_id}`), credential metadata and the server-side provisioning command stay admin-only. The read response carries only the fields planned for `devices` in the proposed [data dictionary](../../api-server/database/data-dictionary.md) (`id`, `display_name`, `hardware_profile`, `hal_mode`, `status`, `last_seen_at`, `retired_at`); api-server `main` has no devices model, route or device role check yet, so these are proposed contract fields, not implemented ones and never `secret_hash`, tokens, credential rows, keys or configuration. Health fields join only if the telemetry part of S-4 is approved, and a region only if #9 adds one. "Online" is a dashboard reading of `last_seen_at`, not a backend status. A `GET /v1/devices/{id}` detail route, if #17 adds one, follows the same read rule and field limit. For the page's recent runs, an optional `device_id` query parameter on `GET /v1/runs` (proposed, conditional): a UUID; a malformed value returns `422 validation_error` with `loc: ["query", "device_id"]`, after authentication and authorization; a well-formed UUID that matches nothing returns an empty list. It would match runs through their capture session's `device_id`, using the `(device_id, started_at)` index planned in the data dictionary. None of the runs, image-pair or capture-session tables, nor that index, is on api-server `main`; the filter stays conditional until their migrations merge (#9, #12). No table or column beyond the data dictionary. Proposed for implementation under api-server #17 (M4) and #15 (runs list, M3); not approved until S-4 sign-off.
  - The research design already logs Pi 5 latency, memory and SoC temperature as research measurements (blueprint DO-4.2/4.3, gap G-03). Whether a live dashboard view is also added is a team decision for M4.

No new table is proposed for any row. Overview, analytics and region filters are derived from run data.

## 5. Recommended sequence

| Step | Backend | Frontend | QA | Conflict-free because |
|---|---|---|---|---|
| 0 now | #5 merged via api-server PR #34; #6 (Package L link) merged via PR #33 | Review this PR; draft frontend issues | Review this PR | No code depends on the open items |
| 1 after Gate A (ADR7-7) | Resume #5 (verification, `/v1/auth/me`) | Supabase client; login, register and pending screens against `m1-identity` fixtures | Contract checks on the 401/403/503 fixtures | Only frozen fixtures are shared |
| 2 after Gate B | Fixtures for the pending list (and deny if B); then #6 | Approval and user-management screens against the fixtures | Fixture review | Fixtures merge before code on either side |
| 3 after Gate C | #8: enable sign-up, email confirmation, CAPTCHA, Google; smoke test | Point at hosted Auth | End-to-end sign-up → pending → approve → access | Settings only; no schema change |
| 4 | #7 integration and M1 verification | Fixes | M1 acceptance | — |
| 5 | #12 `/v1` OpenAPI and consumer fixtures for runs (run list, detail, kernels, sweep) | Results list, detail and inspector against fixtures | Fixture review | FE does not wait for M2/M3 code |
| 6 | #9–#11, then #13–#15 | Switch from fixtures to the live API (#16) | Gate 1 evidence | — |

Shortest path to the four goals:

1. Working authentication: steps 1 and 3.
2. Approval and role resolution: step 2, which reuses #6.
3. Scan results: step 5 lets the frontend show realistic results early. Live results need step 6.
4. Other pages: after S-1 to S-4, in M3–M6.

## 6. Decision list for review, grouped by what each decision unblocks

Each gate needs only its own items. A later gate never blocks an earlier one.

**Gate A: before Issue #5 starts (priority).**

| ID | Proposal | Approvers |
|---|---|---|
| ADR7-7 | **#5 authentication contract.** Freeze `GET /v1/auth/me` (`Me`: `id`, `display_name`, `role`, `is_active`) and the common fixtures `auth-me-*`, `cors-*` and `audit-correlation` in `m1-identity/0.3.0-proposed` unchanged. `403 account_not_provisioned` also covers a pending registration (ID-2). The frontend owns the message text. Four roles (ID-8). Bearer Supabase JWT, verified by the backend through JWKS, method-agnostic (no backend change for Google later). #5 then resumes; the frontend builds login, session and pending screens against these fixtures in parallel | Frontend, backend |
| ADR7-1 | Correct the approval record as in §2. 025 §4 private-message agreement is not evidence, and the route freeze is not final. Q-FE-1 and Q-FE-3 are superseded by the owner; Q-FE-2 and every other 026 decision stay in force. D6 reopens only to add `GET /v1/pending-accounts` to the route set. ADR7-7 is the route freeze for `/v1/auth/me` | Frontend, backend, QA, owner |

**Gate B: before Issue #6 starts.**

| ID | Proposal | Approvers |
|---|---|---|
| ADR7-2 | Registration with admin approval (ID-1, ID-2, ID-4): pending = Supabase identity without a `gv.users` row; approval = Package L link `POST /v1/users`; no migration. **ADR7-2 does not itself enable public or hosted registration.** Hosted sign-up stays disabled until ADR7-5 (Gate C) and separate written owner authorization | Frontend, backend, QA, owner |
| ADR7-3 | Admin-only `GET /v1/pending-accounts` as specified in 022 §11.10, with the explicit 022 §11.3 email and provider-UID exception (ID-3). Fixtures `pending-accounts-200-admin`, `-403-operator` and `-503-provider-unavailable` merge before code | Frontend, backend, QA |
| ADR7-4 | Deny: Option A now, Option B later or in #6 (ID-5) | Frontend, backend |
| ADR7-6 | Regions are filters only, covering all Philippine regions; the attribute is decided in #9 (ID-9) | Frontend, backend |

**Gate C: before any hosted Supabase Auth change (#8).**

| ID | Proposal | Approvers |
|---|---|---|
| ADR7-5 | Public sign-up and Google sign-in stay **disabled** on hosted Supabase until (1) #5 and #6, including the pending list and the approval link, are merged; (2) the sign-up → pending → approve → access flow and the denial of unapproved identities are verified locally (#7); (3) the duplicate-identity check (ID-7) is done; and (4) the owner gives separate written authorization for the hosted settings (sign-up, email confirmation, CAPTCHA or rate limits, Google provider, redirect URLs) | Frontend, backend, owner |

**Gate D: dashboard features needing research adviser confirmation (do not block A–C).**

| ID | Proposal | Approvers |
|---|---|---|
| ADR7-8 | Scope checks S-1 (multi-factor grades), S-2 (corrections), S-3 (suggestions) and S-4 (device telemetry). Nothing changes until they decide. The frontend teammate drafts any resulting `web-dashboard` issues; backend requirements are in §4 | All, research adviser |

**Process.** ADR7-9: governance in §7. Approvers: all.

## 7. Shared governance (proposed for adoption)

1. Approval evidence is a GitHub review or comment by the teammate concerned. Private messages and owner reports do not count.
2. AI technical reviews (Codex, Claude) are labelled as such and never count as human approval.
3. At least one other teammate approves a PR before it merges. Nobody merges their own PR.
4. Cross-repository contract changes (`shared/contracts/`, `/v1` routes, fixtures) need approval from the lead of every affected repository.
5. Routine implementation inside an approved contract needs no further architecture approval.
6. Every PR uses the canonical template (`api-server/.github/pull_request_template.md`) exactly. The rule stays in the dispatch `COMMON.md` and every agent handoff.
7. Repository visibility, subscriptions and organization settings are unchanged by this record. Branch protection that enforces rule 3 is an organization setting for the team to decide.

## 8. Updates once approved

| Target | Update |
|---|---|
| Plan 025 §3, §4, §7, §11 | Link the GitHub approvals on this PR; record the D6 route freeze date |
| Plan 026 | Point Q-FE-1 to Q-FE-3 to the approved ADR7 items |
| `api-server/APPROVALS.md` | Replace the disputed notices |
| Plan 022 | *Done in the review corrections:* §8.1 owner supersession note; §11.2, §11.3 and §11.10 pending-accounts route, DTOs and exception. *Still to do:* §7.2 audit allowlist (`user.registration_denied` if Option B) and the hosted-deployment list |
| `api-server/architecture/api-design.md` §7.3 and `authentication-and-authorization.md` | Add the pending-accounts route(s) and the registration flow |
| `shared/contracts/m1-identity/` | *Done:* the three pending-account fixtures were added under `0.3.0-proposed` (an additive proposed route), and `manifest.json` was regenerated. *At freeze:* bump the version; add deny fixtures if Option B |
| `api-server#5` | Hold notice now; after ADR7-7, a comment linking the approvals, and the hold removed from the handoff |
| `api-server#6` | Add the pending list, `AuthAdminPort.list_users`, and deny if Option B |
| `api-server#7` | Add sign-up → pending → approve → access acceptance |
| `api-server#8` | Add hosted Auth settings: sign-up, email confirmation, CAPTCHA, Google provider, redirect URLs |
| `api-server#9` | Region attribute, if ADR7-6 is approved |
| `api-server#12`, `#16` | Dashboard consumer fixtures for the run list, summaries and inspector |
| `web-dashboard` | Issues drafted by the frontend teammate: auth integration, approval UI, scope alignment after S-1 to S-4 |

### Sign-off (filled only from GitHub reviews on this PR)

| Role | GitHub login | Items | Decision | Evidence |
|---|---|---|---|---|
| Frontend lead | `Pakibabes` | ADR7-1 to ADR7-9 | **Approved `c729a95`** (dismissed after #16); re-review of the final head pending. S-1 and S-4 positions recorded in §4 as proposals; regions corrected to all Philippine regions | [review](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/15#pullrequestreview-6202140641) on `c729a95`; [correction](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/15#issuecomment-7436150841) |
| Frontend lead (Gate C note) | `Pakibabes` | ADR7-1 to -5, -7 | Final-text re-approval still pending (deferred, [#27](https://github.com/PhilRice-Group-N/documentation-and-architecture/issues/27)). Gate C frontend acceptance was given by the **owner as an exception**, not by the frontend lead | [api-server#8 decision](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7507854206) |
| QA | `curlyliii` (025 named `sphynxxx`; the team to confirm) | ADR7-1, -2, -3, -8, -9 | **Changes requested** on ADR7-1 and ADR7-3, addressed in §2 and 022 §11.10. ADR7-2 aligned with a condition, now stated. ADR7-8 aligned as a deferral. ADR7-9 aligned in principle | [review](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/15#pullrequestreview-6202227678) on `c729a95`; re-review pending |
| QA (confirmed login) | `everything73211` (confirmed by the owner, 2026-12-08) | ADR7-1, -2, -3 | Pending; deferred by the owner's 2026-12-08 decision. `curlyliii`'s 2026-12-06 approval of `ad51c25` is a Backend Lead review (see api-server#12) | [request](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/15#issuecomment-7505253171); [documentation-and-architecture#27](https://github.com/PhilRice-Group-N/documentation-and-architecture/issues/27) |
| Backend lead | `jones21312321313213` | Gate A first (ADR7-7, ADR7-1), then ADR7-2 to ADR7-9 | Pending | — |
| Owner | `jones21312321313213` | Q-FE supersession (ADR7-1, ADR7-2, ADR7-5) | Decided 2026-12-05 (§2); **confirmed on GitHub 2026-12-08** on the final text `ad51c25`. Gate C completed under the owner's revised acceptance boundary (frontend acceptance by owner exception; QA acceptance deferred) | [api-server#8 decision](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7507854206); [Authorization C](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7509181125) |
| Research adviser | — | ADR7-8 | Pending | — |
