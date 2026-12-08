# QA Test Report — Gate C (ADR7-5): M1 sign-up → pending → approve → access, local Supabase Auth

> Prepared by Claude (AI coordinating agent) for api-server#8 (BE-M1-07). Accounts are synthetic `@example.com` addresses or Google **test users** of the GrainVision OAuth app (named here only as "Google test user 1–3"). No user IDs, keys or local paths are recorded.
> Part A is Claude's technical verification. It is **not** FE/QA acceptance. Part B rows stay `Unexecuted` until the QA tester (@everything73211), with the frontend lead, runs them and signs off.

## Metadata
| Field | Value |
|---|---|
| **Report ID** | `TR-001` |
| **Execution Date** | `2026-12-08` (Parts A and C, owner acceptance, hosted smoke). Part B: not executed (deferred) |
| **Tester** | Claude (technical checks, not acceptance); project owner `@jones21312321313213` (browser runs). Part B: `@everything73211` (QA), **not executed** |
| **Target Acceptance Gate** | `Non-Gate` (ADR-007 Gate C / ADR7-5, api-server#8) |
| **Evidence Class** | `Software Fixtures` (real local Supabase Auth + real adapter; synthetic accounts; no AI) |
| **Overall Result** | `Partial`: Parts A and C and the hosted smoke test pass; Part B (independent QA UI acceptance) **Unexecuted, deferred** by owner decision ([api-server#8](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7507854206); tracked in documentation-and-architecture#27) |

## Repositories & Revisions Tested
| Repository | Branch | Exact Commit SHA | Artifact |
|---|---|---|---|
| api-server | main | `7dd6409` | `.venv` from `requirements-dev.lock` |
| web-dashboard | main | `14f70cf` | `npm ci` |
| Supabase CLI local stack | — | CLI `3.5.0` | auth, kong, db, mailpit only |

## Test Environment & Inputs
- Ubuntu, Python 3.12, Node 24, Docker Desktop. Local Supabase Auth: issuer `http://127.0.0.1:54321/auth/v1`, **ES256** JWKS (single P-256 key), sign-up on, email confirmation on, anonymous off, mail to Mailpit.
- api-server: `GV_ENV=test` (no validator weakened), local PostgreSQL 17 database `gv_gatec` at `0002_capture` (local only), runtime login `gv_api_test_gatec` (member of `gv_runtime`), real `SupabaseAuthAdmin` against the local stack.
- Inputs: synthetic `@example.com` accounts generated per run. No real or research data.

## Test Execution Results
### Part A — Claude technical verification (API level, run `eda6df`)
| QA Test ID | Related | Method | Expected | Observed | Status |
|---|---|---|---|---|---|
| QA-API-GC-01 | ADR7-2 | Supabase `/signup` | 200, no session before confirmation | as expected | Pass |
| QA-API-GC-02 | ADR7-2 | password sign-in before confirmation | 400 `email_not_confirmed` | as expected | Pass |
| QA-API-GC-03 | ADR7-3 | `GET /v1/pending-accounts` | unconfirmed user absent | absent | Pass |
| QA-API-GC-04 | ADR7-2 | Mailpit confirmation link | 303 redirect, then sign-in succeeds | as expected | Pass |
| QA-API-GC-05 | ADR7-2/7 | `GET /v1/auth/me`, unapproved | 403 `account_not_provisioned` | as expected | Pass |
| QA-API-GC-06 | ADR7-3 | pending list | 1 entry, provider `email`, `Cache-Control: no-store` | as expected | Pass |
| QA-API-GC-07 | Package L | approve with wrong `expected_email` | 422 reason `email_mismatch` | as expected | Pass |
| QA-API-GC-08 | ADR7-2 | `POST /v1/users` role operator | 201 | as expected | Pass |
| QA-API-GC-09 | Package L | second link of the same identity | 409 | as expected | Pass |
| QA-API-GC-10 | ADR7-2 | `/v1/auth/me` after approval | 200, role `operator` (sign-up metadata `role=admin` ignored) | as expected | Pass |
| QA-API-GC-11 | ADR7-3 | pending list after approval | entry gone | as expected | Pass |
| QA-API-GC-12 | authz | operator: list users, pending list, self-promotion PATCH, approve another user | 403 each | 403 ×4 | Pass |
| QA-API-GC-13 | lifecycle | deactivate → `/v1/auth/me` → reactivate | 200, 403 `account_inactive`, 200 | as expected | Pass |
| QA-API-GC-14 | lifecycle | demote / deactivate the last active admin | 409 `last_admin` | 409 `last_admin` ×2 | Pass |
| QA-API-GC-15 | ID-7 (email) | re-sign-up same email, and case variant | still 1 Auth user; no pending duplicate | as expected | Pass |

### Part B — FE/QA acceptance through the dashboard UI (http://localhost:5173)
| QA Test ID | Scenario | Status |
|---|---|---|
| QA-UI-GC-01 | Register → "check your inbox" → Mailpit link (same browser) → `/auth/callback` → `/account` awaiting approval | Unexecuted |
| QA-UI-GC-02 | Admin: Users → Pending tab lists the user; approve with role; user reloads → role home | Unexecuted |
| QA-UI-GC-03 | Non-admin cannot reach Users/Pending (UI and direct URL) | Unexecuted |
| QA-UI-GC-04 | Deactivate → user sees inactive screen; reactivate restores; last-admin protection message | Unexecuted |
| QA-UI-GC-05 | Approval with stale data (409) and email mismatch (422) messages | Unexecuted |
| QA-INT-GC-G0 | Local Google provider: settings list `google`; authorize → accounts.google.com, redirect URI `http://127.0.0.1:54321/auth/v1/callback`, local client ID, scopes `email profile` (Claude, 2026-12-08) | Pass (technical) |
| QA-INT-GC-ID7a | Email confirmed, then Google with the same address → one Auth user (identities email + google), one pending entry, same `sub` | Pass (Part C A-1/A-2, P-1..P-3) |
| QA-INT-GC-ID7b | Google first, then email sign-up with the same address → no second Auth user | Pass (Part C B-1/B-2) |
| QA-INT-GC-ID7c | Unconfirmed email sign-up, then Google with the same address → record result; never two pending entries | Pass (Part C C-1..C-3) |
| QA-INT-GC-ID7d | Two different addresses → two pending entries (expected) | Pass (Part C) |

### Part C — ID-7 browser runs (owner in browser; Claude inspection via `id7_inspect.py`)
| Step | Action (owner, Chrome, http://localhost:5173) | Observed (Claude inspection) | Status |
|---|---|---|---|
| A-1 (2026-12-08) | Email registration Google test user 1 → Mailpit confirmation link → callback → "Awaiting approval" screen | 1 Auth user, email confirmed, providers `[email]`, identities `[email]`; pending entries 1 (provider `email`); no `gv.users` row | Pass (baseline; also covers QA-UI-GC-01 flow, owner-run, not QA acceptance) |
| A-2 (2026-12-08) | Sign out → "Continue with Google" as Google test user 1 → "Awaiting approval" | Still 1 Auth user, same UUID; providers `[email, google]`, identities `[email, google]` (automatic linking); pending entries 1 (provider label `email`, first provider); `gv.users` rows for this UUID 0; total Auth users unchanged (6) | Pass |
| **Case A (QA-INT-GC-ID7a)** | Confirmed email account, then Google with the same address | One identity, one UUID, one pending entry | **Pass** |
| B-1 (2026-12-08) | Sign out → "Continue with Google" as Google test user 2 (consent screen → Continue) → "Awaiting approval" | 1 Auth user, email confirmed (by Google), providers `[google]`, identities `[google]`; pending entries 1 (provider `google`); `gv.users` rows 0; total Auth users 7 | Pass (baseline) |
| B-2 (2026-12-08) | Sign out → email/password registration as Google test user 2 | Dashboard: "An account with this email already exists. Log in instead." (Auth error `user_already_exists`/`email_exists`); no Mailpit email; still 1 Auth user, same UUID, identities `[google]` only, **no password set**; pending entries 1; `gv.users` rows 0; total Auth users 7 | Pass |
| **Case B (QA-INT-GC-ID7b)** | Google first, then email sign-up with the same address | Refused; no second user, no password attached | **Pass** |
| **Case D (QA-INT-GC-ID7d)** (2026-12-08) | Two different Google addresses (Google test user 1 with email+google, Google test user 2 with google) | 2 Auth users, distinct UUIDs; 2 pending entries, one per UUID; `gv.users` rows 0 | **Pass** (expected: admin approves each separately) |
| Observation (see follow-up) | B-2 message | Confirms that an address is registered (account enumeration). ADR-007 has no requirement on this; recorded for owner/FE decision, not a defect | Info |
| C-1 (2026-12-08) | Email/password registration as Google test user 3 → "Check your email"; Mailpit received confirmation, link **not** clicked | 1 Auth user, **unconfirmed**, providers `[email]`, identities `[email]`, password set (presence only), never signed in; pending entries **0** (unconfirmed not listed); `gv.users` rows 0; total Auth users 8 | Pass (baseline) |
| C-2 (2026-12-08) | "Continue with Google" as the same address, confirmation link still unclicked → "Awaiting approval" | Same UUID; still 1 Auth user (total 8); identities now `[google]` only — the unconfirmed `email` identity was **removed** and the password **cleared**; email confirmed (by Google); pending entries 1 (provider `google`); `gv.users` rows 0 | Pass |
| C-3 (2026-12-08) | One local password sign-in with the pre-confirmation password (from a 0600 file, then shredded) | **Refused**: 400 `invalid_credentials` | Pass (no pre-account takeover) |
| **Case C (QA-INT-GC-ID7c)** | Unconfirmed email sign-up, then Google with the same address | One user, one pending entry; unverified password cannot sign in | **Pass** |
| Follow-up (non-blocking, outside #8) | Account enumeration via the B-2 sign-up message | Owner/FE decision on a neutral message later | Info |
| P-1 (2026-12-08) | Owner (incognito) signs in as local synthetic admin → Users → Pending → approve Google test user 1 as **operator** | `gv.users` row for UUID: role `operator`, active, version 1, `created_by_user_id` = local admin (`GateC Admin`); audit `user.created` by actor `user` (admin id), outcome `success`; pending entry removed | Pass |
| P-2 (2026-12-08) | Owner signs in with **Google** as Google test user 1 | Lands on `/results`, "API Connected"; no Users in sidebar; `/users` redirects to `/results`. Auth: same UUID, identities `[email, google]`, Google sign-in at 05:43:04Z after approval (05:42:39Z) | Pass |
| P-3 (2026-12-08) | Claude API check with a locally minted session for the same user (admin `generate_link` on the local stack; Google proof is P-2) | token `sub` = original UUID; `/v1/auth/me` 200 role `operator`; operator `GET /v1/users`, `GET /v1/pending-accounts`, `POST /v1/users` (self-escalation attempt), `PATCH` own role → **403 `forbidden`** ×4; role unchanged (`operator`, version 1); identities unchanged | Pass |
| P-4 (2026-12-08) | Other accounts | Google test user 2 and Google test user 3 still pending, 1 entry each, no `gv.users` row | Pass |
| **Local ID-7 verification** | Cases A, B, C, D + post-approval Google access | All pass on the local Supabase Auth stack (Claude technical evidence + owner browser runs; **not** QA acceptance) | **Complete** |

### Researcher lifecycle (Claude, API level, 2026-12-08; synthetic account)
Approve as researcher → `/v1/auth/me` 200 researcher → `GET /v1/users`, `GET /v1/pending-accounts`, self-promotion `PATCH` → 403 → role changes researcher→evaluator→researcher 200 → stale `expected_version` 409 `version_conflict` → deactivate 200 → 403 `account_inactive` → reactivate 200. **12/12 pass.** Audit: `user.created` 1, `user.role_changed` 2, `user.deactivated` 1, `user.reactivated` 1, `authz.forbidden` 1. Technical evidence, not QA acceptance.

### Owner acceptance — frontend portion (2026-12-08)
The project owner (@jones21312321313213) **explicitly accepts the frontend implementation and integration for M1 Gate C** under owner authority, as a recorded **exception** to the outstanding Frontend Lead sign-off. The Frontend Lead (@Pakibabes) is unavailable; this acceptance is the owner's own and is **not** attributed to the Frontend Lead.
Basis (owner personally verified in the browser, local stack, web-dashboard `14f70cf`, api-server `7dd6409`): email registration and confirmation; Google OAuth registration and sign-in; awaiting-approval behaviour; administrator approval; post-approval dashboard access; operator role restrictions; denied access to `/users`; all four ID-7 scenarios (Part C), plus Claude's technical evidence (Parts A and C).
Independent QA acceptance of Part B is **deferred, not waived** (owner decision, [api-server#8](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7507854206); documentation-and-architecture#27).

### Hosted smoke test under Authorization C (2026-12-08)
Owner browser steps; Claude read-only checks; dashboard `14f70cf` on `http://localhost:5173` against hosted Auth; API `7dd6409` against the hosted M1 database as `gv_api`. Authorization: [api-server#8](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7509181125); evidence: [api-server#8](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7510105695).
| Step | Observed | Status |
|---|---|---|
| S1 | sign-up on; providers `email` + `google`; confirmation required; anonymous, phone, SAML and passkeys off; ES256 only | Pass |
| S2 | email sign-up of Google test user 1 → real confirmation email via custom SMTP within ~1 min (**in Gmail Spam**) → "Awaiting approval" (`403 account_not_provisioned`); 1 confirmed Auth user; no `gv.users` row | Pass |
| S3 (ID-7 hosted) | Google sign-in, same address → same Auth user, identities `email` + `google`; 1 pending entry; no new `gv.users` row | Pass |
| S4 | owner approves as `operator` → 1 `gv.users` row (active, created by the bootstrap admin) + 1 `user.created` audit row; Google sign-in reaches `/results`; Users hidden; `/users` redirects | Pass |
| S5 | catalog, grants, RLS, triggers, runtime denials, TLS identical to the preflight except row counts; Alembic `0001_identity`; M1 drift none | Pass |
| Deviation | 54 `auth.account_not_provisioned` denial audit rows on hosted (approved denial auditing; repeated `/v1/auth/me` calls while pending). Owner acknowledged; preserved | Info (web-dashboard#12) |

### Part B instructions (for the deferred QA run)
Run on a local Supabase Auth stack (Auth, gateway, database, Mailpit; ES256 key; sign-up and confirmation on) with api-server `7dd6409` (`GV_ENV=test`, real Auth Admin adapter) and web-dashboard `14f70cf` (`VITE_USE_MOCKS=false`). Use synthetic `@example.com` addresses; open each confirmation link in the same browser; keep the admin session in an incognito window. Execute QA-UI-GC-01 to -05 above, plus: second admin tab edit → stale-version message; unapproved user signing out and in stays on "Awaiting approval". Record Pass/Fail with observations; open a GitHub issue for each defect.

## Defects Found
- None.

## Limitations & Scope Guard
- Parts A and C ran on a local Supabase Auth stack; the hosted project is covered only by the S1–S5 smoke test above.
- Part A exercises the API directly. Owner browser runs are not independent QA acceptance; Part B is unexecuted.
- Google sign-in is limited to the OAuth app's listed test users while the app is in Testing mode.
- Hosted rate limits, CAPTCHA (off) and SMTP deliverability (Spam) were not load-tested.

## Sign-Off / Next Steps
- Deferred: QA (@everything73211) runs Part B; the frontend lead's ADR-007 sign-off (documentation-and-architecture#27).
- Follow-ups: web-dashboard#11 (neutral sign-up message), web-dashboard#12 (`/v1/auth/me` call frequency), api-server#42 (legacy keys / HS256), api-server#43 (domain email sender), api-server#44 (`--authorization-ref` format).
