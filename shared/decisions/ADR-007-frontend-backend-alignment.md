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

## 1. Current state

**Backend (`api-server@85ac4b9`).**

- Merged: health route `GET /v1/health`, safe error handling (#3), the M1 schema `gv.users` and `gv.audit_events` with append-only audit (#4), and hosted-compatible provisioning scripts (#8, PRs #30–#31). The hosted database has the schema only (update [005](../../api-server/updates/005-hosted-schema-initialization.md)).
- Not started: token verification and `GET /v1/auth/me` (#5), user management routes (#6), integration (#7) and every M2+ capability (#9–#23). No `#5` branch or PR exists. The go brief for #5 is written but no implementation has begun.
- `gv.users` holds only approved identities. `role` is `NOT NULL` and limited to `admin`, `researcher`, `operator` and `evaluator`. A row is the only thing that grants access.

**Frontend (`web-dashboard@852991f`).** The frontend is unchanged since Plan 025 read it.

- 13 routes: `/`, `/about`, `/login`, `/register`, `/docs`, `/docs/$slug`, and, behind a guard, `/results`, `/scans/$scanId`, `/devices`, `/analytics`, `/profile`, `/test-grading` and `/suggestions`.
- Every call in `src/api/index.ts` reads in-memory mocks from `src/mocks/seed.ts`. There is no HTTP client, no Supabase client and no `/v1` call yet.
- Mock roles are `user` and `superadmin`. `login()` returns `superadmin` for any password of 8 or more characters. `register()` is a three-step wizard (email or Google, name, password) and returns role `user`.
- The domain model is a multi-factor grade: `premium`, `g1`–`g5` and `off`, from broken, chalky, brewers, discolored and red percentages, plus foreign matter and paddy. It also has grain-level corrections that change the grade, suggestions, device telemetry and regions.
- `docs/BACKEND_PLAN.md` still describes open sign-up, region-scoped admins and `superadmin`. The frontend teammate's current proposal (§3) has moved away from that plan.

**Governance.** Every merged PR in `api-server` and `documentation-and-architecture` was opened and merged by the same account. Plan 025 §4 records frontend and QA agreement as "private message, reported by the project owner". No GitHub review from either teammate exists. §2 and §7 address both gaps.

## 2. Correction of the approval record

| Record | What it says | Status under this record |
|---|---|---|
| [025 §4](../../api-server/plans/025-m1-identity-finalization-record.md#4-frontend-and-qa-agreement) | Frontend and QA "Agreed" through private messages; the D6 route freeze is "final" | **Disputed by the frontend teammate.** This is not GitHub approval evidence. The D6 route freeze is **not final** |
| [025 §3, §7, §11 item 2](../../api-server/plans/025-m1-identity-finalization-record.md#3-gv-d12-frontend-and-backend-contract-alignment) | GV-D12 "resolved" | **Reopened.** It is resolved only by §8 approvals |
| [026](../../api-server/plans/026-m1-owner-decision-record.md) Q-FE-1 to Q-FE-3 | Invitation-only onboarding; no regions or `superadmin`; email/password only, Google deferred | **Disputed.** They were recorded as owner decisions on frontend questions without frontend approval on GitHub. They now count as one proposal among those in §3 |
| 026 D1–D9, TP-1–TP-6 | Backend-internal decisions | **Unchanged.** Only D4–D6 touch the frontend; D4–D6 are reopened as far as §3 requires |
| [`APPROVALS.md`](../../api-server/APPROVALS.md) status lines | "route freeze final" | Marked disputed, pointing to this record |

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
| ID-1 | Onboarding | Public register wizard (email/password or Google); accounts wait for admin approval | Invitation only; public sign-up off (022 §8.1 and its hosted-deployment notes; 026 Q-FE-1) | Allow public sign-up in Supabase Auth; keep linking as the approval step | No | Anyone can create a Supabase identity. It gets no data: no `gv.users` row, Data API off, no grants to `authenticated`. Require email confirmation, keep anonymous sign-in off, enable CAPTCHA or rate limits, and confirm no Storage policy grants `authenticated` | Frontend calls Supabase `signUp` / OAuth directly. Backend code is unchanged. Enabling sign-up is a hosted setting under #8 and needs separate written authorization |
| ID-2 | Pending state | A "pending" account state | No row → `403 account_not_provisioned` | None in the contract. The frontend shows "awaiting approval" for this code | No | Pending, denied and unknown identities look the same to the user, so nothing can be enumerated | Reuse `account_not_provisioned` unchanged. The frontend owns the message text |
| ID-3 | Pending list | Admin screen that lists pending registrations | Not specified. 022 §11 says browser DTOs never carry email or `auth_user_id` | New admin-only route, proposed `GET /v1/pending-accounts`. It returns `auth_user_id`, email, sign-in provider and `created_at` for confirmed, non-anonymous, non-banned identities with no `gv.users` row | No | First browser DTO carrying email and provider UID. Admin only, and an explicit exception to 022 §11. Non-admins get the standard zero-disclosure `403 forbidden`. Requires the server-only secret key that Package L already uses | Add a read-only `AuthAdminPort.list_users` and filter in the service. Bound the result at research scale (for example 1,000) |
| ID-4 | Approve and assign role | Admin approves and assigns the role; users never pick one | `POST /v1/users` (Package L), admin only | None. The approval screen prefills `auth_user_id` and `expected_email` from ID-3 | No | Unchanged: the link verifies the provider identity every time | Reuse #6 as specified |
| ID-5 | Deny | Admin can deny a registration | No deny action | **Option A (MVP):** no deny route; an unapproved identity stays inert and an operator removes it in Supabase. **Option B:** `POST /v1/pending-accounts/{auth_user_id}/deny` bans the provider identity and writes audit action `user.registration_denied` | No (audit `action` is free text with a length check; the allowlist is application-level) | B adds a provider **write** through the secret key. Ban, not delete, so the denial is reversible and a later link fails with `banned` | Start with A. Add B under #6 if the team wants it in M1 |
| ID-6 | Google sign-in | Google button on login and register | Deferred (026 Q-FE-3). Token verification is method-agnostic | Configure the Google provider in Supabase Auth | No | OAuth client secret lives in Supabase only. Restrict redirect URLs to the dashboard origins. Google identities have confirmed email, so the Package L check passes | No backend code change. Hosted setting under #8 with separate written authorization |
| ID-7 | Duplicate identities | — | `auth_user_id` is unique; email is not stored in `gv` | Confirm that Supabase links Google and email/password identities with the same confirmed email into one user before enabling Google | No | Two provider users for one person could be approved twice | ID-3 shows the provider and email, and the admin approves one. Verify the linking behaviour when #8 configures Google |
| ID-8 | Roles | Mock `user` / `superadmin` | `admin`, `researcher`, `operator`, `evaluator` | Frontend replaces its mock roles. **No disagreement** with the frontend proposal | No | — | Frontend change only |
| ID-9 | Regions | Filters, not authorization (proposal); region-scoped admins in the old plan | No region scoping. No region attribute in the blueprint data model | Agree that regions are filters only. A region filter needs a region attribute on a device or capture session | Not in M1. Possibly a column in #9's `0002_capture`, never a new table | Filters never widen access | Decide the attribute when #9's contract is drafted |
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
- **S-2 Corrections.** Editing labels to change a result conflicts with immutable runs. Human judgement belongs in the blinded evaluator workflow (#22).
- **S-3 Suggestions.** Not in the blueprint. Keep as a later item only if the team approves it.
- **S-4 Device telemetry.** CPU, memory and temperature are not in any contract. Device status from registration and sync (#17, #18) is.

No new table is proposed for any row. Overview, analytics and region filters are derived from run data.

## 5. Recommended sequence

| Step | Backend | Frontend | QA | Conflict-free because |
|---|---|---|---|---|
| 0 now | PR #32 review continues. #5 on hold | Review this PR; draft frontend issues | Review this PR | No code depends on the open items |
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
| ADR7-1 | Mark 025 §4 and 026 Q-FE-1 to Q-FE-3 as disputed (§2). ADR7-7 replaces the disputed route freeze for `/v1/auth/me` only | Frontend, backend, QA |

**Gate B: before Issue #6 starts.**

| ID | Proposal | Approvers |
|---|---|---|
| ADR7-2 | Registration with admin approval (ID-1, ID-2, ID-4): pending = Supabase identity without a `gv.users` row; approval = Package L link `POST /v1/users`; no migration | Frontend, backend, QA |
| ADR7-3 | Admin-only `GET /v1/pending-accounts` with the email and provider-UID exception (ID-3); fixtures merge before code | Frontend, backend, QA |
| ADR7-4 | Deny: Option A now, Option B later or in #6 (ID-5) | Frontend, backend |
| ADR7-6 | Regions are filters only; the attribute is decided in #9 (ID-9) | Frontend, backend |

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
| Plan 022 | §8.1 sign-up rule, §11 routes, §11 browser-DTO exception for ID-3, §7.2 audit allowlist (`user.registration_denied` if Option B), hosted-deployment list |
| `api-server/architecture/api-design.md` §7.3 and `authentication-and-authorization.md` | Add the pending-accounts route(s) and the registration flow |
| `shared/contracts/m1-identity/` | Bump to `0.4.0-proposed`; add pending-list `200` and `403` (and deny) fixtures; regenerate `manifest.json` |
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
| Frontend lead | `Pakibabes` | Gate A first (ADR7-7, ADR7-1), then ADR7-2 to ADR7-9 | Pending | — |
| Backend lead | `jones21312321313213` | Gate A first (ADR7-7, ADR7-1), then ADR7-2 to ADR7-9 | Pending | — |
| QA | `sphynxxx` | ADR7-1, -2, -3, -8, -9 | Pending | — |
| Research adviser | — | ADR7-8 | Pending | — |
