# 006 — Planning Reconciliation of the Independent Codex Review

> **Status: PROPOSED — INDEPENDENTLY REVIEWED AND REVISED; AWAITING HUMAN APPROVAL.**
> This document records how the Planner (Claude) resolved each finding of [`005-codex-viability-review.md`](005-codex-viability-review.md). It is a planning record. It is **not** implementation approval, and nothing in it is implemented.

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-03 |
| **Author** | Claude (Planner role) |
| **Original planning revision** | `d00cd60a00a57d5574f65bcfe0fc959ec3b1ad58` (001–004); database plan first committed at `35e4c74ec91e9309463edd9fc13a70da4c1270a4` |
| **Codex review revision** | `cf35b33` on branch `review/codex-viability-d00cd60`, fast-forwarded into `main` |
| **Reconciled revisions** | `8ca7b63541923ecb513e71e071b2192dce25cde3` (revision 2 of 001–004); revision 3 is the commit that adds §8 of this file |
| **Codex re-verification** | `fc77448` (addendum to 005, reviewing `8ca7b63`) |
| **Baseline** | `project-blueprint` `4cc303d8baee68ce56d3505f91c78cf3b560929d`; master plan SHA-256 `2fcffd5f…dc00d` (unchanged) |
| **Review verdict received** | **VIABLE WITH REQUIRED REVISIONS**: 0 BLOCKER, 15 MAJOR, 6 MINOR, 1 SUGGESTION |

## 1. Plain-English Summary

Codex found no blocker and agreed with the main architecture: one FastAPI app plus one database-backed worker, PostgreSQL and SQLite, scientific maths only in `grainvision_core`, and typed per-kernel evidence. It also found real defects in the details. Five matter most:

- The SQLite lease-time arithmetic would not have worked.
- Two foreign-key cycles made some rows impossible to insert.
- `CHECK` constraints could be satisfied by a row with a missing pixel count.
- Models A and C could not share weight bytes.
- An export could change after publication.

I checked each claim against the plans and sources before deciding. Every material claim I checked was correct. Nineteen findings are accepted and corrected in revision 2 of 001–004, and three are partially accepted. Six findings also carry a decision escalated to owners outside `api-server`; their technical corrections are applied regardless. No finding was rejected outright.

## 2. How Findings Were Verified Before Deciding

| Claim | Check performed | Result |
|---|---|---|
| `strftime` text plus a TTL (CX-01) | Re-read 002 §10.3 and 003 §8.3 against [SQLite date functions](https://www.sqlite.org/lang_datefunc.html) | Confirmed: `db_now() + :ttl` on SQLite text is numeric coercion, not time arithmetic |
| FK cycles (CX-02) | Traced 002 §7.C `image_pairs.sync_inbox_id` ↔ §7.J `sync_inbox.image_pair_id`; §7.D `job_queue.parent_masks_source_run_id` ↔ `analysis_runs.job_id`; §16 R4 depends only on R1 | Confirmed |
| NULL-tolerant checks (CX-03) | Re-read 002 §8.2 check 3 (`grain_pixels > 0` without `IS NOT NULL`) | Confirmed |
| Unique primary weight hash (CX-04) | 002 §7.D `model_artifacts.sha256` UK | Confirmed |
| Device auth on `POST /v1/sessions` (CX-10) | blueprint `docs/reference/contracts.md` §2: "Scoped operator/device auth" | Confirmed |
| QA-SCI-04 vs QA-SCI-05 (CX-18) | blueprint `docs/qa/index.md` oracle table | Confirmed |
| Predecessor `area_px` and `stub_mode=False` (CX-17) | Predecessor fork `api-server@46f647c` `app/grading/features.py`, `app/services/grading_service.py` | Confirmed |

## 3. Finding-by-Finding Resolution

| ID | Sev. | Decision | Resolution (where) |
|---|---|---|---|
| CX-01 | MAJOR | **Accept** | Lease and retry deadlines become integer UTC epoch milliseconds from a per-dialect `db_now_ms()`; lock-then-decide on both engines; exact live/expired complement; full dual-engine test list. 002 PCH-09, §6, §7.D, §10.3; 003 §5.5, §8.3; 004 WG-6 |
| CX-02 | MAJOR | **Accept** | PCH-16. `image_pairs` loses `sync_inbox_id` and gains `ingested_by_device_id`; the receipt points to the pair. `job_queue.parent_masks_source_run_id` has no FK (validated at enqueue, enforced by the run's FK). R4 now depends on R3. Dependency trace and populated up/down tests. Rule for re-creating triggers after SQLite batch copies. 002 §4, §7.C–D, §7.J, §11.2, §16; 004 WG-2 |
| CX-03 | MAJOR | **Accept** | Valid rows check **presence before range** (pixels, component count, clipped RLE and hash). Calibration requires `px_per_mm > 0`. Matched rows require IoU. Decoded-size, area and bbox-in-frame checks at publication. Eligibility is tied to class through the truth table (with CX-21). 002 §7.D–E, §7.I, §8.2; 004 WG-2 |
| CX-04 | MAJOR | **Accept** | PCH-14. The weight hash is no longer unique. `artifact_manifest_sha256` and a unique `artifact_identity_sha256` identify a runnable arm. The worker cache is keyed by identity. Model C loads and verifies both branches, and its memory is measured. 002 §7.D; 003 §8.1, §8.4; 004 WG-7 |
| CX-05 | MAJOR | **Accept** | PCH-13. New Gate 1 table `run_seals`, written last. It binds the manifest and the JSON/CSV export bytes. Seal triggers block late child inserts. Runs snapshot `schema_version`, `sample_id` and the cultivar code. `samples.cultivar_id` becomes write-once after first use. Exports stream the sealed bytes. 002 §4, §7.B, §7.D–E, §11.2; 003 §7.2; 004 WG-2, WG-8 |
| CX-06 | MAJOR | **Accept** | Composite FKs: a chalk child's parent must be in the same run, and a measurement's instance must be in `(instance_id, instance_run_id)`. Service publication guards: reserved `run_id`, same pair/artifact/config, a source run on the same pair, a reference kernel on the same pair. 002 §7.D–E, §7.I; 004 WG-7 |
| CX-07 | MAJOR | **Accept** | Worker failures are fenced like success. The attempt is inserted with the claim and closed in the same transaction as every success, failure, retry or expiry, scoped by `lease_generation`. Explicit retry scheduling. UK `(job_id, lease_generation)`. 002 §7.D, §10.3; 003 §8.3–8.4; 004 WG-6 |
| CX-08 | MAJOR | **Accept** | Canonical digest defined over `{event_type, payload, assets, image_pair_id, run_id}` and recomputed by the server. Ownership checks. Race-safe receipt insert (re-read the winner). Quarantine committed before `409`. The acknowledgement echoes identity, digest and durability flags, and the device verifies them. 002 §7.J, §12; 003 §7.2, §9.2–9.3; 004 WG-9 |
| CX-09 | MAJOR | **Partially accept + escalate (OD-16)** | Technical part applied: proposed `GET /v1/edge/samples` pull before going offline; an unknown sample returns `422 missing_dependency`; Gate 1 accepts only `capture_pair_upload`. **Escalated:** whether a device may create a new physical lot offline, and when calibration upload is enabled, needs Shared Edge + L2. 002 §7.B, §7.J, §12, §18; 003 §7.3, §9.2; 004 WG-0, WG-9 |
| CX-10 | MAJOR | **Partially accept + escalate (OD-17)** | **Accepted:** device auth restored on `POST /v1/sessions` for its own `device_id`. Device secrets are issued only by a server-side provisioning command, never in a browser response; expiry is enforced. **Not accepted as a defect:** the claim that a peppered verifier "does not establish signed-token semantics". The blueprint backend guide ("verify `X-Device-Token` against hashed, rotatable credentials … `secret_hash`") describes exactly this design. The wording "signed" is ambiguous, so it is recorded as OD-17 rather than silently resolved. 002 §7.A; 003 §6.1–6.2, §7.2–7.3, §10; 004 WG-4 |
| CX-11 | MAJOR | **Accept** | Staff evaluation routes move to `/v1/evaluation/*`. Adjudication moves inside `/v1/evaluator/*` and is authorized by `assignment_kind = 'adjudication'`. A per-operation role matrix. Adjudicators cannot adjudicate kernels they rated. The import ban extends to `models/analysis`. `GET /v1/health` is named as the only public exception. 002 §7.I; 003 §5.3, §6.2–6.3, §7.3, §14.5; 004 WG-12 |
| CX-12 | MAJOR | **Accept + escalate protocol rules (OD-18)** | The redundant `human_is_chalky` is removed. `chalk_mask_status` distinguishes a drawn mask, a valid empty mask, not required and cannot judge. `adjudication_inputs` binds an adjudication to the exact submissions it resolved. Evaluation reports carry a reference snapshot. Proposed default: the first submission per rater and kernel feeds kappa. **Escalated:** when masks are mandatory, and how abstentions count, belong to L2 + Research Adviser. 002 §7.H–I; 003 §7.2–7.3; 004 WG-12 |
| CX-13 | MAJOR | **Accept + escalate (OD-19)** | The OpenAPI freeze covers all 11 canonical routes; later-gate routes return `501`. A separate `KernelSummary` projection. Entity UUIDs are distinguished from `kernel_id`. Legacy-direct run import is no longer promised before Gate 4; enabling it earlier is OD-19. 002 §7.J, §12; 003 §7.1–7.2, §9.1; 004 WG-3, WG-14 |
| CX-14 | MAJOR | **Accept** | Directory fsync before commit and acknowledgement. Single-run GC of unreferenced files after a grace period. Backups take the database snapshot first (SQLite online backup API), then the append-only store; restore is verified by re-hash. 002 §11.3; 003 §5.2, §5.5, §9.3, §10; 004 WG-5, WG-11 |
| CX-15 | MINOR | **Accept** | Lowercase-hex `CHECK` per dialect. Pixel counts bounded ≤ 2^31−1 and checked against the frame size. `Boolean(create_constraint=True)`. Partial unique indexes for archival calibration tags. Column-limited one-time transitions instead of trigger exceptions. 002 §6, §7.C, §11.2 |
| CX-16 | MINOR | **Accept** | ERD ends corrected: optional cultivar/device, a session with zero pairs, a job with zero attempts, a run with zero instances, job↔run optional both ways, the seal, a receipt pointing to the pair, adjudication inputs. Uncovered items (`audit_events`, other asset links) are stated. 002 §13 |
| CX-17 | MINOR | **Accept** | P-01 now says per-grain `area_px` exists but nested numerator/denominator evidence does not. P-04 now says `stub_mode` shows representability, not an active fallback (grading paths pass `false`). 001 Part C, Part E |
| CX-18 | MINOR | **Accept** | Calibration oracle corrected to `QA-SCI-05`. OD-04 added to WG-2. WG-5 split into fixture-buildable transport and core-dependent real QC. WG-11 depends only on the Gate 1 part of WG-9; bridge runs became WG-9b (Gate 2). 002 §2, §8.2, §8.4; 004 §1, WG-0, WG-2, WG-5, WG-9, WG-11 |
| CX-19 | MINOR | **Accept + remains escalated (OD-03)** | The baseline "content-addressed mask references" wording stays in force until OD-03 is decided. The mask hash covers the canonical RLE object including dimensions. Over-cap behaviour is defined (permanent `mask_too_large`, never truncation). Measurements are required before deciding. PCH-15 makes assets role-free (roles come from referencing columns). 002 §4, §7.C, §7.E, §8.3 |
| CX-20 | SUGGESTION | **Partially accept** | **Accepted:** provisional wire fixtures may go to consumers before the formal freeze; demonstration order added; one migration history kept. **Not adopted now:** consolidating tables. Codex itself found every Gate 1 table has a consumer, and effort data does not yet exist. 004 WG-3, §4 |
| CX-21 | MAJOR | **Accept + remains escalated (OD-05, REC-4)** | Proposed truth table (002 §8.2a): every detection falls into exactly one of eligible-valid, eligible-invalid or excluded. Truncated or empty-mask kernels are `milled_grain`, eligible, `invalid_geometry`. The bbox is the detector box. In-frame area weighting stays valid when calibration is invalid; cross-scale pooling follows `QA-SCI-05`(b). The blueprint conflict PC-ELIG is preserved for L1. 002 §7.E, §8.2, §8.2a |
| CX-22 | MINOR | **Accept** | `evaluation_metrics.population` plus `n_denominator`; `evaluation_reports.reference_snapshot_sha256`; benchmarks return the population. 002 §7.H; 004 WG-13 |

**Totals:**

| Decision | Count | Findings |
|---|---|---|
| Accepted | 19 | CX-01–08, CX-11–19, CX-21, CX-22 (CX-12, CX-13, CX-19 and CX-21 also escalate an owner decision) |
| Partially accepted | 3 | CX-09 and CX-10 (both also escalated), CX-20 |
| Rejected | 0 | — |

Escalated decisions total six: OD-16, OD-17, OD-18, OD-19, OD-03, OD-05.

## 4. Updated Design Decisions (summary of revision 2)

- **Lease clock:** integer epoch milliseconds from the database, with a write lock taken before every decision (PCH-09, revised).
- **Publication:** lock, then fence, then close the attempt, then insert, then guards, then `run_seals` last. Exports are sealed bytes (PCH-13).
- **Model identity:** `artifact_identity_sha256` over the arm manifest (PCH-14).
- **Assets:** role-free registry; roles come from the referencing columns (PCH-15).
- **No FK cycles:** receipts point to pairs, and source runs are validated at enqueue (PCH-16).
- **Tables:** Gate 1 now has **20** tables (+`run_seals`); Gate 3A has **10** (+`adjudication_inputs`).
- **Evaluation namespaces:** staff use `/v1/evaluation/*`; raters and adjudicators use `/v1/evaluator/*`, authorized by assignment kind.
- **Devices:**
  - may register their own sessions;
  - secrets are issued by a server-side command only;
  - samples are pulled before going offline;
  - only `capture_pair_upload` is accepted at Gate 1.
- **OpenAPI:** the full canonical surface is frozen; later-gate routes return `501`.

## 5. Remaining Risks

| Risk | Why it remains | Mitigation |
|---|---|---|
| Dual-engine invariant testing is the main implementation burden | Codex's MVP conclusion. Revision 2 adds more tests. | WG-2/WG-6 DoDs list every case; CI runs both engines from WG-1 |
| Inline mask size on dense trays is unmeasured | No real trays processed yet | OD-03 requires measurement before R3 is frozen |
| Model C peak memory on target hardware | No hardware measurements | Measure before Gate 2/4; `GV_MAX_CACHED_MODELS = 1` |
| SQLite write contention between the web process, worker and heartbeat | Single writer | Bounded `busy_timeout`; short transactions; heartbeat surrenders on timeout; measure lease TTL |
| Genuine Gate 1 depends on paired data, the core wheel, a compatible artifact and the QC runtime | Owned by other repositories, and none exist yet | Fixture-first work groups; `QA-INT-01` evidence is never satisfied by fixtures |
| Blueprint wording conflicts (PC-ORG, PC-MASK, PC-SUMMARY, PC-ELIG) | Need owner decisions | OD-03, OD-05, OD-06, OD-11 |

## 6. Human and Adviser Decisions Required

**Before WG-1 to WG-3 (Gate 0):**

| ID | Decision | Owner |
|---|---|---|
| OD-02 | User authentication | Project Owner + Backend |
| OD-03 | Mask storage | L1 + Backend |
| OD-04 | Paradigm 2 parent masks | L1/L2 |
| OD-05 | Eligibility truth table / `REC-4` | L1 |
| OD-07 | Formats and limits | L1/L2 + Shared Edge |
| OD-08 | Cultivar placement | L1 + Backend |
| OD-13 | `409` on key reuse | Backend + Frontend |
| OD-14 | `inference_location` vocabulary | L1 |
| OD-15 | PCH-13 to PCH-16 | L1 + Backend |
| OD-17 | Device token semantics | Backend + Shared Edge + Project Owner |
| OD-B01 | Endpoint additions | Backend + Frontend + Shared Edge |
| OD-B02 | Core interface | AI Engineer + Backend |
| PD-01 to PD-06 | Proposed decisions | Project Owner |
| OD-11 | Organization names | Project Owner |

**Before WG-9 (Gate 1 sync):**

| ID | Decision | Owner |
|---|---|---|
| OD-16 | Offline sample provisioning; calibration upload gate | Shared Edge + L2 + Backend |

**Before Gate 3A:**

| ID | Decision | Owner |
|---|---|---|
| OD-06 | Sample-level aggregation | L2 + Research Adviser |
| OD-09 | Adjudication and assignments | L2 + Backend |
| OD-18 | Evaluator protocol rules | L2 + Research Adviser |
| OD-B05 | Dual evaluator/researcher accounts | Evaluator protocol owner + Research Adviser |

**Before research data is stored:**

| ID | Decision | Owner |
|---|---|---|
| OD-10 | Retention, backup scope, purge | Project Owner + Data Custodian |

**Optional / timing:**

| ID | Decision | Owner |
|---|---|---|
| OD-01 | Central PostgreSQL host after Gate 2 | Project Owner + Backend |
| OD-19 | Legacy-direct run import before Gate 4 | Shared Edge + L1 + Project Owner |
| OD-B06 | Worker parameters | Backend, after measurement |
| OD-B07 | Deployment topology | Backend + Project Owner |

**Existing blueprint sign-offs (unchanged):**

| ID | Topic |
|---|---|
| REC-1 | Optics |
| REC-2 | Scope cleanup |
| REC-3 | Pi memory |
| REC-4 | Eligibility and rights |

## 7. Process Notes

- **Orca coordination:** Codex ran in a separate Orca worktree (`codex-viability-review`, branch `review/codex-viability-d00cd60`) based at the exact revision `d00cd60`.
  - The first launch was consumed by the Codex CLI's interactive self-update prompt and performed no review.
  - The agent was relaunched with `orca agent launch --agent codex` in the same worktree; that run produced `005` and committed only that file.
  - Claude did not edit files while Codex was running.
- **Re-verification:** a second, separate Orca worktree (`codex-reverify-8ca7b63`, branch `review/codex-reverify-8ca7b63`) at `8ca7b63`; Codex appended only the 005 addendum (`fc77448`), which was fast-forwarded into `main` unchanged.
- **AGY:** not launched, by design.
- **Live databases:** none created or touched; no DDL or migrations executed.

## 8. Focused Re-verification and Revision 3

Codex re-verified revision 2 at `8ca7b63` (005 addendum, commit `fc77448`). It closed 9 original findings, partially closed 13 and left none open. It raised 9 new findings against the revision-2 text (7 MAJOR, 2 MINOR) and kept the verdict **VIABLE WITH REQUIRED REVISIONS**.

Every new finding is a gap in the specification text, not a disagreement about the architecture. All are accepted and corrected in revision 3:

| ID | Sev. | Decision | Resolution (where) |
|---|---|---|---|
| CX-R01 | MINOR | **Accept** | SQLite `db_now_ms()` now **rounds** the Julian-day product; the §8.5 text says lock first, then re-check. 002 §10.3; 003 §8.5 |
| CX-R02 | MAJOR | **Accept** | An attempt row is mutated only after a fenced job update returns one row (failure and sweeper alike). Errors after the fence roll back the whole transaction: contract, guard and `CHECK` errors are permanent, I/O and lock errors transient. On an uncertain commit, the worker checks `run_seals` before anything else. 002 §10.3; 003 §8.4; 004 WG-6 |
| CX-R03 | MAJOR | **Accept** | `run_seals` (and `adjudication_inputs`) are in the append-only inventory with triggers and no update/delete grant. The publication transaction is the only child write path. Tests cover update, delete and `REPLACE` of a seal. §5.5 now states sealed streaming. 002 §11.2; 003 §5.5; 004 WG-2 |
| CX-R04 | MAJOR | **Accept** (within OD-04) | `predicted_instances.parent_instance_run_id`: new chalk children of a conditioned run point to the reused Stage-1 parent through a composite FK. `detected_count` is defined as the run's measurement-row count. A conditioned fixture is required. 002 §7.D–E, §8.1; 004 WG-2 |
| CX-R05 | MAJOR | **Accept** | Sync is **serialized per device** before any read (PostgreSQL device-row lock; SQLite `BEGIN IMMEDIATE`). The canonical digest is fixed: absent IDs serialize as `null`, assets are sorted by `(role, sha256)`. The success schema is explicit, and a replay returns the original receipt and pair. Each pair or run has at most one receipt (partial UKs). 002 §7.J; 003 §5.5, §9.2; 004 WG-9 |
| CX-R06 | MAJOR | **Accept** | Assigned adjudicators may read the pair's originals through the assignment-scoped asset route. Authorization runs before `501`, so evaluators get `403` on unimplemented prediction routes. 003 §6.2–6.3, §7.3; 004 WG-12 |
| CX-R07 | MAJOR | **Accept** | `capture_sessions.created_by_user_id` / `created_by_device_id` (exactly one). Device routes may use only sessions the device created; identical re-registration requires the same creator. 002 §7.C; 003 §7.2, §9.2; 004 WG-9 |
| CX-R08 | MAJOR | **Accept** | A per-table allowed-transition table replaces the generic NULL-to-value rule (covers `sync_conflicts` `pending` → resolved and `job_attempts.error_message`). SQLite `REPLACE` is handled with `recursive_triggers = ON`, no `REPLACE` clauses and a test. 002 §11.2 |
| CX-R09 | MINOR | **Accept** | Backup and purge share a maintenance lock. On restore, missing files are reconciled against `purged_at`. 002 §11.3; 004 WG-11 |

Residual partial closures were also tightened:

| Finding | Change |
|---|---|
| CX-12 | Adjudications require the eligible original submissions of at least two raters |
| CX-14 | GC runs offline, with the API and worker stopped |
| CX-16 | Calibration device made optional in the full ERD; one receipt per pair |
| CX-22 | `reference_snapshot_sha256` made mandatory |

The remaining partial closures (CX-09, CX-10, CX-12, CX-21) depend on owner decisions OD-16, OD-17, OD-18 and OD-04/OD-05, which are escalated in §6.

**Proportionality.** The brief allows one focused re-verification, and it has been used. Revision 3 has **not** been independently re-verified. The corrections are narrow and textual, and each is traceable above. A further focused Codex pass is left to the human approver's discretion rather than consuming another agent cycle automatically.

## 9. Final Proposed Planning Status

**PROPOSED — INDEPENDENTLY REVIEWED, RE-VERIFIED AND REVISED (r3); AWAITING HUMAN APPROVAL.**

- The last independent verdict (on revision 2) is **VIABLE WITH REQUIRED REVISIONS**; revision 3 applies all of those required revisions. Revisions 2 and 3 together address every finding: each is accepted, partially accepted or escalated, and none is rejected without evidence.
- No implementation is approved by this document.
- AGY may start only after:
  - the human project owner approves `002` and `003` at a named revision;
  - the Gate 0 decisions in §6 are recorded or explicitly defaulted (004 §5).
