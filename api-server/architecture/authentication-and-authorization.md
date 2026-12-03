# Authentication, Authorization and Security

> **Status: PROPOSED — not approved for implementation unless listed as authorized in the README status table. Nothing described here is implemented. Supabase Auth for people with application-owned roles (SB-02), modern keys and asymmetric JWT (SB-08) and no direct browser data access (SB-04) are human-approved directions; WG-1 implements **none** of this (only configuration placeholders).**
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/003`](../plans/003-backend-architecture-plan.md) (revision 3, `8a012f2`) §6, §10, §14.5; [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03) §5, §7. Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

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

### 6.1a Token verification (SB-02, SB-08 — approved direction; details proposed)

> **M1 correction cycle (2026-12-03):** Codex report [`014`](../plans/014-supabase-and-m1-readiness-audit.md) found the M1 identity design NOT READY. The corrected proposal is [`016`](../plans/016-corrected-m1-implementation-readiness.md) (proposed; not yet independently verified or approved). Where this page and `016` differ on M1 identity, `016` is the current proposal.
> The full verification contract (required claims, `kid`, algorithm allowlist, cache, refresh and stale-key bounds, revocation latency, test matrix) is `016` §7. The summary below is kept for orientation.

1. Read `Authorization: Bearer <token>`; missing → `401 not_authenticated`.
2. Verify locally with PyJWT against the project JWKS (`https://<project-ref>.supabase.co/auth/v1/.well-known/jwks.json`): asymmetric algorithms only (`ES256`/`RS256`, never `HS256` or `none`), signature, `exp`, `iss = https://<project-ref>.supabase.co/auth/v1`, `aud = authenticated`. Any failure → `401`.
3. Cache the JWKS for **at most 10 minutes** (Supabase's own edge cache period); on an unknown `kid`, refetch once. If keys cannot be obtained and no fresh cache exists → `503 auth_keys_unavailable` (fail closed).
4. Look up `users` by `auth_user_id = sub`: no row → `403 account_not_provisioned`; `is_active = false` → `403`. The role comes **only** from this row.
5. `user_metadata` and `app_metadata` claims are ignored for authorization.

**Key rotation.** Supabase lets the owner add a standby signing key and rotate; because FastAPI refetches the JWKS on unknown `kid` and caches ≤ 10 minutes, rotation needs no deployment. Revoking a compromised key invalidates its tokens once caches expire (Supabase advises waiting at least 20 minutes after key changes).

### 6.1b Account provisioning (prevents privilege escalation)

> **Superseded in part by [`016`](../plans/016-corrected-m1-implementation-readiness.md) §§5–6.** The sentence "if the database insert fails, the Supabase user is deleted again" is **withdrawn**: Auth and the database are not atomic, and compensating after an ambiguous outcome can delete an identity that is already linked. Provisioning is now a durable, idempotent, roll-forward operation, and access exists only once an active `users` row is linked. Bootstrap verifies the identity in the configured project and is serialized by a database constraint. Deactivation is local-first.

- Supabase **public sign-up is disabled**; other providers are off.
- `POST /v1/users` (admin only) creates the Supabase user through the Auth admin API with the **server-only secret key**, then inserts the `users` row with the admin-chosen role and an `audit_events` row; if the database insert fails, the Supabase user is deleted again.
- The first admin is linked once with `scripts/bootstrap_admin.py --auth-user-id <uuid>`, which refuses if an admin already exists.
- **No trigger on `auth.users`** (the predecessor's escalation path).
- Deactivation (`is_active = false`) takes effect on the next request; logout only discards the browser's tokens.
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
2. **Only evaluator operations live under `/v1/evaluator/*`** (staff assignment management moved to `/v1/evaluation/*`) `[CX-11]`. Every `/v1/evaluator/*` request checks that the assignment belongs to the authenticated evaluator **and** has the right kind (rating vs adjudication); anything else is `403` with a generic body and an `audit_events` row.
3. A deny-by-default route policy: every router declares its allowed roles **per operation**, and the **same** policy applies at every gate: authorization runs **before** the `501 not_available_until_gate` response, so an evaluator receives `403`, never `501`, on a prediction-bearing route that is not yet implemented `[CX-R06]`; a test enumerates **all** registered routes and asserts that both evaluator kinds receive `403` on every route except their permitted `/v1/evaluator/*` operations, `GET /v1/auth/me` and the unauthenticated `GET /v1/health` (which returns no research data). New routes are therefore blinded unless explicitly opened.
4. Evaluator asset URLs are assignment-scoped (`/v1/evaluator/assets/{assignment_id}/{rgb|nir}`); content hashes are not revealed to evaluators.
5. Adjudicators see the independent submissions for that kernel (bound later through `adjudication_inputs`) but no model output, and cannot adjudicate a kernel they rated.
6. Test matrix `[CX-11]`: ordinary rater, assigned adjudicator, unassigned adjudicator and assigning staff × every read, write, asset and prediction-bearing route.

## 10. Security, Privacy and Research Integrity

| Area | Measure |
|---|---|
| User authentication | Supabase Auth (SB-02): login, password policy and login rate limiting handled by Supabase; FastAPI verifies tokens (§6.1a). Invalid or expired tokens are logged only (no database write by unauthenticated callers). Valid-token denials (`account_not_provisioned`, `account_inactive`, role `403`) are recorded in `audit_events` (`016` §2.2) |
| Sessions | Held by Supabase (access + refresh tokens in the dashboard); FastAPI is stateless; revocation via `users.is_active` per request |
| Authorization | Role dependency on every route; deny-by-default route inventory test; evaluator isolation (§6.3) |
| Device authentication | Header pair over TLS on untrusted networks; HMAC-SHA256 verifier with server pepper; expiry, rotation and revocation; admin-only registration; secrets issued by a server-side command only (OD-17 decides whether per-request signatures are also required) `[CX-10]` |
| Database access | Only `api-server` reaches the database; Supabase Data API disabled; dedicated schema `gv`; `PUBLIC`/`anon`/`authenticated`/`service_role` revoked; RLS with explicit policies for the runtime group role only; runtime login `gv_api` (member of `gv_runtime`) without ownership, DDL or `UPDATE`/`DELETE` on append-only tables; migration owner used only by Alembic (`016` §3) |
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
