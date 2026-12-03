# Edge Integration and Offline Synchronization

> **Status: PROPOSED — not approved for implementation unless listed as authorized in the README status table. Nothing described here is implemented. Offline-first edge persistence is approved (ADR-2); OD-16 and OD-17 are pending.**
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/003`](../plans/003-backend-architecture-plan.md) (revision 3, `8a012f2`) §9. Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

How edge devices sync with `api-server`. **Edge devices never receive any Supabase key** and never talk to Supabase; they authenticate to FastAPI with their own device credentials, and keep working offline on SQLite.

## 9. Edge and Offline Integration

### 9.1 Modes

| Mode | Who runs inference | `inference_location` | Server role |
|---|---|---|---|
| Dataset replay via dashboard/API (Gate 1) | Central worker | `host_api` | Full |
| Legacy Pi Hybrid Bridge (Gate 2 default) | Central (host) worker | `hybrid_host_api` | Receives synced captures, runs inference |
| Legacy Pi direct (Gate 2, opt-in after `QA-HW-02`) | Pi | `local_edge_legacy_pi` (vocabulary to confirm, OD-14) | Captures sync as usual; **run import not supported** before Gate 4 unless OD-19 enables it `[CX-13]` |
| Pi 5 local (Gate 4) | Pi 5 | `local_edge_pi5` | Imports runs; local operation never depends on the server |

### 9.2 Sync protocol

1. **Registration:** an admin registers the device and runs the server-side provisioning command, which prints a one-time secret for installation on the device out of band (never via a browser) `[CX-10]`. Before going offline the device pulls the active sample list (`GET /v1/edge/samples`) `[CX-09]`.
2. **Assets first:** for each blob in a pending outbox item, the device calls `PUT /v1/edge/assets/{sha256}`. The server re-hashes the bytes; a mismatch is `422`. An existing hash is `200` without rewriting.
3. **Event:** the device sends `POST /v1/edge/sync` with the envelope and its own `idempotency_key` (stable across retries) and `payload_sha256` (hash of the canonical payload).
4. **Server decision:**
   - authenticate the device; reject unknown, retired or revoked (`401`/`403`);
   - **recompute** the canonical payload digest; if it differs from the declared `payload_sha256` → `422` `[CX-08]`. Canonical form `[CX-R05]`: the core's canonical JSON (sorted keys, no insignificant whitespace, UTF-8) of `{event_type, payload, assets, image_pair_id, run_id}`, where absent IDs are serialized as `null` and `assets` is sorted by `(role, sha256)`;
   - **serialize per device** before reading anything: PostgreSQL locks the device row (`FOR UPDATE`) at the start of the transaction; SQLite's `BEGIN IMMEDIATE` already serializes writers. Two first submissions from the same device can therefore never race on the session or pair keys `[CX-R05]`;
   - look up `(device_id, idempotency_key)` in `sync_inbox`:
     - found with same digest → `200 acknowledged_replay`, no writes;
     - found with different digest → in its own transaction insert `sync_conflicts` and store the payload as an asset; **commit**; then `409`;
     - not found → verify ownership (session `device_id` = authenticated device; an existing session must have `created_by_device_id` = this device `[CX-R07]`; sample exists), every referenced asset exists and verifies; validate the payload with core contracts; in one transaction insert the session (if new), the pair (`ingested_by_device_id`) or imported run, and finally the inbox row; commit; respond `201`. If the inbox insert loses a race on the unique key, roll back, re-read the winner and answer replay or conflict.
   - The success body `[CX-R05]` is `{status: "committed" | "acknowledged_replay", receipt_id, device_id, idempotency_key, payload_sha256, image_pair_id, run_id, durable_commit_verified: true, assets_checksum_verified: true}`. A replay returns the **original** `receipt_id` and `image_pair_id`. The device checks that `receipt_id` is a UUID and that the echoed device, key, digest and pair match its outbox row.
5. **Device side:** marks the outbox row acknowledged only on `200`/`201` **whose echoed device, key and digest match the outbox row and whose durability flags are true** `[CX-08]`; keeps retrying on network errors, `5xx` and malformed acknowledgements; surfaces `409` and `422` to the operator.

```mermaid
sequenceDiagram
    participant E as edge-client (outbox)
    participant API as api-server
    participant BS as Blob store
    participant DB as Database
    loop each referenced asset
        E->>API: PUT /v1/edge/assets/{sha256} (device headers)
        API->>BS: store if absent, re-hash
        API-->>E: 200 or 201 (422 on hash mismatch)
    end
    E->>API: POST /v1/edge/sync (idempotency_key, payload_sha256)
    API->>DB: lookup (device_id, idempotency_key)
    alt same key, same digest
        API-->>E: 200 acknowledged_replay
    else same key, different digest
        API->>DB: INSERT sync_conflicts (quarantine), COMMIT
        API-->>E: 409 idempotency_digest_conflict
    else new key
        API->>DB: BEGIN, INSERT session and pair or imported run and sync_inbox, COMMIT
        API-->>E: 201 committed (durable_commit_verified)
    end
    Note over E: Outbox row acknowledged only after 200 or 201 with matching echo
```

**Text equivalent.** The device uploads each file by fingerprint (safe to repeat), then sends one sync event. The server answers from its receipt log: identical repeats are acknowledged without changes; a different payload under a used key is quarantined with `409`; a new event is validated and committed in one transaction before the server replies. The device only forgets an item after a success reply.

### 9.2a Hybrid Bridge inference (Gate 2)

After a capture is synced, the device calls `POST /v1/edge/runs` with its own idempotency key, the `image_pair_id` and the model artifact named in its configuration. The server enqueues a normal job with `requested_by_device_id` set and `inference_location = 'hybrid_host_api'` stored on the job, so the published run carries the correct provenance regardless of which worker executed it. The device polls `GET /v1/edge/runs/{run_id}` (scoped to pairs it uploaded) and shows the result with its provenance badge. While disconnected it shows "Queued Offline" and never claims local inference (ADR-6).

### 9.3 Consistency guarantees

- **At-least-once delivery, exactly-once effect** per `(device_id, idempotency_key)`.
- **No acknowledgement before durability:** the database commit and blob file **and directory** fsync complete before the response `[CX-14]`.
- **Capture before run:** captures sync independently; runs (Gate 4) reference already-synced pairs, otherwise `422 missing_dependency` and the device retries later. A capture for a sample unknown to the server is also `422 missing_dependency` (OD-16).
- **Concurrency:** simultaneous identical submissions produce one receipt; simultaneous conflicting ones produce one receipt and one quarantine row `[CX-08]`.
- **Conflicting or incomplete records** are never merged automatically; they are quarantined or rejected.
- **Ownership:** the device owns its outbox and retry policy; the server owns acceptance, receipts and quarantine.
- **Provenance:** acquisition device and execution location are recorded separately on the session and the run.
