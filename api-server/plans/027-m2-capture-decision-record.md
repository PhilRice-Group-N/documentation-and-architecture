# 027 — M2 capture decision record (api-server #9)

> **Status: owner decisions recorded; L1 agreed (D1–D4, D6); frontend agreement on D7 pending.** Every item below is approved by the owner. D1–D4 and D6 also need the **AI Core lead (L1)** to agree on this PR. D7 also needs the **frontend lead** to agree on this PR, and stays **provisional** until then. Agreement counts only as a GitHub review or comment by that person. AI reviews are not approvals.
> No hosted operation is authorized. Gate 0 and Gate 1 are not passed. Nothing here freezes the `/v1` contract (that is #12).

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-06 |
| **Issue** | [api-server#9](https://github.com/PhilRice-Group-N/api-server/issues/9) (BE-M2-01) |
| **Baselines** | `api-server@279a1344e0af53f85ca9ed13ed1297e79a16cde5` (local backend M1 accepted) · `project-blueprint@6c5322970307e7b88d1fb1df65f99524f632caa7` (requirements `4cc303d8`) · `documentation-and-architecture@d1235df0be3b4bbfe51ea5af9d51fed93bd0117d` |
| **Design sources** | [data dictionary](../database/data-dictionary.md) §7.A–7.C · [constraints](../database/constraints-and-scientific-integrity.md) §11 · [`002`](002-database-schema-plan.md) §4, §6, §12 · [api-design](../architecture/api-design.md) §7.2–7.3 · [`008`](008-gate-0-decision-guide.md) cards and §2.1 · [`013`](013-database-final-verification.md) GV-B01 |
| **Implementer** | Codex, with an independent technical review by Claude in a fresh session, then human peer review |

## Verbatim owner decision

> I approve D1–D10 as drafted from the owner side, subject to the required affected-lead agreements. Before recording the approval, confirm that the complete R1–R12 technical bundle and D4 match the existing project specifications without introducing additional scope. D7 remains provisional until the frontend contract agreement is recorded. […] I approve the Tier A and Tier B separation. […] Do not make pending frontend agreement block Tier A. Once the owner and L1 design approvals are recorded, proceed with Codex implementation of Tier A without waiting for Tier B approval.

The requested confirmation was carried out before this record was written; the result is under D9.

## Decisions

| ID | Decision | Agreement needed |
|---|---|---|
| D1 | **PD-03, M2 portion.** PCH-01: `assets` is a registry keyed by `sha256`, referenced by typed columns. This replaces the blueprint logical `ASSETS.image_pair_id` and `kind` | **L1** |
| D2 | **OD-08 (PCH-03).** The cultivar is stored only on `samples`. If `POST /v1/sessions` sends `cultivar_id` (including `null`), it must equal the sample's; otherwise `409 cultivar_mismatch`. If omitted, it is not checked | **L1** |
| D3 | **PD-04, M2 portion.** Mutability is enforced by the database, per constraints §11.2. Triggers on both engines; the SQLite `REPLACE` guard; PostgreSQL `TRUNCATE` refused; platform revokes; RLS with explicit `gv_runtime` policies. Runtime grants: `SELECT` on `devices`; `SELECT, INSERT` on `cultivars`, `samples`, `assets`, `capture_sessions` and `image_pairs` | **L1** |
| D4 | **OD-15, M2 portion.** PCH-15: assets have no `kind`, and `first_registered_role` is informational. PCH-16: `image_pairs` has no FK to `sync_inbox`; the PCH-16 `job_queue` part is M3 | **L1** |
| D5 | **GV-B01 correction:** `CHECK (created_by_device_id IS NULL OR (device_id IS NOT NULL AND created_by_device_id = device_id))`, together with the exactly-one-creator and device-required-unless-`dataset_replay` checks. Staff `dataset_replay` sessions without a device stay valid | Owner only |
| D6 | **Pilot-null rule:** `CHECK (is_pilot OR cultivar_id IS NOT NULL)`. Only pilot samples may be untagged (contract field 6) | **L1** |
| D7 | **OD-B01, M2 subset (provisional).** Routes: `POST/GET /v1/cultivars` (write: admin, researcher), `POST/GET /v1/samples`, `GET /v1/samples/{id}` (include `?include_archived`) and `GET /v1/sessions/{id}`. Also the DTOs of the canonical `POST /v1/sessions`. Replay rules for sessions and client-identified samples: same-creator identical → `200`; other principal → `403`; same creator with different fields → `409 immutable_record`. For sessions, an existing `session_id` is resolved **before** the submitted sample is validated. A valid replay still enforces an explicit `cultivar_id`, and succeeds on an archived sample. New error codes: `409 sample_archived`, `409 sample_code_exists {sample_id}`, `409 cultivar_exists {cultivar_id}`. Read access: admin, researcher, operator; evaluator `403` | **Frontend lead**; edge and QA input |
| D8 | **Scope limits for #9:** `devices` is a table only (registration and credentials stay in #17). No routes to archive or edit samples or cultivars. No region column (ADR-007 ID-9 is proposed only). No cultivar seed data. No new audit actions | Owner only |
| D9 | **Routine bundle R1–R12**, audited against the specifications (below) | Owner only |
| D10 | **Delivery.** Tier A (migration, models, repositories, unit of work, services, dual-engine tests) starts once L1 agrees to D1–D4 and D6. Tier B (schemas, routes, API tests) waits for the frontend lead's agreement to D7, and does not block Tier A. Both tiers go in one PR if D7 is agreed before Tier A review completes; otherwise a focused follow-up PR. Local SQLite and Docker PostgreSQL 17 only | Owner only |

### D9 audit result

- Each kept item either comes from a specification or is a minimal reading of a point the specifications leave open.
- Additions that the audit found were **removed** before this record was written:
  - database text-length checks (Tier B DTO validation keeps the limits);
  - a device-retirement consistency check and one-way status;
  - a sample list index;
  - dimension checks beyond the dictionary;
  - a delete trigger on `cultivars`. The dictionary's "never deleted once referenced" is met by FK RESTRICT plus no runtime `DELETE` grant.

| Item | Rule | Basis |
|---|---|---|
| R1 | Constraint naming; app-clock UTC timestamps; `Boolean(create_constraint=True)`; hash pattern checks | Spec: `002` §6, dictionary §7.A |
| R3 | `devices` write-once identity columns are `id`, `registered_by_user_id` and `created_at`; delete refused | Spec: dictionary ("identity fields write-once", "never deleted"), minimal reading |
| R4 | `cultivars` protected by FK RESTRICT and grants only | Spec: dictionary |
| R6 | `assets.width_px` and `height_px` `> 0` when present | Spec: dictionary |
| R7 | `capture_sessions.operator_user_id` stays NULL in M2 | Reading: no request field (api-design §7.2) |
| R8 | Same creator with different fields → `409 immutable_record` | Reading: CX-R07 is silent on this case; existing catalogue code |
| R9 | Unknown referenced device or cultivar → `422 missing_dependency {field}` | Reading: existing catalogue code |
| R10 | `INSERT` grants on `assets` and `image_pairs` in `0002`, so #10, #11 and #18 add no migration | Spec: constraints §11.2 |
| R11 | **Corrected during implementation:** no explicit sample lock. PostgreSQL `FOR SHARE` needs `UPDATE` privilege, which D3 does not grant, and the runtime cannot modify `samples`. A future route that grants `UPDATE` on `samples` must add the lock with that grant | Constraints §11.2 cultivar rule, enforced by the `samples` trigger |
| R12 | M1 tests may change only for head-revision strings and M1-only catalog sets | Process |

R2 and R5 were removed. D4 was checked against data dictionary §7.C and `002` §4, and adds no scope. The only non-specification behavior left is stated openly as D6 and D7.

## Effect

- `0002_capture` creates `devices`, `cultivars`, `samples`, `assets`, `capture_sessions` and `image_pairs` in `gv`. M1 objects are unchanged.
- #10 integrates with `assets` without a migration. #11 writes `image_pairs`.
- The blueprint logical ERD is not edited. The physical differences (D1, D2, D4) are recorded here, per `002` §4.

## Implementation reconciliation (api-server#38, head `1be33f6`)

- **Delivery:** both tiers shipped in one PR under the owner-authorized exception ([#9 comment](https://github.com/PhilRice-Group-N/api-server/issues/9#issuecomment-7456826130)). Tier B is provisional until the frontend lead agrees to D7.
- **R11:** corrected to no explicit lock (see D9).
- **Session replay ordering:** corrected after human review ([review](https://github.com/PhilRice-Group-N/api-server/pull/38#pullrequestreview-6211975377)), in commit `1be33f6`. The D7 wording above states the final order. This is D7 scope, so the L1 items (D1–D4, D6) are unchanged.
- **Spec alignment:** [data dictionary](../database/data-dictionary.md) §7.B–7.C now states D5 and D6. [api-design](../architecture/api-design.md) §7.2, §7.3 and §11 mark the provisional routes, the replay order and the new error codes. The implementation and review evidence goes in the development update after merge.

## Sign-off (filled only from GitHub reviews or comments on this PR)

| Role | GitHub login | Items | Decision | Evidence |
|---|---|---|---|---|
| Owner | `jones21312321313213` | D1–D10 | Approved (verbatim above) | This PR |
| AI Core lead (L1) | `JohnClyde121` (confirmed by the owner, 2026-12-06) | D1–D4, D6 | **Approved** at `0243ae4`. Later commits change only D9's R11 wording and this table, outside L1's scope | [review](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/23#pullrequestreview-6210492871) |
| Frontend lead | `Pakibabes` | D7 | Pending | — |
| Edge, QA | — | D7 (input) | Optional | — |
