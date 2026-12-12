# Development Update — BE-M4-01 Scoped Device Registration and Credentials

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-12` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Planner and independent auditor: Claude (Opus 5.5, medium). Implementer: Codex (`gpt-6-sol`, medium effort) in one session, under the owner's written dispatch |
| **GitHub Issue / PR** | `PhilRice-Group-N/api-server#17` (closed as completed for its accepted backend scope once this record is published; see [Remaining Work](#remaining-work)). PR [#52](https://github.com/PhilRice-Group-N/api-server/pull/52) (merged) |
| **Branch** | `jones21312321313213/Issue-17` |
| **Source Commit SHA(s)** | `96bb215` (migration, models, repository, verifier, routes, provisioning CLI, OpenAPI, tests), `a029cea` (independent audit corrections) |
| **Final Head SHA** | `a029ceae92abc9ce027cac2f79368272f4070a88` |
| **Merge SHA** | `f3dc6ff4cf4ca08d509446e13a1c6a6eae20af78` (merged 2026-12-12T01:11:35Z by `everything73211`, not the author) |
| **Decisions** | Owner authorization and pre-implementation decisions recorded on [#17](https://github.com/PhilRice-Group-N/api-server/issues/17#issuecomment-7627869744) before dispatch (see [Decisions Applied](#decisions-applied)) |
| **Review Evidence** | **Independent Claude technical audit (AI technical review; not an approval):** corrections in `a029cea`. **Human review:** `everything73211` approved `a029cea` ([PR #52](https://github.com/PhilRice-Group-N/api-server/pull/52)). The human review requested no changes, so there are no human-review corrections |
| **Post-merge Verification** | Run [`48911140478`](https://github.com/PhilRice-Group-N/api-server/actions/runs/48911140478) on `f3dc6ff`: `lint-and-test` success (1008 passed, 2 skipped); `docker-build` success |
| **Related Blueprint Objective** | DO-3.2, DO-3.4 / BE-OBJ-05 |
| **Related GV Task** | GV-API-01, GV-API-02; GV-EDGE-01 (consumer) |
| **Status** | `Independently verified` (AI technical review) and `Merged with human peer approval`. **Provisional:** device routes and the credential protocol are not frozen (OD-B01 settlement outstanding; S-4 read access is provisional). Edge cross-verification is outstanding. No Gate 0 or Gate 1 claim. Not applied to hosted Supabase |

---

## Summary of Changes

M4 device identity for the backend:
- migration `0005_device_sync`;
- a hashed bearer credential, verified with a pepper;
- a scoped device principal;
- admin device administration;
- server-side issuance, rotation, revocation and retirement;
- device authentication on `POST /v1/sessions`.

Synchronization logic is not part of this; it belongs to api-server#18.

## Decisions Applied

| Decision | Record | Applied as |
|---|---|---|
| **OD-17 = option (a)** | [`008` §OD-17](../plans/008-gate-0-decision-guide.md#od-17--how-edge-devices-prove-their-identity) | Decided for Gates 1–2. A high-entropy (256-bit) bearer secret over TLS, stored as HMAC-SHA256 with a server-side pepper ([data dictionary](../database/data-dictionary.md) `device_credentials.secret_hash`). It is **not** a per-request HMAC signature; that option is revisited before Gate 4. Headers `X-Device-ID` and `X-Device-Token` |
| **D7 (M1)** | [`026`](../plans/026-m1-owner-decision-record.md) D7 | Human authentication in M1; devices in M4 (this issue) |
| **D7 (M2) / OD-B01 M2 subset** | [`027`](../plans/027-m2-capture-decision-record.md) D7 (provisional; frontend agreement pending) | `POST /v1/sessions` request format and replay rules unchanged; devices reach it through the existing device-creator guard |
| **OD-B01 Gate 1: "devices (admin, without secrets)"** | [`008` §OD-B01](../plans/008-gate-0-decision-guide.md#od-b01--accept-the-proposed-new-endpoints) | Device writes and credential metadata are admin-only; no route returns a secret. The OD-B01 freeze is still open |
| **ADR-007 S-4 read inventory (provisional)** | S-4 proposal on [#17](https://github.com/PhilRice-Group-N/api-server/issues/17) | `GET /v1/devices` and `GET /v1/devices/{id}`: admin, researcher, operator; evaluator `403`. Fields: `id, display_name, hardware_profile, hal_mode, status, last_seen_at, retired_at`. No telemetry and no `GET /v1/runs` device filter |

## Technical Implementation Changes

### Migration `0005_device_sync` and database permissions

- **Chain:** follows `0004_results`; still one head. Upgrade, downgrade and re-upgrade pass on SQLite and PostgreSQL 17.
- **New tables:**
  - `device_credentials`, with a partial index `(device_id) WHERE revoked_at IS NULL`;
  - `sync_inbox`, with a unique `(device_id, idempotency_key)` and partial unique indexes on `image_pair_id` and `run_id`. **`run_id` keeps its FK to `analysis_runs`**;
  - `sync_conflicts`.
  - Only the tables are created. Nothing writes to `sync_inbox` or `sync_conflicts` yet; that is #18.
- **Triggers on both engines:**
  - credential rows are write-once, except `revoked_at`, which can be set once;
  - `sync_inbox` is append-only;
  - a `sync_conflicts` resolution can be set once;
  - device retirement is one-way (`devices_retire_once`);
  - deletes are refused; on PostgreSQL, `TRUNCATE` is also refused.
- **Least-privilege `gv_runtime` grants, with row-level security and explicit runtime policies:**

  | Table | Runtime grants |
  |---|---|
  | `devices` | adds `INSERT`, `UPDATE (status, retired_at, last_seen_at)` |
  | `device_credentials` | `SELECT`, `INSERT`, `UPDATE (revoked_at)` |
  | `sync_inbox` | `SELECT`, `INSERT` |
  | `sync_conflicts` | `SELECT`, `INSERT`, `UPDATE (resolution, resolved_by_user_id, resolved_at)` |

  No `DELETE` or `TRUNCATE` anywhere. Platform roles are revoked. The downgrade restores the `0002` grants on `devices`.

### Device authentication

- **Token:** `base64url(32 random bytes)` without padding (43 characters).
- **Stored hash:** lowercase hex of `HMAC-SHA256(key = pepper, msg = token)`, compared in constant time. The pepper lives only in server configuration (`GV_DEVICE_SECRET_PEPPER`, typed `SecretStr`).
- **Success:** the device is active and an unrevoked, unexpired credential matches. The result is `DevicePrincipal(device_id, credential_id)`. `last_seen_at` is updated best-effort, at most once a minute.
- **Failure:** every failure returns the same `401 device_unauthorized` body and writes a best-effort `device.auth_failed` audit with a fixed `reason`. The failures are:
  - a missing or malformed header;
  - an unknown device;
  - a retired device;
  - a wrong, expired or revoked credential;
  - one device's ID sent with another device's token;
  - device headers sent together with `Authorization`.
- **No pepper configured:** `503 device_auth_unavailable`.
- **Scope:** device credentials authorize only `POST /v1/sessions`. A device that names a different `device_id` in the request body gets `403 forbidden` from the existing creator guard. Human tokens never authorize as a device.

### Device administration (provisional routes)

| Route | admin | researcher | operator | evaluator |
|---|---|---|---|---|
| `POST /v1/devices` | ✔ `201` | 403 | 403 | 403 |
| `GET /v1/devices`, `GET /v1/devices/{device_id}` | ✔ | ✔ | ✔ | 403 |
| `POST /v1/devices/{device_id}/retire` | ✔ | 403 | 403 | 403 |
| `GET /v1/devices/{device_id}/credentials` (metadata only) | ✔ | 403 | 403 | 403 |
| `DELETE /v1/devices/{device_id}/credentials/{credential_id}` | ✔ `204` | 403 | 403 | 403 |

Credential metadata contains only `id, device_id, created_by_user_id, created_at, expires_at, revoked_at`. New error codes:
- `404 device_not_found`
- `404 credential_not_found`
- `409 device_retired`
- `409 credential_already_revoked`
- `409 credential_limit_reached`
- `401 device_unauthorized`
- `503 device_auth_unavailable`

### Provisioning, rotation, revocation and retirement

- **Issuance is server-side only:** `scripts/provision_device.py issue --device-id … --actor-user-id … [--expires-in-days N] [--revoke-others] [--output PATH]`. Rules:
  - the actor must be an active admin;
  - the device must be active;
  - expiry is 1–365 days, default 90.
- **Secret output:** the secret is printed once to the operator's terminal, or written to a new file with mode `0600`. No HTTP response ever carries it.
- **Issuance limit:** a device can hold at most **2 usable credentials** (unrevoked and unexpired), checked under a device row lock in the same transaction as the insert. A third gets `credential_limit_reached`. Expired and revoked credentials don't count.
- **Rotation:** `issue --revoke-others` inserts the new credential and revokes the others in one transaction.
- **Revocation:** through the admin route or `provision_device.py revoke`.
- **Retirement:** one-way; it revokes all of the device's unrevoked credentials in the same transaction.
- **Audit:** the actions are `device.registered`, `device.retired`, `device.credential_issued`, `device.credential_revoked` and `device.auth_failed`. Details are allowlisted:
  - `credential_id` and `expires_at`;
  - `reason`, one of `admin`, `rotation` or `retirement`;
  - the fixed failure reasons.

  Lifecycle audit records are written in the same transaction as the change.

## Integration Impact

- **Edge (edge-client#12):** the backend protocol is available.
  - Backend-owned vector: `tests/contracts/device_auth_vectors.json` in api-server, built from a synthetic pepper and fixed 32-byte entropy. The backend tests reproduce it, and the audit recomputed it independently.
  - **No cross-component verification has been done.** The Edge implementation of the vector, and an integration test against a local api-server, are outstanding on edge-client#12.
- **Sync (api-server#18):** can consume the verifier and `DevicePrincipal`. The `sync_inbox` and `sync_conflicts` DDL is in place.
- **Frontend:** OpenAPI includes the devices routes. A browser on another origin cannot call `DELETE …/credentials/{id}` yet, because CORS is pinned by the frozen M1 contract (see [Known Issues](#known-issues)). Browsers are never allowed to send the device headers.

## Acceptance Criteria and Evidence

| Criterion (#17) | Evidence |
|---|---|
| Active credentials are scoped and revocable | `test_device_routes.py`: revoked, rotated-out and retired credentials get `401`; device credentials get `401` on every route except `POST /v1/sessions` |
| Device ID spoofing and cross-device access fail | Another device's ID with this device's token gets `401`; a session body naming another `device_id` gets `403` |
| Enrollment and rotation guards | `test_device_credentials.py`: the 2-credential limit, atomic rotation, retirement revoking all credentials, expired credentials not counted; concurrent issuance on PostgreSQL never exceeds 2 |
| Effective database access matches the design | `test_device_migration.py`: allowed `gv_runtime` operations succeed; `DELETE`, `TRUNCATE` and updates of ungranted columns are denied; triggers refuse changes on both engines |
| No secret exposure | Responses, errors, logs (`caplog`) and audit details contain no token, hash or pepper. The CLI writes the secret only to stdout or a `0600` file |
| Evaluator isolation / QA-API-06 | Evaluator gets `403` on device reads and writes. Missing, wrong, expired and revoked device credentials get `401` |

## Testing Results

- **Final full regression** on head `a029cea`, before merge: **1008 passed, 2 skipped** (SQLite and local Docker PostgreSQL 17.12).
- **Static checks:** Ruff check and format are clean, and `python -m scripts.export_openapi --check` passes.
- **First full run** on `96bb215`: 7 inventory and expectation failures, fixed in `a029cea` (see the next section).

## Independent Audit Summary

Claude audited Codex's commit `96bb215` (AI technical review; not an approval). Corrections in `a029cea`:
1. **CORS:** Codex had added `DELETE`, `X-Device-ID` and `X-Device-Token` to the allowed CORS values. That broke the frozen M1 CORS conformance fixture and would have let browsers send device secrets. The values are back to the frozen contract.
2. **New regression test:** device secrets never appear in logs or audit details, and device credentials work only on `POST /v1/sessions`.
3. **Inventory tests:** seven route, contract, catalog and grant tests didn't yet list the new routes, the `DevicePrincipal` contract type, the new audit actions, the new tables and triggers, and the new device grants. They are updated. None of them showed a logic defect.

The human review approved `a029cea` without requesting changes.

## Execution Metrics

- **Implementation:** one Codex session (`gpt-6-sol`, medium): 94 requests, peak input about 118k tokens. It stopped at the owner's 20-point five-hour quota after its implementation and focused checks were complete.
- **Audit:** done directly by Claude.
- **Active engineering time:** about 48 minutes against a 30-minute target. Most of the overrun was the two full-suite runs.

## Known Issues

- **Browser `DELETE` and CORS:** the frozen M1 contract allows only `GET`, `POST` and `PATCH`, so the dashboard cannot revoke a credential cross-origin yet. This needs frontend lead agreement and a reviewed M1 contract amendment. Tracked in api-server#53; the frozen contract is unchanged.
- **Provisional contracts:** the device routes and the credential protocol are not frozen. OD-17 (b) is revisited before Gate 4.

## Remaining Work

- **edge-client#12:** implement and verify the backend vector, and run an integration test against a local api-server (revocation, spoofing, secret handling). It keeps its own authorization requirements, including the owner's decision on kiosk region selection.
- **api-server#18 (BE-M4-02):** synchronization logic on top of this verifier and DDL. It keeps its own authorization and integration requirements.
- **api-server#53:** the CORS decision.
- **Hosted:** none. No hosted role or migration was applied.

## Related Architecture Documents

- [`database/data-dictionary.md`](../database/data-dictionary.md): `devices`, `device_credentials`, `sync_inbox`, `sync_conflicts`
- [`plans/008-gate-0-decision-guide.md`](../plans/008-gate-0-decision-guide.md): OD-17, OD-B01
- [`plans/026-m1-owner-decision-record.md`](../plans/026-m1-owner-decision-record.md), [`plans/027-m2-capture-decision-record.md`](../plans/027-m2-capture-decision-record.md): D7
- [`architecture/authentication-and-authorization.md`](../architecture/authentication-and-authorization.md)
