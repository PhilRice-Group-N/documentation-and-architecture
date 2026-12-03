# Authentication, Authorization and Security

> **Status: PROPOSED — not approved for implementation unless listed as authorized in the README status table. Nothing described here is implemented. Supabase Auth for people with application-owned roles (SB-02), modern keys and asymmetric JWT (SB-08) and no direct browser data access (SB-04) are human-approved directions; WG-1 implements **none** of this (only configuration placeholders).**
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); not approved, not implementation-authorized.
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/003`](../plans/003-backend-architecture-plan.md) (revision 3, `8a012f2`) §6, §10, §14.5; [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03) §5, §7; M1 identity reconciled by [`plans/022`](../plans/022-m1-identity-design-reconciliation.md). Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

Who may call what, how people and devices prove their identity, and how evaluator blinding is enforced.

## 6. Authentication, Authorization and Blinding

### 6.0 In plain English

- **People** prove who they are to **Supabase Auth** (email + password from the dashboard). FastAPI checks the resulting token on every request and then looks up the person in GrainVision's own `users` table to find their **one** role. Nothing the browser or Supabase user metadata says can change a role.
- **Devices** never use Supabase. They prove who they are to FastAPI with `X-Device-ID` + `X-Device-Token`.
- **Every route** declares which roles may call it; everything else is denied. Evaluators can only reach their own blinded assignments.

### 6.1 Principals (revised by `010`)

| Principal | How it authenticates | Notes |
|---|---|---|
| User (browser) | Signs in with `supabase-js` (publishable key) → sends `Authorization: Bearer <access token>` to FastAPI | No cookies, so no cookie-CSRF; strict CORS allowlist remains |
| User (scripts, CI, QA) | Same bearer token; automated tests use a **local test issuer** (test key pair + JWKS fixture), never the hosted project | |
| Device | `X-Device-ID` + `X-Device-Token` on every `/v1/edge/*` request **and on `POST /v1/sessions`** (contracts: "scoped operator/device auth") `[CX-10]`, over TLS on untrusted networks | Token verified against non-revoked, unexpired `device_credentials`; device must be `active`; a device may only act for its own `device_id`. The secret is provisioned by a server-side command, never shown in a browser. Token semantics (hashed bearer secret vs per-request signature) is OD-17 (pending). |

### 6.1a Token verification (SB-02, SB-08 — approved direction; M1 details PROPOSED: [`016` §7](../plans/016-corrected-m1-implementation-readiness.md#7-fastapi-token-validation-contract-corrects-gv-c05), [`022` §10](../plans/022-m1-identity-design-reconciliation.md#10-jwt-verification-gv-c05-final-proposal))

1. Read `Authorization: Bearer <token>`; missing or malformed header → `401 not_authenticated` (`details.reason ∈ {missing, malformed, expired, invalid}`, `WWW-Authenticate: Bearer`).
2. Verify locally with PyJWT against `{GV_AUTH_ISSUER}/.well-known/jwks.json` (never token headers such as `jku`/`x5u`/`jwk`): asymmetric algorithms only (`GV_AUTH_ALLOWED_ALGORITHMS` ⊆ `{ES256, RS256}`, never `HS256` or `none`), key selected strictly by `kid` with matching key type, signature verified first, required claims `iss`, `aud`, `exp`, `iat`, `sub` (canonical UUID), `role = authenticated`, `session_id`, and `is_anonymous = false`, with **30 s clock leeway** on `exp`, `nbf`, and `iat` (`022` TP-2). Any failure → `401 not_authenticated`.
3. **JWKS caching and stale grace — PROPOSED ([`022` §10](../plans/022-m1-identity-design-reconciliation.md#10-jwt-verification-gv-c05-final-proposal), X-06, TP-1):** Fresh TTL is **600 s (10 min)**. On an unknown `kid`, perform at most one single-flight refetch per **60 s**; if still unknown → `401 not_authenticated` (`reason = invalid`). A **successful** refresh replaces the cached key set immediately (so a key removed from JWKS stops working at the next successful refresh). Only when a refresh **fails** may cached keys remain usable for at most `GV_AUTH_JWKS_STALE_GRACE_SECONDS` past their fresh TTL (default `1800` s, allowed `0–1800`; `0` = fresh-only). Past that grace window, or when no cache exists → `503 auth_keys_unavailable` (`Retry-After: 30`, fail closed).
4. Look up `users` by `auth_user_id = sub`: no row → `403 account_not_provisioned`; `is_active = false` → `403 account_inactive`. The role comes **only** from this row.
5. `user_metadata` and `app_metadata` claims are ignored for authorization.

**Key rotation and revocation latency (proposed).** Supabase lets the owner add a standby signing key and rotate; because FastAPI refetches the JWKS on unknown `kid` and caches ≤ 10 minutes, rotation needs no deployment. Normal signing-key revocation latency is ≤ 20 min (Supabase layers) + ≤ 10 min (local TTL) ≈ 30 min, or up to ≈ 60 min worst case during a JWKS outage when stale grace is 1800 s; local account deactivation takes effect on the very next request ([`022` §10](../plans/022-m1-identity-design-reconciliation.md#10-jwt-verification-gv-c05-final-proposal)).

### 6.1b Account provisioning, bootstrap and recovery (prevents privilege escalation — M1 details PROPOSED)

- Supabase **public sign-up and anonymous sign-in are disabled**; other providers are off.
- **Admin account creation (`POST /v1/users`) — PROPOSED, owner decision (`M1-D4`, `M1-D5`, `M1-D6`; [`022` §8](../plans/022-m1-identity-design-reconciliation.md#8-account-creation-gv-c02-two-coherent-packages)):** The earlier delete-on-failure compensation rule is **withdrawn** (`022` X-02; Codex GV-C02). Two coherent proposed packages await owner selection:
  - **Package L (link-only, planner-recommended for M1; [`022` §8.2](../plans/022-m1-identity-design-reconciliation.md#82-package-l--link-only-narrower-alternative-from-016-56-completed)):** An admin creates the identity in the Supabase dashboard, then `POST /v1/users` verifies the existing provider identity via `AuthAdminPort.get_user(uid)` (outside any DB transaction) and inserts `users` + `audit_events` in one local transaction (no cross-system write, no `account_provisioning` table).
  - **Package P (server-side provisioning; [`022` §8.3](../plans/022-m1-identity-design-reconciliation.md#83-package-p--durable-server-side-provisioning-016-45-amended), amending [`016` §5](../plans/016-corrected-m1-implementation-readiness.md#5-account-provisioning-and-failure-recovery-corrects-gv-c02)):** `POST /v1/users` records durable intent in `account_provisioning` (`idempotency_key` in body), creates/correlates the Supabase user via `app_metadata.gv_provisioning_id`, rolls forward on retry (`202 ProvisioningPending` on ambiguity), and compensates **only** via explicit admin abandonment when proven ours and unlinked.
- **Bootstrap and break-glass recovery — PROPOSED (`M1-D8`; [`022` §9.3](../plans/022-m1-identity-design-reconciliation.md#93-bootstrap)–[`§9.4`](../plans/022-m1-identity-design-reconciliation.md#94-break-glass-recovery-corrects-x-04-x-05)):** `scripts/bootstrap_admin.py` links a verified provider UID once ever (`creation_source = 'bootstrap'`, `bootstrap_slot = 1`, `created_by_user_id = NULL`; refused permanently once any `bootstrap_slot = 1` row exists, superseding the earlier "if an admin exists" wording per `022` X-03). `scripts/recover_admin.py` is break-glass CLI recovery when **no active admin has a usable provider identity** (refusing if any usable active admin exists or if the provider is unreachable, resolving the `016` deadlock per `022` X-04, and recording `creation_source = 'recovery'`, `created_by_user_id = NULL` per `022` X-05). Both require owner written `--authorization-ref`.
- **No trigger on `auth.users`** (the predecessor's escalation path).
- Deactivation (`is_active = false`) takes effect on the next request (`403 account_inactive`); logout only discards/revokes the browser's refresh session.
- Offline lab-host login (e.g. Gate 2 Hybrid Bridge laptop) is **SB-06, pending**.


### 6.2 Role matrix (proposed, per operation) `[CX-10]`, `[CX-11]`

| Capability | admin | researcher | operator | evaluator (rater) | evaluator (adjudicator) | device |
|---|---|---|---|---|---|---|
| Manage users, roles, model artifacts; provision device credentials (server CLI) | ✔ | | | | | |
| Create samples, upload pairs | ✔ | ✔ | ✔ | | | |
| `POST /v1/sessions` | ✔ | ✔ | ✔ | | | ✔ own `device_id` only |
| Enqueue runs | ✔ | ✔ | ✔ | | | via `/v1/edge/runs`, own pairs only |
| Read runs, kernels, sweep, exports, run assets, benchmarks | ✔ | ✔ | ✔ | **403** | **403** | |
| Create reference kernels and assignments (`/v1/evaluation/*`, staff namespace) | ✔ | ✔ | | **403** | **403** | |
| Blinded task and submissions — own active rating assignment only | | | | ✔ | | |
| Original RGB/NIR of the assigned pair (`/v1/evaluator/assets/{assignment_id}/…`) — own active assignment of either kind | | | | ✔ | ✔ | |
| Blinded adjudication of a reference kernel — only when assigned as adjudicator for that pair, and never for a kernel the same person rated | | | | | ✔ | |
| Agreement, evaluation-report import | ✔ | ✔ | | **403** | **403** | |
| Resolve sync quarantine | ✔ | | | | | |
| `/v1/edge/*` | | | | | | ✔ |

Each user has exactly one role; `evaluators.evaluator_role` distinguishes rater from adjudicator, and the assignment row (`evaluator_assignments`, with an `assignment_kind` of `rating` or `adjudication`) is what authorizes each request. Whether one *person* may hold both an evaluator account and a researcher account is OD-B05.

### 6.3 Blinding rules (BE-OBJ-06, `QA-API-08`)

1. The evaluator service builds blinded payloads **only** from `reference_kernels`, `evaluator_assignments`, `evaluator_submissions` and original RGB/NIR assets; it cannot import run or measurement repositories or their ORM models (§5.3).
2. **Only evaluator operations live under `/v1/evaluator/*`** (staff assignment management moved to `/v1/evaluation/*`) `[CX-11]`. Every `/v1/evaluator/*` request checks that the assignment belongs to the authenticated evaluator **and** has the right kind (rating vs adjudication); anything else is `403` with a generic body and an `audit_events` row. In M1 (proposed, [`022` §7.2](../plans/022-m1-identity-design-reconciliation.md#72-audit_events--append-only-m1-d1-m1-d2), X-15), the audit action for role and route denials is `authz.forbidden` (with `detail_json` carrying `method` and `route_template`).
3. A deny-by-default route policy: every router declares its allowed roles **per operation**, and the **same** policy applies at every gate: authorization runs **before** the `501 not_available_until_gate` response, so an evaluator receives `403`, never `501`, on a prediction-bearing route that is not yet implemented `[CX-R06]`; a test enumerates **all** registered routes and asserts that both evaluator kinds receive `403` on every route except their permitted `/v1/evaluator/*` operations, `GET /v1/auth/me` and the unauthenticated `GET /v1/health` (which returns no research data). New routes are therefore blinded unless explicitly opened.
4. Evaluator asset URLs are assignment-scoped (`/v1/evaluator/assets/{assignment_id}/{rgb|nir}`); content hashes are not revealed to evaluators.
5. Adjudicators see the independent submissions for that kernel (bound later through `adjudication_inputs`) but no model output, and cannot adjudicate a kernel they rated.
6. Test matrix `[CX-11]`: ordinary rater, assigned adjudicator, unassigned adjudicator and assigning staff × every read, write, asset and prediction-bearing route.

## 10. Security, Privacy and Research Integrity

| Area | Measure |
|---|---|
| User authentication | Supabase Auth (SB-02): login, password policy and login rate limiting handled by Supabase; FastAPI verifies tokens (§6.1a). **Proposed (`022` X-07):** invalid, expired, or malformed tokens emit structured logs only (never `audit_events` rows, so unauthenticated callers cannot write to the database), whereas valid-token denials (`auth.account_not_provisioned`, `auth.account_inactive`, `authz.forbidden`) are recorded best-effort in `audit_events` ([`022` §7.2](../plans/022-m1-identity-design-reconciliation.md#72-audit_events--append-only-m1-d1-m1-d2)) |
| Sessions | Held by Supabase (access + refresh tokens in the dashboard); FastAPI is stateless; revocation via `users.is_active` per request |
| Authorization | Role dependency on every route; deny-by-default route inventory test; evaluator isolation (§6.3) |
| Device authentication | Header pair over TLS on untrusted networks; HMAC-SHA256 verifier with server pepper; expiry, rotation and revocation; admin-only registration; secrets issued by a server-side command only (OD-17 decides whether per-request signatures are also required) `[CX-10]` |
| Database access | **Proposed ([`022` §6](../plans/022-m1-identity-design-reconciliation.md#6-database-principals-privileges-and-rls-gv-c01-final-proposal), M1-D3):** Only `api-server` reaches the database; Supabase Data API required disabled (SB-04); dedicated schema `gv` with `PUBLIC`/`anon`/`authenticated`/`service_role` revoked, RLS enabled with explicit permissive policies for `gv_runtime` (`NOLOGIN` group role) inherited by `gv_api` (`LOGIN`, provisioned outside Alembic; supersedes `gv_app` and no-policy RLS per `022` X-01), column-limited `UPDATE` grants and no DDL/`DELETE`/`TRUNCATE`; migration owner (`postgres` on Supabase) used only by Alembic |
| Secrets | Environment variables or a mounted secrets file; `.env.example` holds placeholders only; nothing secret in Git, logs, OpenAPI examples, frontend bundles or edge devices. The Supabase **secret** key and database passwords never leave the server; the browser holds only the **publishable** key. See [`configuration-and-environments.md`](configuration-and-environments.md) |
| Uploads | Size limit enforced while streaming; content sniffing (magic bytes) and decode check; maximum pixel count (decompression-bomb guard); client filenames ignored; storage path derived from hash only |
| Asset access | Through authorized API routes only; private Supabase bucket with no policies (SB-03, SB-04); evaluator assets only via assignment-scoped routes |
| CORS | Explicit allowlist from configuration; no wildcard with credentials. Preferred deployment serves dashboard and API from one origin (reverse proxy), making CORS unnecessary in production |
| Logging | Structured JSON logs with `request_id`; never log tokens, secrets, raw images or full request bodies |
| Research integrity | Append-only evidence tables; no update code paths for runs or submissions; `ai_labels_hidden` recorded; exports carry manifests and checksums |
| Data retention and backup | Database snapshot first (`pg_dump`; SQLite online backup API), then blob store copy; restore verified by re-hashing `[CX-14]`; retention and rights-withdrawal purge procedure pending OD-10 |
| Compliance | No compliance certification is claimed. |

### 14.5 Blinded human evaluation (planned, Gate 3A)

```mermaid
sequenceDiagram
    actor R as Researcher
    actor E as Evaluator
    participant API as api-server
    participant DB as Database
    R->>API: POST /v1/evaluation/reference-kernels and assignments
    API->>DB: INSERT reference_kernels, evaluator_assignments
    E->>API: GET /v1/evaluator/tasks/{pair_id}/blinded
    API->>DB: check assignment belongs to evaluator
    API-->>E: outlines only, ai_labels_hidden = true
    E->>API: GET /v1/runs/{run_id}
    API-->>E: 403 Forbidden (audited)
    E->>API: POST /v1/evaluator/submissions
    API->>DB: INSERT evaluator_submissions (immutable)
    R->>API: GET /v1/evaluation/agreement
    API-->>R: Cohen's kappa (computed by core)
```

**Text equivalent.** A researcher defines reference kernels and assigns pairs. An evaluator sees only outlines for their own assignments; any attempt to read predictions is refused and audited. Submissions are stored immutably, and agreement is computed before adjudication.

Job lifecycle with error recovery is shown in §8.2 and §8.5; edge synchronization in §9.2.
