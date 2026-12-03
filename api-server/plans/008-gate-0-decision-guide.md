# 008 — Gate 0 Decision Guide (plain English)

> **Status: PROPOSED — DECISIONS AWAITING HUMAN APPROVAL.**
> Every recommendation below is the Planner's **proposal**, not a decision. Nothing is approved until the human owner (and, where marked, the Research Adviser) answers. The guide is based on planning revision `8a012f2`, which has **not yet** passed Codex's final verification ([`007`](007-codex-final-verification.md) is pending).

> **Supabase revision (2026-12-03).** At the owner's direction, [`010`](010-supabase-integration-plan.md) proposes a Supabase-first platform. Its decisions `SB-01`–`SB-08` are explained in §9 below and added to the response sheet. They **replace** the recommendations for `PD-02`, `OD-02` and `OD-01` (Gates 0–2), and narrow `OD-B07`. The original cards are kept unchanged for the record; answer the `SB-` rows instead.

## How to Use This Guide

1. Read the short summary (§1) and the four categories (§2).
2. For detail on any decision, open its card (§3–§6). Each card explains the question, why it matters, the options, and what changes in each repository.
3. Answer in the **response sheet** (§8) with **Approve**, **Reject**, **Modify** (say how) or **Defer** (say until when).

IDs come from the planning documents:
- `OD-xx`, `PD-xx` and `PCH-xx`: `002` §4, §17, §18.
- `OD-Bxx`: `003` §17.
- `REC-x`: the blueprint's [decision register](https://github.com/PhilRice-Group-N/project-blueprint/blob/main/docs/project/decisions.md).

Two labels are **new to this guide**: `APP-01` (approval of the plan package itself) and `X-DEF` (the additional-defect boundary in `002` §9, which had no ID).

Roles:
- **Owner**: Project Owner.
- **BE**: Backend Developer.
- **AI**: AI Engineer (`L1` core/contract, `L2` research).
- **FE**: Frontend Developer.
- **Edge**: Shared Edge contact.
- **QA**: QA Tester.
- **Adviser**: Research Adviser.

## 1. Summary

- **Only six items block backend scaffolding** (Category A). Five are confirmations of the already-approved stack direction. The sixth is approving the plan package itself (`APP-01`).
- **Seventeen items block particular features** (Category B). The ones needed soonest gate the first migrations and capture ingestion:
  - user authentication (`OD-02`);
  - the design changes (`PD-03`, `OD-15`);
  - mask storage (`OD-03`);
  - two scientific rules (`OD-04`, `OD-05`);
  - image formats (`OD-07`).
- **Research and hardware items** (Category C) do not block any Gate 1 software work.
- **Four items can wait** (Category D).

## 2. Decisions by Implementation Impact

| Cat. | Meaning | Decisions |
|---|---|---|
| **A** | Must be approved before **any** backend implementation (repository scaffolding, work group WG-1) | `APP-01`, `PD-01`, `PD-02`, `PD-05`, `PD-06`, `OD-B07` |
| **B** | Must be approved before a **particular** backend feature (listed per card) | `OD-02`, `PD-03`, `OD-15`, `PD-04`, `OD-03`, `OD-04`, `OD-05`, `OD-07`, `OD-08`, `OD-13`, `OD-14`, `OD-B01`, `OD-B02`, `OD-B03`, `OD-B06`, `OD-17`, `OD-16` |
| **C** | Must be approved before **research experiments or physical hardware integration** | `REC-1`, `REC-2`, `REC-3`, `REC-4`, `X-DEF`, `OD-06`, `OD-09`, `OD-18`, `OD-B05`, `OD-10`, plus the blueprint register items in §5.1 |
| **D** | Can safely be **deferred** | `OD-01`, `OD-11`, `OD-12`, `OD-19` |

### 2.1 Who must weigh in

| Decision | Owner | BE | AI | FE | Edge | QA | Research team | Adviser |
|---|---|---|---|---|---|---|---|---|
| APP-01 | **Approves** | input | input | input | input | input | | |
| PD-01, PD-02, PD-05, PD-06, OD-B07 | **Approves** | input | PD-06 input | | | | | |
| OD-02 | **Approves** | input | | input | | | | |
| PD-03, OD-15, PD-04 | **Approves** | input | **L1 agrees** | | input (PCH-02, 08) | input | | |
| OD-03 | approves | input | **L1 decides** | input | | | | |
| OD-04, OD-05 | informed | input | **L1/L2 decide** | | | input | agree | OD-05: via `REC-4` |
| OD-07 | approves | input | **L1/L2** | input | **Edge** | | | |
| OD-08, OD-13, OD-14 | approves | input | OD-08/14: **L1** | OD-13: input | | | | |
| OD-B01, OD-B02, OD-B03 | approves | **BE** | OD-B02/B03: **L1** | **FE** | OD-B01: input | input | | |
| OD-B06 | informed | **BE** | | | | input | | |
| OD-17, OD-16 | **Approves** | input | OD-16: L2 | | **Edge** | | | |
| REC-1 – REC-4 | **Approves** | | input | | REC-1/3: hardware | | agree | **Required** |
| X-DEF, OD-06, OD-09, OD-18, OD-B05 | approves | input | **L2** | | | | **agree** | **Required** (X-DEF, OD-06, OD-18, OD-B05) |
| OD-10 | **Approves** with data custodian | input | input | | | | | consulted |
| OD-01, OD-11, OD-12, OD-19 | **Approves** | input | OD-19: L1 | | OD-19: Edge | | OD-12: agree | OD-12 |

---

## 3. Category A — Before Any Backend Implementation

### APP-01 — Approve the planning package as the implementation baseline
| Field | Content |
|---|---|
| Question | Do we accept plans `002` (database), `003` (backend) and `004` (roadmap) at a named revision as the basis for implementation? |
| Why | AGY and the backend developer need one frozen reference. Without it, implementation would follow a moving target. |
| Options | **(a)** Approve at `8a012f2` now. **(b)** Approve after Codex's final verification (`007`) and any fixes. **(c)** Approve only WG-1 (scaffolding) now, and the database and API design after `007`. |
| Pros / cons | (a) fastest, but revision 3 is not independently verified. (b) safest, but waits on the host sandbox issue (`007` §1). (c) lets work start without locking unverified schema details. |
| **Recommendation** | **(c)** — approve WG-1 scope now; approve `002`/`003` after `007` is complete. |
| Why | Scaffolding (FastAPI skeleton, configuration, CI, Alembic setup with an empty baseline) does not depend on any detail Codex is still checking. |
| Effect: DB / BE / FE-AI-Edge | DB: none until approved. BE: WG-1 may start. Others: none. |
| Requirements | Workflow: Claude plans → AGY implements → Codex reviews → humans approve. |
| Adviser? / Blocks now? / Latest gate | No / **Yes** / before WG-1 |
| Status | Awaiting owner decision; `007` pending |

### PD-01 — Database engines
| Field | Content |
|---|---|
| Question | Use PostgreSQL centrally and SQLite on the edge, through SQLAlchemy 2.0 and Alembic, with a local Docker PostgreSQL for Gates 0–2? |
| Why | Every table, migration and test depends on the engines. |
| Options | **(a)** As stated (already ADR-2). **(b)** PostgreSQL only (edge uses files). **(c)** A managed cloud database from day one. |
| Pros / cons | (a) matches the approved architecture; the same code works offline; the cost is testing on two engines. (b) simpler tests, but breaks offline-first edge persistence (ADR-2). (c) adds cost and a cloud dependency before it is needed. |
| **Recommendation** | **(a)** |
| Why | Already approved direction (ADR-2). Offline edge operation needs SQLite. |
| Effect: DB / BE / FE-AI-Edge | DB: dual-engine portable types and constraints. BE: CI runs both engines. Edge: same column names on its own SQLite. |
| Requirements | ADR-2; `BE-OBJ-01`; `GV-ARCH-03` |
| Adviser? / Blocks now? / Latest gate | No / **Yes** / before WG-1 |
| Status | Proposed (confirms ADR-2) |

### PD-02 — Supabase not required
| Field | Content |
|---|---|
| Question | Drop the predecessor's dependency on Supabase, using it (if at all) only as a plain PostgreSQL host? |
| Why | The predecessor required Supabase at start-up, which breaks offline use (`001` P-10). |
| Options | **(a)** Not required; plain PostgreSQL. **(b)** Full Supabase (Auth, Storage, Data API). |
| Pros / cons | (a) offline, portable, no vendor lock; but we build auth ourselves (`OD-02`). (b) ready-made auth and storage, but a cloud dependency, client-side keys and RLS complexity. |
| **Recommendation** | **(a)** |
| Why | The final edge prototype must work without a permanent cloud connection. |
| Effect: DB / BE / FE-AI-Edge | DB: no RLS. BE: owns auth and storage. FE: talks only to the API. |
| Requirements | ADR-2; master §12; `002` §3 |
| Adviser? / Blocks now? / Latest gate | No / **Yes** / before WG-1 |
| Status | Proposed |

### PD-05 — IDs generated by the producer
| Field | Content |
|---|---|
| Question | Should whoever creates a record (server or edge device) generate its random UUID, so offline records never need renumbering? |
| Why | Offline devices create sessions and pairs before the server knows about them. |
| Options | **(a)** Producer-generated UUIDv4. **(b)** Server-assigned integers plus an ID-mapping table. |
| Pros / cons | (a) no mapping, simple sync; IDs are long. (b) short IDs, but a mapping table and remapping bugs. |
| **Recommendation** | **(a)** |
| Why | Simplest correct offline sync. |
| Effect: DB / BE / FE-AI-Edge | DB: UUID keys. BE: sync stores IDs as-is. Edge: generates UUIDs. |
| Requirements | ADR-2 (offline-first); `BE-OBJ-05` |
| Adviser? / Blocks now? / Latest gate | No / **Yes** (key types are fixed in the first migration) / before WG-1/WG-2 |
| Status | Proposed |

### PD-06 — Science computed only in the shared AI core
| Field | Content |
|---|---|
| Question | Must `R_chalk`, the 50% label, union/clipping, the sweep and kappa be computed only by `grainvision_core`, with the database only checking for contradictions? |
| Why | Three implementations of one formula drift apart. |
| Options | **(a)** Core computes; DB checks. **(b)** Backend re-implements for speed. |
| Pros / cons | (a) one source of truth; the backend waits for the core. (b) independent, but duplicated and drifting science. |
| **Recommendation** | **(a)** |
| Why | Approved architecture (ADR-3) and research integrity. |
| Effect: DB / BE / FE-AI-Edge | DB: `CHECK` backstops. BE: no scientific maths. AI: owns the functions (`OD-B02`). |
| Requirements | ADR-3; `AGENTS.md` science rule |
| Adviser? / Blocks now? / Latest gate | No / **Yes** / before WG-1 |
| Status | Proposed (confirms ADR-3) |

### OD-B07 — How the system runs during development and the Gate 1 demo
| Field | Content |
|---|---|
| Question | Run PostgreSQL, the API and the worker with Docker Compose on one machine, or as separately installed processes? |
| Why | Every developer needs the same reproducible setup from day one. |
| Options | **(a)** Docker Compose (dev and Gate 1 demo). **(b)** Bare processes with a locally installed PostgreSQL. |
| Pros / cons | (a) one command, same versions for everyone; needs Docker. (b) no Docker; versions drift between laptops. |
| **Recommendation** | **(a)**, with SQLite runnable without Docker for quick tests |
| Why | Reproducibility for a four-person team. |
| Effect: DB / BE / FE-AI-Edge | DB: containerized PostgreSQL. BE: `compose.yaml`. FE: points at the composed API. |
| Requirements | `003` §5.1; ADR-2 |
| Adviser? / Blocks now? / Latest gate | No / **Yes** (part of WG-1) / before WG-1 |
| Status | Proposed |

---

## 4. Category B — Before a Particular Backend Feature

### OD-02 — How people log in
| Field | Content |
|---|---|
| Question | How do dashboard users (admins, researchers, operators, evaluators) prove who they are? |
| Why | Every protected route, and blinding, depends on it. The first migration creates the user tables. |
| Options | **(a)** Local accounts in `api-server`: Argon2id password hashes, opaque session cookie. **(b)** Supabase Auth. **(c)** University single sign-on (OIDC). |
| Pros / cons | (a) works offline and on a lab LAN, no vendor; the team handles password resets (admin resets). (b) less code, but cloud-dependent with token verification and keys. (c) no passwords to manage, but needs IT cooperation, and evaluators or PhilRice staff may lack accounts. |
| **Recommendation** | **(a)** |
| Why | Offline operation; the fewest external dependencies; roles are assigned by an admin, never chosen by the user (fixes `001` P-07). |
| Effect: DB / BE / FE-AI-Edge | DB: `users`, `user_sessions`. BE: login/logout/me, role checks. FE: login page, cookie sessions. |
| Requirements | `BE-OBJ-02`, `BE-OBJ-06`; `QA-API-08` |
| Adviser? / Blocks now? / Latest gate | No / blocks migration M1 and WG-4 / Gate 0 |
| Status | Open |

### PD-03 — Adopt design changes PCH-01 to PCH-12
| Field | Content |
|---|---|
| Question | Accept twelve proposed refinements of the blueprint's logical data model? |
| Why | The blueprint ERD is logical; these changes make it physically buildable and consistent. They change shared contracts, so the contract owner must agree. |
| The changes (short) | **01** files identified by SHA-256 in one registry. **02** the server keeps a sync receipt log and quarantine; the outbox stays on the device. **03** cultivar recorded once, on the sample (= `OD-08`). **04** adjudications in their own versioned table. **05** evaluator assignments table. **06** users, sessions, device credentials, job attempts, audit log. **07** idempotency kept only on jobs and receipts; imported edge runs have no job; pixel sums stored on runs. **08** sync keys unique per device. **09** lease clock decided by the database (revised in r3). **10** dataset versions and evaluation report tables (Gate 3A). **11** integer arithmetic for the borderline flag and sweep. **12** masks stored inline (= `OD-03`). |
| Options | **(a)** Adopt all. **(b)** Adopt selectively (mark per PCH). **(c)** Keep the blueprint model unchanged. |
| Pros / cons | (a) a consistent, reviewed design; a few contract wording updates are needed. (b) flexible, but rejecting one can break others (03, 07 and 12 interlock with later tables). (c) leaves known gaps: no assignments, no attempt history, no receipt log. |
| **Recommendation** | **(a)**, with PCH-11 and PCH-12 subject to `L1` agreement |
| Why | Each change fixes a specific gap found during planning or review. |
| Effect: DB / BE / FE-AI-Edge | DB: table set of `002` §7. BE: as designed. AI: PCH-11 changes how the core computes the borderline flag (same result, integer maths). Edge: PCH-02/08 define the sync protocol. |
| Requirements | blueprint contracts §5–§6; `002` §4 |
| Adviser? / Blocks now? / Latest gate | No / blocks M1–M3 / Gate 0 |
| Status | Proposed |

### OD-15 — Adopt design changes PCH-13 to PCH-16 (from the Codex review)
| Field | Content |
|---|---|
| Question | Accept four changes made after the Codex review? |
| Why | They close review findings about export drift, model identity and impossible inserts. |
| The changes (short) | **13** Each run gets a final "seal" row that freezes its manifest and its JSON/CSV export bytes; nothing can be added to a sealed run. **14** A model is identified by a fingerprint of its whole manifest, so Models A and C can share an RGB weight file. **15** File registry rows carry no fixed "kind"; the role comes from where the file is used. **16** Two foreign-key loops removed, so rows can actually be inserted. |
| Options | **(a)** Adopt all. **(b)** Adopt selectively. |
| Pros / cons | (a) closes CX-02, CX-04, CX-05 and CX-19; adds one table (`run_seals`). (b) rejecting 16 makes the schema uninsertable; rejecting 13 lets exports change after publication. |
| **Recommendation** | **(a)** |
| Why | Each is the minimal fix for a confirmed defect. |
| Effect: DB / BE / FE-AI-Edge | DB: `run_seals`; `artifact_identity_sha256`. BE: publication writes the seal last; exports stream sealed bytes. AI: core computes the artifact identity and serializes exports once. |
| Requirements | `005`/`006`; `QA-API-07` |
| Adviser? / Blocks now? / Latest gate | No / blocks M2–M3 / Gate 0 |
| Status | Proposed; part of what `007` verifies |

### PD-04 — Make evidence tables append-only in the database itself
| Field | Content |
|---|---|
| Question | Enforce "never edit or delete scientific evidence" with database triggers (both engines) and PostgreSQL permissions, not just application code? |
| Why | Results that can be silently overwritten are not reproducible (the predecessor overwrote in place, `001` P-03). |
| Options | **(a)** Triggers plus role grants. **(b)** Application discipline only. |
| Pros / cons | (a) a bug or a manual SQL edit cannot rewrite history; more migration work and trigger tests. (b) less work, no protection. |
| **Recommendation** | **(a)**. Ship each table's triggers **in the same migration** that creates the table (see `009`). |
| Why | Research integrity; QA can test it directly. |
| Effect: DB / BE / FE-AI-Edge | DB: triggers and the allowed-transition table (`002` §11.2). BE: no update paths. Others: none. |
| Requirements | `BE-OBJ-04`; contracts §6 |
| Adviser? / Blocks now? / Latest gate | No / blocks M1 onward / Gate 0 |
| Status | Proposed |

### OD-03 — Where kernel and chalk masks are stored
| Field | Content |
|---|---|
| Question | Store each mask (compressed outline data, "RLE") inside the database row, or as a separate file referenced by its fingerprint? |
| Why | A run can have hundreds of masks. The blueprint's wording conflicts with itself (`001` PC-MASK). |
| Options | **(a)** Inline compressed RLE text in the row, with a size cap. **(b)** One content-addressed file per mask. **(c)** One mask bundle file per run. |
| Pros / cons | (a) saved atomically with the run, no orphan files, simple backups; the database grows. (b) matches the contract wording, but hundreds of tiny files per run and a crash can leave half-saved runs. (c) few files, but partial reads need custom indexing and saving is still non-atomic. |
| **Recommendation** | **(a)**, after measuring mask sizes on a dense real tray (cap is provisional) |
| Why | Atomic publication is the simplest way to guarantee "no partial runs". |
| Effect: DB / BE / FE-AI-Edge | DB: `mask_rle` columns. BE: no per-mask files. FE: unchanged (the API returns RLE either way). AI: contract wording updated by `L1`. |
| Requirements | contracts §3 vs §5; master §5.4 |
| Adviser? / Blocks now? / Latest gate | No / blocks M3 / Gate 0 |
| Status | Open (contract owner `L1`) |

### OD-04 — Paradigm 2: reuse grain masks from another run, or make its own?
| Field | Content |
|---|---|
| Question | When Paradigm 2 (grain masks plus NIR thresholding) runs, does it **reuse** the grain masks from an earlier Stage-1 run, or produce and store its **own** grain masks? |
| Why | It decides whether runs can depend on other runs, which adds schema and validation complexity (CX-R04). |
| Options | **(a)** Self-contained: every run stores its own grain masks. **(b)** Reuse: a Paradigm 2 run points to a Stage-1 run's masks. |
| Pros / cons | (a) every run is complete on its own, with simpler queries and tests; masks may be stored twice. (b) guarantees both paradigms measure the **identical** kernels, which helps a strict paired comparison; but cross-run links, guards and more tests are needed. |
| **Recommendation** | **(a) for Gate 1.** Keep the designed reuse columns (nullable, unused) so that (b) can be switched on at Gate 3A if `L2` needs identical-mask comparisons. |
| Why | Keeps the MVP simple without closing the research option. |
| Effect: DB / BE / FE-AI-Edge | DB: reuse columns stay `NULL` at Gate 1. BE: no conditioned-run path at Gate 1. AI: the core runs Stage 1 inside Paradigm 2. |
| Requirements | master §7.2–7.3 (both paradigms); `002` §8.1 |
| Adviser? / Blocks now? / Latest gate | Adviser consulted if it changes the comparison protocol / blocks M3 / Gate 0 (switch-on: Gate 3A) |
| Status | Open (`L1`/`L2`) |

### OD-05 — How a cut-off or empty kernel is counted
| Field | Content |
|---|---|
| Question | A milled kernel cut off at the image edge, or with an empty mask: is it "eligible but invalid (bad geometry)" or "not eligible"? |
| Why | It decides the denominators of every chalkiness percentage. The blueprint wording conflicts (`001` PC-ELIG). |
| Options | **(a)** Eligible + `invalid_geometry`: counted in "invalid", never as 0% chalk. **(b)** Not eligible, with a new validity value: counted with the excluded objects. |
| Pros / cons | (a) every detection falls into exactly one bucket (valid / invalid / excluded), uses existing values and makes invalids visible. (b) matches master §7.3's word "excluded", but needs a new contract value and mixes image artifacts with contaminants. |
| **Recommendation** | **(a)** (the truth table in `002` §8.2a) |
| Why | Keeps counts honest and auditable. Neither option ever reports a cut-off kernel as "0% chalky". |
| Effect: DB / BE / FE-AI-Edge | DB: `CHECK`s 2–4. BE: none. AI: the core assigns the validity. FE: shows invalid counts. |
| Requirements | master §7.3; contracts field 31; `QA-SCI-03`, `QA-SCI-06`; `REC-4` (broken kernels) |
| Adviser? / Blocks now? / Latest gate | Truncation is `L1`'s; broken-kernel eligibility goes through `REC-4` (adviser) / blocks M3 / Gate 0 |
| Status | Open |

### OD-07 — Which image files are accepted
| Field | Content |
|---|---|
| Question | Which file formats, bit depths (8- or 16-bit NIR) and maximum sizes may be uploaded? |
| Why | Upload validation, storage size and the core's decoding all depend on it. |
| Options | **(a)** Lossless only (PNG, TIFF); RGB 8-bit; NIR 8- or 16-bit grayscale; with size and pixel limits. **(b)** Also JPEG for everything. **(c)** Lossless for new captures; JPEG only for archival `dataset_replay` data, flagged. |
| Pros / cons | (a) no compression artifacts in research data; rejects any archival JPEG. (b) convenient, but JPEG artifacts can mimic or hide chalk. (c) honest about archival data; one more rule to enforce. |
| **Recommendation** | **(c)**, with provisional limits (for example 50 MB and 40 megapixels, configurable) confirmed against the real camera output |
| Why | Protects new research data while still allowing pilot archives. |
| Effect: DB / BE / FE-AI-Edge | DB: none (media type stored). BE: validation rules. Edge: capture format. AI: core decoders. |
| Requirements | contracts §2 (validate MIME, dimensions, size); master §2.3 (archival data) |
| Adviser? / Blocks now? / Latest gate | No / blocks WG-5 / Gate 1 (before capture ingestion) |
| Status | Open (`L1`/`L2` + Edge) |

### OD-08 — Cultivar recorded once, on the physical sample (PCH-03)
| Field | Content |
|---|---|
| Question | Record the rice cultivar only on the sample, not again on every capture session? |
| Why | Two copies can disagree. |
| Options | **(a)** Sample only; the session endpoint checks for a match. **(b)** Both places. |
| Pros / cons | (a) one truth; the API still accepts the field for compatibility. (b) matches the blueprint ERD, but contradictions are possible. |
| **Recommendation** | **(a)** |
| Why | A bag of rice has one cultivar. |
| Effect: DB / BE / FE-AI-Edge | DB: `samples.cultivar_id`. BE: mismatch → `409`. FE: cultivar chosen at sample creation. |
| Requirements | contracts field 6 |
| Adviser? / Blocks now? / Latest gate | No / blocks M2 / Gate 0 |
| Status | Proposed |

### OD-13 — Same request key, different content
| Field | Content |
|---|---|
| Question | If a client resends `POST /v1/runs` with the same idempotency key (a "this is the same request" label) but a **different** body, what error is returned? |
| Why | It prevents a typo from silently returning someone else's run. |
| Options | **(a)** `409 Conflict`. **(b)** `422 Unprocessable Content` (the IETF idempotency-key draft's suggestion). |
| Pros / cons | (a) consistent with the blueprint's sync contract, which already uses `409` for digest mismatches. (b) follows the draft standard, but is inconsistent inside GrainVision. |
| **Recommendation** | **(a)** `409` |
| Why | One rule across the API is easier for FE, Edge and QA. |
| Effect: DB / BE / FE-AI-Edge | DB: `request_sha256` on jobs. BE: compare hashes. FE: shows the conflict. |
| Requirements | contracts §2 (sync `409`); `QA-API-02` |
| Adviser? / Blocks now? / Latest gate | No / blocks the OpenAPI freeze (WG-3) / Gate 0 |
| Status | Proposed |

### OD-14 — The list of "where inference ran" values
| Field | Content |
|---|---|
| Question | Fix the allowed values of `inference_location` as `host_api`, `hybrid_host_api`, `local_edge_legacy_pi`, `local_edge_pi5`? |
| Why | The contract shows examples "etc." A database check needs an exact list, and results must honestly say where they were computed. |
| Options | **(a)** These four. **(b)** Free text. |
| Pros / cons | (a) validated and queryable; adding a value is a small migration. (b) flexible, but typos break provenance. |
| **Recommendation** | **(a)** |
| Why | Provenance must be exact (ADR-6 "no false local-inference claims"). |
| Effect: DB / BE / FE-AI-Edge | DB: `CHECK`. FE: provenance badge. Edge: honest labels. |
| Requirements | contracts field 9; ADR-6 |
| Adviser? / Blocks now? / Latest gate | No / blocks M3 / Gate 0 |
| Status | Open (`L1`) |

### OD-B01 — Accept the proposed new endpoints
| Field | Content |
|---|---|
| Question | Add the endpoints listed in `003` §7.3 to the 11 canonical ones before the API contract is frozen? |
| Why | Real workflows need them. For example, sessions require a sample to exist, but there is no endpoint to create one; there is also no login and no run list. |
| Options | **(a)** Approve the Gate 1 additions now, and the Gate 3A additions later. **(b)** Approve all now. **(c)** Keep only the canonical 11. |
| Pros / cons | (a) unblocks FE and Edge now and keeps research routes open for revision. (b) one freeze, but evaluator routes may change with the protocol (`OD-18`). (c) the MVP cannot work (no login, no samples). |
| **Recommendation** | **(a)** |
| Why | Freeze what Gate 1 needs; avoid premature research contracts. |
| Gate 1 additions | `GET /v1/health`; auth login/logout/me; users (admin); samples; cultivars; session and pair detail; `GET /v1/runs`; run manifest; asset streaming (staff); model artifacts; devices (admin, without secrets); `GET /v1/edge/samples`; `PUT /v1/edge/assets/{sha256}`; sync quarantine review; calibration profiles |
| Effect: DB / BE / FE-AI-Edge | DB: none extra. BE: routes. FE: generated client. Edge: asset upload and sample pull. |
| Requirements | contracts §2; FE guide (run list, inspector); `GV-ARCH-03` |
| Adviser? / Blocks now? / Latest gate | No / blocks WG-3 / Gate 0 |
| Status | Proposed |

### OD-B02 — What the backend needs from `grainvision_core`
| Field | Content |
|---|---|
| Question | Will the AI engineer provide the functions listed in `003` §8.1? |
| Why | The backend must not compute science itself (`PD-06`), so it depends on these functions. |
| The functions | load a model and verify its file hashes plus artifact identity; analyse one image pair; capture QC; configuration hash; validate and serialize `gv-kernel-v1.0` JSON/CSV and the run manifest; canonical JSON digest; RLE encode/decode; threshold sweep from counts; Cohen's kappa; validate an imported edge run |
| Options | **(a)** All provided by the core. **(b)** Kappa and sweep implemented in the backend. |
| Pros / cons | (a) one implementation; AI workload rises slightly. (b) less work for AI, but duplicated statistics. |
| **Recommendation** | **(a)**, delivered in stages (contract types first, then QC, then runtime) |
| Why | Consistent with ADR-3. Staging lets backend work start early (`009`). |
| Effect: DB / BE / FE-AI-Edge | AI: an interface to publish (handoff H-AI-01). BE: `core_adapter`. Edge: same core. |
| Requirements | ADR-3; `GV-ARCH-02`, `GV-AI-01`, `GV-AI-02` |
| Adviser? / Blocks now? / Latest gate | No / contract types block M3; runtime blocks WG-7 / Gate 0 (types), Gate 1 (runtime) |
| Status | Open (AI Engineer) |

### OD-B03 — What "Mode A replay" means for the backend
| Field | Content |
|---|---|
| Question | When the dashboard "replays" stored genuine image pairs, does it upload them like any other pair, or ask the server to read files from its own disk? |
| Why | Letting a browser make the server read arbitrary paths is a security hole (path traversal). |
| Options | **(a)** Upload as normal pairs marked `dataset_replay`; plus an admin-only bulk-import command on the server. **(b)** A server endpoint that browses and imports folders. |
| Pros / cons | (a) safe, one ingestion path; large replays are slower over HTTP. (b) fast, but a filesystem-access endpoint. |
| **Recommendation** | **(a)** |
| Why | Security, and a single validated ingestion path. |
| Effect: DB / BE / FE-AI-Edge | DB: `capture_source = 'dataset_replay'`. BE: no browse endpoint. FE: a replay upload screen. |
| Requirements | contracts §2 (reject path traversal) |
| Adviser? / Blocks now? / Latest gate | No / blocks WG-5 / Gate 1 |
| Status | Proposed |

### OD-B06 — Worker timing defaults
| Field | Content |
|---|---|
| Question | Start with these values? Lease 120 s, heartbeat every 40 s, poll every 2 s, at most 3 attempts, retry wait 10 s × 2^(attempt−1). |
| Why | The job queue needs numbers; the right ones depend on real inference time. |
| Options | **(a)** These as configurable defaults, re-measured at Gate 1. **(b)** Measure first, then choose. |
| Pros / cons | (a) unblocks WG-6 now. (b) more accurate, but blocks work. |
| **Recommendation** | **(a)** |
| Why | They are settings, not schema. |
| Effect: DB / BE / FE-AI-Edge | BE configuration only. |
| Requirements | `QA-API-02`, `QA-API-03` |
| Adviser? / Blocks now? / Latest gate | No / WG-6 / Gate 1 |
| Status | Proposed |

### OD-17 — How edge devices prove their identity
| Field | Content |
|---|---|
| Question | Does the blueprint's "signed device token" mean (a) a random secret sent over TLS and stored hashed on the server, or (b) a cryptographic signature computed over every request? |
| Why | It decides what the edge client must implement and how replay attacks are prevented. |
| Options | **(a)** Hashed bearer secret over TLS; rotation, expiry and revocation; issued by a server-side command. **(b)** Per-request HMAC signature with timestamp and nonce. |
| Pros / cons | (a) simple and standard, and matches the backend guide's "verify against hashed credentials"; relies on TLS on untrusted networks. (b) protects even if TLS is misconfigured and resists replay; more complex, with clock and nonce handling on a Pi. |
| **Recommendation** | **(a)** for Gates 1–2; revisit (b) before Gate 4 field deployment |
| Why | Lab and LAN use first; idempotent sync already makes replayed uploads harmless. |
| Effect: DB / BE / FE-AI-Edge | DB: `device_credentials`. BE: header check. Edge: stores one secret. FE: never sees secrets. |
| Requirements | backend guide (device authentication); contracts §2; `QA-API-06` |
| Adviser? / Blocks now? / Latest gate | No / blocks WG-4 device auth / Gate 1 |
| Status | Open |

### OD-16 — Registering rice lots while a device is offline
| Field | Content |
|---|---|
| Question | Must every sample be registered on the server before a device goes offline, or may a device create a new lot offline? And when do devices upload calibration? |
| Why | An offline capture must reference a sample the server will recognize. |
| Options | **(a)** Pre-register on the server; the device pulls the list (`GET /v1/edge/samples`); unknown samples are rejected with `422`. **(b)** Devices create lots offline and the server accepts them on sync. **(c)** Devices create provisional lots that an admin confirms. |
| Pros / cons | (a) simple and clean, with one registry; operators must plan ahead. (b) flexible, but duplicate or misspelled lots and no admin review. (c) flexible and controlled, but more workflow to build. |
| **Recommendation** | **(a)** for Gate 1–2; reconsider (c) if field use needs it. Calibration upload enabled at Gate 2. |
| Why | Sample identity is the research unit; it must be clean. |
| Effect: DB / BE / FE-AI-Edge | DB: none new for (a). BE: sample-pull endpoint. Edge: caches the sample list. |
| Requirements | master §7.4 (sample = independent unit); `BE-OBJ-05` |
| Adviser? / Blocks now? / Latest gate | No (L2 consulted) / blocks WG-9 / Gate 1 (sync) |
| Status | Open |

---

## 5. Category C — Before Research Experiments or Hardware Integration

These do **not** block Gate 1 backend work. Owners and wording are from the blueprint register.

### REC-1 to REC-4 — Research document reconciliations (blueprint register §2)
| ID | Plain-English question | Backend impact | Planner view | Adviser? | Latest gate | Status |
|---|---|---|---|---|---|---|
| REC-1 | The proposal's fixed 850 nm filter would block the visible light needed for RGB. Which optical design replaces it (unfiltered NoIR with LEDs, switchable IR-cut, or dual-bandpass)? | None on schema; calibration rows already store polarity and residuals | Hardware/optics decision outside `api-server`; no backend preference | **Yes** | Gate 3A data capture | Pending sign-off |
| REC-2 | The literature review calls GrainVision an industrial sorter with pneumatic ejection; the project is a benchtop profiler with no sorting. Correct the wording? | None | Correct the wording (also matches the no-pneumatic-sorting guardrail) | **Yes** | Thesis/publication | Pending sign-off |
| REC-3 | Documents say Pi 5 with 4 GB; the team plans 16 GB. Record a formal amendment? | Worker memory budget: keep inference within 4 GB anyway | Amend, but keep the 4 GB runtime budget (as the register says) | **Yes** | Gate 4 hardware freeze | Pending sign-off |
| REC-4 | Fix certification claims; confirm paddy and foreign matter are excluded only; confirm broken kernels are eligible under the NCT manual; fix citations | Eligibility rules feed `OD-05` and `CHECK`s | Confirm as the register proposes | **Yes** (+ PhilRice consultant) | Annotation freeze (`GV-AI-03`/`04`) | Pending sign-off |

### X-DEF — Additional defects beyond chalkiness (`002` §9)
| Field | Content |
|---|---|
| Question | Should GrainVision measure other defects (broken, discolored, immature, damaged) now, or only use those classes to keep them out of the chalkiness count? |
| Why | Each defect needs its own method, units and reference standard; chalkiness maths does not transfer. |
| Options | **(a)** Keep the current scope: other classes are annotated to separate them from chalk; a ready-designed extension (definition table plus typed measurement table) is created only when approved. **(b)** Add defect measurement now. |
| Pros / cons | (a) protects the primary research and keeps the MVP small; later defects need a migration. (b) more features, but unapproved scope and weaker science. |
| **Recommendation** | **(a)** |
| Why | Research Design §7 annotates other classes only to separate them from chalk. |
| Effect: DB / BE / FE-AI-Edge | None now. |
| Adviser? / Blocks now? / Latest gate | **Yes** for any expansion / No / any future scope change |
| Status | Proposed boundary |

### Research-protocol decisions
| ID | Plain-English question | Options → **Recommendation** | Effect | Adviser? | Latest gate | Status |
|---|---|---|---|---|---|---|
| OD-06 | What is a "sample-level result" when one bag is photographed in many pairs and sessions? | per-run only / pool the latest run per pair per model / pool designated sessions → **show per-run only at Gate 1; define pooling in the Gate 3A protocol** | Derived query; optional snapshot table later | **Yes** | Gate 3A | Open |
| OD-09 | Keep adjudications in their own versioned table and add evaluator assignments (PCH-04/05)? | adopt / keep the blueprint's single mutable column → **adopt** (keeps every original and adjudicated answer) | R6 tables | No (L2 agrees) | Gate 3A | Proposed |
| OD-18 | Evaluator rules: when must a rater draw the chalk area; which answer counts for agreement; how "cannot judge" is treated | → **draw the mask whenever the judgment is "chalky"; the first submission per rater feeds kappa; "cannot judge" is excluded from kappa and reported separately** | R6 checks; evaluator UI | **Yes** | Gate 3A | Open |
| OD-B05 | May the same person hold an evaluator account and a researcher account? | allow / forbid → **forbid during the evaluation period** (they could see predictions) | Account policy | **Yes** | Gate 3A | Open |
| OD-10 | How long data is kept, how backups are scoped, and how files are purged if dataset rights are withdrawn | → **keep originals while rights are valid; nightly database-then-files backup; the designed purge procedure keeps a record that a file existed** | Purge procedure, backups | Consulted (+ data custodian) | **Before any research data is stored** | Open |

### 5.1 Other blueprint register items (outside `api-server`; listed for completeness)
| Item (register §3) | Owner | Backend impact |
|---|---|---|
| Archival dataset rights and IR permissions | Owner + Adviser + data custodian | Gates storage of real research data (`OD-10`) |
| Empirical NIR chalky polarity calibration | `L1`/`L2` | Stored in `calibration_profiles` |
| Human evaluator and NSIC cultivar protocol | `L2` + Adviser | Feeds `OD-06`, `OD-18`, cultivar list |
| Controlled standards procedure alignment | Adviser + consultant | Feeds `REC-4`, `OD-05` |
| Model, checkpoint and dependency license review (AGPL) | Owner | Affects model artifact registration (`license_id`) |
| Borrowed legacy Pi physical audit | Owner (hardware) | Gate 2 device profile |
| Proposed algorithmic and benchmark thresholds | Team | Matching IoU threshold (`instance_reference_matches`) |
| Role and Shared Edge contact assignment (`G-02`) | Owner | Every handoff needs named people |
| Hardware build and procurement ownership (`G-01`) | Owner | Gate 2–4 only |
| Unassigned research measurements (`G-03`, `G-04`) | Owner + Adviser | Runs already store latency, RAM and temperature fields when measured |

---

## 6. Category D — Can Safely Be Deferred

| ID | Plain-English question | **Recommendation** | Why it can wait | Latest gate |
|---|---|---|---|---|
| OD-01 | Where does the central PostgreSQL live after Gate 2 (lab machine, managed service, Supabase-as-PostgreSQL)? | Decide at Gate 3A planning; keep the local Docker setup until then | Code is portable across hosts | Before multi-site Gate 3A use |
| OD-11 | Fix the organization name mismatch (`PhilRice-Group-N-CITU` in the register vs `PhilRice-Group-N` in reality) | Record `PhilRice-Group-N` as actual | Documentation links only | Any time |
| OD-12 | Does the cultivar protocol need structured provenance (region, farm, harvest date)? | Defer; add columns later (additive migration) | Free-text note exists | When the cultivar protocol is frozen |
| OD-19 | May legacy-Pi direct inference results be imported before Gate 4? | No; keep import at Gate 4 | The bridge mode covers Gate 2 | Gate 4 |

---

## 7. What Genuinely Blocks Backend Work

| To start… | Needs approval of |
|---|---|
| WG-1 repository foundation (no domain tables) | Category A only |
| First migrations (identity, capture) | `OD-02`, `PD-03`, `PD-04`, `OD-08`, `OD-15`; `APP-01` for `002` |
| Analysis tables (runs, kernels, seals) | `OD-03`, `OD-04`, `OD-05`, `OD-14`; `GV-ARCH-02` contract types (`OD-B02`) |
| OpenAPI freeze (WG-3) | `OD-B01`, `OD-13` |
| Capture ingestion (WG-5) | `OD-07`, `OD-B03` |
| Device auth and sync (WG-4/WG-9) | `OD-17`, `OD-16` |
| Real inference (WG-7) | `OD-B02` runtime delivered by AI |

## 8. Response Sheet

> **Owner responses recorded 2026-12-03** (see [`011`](011-platform-and-wg1-approval-record.md)). Rows without a response are still pending.

Reply per line with **Approve**, **Reject**, **Modify: …** or **Defer: until …**.

| ID | Decision (short) | Planner recommendation | Cat. | Your response |
|---|---|---|---|---|
| APP-01 | Plan package as baseline | Approve WG-1 scope now; `002`/`003` after `007` | A || **Approved 2026-12-03:** WG-1 scaffolding only |
| PD-01 | PostgreSQL + SQLite via SQLAlchemy/Alembic | Approve | A || **Approved 2026-12-03** |
| PD-02 | Supabase not required | **Superseded by SB-01** | A | — |
| PD-05 | Producer-generated UUIDs | Approve | A || **Approved 2026-12-03** |
| PD-06 | Science only in `grainvision_core` | Approve | A || **Approved 2026-12-03** |
| OD-B07 | Docker Compose dev/demo | **Narrowed by SB-01:** Compose for tests and local work only | A || **Approved 2026-12-03** (Docker PostgreSQL for local dev and tests) |
| OD-02 | Local accounts + session cookie | **Superseded by SB-02** | B | — |
| PD-03 | PCH-01–12 | Approve (PCH-11/12 with `L1`) | B | |
| OD-15 | PCH-13–16 | Approve | B | |
| PD-04 | Append-only triggers + grants | Approve | B | |
| OD-03 | Inline masks (after measurement) | Approve | B | |
| OD-04 | Self-contained Paradigm 2 at Gate 1 | Approve | B | |
| OD-05 | Truncated = eligible + invalid geometry | Approve | B | |
| OD-07 | Lossless for new captures; JPEG only for archival replay | Approve (confirm limits) | B | |
| OD-08 | Cultivar only on sample | Approve | B | |
| OD-13 | `409` on key reuse | Approve | B | |
| OD-14 | Four `inference_location` values | Approve | B | |
| OD-B01 | Gate 1 endpoint additions | Approve | B | |
| OD-B02 | Core interface (staged) | Approve | B | |
| OD-B03 | Replay = normal upload + admin import CLI | Approve | B | |
| OD-B06 | Worker timing defaults | Approve | B | |
| OD-17 | Hashed bearer device secret (Gates 1–2) | Approve | B | |
| OD-16 | Pre-register samples; calibration upload at Gate 2 | Approve | B | |
| REC-1 | Optical design | Adviser/hardware decision | C | |
| REC-2 | Correct the sorting claims | Approve correction | C | |
| REC-3 | Pi 5 16 GB amendment, 4 GB budget | Approve amendment | C | |
| REC-4 | Standards reconciliation | Approve as proposed | C | |
| X-DEF | Keep defect scope; extension only on approval | Approve | C | |
| OD-06 | Per-run only at Gate 1; pooling at Gate 3A | Defer to Gate 3A | C | |
| OD-09 | Adjudication table + assignments | Approve | C | |
| OD-18 | Evaluator rules (proposed defaults) | Adviser decision | C | |
| OD-B05 | No dual evaluator/researcher accounts | Approve | C | |
| OD-10 | Retention, backup, purge | Decide before research data | C | |
| OD-01 | Central DB host | **Gates 0–2: answered by SB-01;** later host decided with SB-05 | D | — |
| OD-11 | Record `PhilRice-Group-N` | Approve | D | |
| OD-12 | Structured provenance | Defer | D | |
| OD-19 | No legacy-direct import before Gate 4 | Approve | D | |
| **SB-01** | Hosted Supabase as shared dev database (Gates 0–2); Docker PostgreSQL for tests | Approve | A || **Approved 2026-12-03** |
| **SB-07** | Alembic-only schema changes; only from `main` on the shared database | Approve | A || **Approved 2026-12-03** |
| **SB-08** | New publishable/secret keys + asymmetric JWT signing keys | Approve | A || **Approved 2026-12-03** |
| **SB-02** | Supabase Auth; roles only in `users`; sign-up off; `user_sessions` dropped | Approve | B (blocks M1) || **Approved 2026-12-03** |
| **SB-03** | Supabase Storage private bucket behind `BlobStore`; masks stay inline | Approve | B (blocks WG-5 central storage) || **Approved 2026-12-03** |
| **SB-04** | Data API off, grants revoked, RLS with no policies, no bucket policies | Approve | B (with M0/M1) || **Approved 2026-12-03** |
| **SB-05** | Free plan for synthetic/pilot data only; confirm data rights and plan before research imagery | Approve | C (adviser on data rights) || **Deferred:** synthetic / authorized pilot data only; research uploads and paid plans need owner + adviser approval |
| **SB-06** | Human login on an offline lab host | Decide before Gate 2 | C || **Deferred:** resolve before the relevant Gate 2 integration |

---

## 9. Supabase Decisions (`010`)

| ID | Plain-English question | Options | Pros / cons | **Recommendation** and why | DB / Backend / FE-AI-Edge effect | Approver | Adviser? | Blocks | Latest gate | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| SB-01 | Where does the team's **shared** development database live? | (a) Hosted Supabase project; Docker PostgreSQL for tests. (b) Docker PostgreSQL on each laptop only (earlier plan). | (a) one shared dataset, nothing to install for FE; internet needed and Free-plan limits. (b) fully offline, but no shared data. | **(a)**, owner's direction; the blueprint permits any PostgreSQL centrally. | DB: unchanged schema. BE: pooler connection. FE: points at the shared API. Edge: none. | Owner | No | WG-1 environment | Gate 0 | Proposed |
| SB-02 | How do **people** log in? | (a) Supabase Auth, roles kept in our `users` table. (b) Local accounts in FastAPI (earlier plan). (c) Supabase Auth with roles in Supabase metadata. | (a) no password code, role safety kept; tokens can't be revoked before expiry (deactivation check covers it). (b) offline, but more code. (c) simplest, but the seniors' escalation path. | **(a)** | DB: `users.auth_user_id`, no `user_sessions`. BE: JWKS verifier. FE: `supabase-js` login. | Owner + BE (+ FE input) | No | M1, WG-4 | Gate 0 | Proposed |
| SB-03 | Where are images, model files and exports stored centrally? | (a) Private Supabase bucket behind `BlobStore`, content-addressed. (b) Local disk on the API host. | (a) shared and durable, no server disk; 1 GB / 50 MB Free limits; Storage not in DB backups. (b) simple, but tied to one machine. | **(a)**; local disk stays for edge and tests. | DB: `storage_backend` value. BE: `SupabaseBlobStore`. FE: unchanged (streams via API). | Owner + BE | No | WG-5 central storage | Gate 1 | Proposed |
| SB-04 | Can the browser talk to the database or bucket directly? | (a) No: Data API off, grants revoked, RLS with no policies. (b) Yes, with RLS policies (seniors' model). | (a) one enforcement point (FastAPI), blinding safe; no direct Supabase queries for FE. (b) faster FE prototyping, but two places to get security right. | **(a)** | DB: revoke + RLS in migrations. BE: none. FE: uses only the API. | Owner + BE + FE | No | M0/M1 | Gate 0 | Proposed |
| SB-05 | When must we leave the Free plan, and may research imagery go to a cloud host? | (a) Free for synthetic/pilot data; decide plan and data rights before real research data. (b) Pay now. (c) Never put research imagery in the cloud (local host for Gate 3A). | (a) no cost now; (b) cost without need; (c) safest for rights, but loses sharing. | **(a)** | Ties to OD-10 and the blueprint dataset-rights item. | Owner + data custodian | **Yes** (data rights) | Uploading research data | Before research data is stored | Open |
| SB-06 | How do people log in on a lab host with no internet (for example the Gate 2 Hybrid Bridge laptop)? | (a) Keep internet on the host for login. (b) A local token issuer only for offline stations. (c) Read-only results viewing without login, bound to localhost. | (a) no extra code, but needs connectivity; (b) works offline, adds a second login path; (c) easy, but weak control. | **Decide before Gate 2**; lean (a) if the lab has internet. | BE: optional second issuer. | Owner + BE + Edge | No | Gate 2 setup | Gate 2 | Open |
| SB-07 | Who may change the shared database schema, and how? | (a) Only Alembic, only from `main`, only the backend developer. (b) Anyone, including dashboard edits. | (a) no drift (fixes the seniors' main defect); slower ad-hoc changes. (b) fast, but drift. | **(a)** | BE: drift check in CI. | Owner + BE | No | First migration on Supabase | Gate 0 | Proposed |
| SB-08 | Which Supabase keys and token signing do we use? | (a) New publishable/secret keys + asymmetric JWT signing keys. (b) Legacy `anon`/`service_role` + shared JWT secret (seniors). | (a) current Supabase direction; keys rotatable; FastAPI never holds a signing secret. (b) deprecated by Supabase. | **(a)** | BE: JWKS verification. FE: publishable key. | Owner + BE | No | WG-1 config | Gate 0 | Proposed |

