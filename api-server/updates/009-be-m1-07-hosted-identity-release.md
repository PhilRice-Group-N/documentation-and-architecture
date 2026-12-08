# Development Update — BE-M1-07 Hosted M1 Identity Release, Supabase Auth Admin Adapter and Gate C

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-08` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Planning and coordination: Claude. Implementer: AGY (`gemini-4-hydrogen-low`, low effort; no Codex fallback needed). Hosted dashboard changes and browser runs: the project owner |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#8`. Implementation PR [#41](https://github.com/PhilRice-Group-N/api-server/pull/41) (merged) |
| **Branch** | `jones21312321313213/Issue-8` |
| **Source Commit SHA(s)** | `2a4d41c` (adapter, settings, wiring, hosted bootstrap mode), `ee9fb72` (Codex corrections: hosted preflight, timestamp parsing, read caps, adapter tests), `61fd054` (hosted port check, driver log silencing, lookup read-cap test) |
| **Final Head SHA** | `61fd054abb59f7492f553aa1989edc0d8bbdaae1` |
| **Merge SHA** | `7dd6409f6b6275e3f6c0197933fc05dc9132ee08` (merged 2026-12-07 by `everything73211`, not the author) |
| **Decisions** | Hosted authorizations on #8: A (read-only; recorded in [7491513996](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7491513996)), B0 [7492047823](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7492047823), B1 [7504884678](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7504884678), C [7509181125](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7509181125). Owner acceptance boundary [7507854206](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7507854206) |
| **Review Evidence** | **AI technical review (Codex; not an approval):** full review of `2a4d41c` (4 blocking findings), focused re-reviews of `ee9fb72` (2 items) and `61fd054` (satisfactory). **Human peer review:** `everything73211` approved `61fd054` (review `6226789837`) |
| **Post-merge Verification** | Run [`47885344945`](https://github.com/PhilRice-Group-N/api-server/actions/runs/47885344945) on `7dd6409`: `lint-and-test` and `docker-build` passed. Locally at `61fd054`: 790 passed on SQLite and PostgreSQL 17 (none skipped) |
| **Related Blueprint Objective** | DO-3.1, DO-4.1 / BE-OBJ-01 |
| **Related GV Task** | GV-ARCH-03, GV-API-01 |
| **Status** | `Independently verified` (AI review, findings fixed), `Merged with human peer approval`. Hosted M1 release accepted under the owner's revised boundary. **Independent QA acceptance (TR-001 Part B) deferred** |

---

## Summary of Changes

BE-M1-07 completes M1 identity on the hosted development project `rorrrqisjaaskztsdcdx`:

1. A read-only **Supabase Auth Admin adapter** behind the existing `AuthAdminPort` (PR #41).
2. Read-only verification of the schema-only initialization from update 005.
3. A one-time hosted **administrator bootstrap**.
4. **Gate C** (ADR-007 ADR7-5): local end-to-end and ID-7 verification, then the owner-authorized hosted Auth settings (sign-up, Google, custom SMTP) and a hosted smoke test.

The hosted database stays at **`0001_identity`**; no migration was applied.

## Technical Implementation Changes (PR #41)

- **`app/integrations/supabase_auth_admin.py`**: `SupabaseAuthAdmin` implements `get_user` and `list_users` over the standard library (`urllib`).
  - **Key handling:** the `sb_secret_` key is sent only in the `apikey` header; redirects are refused.
  - **Read caps:** 64 KiB for a lookup, 4 MiB for a listing.
  - **Response validation:** timezone-aware timestamps are strictly parsed; malformed or ambiguous responses map to existing typed outcomes and fail closed; users without an email are left out of listings.
  - **Paging:** `has_more` comes from `X-Total-Count`, then `Link rel=next`, then a full page.
- **`app/config.py`**: `GV_AUTH_ADMIN_BACKEND` (`fake` default, or `supabase`) and `GV_AUTH_ADMIN_TIMEOUT_SECONDS`. With `supabase`, startup requires an https Supabase URL, a matching issuer and an `sb_secret_` key.
- **`app/main.py`**: the adapter is selected from settings; local work, tests and CI stay on the fake provider.
- **`app/db/engine.py`**: optional `connect_args` keyword on `create_db_engine` (backward-compatible).
- **`scripts/bootstrap_admin.py --hosted --authorization-ref`**: reuses the hosted preflight in `scripts/local_postgres.py` (TLS `verify-full`, live port and database checks, psycopg logging silenced).
- Tests: `tests/test_supabase_auth_admin.py`, `tests/test_bootstrap_hosted_mode.py`, plus additions to the settings and pending-accounts tests.

Deviations from plan 022, recorded in PR #41: `urllib` instead of `httpx` (no new runtime dependency), the two new settings, and email-less provider users omitted rather than failing the listing.

## Hosted Operations (all authorized on #8)

| Stage | What happened | Result |
|---|---|---|
| A (read-only) | Alembic, M1-scoped drift, catalog, grants, RLS, triggers, TLS, runtime denials, JWKS/OIDC, Auth settings, adapter `get_user`/`list_users` | Matched update 005; no discrepancies |
| B0 | Owner created one confirmed email Auth user for themselves in the dashboard | 1 eligible identity, verified twice |
| B1 | `bootstrap_admin --hosted` as `gv_api` from `7dd6409` | 1 `gv.users` admin row + 1 `system.bootstrap_admin` audit row; repeat run refused; no drift. Token checks: ES256 signature, issuer and audience verified; `/v1/auth/me` 200 admin; missing or tampered token 401 |
| C1–C5 | Owner set: custom SMTP (Gmail, port 587); email rate limit 2 → 30 per hour with confirmation on; Site URL `http://localhost:5173` with one redirect `http://localhost:5173/auth/callback`; Google provider (hosted OAuth client, Testing mode); sign-ups on (anonymous, phone, other providers and CAPTCHA off) | Verified read-only (S1) |
| S2–S5 | Email sign-up with real SMTP confirmation → pending → Google linking (ID-7) → approval as operator → access; final catalog/drift/TLS check | All pass ([evidence](https://github.com/PhilRice-Group-N/api-server/issues/8#issuecomment-7510105695)) |

Final hosted state: Alembic `0001_identity`; `gv.users` 2 (bootstrap admin, smoke-test operator); `gv.audit_events` 56 (1 `system.bootstrap_admin`, 1 `user.created`, 54 `auth.account_not_provisioned`). Platform roles have no privileges on `gv`; the Data API is disabled.

## Gate C (ADR7-5)

| Condition | Status |
|---|---|
| 1. #5 and #6, with the pending list and approval link, merged | Met (api-server #33, #34, #37) |
| 2. Sign-up → pending → approve → access and denial verified locally | Met under the owner boundary: Claude's technical runs (27/27 API checks, a 12/12 researcher lifecycle run) and the owner's browser runs on a local Supabase Auth stack ([TR-001](../../qa/test-reports/TR-001-gate-c-m1-identity.md)). Frontend accepted by **owner exception** (Frontend Lead unavailable). Independent QA acceptance **deferred** |
| 3. ID-7 duplicate identities | Met: all four cases pass locally. In case C, an unconfirmed email identity is dropped and its password cleared when Google is used, so the pre-confirmation password is refused. Case A is repeated on hosted (S3) |
| 4. Owner's written authorization of hosted settings | Given (Authorization C) |

## Integration Impact

- **web-dashboard:** no code change. `14f70cf` works unchanged against hosted Auth. Redirects use only `<origin>/auth/callback`; open the dashboard on `localhost`, not `127.0.0.1`.
- **Hosted configuration:** a deployed dashboard origin needs a new owner authorization for its Site URL and redirect entry.
- **ADR-007:** the owner confirmed §2 (ADR7-1, -2, -5). Frontend Lead and QA sign-offs are pending and deferred ([#27](https://github.com/PhilRice-Group-N/documentation-and-architecture/issues/27)). The record stays PROPOSED.

## Testing Results

- **PR #41:** 790 passed on SQLite and PostgreSQL 17; Ruff clean; Docker build success; post-merge CI passed.
- **Mocked versus real:** the PR's adapter tests use a fake transport; real-provider behaviour was verified only by the authorized hosted checks above.
- **TR-001** (local stack, synthetic and test-user accounts): Part A 27/27, researcher lifecycle 12/12, Part C ID-7 A–D plus post-approval access all pass; **Part B not executed**.

## Known Issues

- **Audit-count deviation:** Authorization C anticipated one audit row. The smoke test also wrote 54 `auth.account_not_provisioned` denials (approved denial auditing; the dashboard repeats `/v1/auth/me` while a user is pending). The owner acknowledged it; rows preserved. Follow-up: web-dashboard#12.
- **Bootstrap authorization reference:** the web URL with `#` was refused by the pattern, so the B1 audit row stores the comment's API URL. Follow-up: api-server#44.
- **Email:** Gmail-to-Gmail confirmation mail lands in Spam. Follow-up: api-server#43.
- **Account enumeration:** the sign-up message reveals existing addresses. Follow-up: web-dashboard#11.
- **Legacy keys:** the previous HS256 secret is not revoked, so the legacy `anon`/`service_role` keys still work. The API rejects HS256. Follow-up: api-server#42.
- **Health check:** `/v1/health` on main reports `degraded` against hosted (database at `0001_identity`, code head `0002_capture`). M2 is not authorized on hosted.
- **Free plan:** no leaked-password protection, session time-box or inactivity timeout. CAPTCHA off (owner decision: rate limits for the controlled MVP).
- **Google sign-in:** limited to the OAuth app's listed test users while it is in Testing mode.

## Remaining Work

- Independent QA acceptance (TR-001 Part B) and ADR-007 Frontend/QA sign-offs: documentation-and-architecture#27.
- Follow-ups: web-dashboard#11, #12; api-server#42, #43, #44.

## Related Architecture Documents

- [ADR-007](../../shared/decisions/ADR-007-frontend-backend-alignment.md)
- [`022`](../plans/022-m1-identity-design-reconciliation.md)
- [`005`](005-hosted-schema-initialization.md)
- [`006`](006-m1-integration-and-pending-accounts.md)
- [`supabase-integration.md`](../architecture/supabase-integration.md)
- [TR-001](../../qa/test-reports/TR-001-gate-c-m1-identity.md)
