# Entity Relationship Diagrams

> **Status: PROPOSED — not approved for implementation unless listed as authorized in the README status table. Nothing described here is implemented.**
> **M1 identity: PROPOSED** — see [`022`](../plans/022-m1-identity-design-reconciliation.md) (reconciles [`016`](../plans/016-corrected-m1-implementation-readiness.md)); owner decisions recorded in [`026`](../plans/026-m1-owner-decision-record.md) (Package L); not implementation-authorized.
> Consolidated specification. Section numbers inside copied sections are kept from the source plan, so a reference such as "§8.2" or "Section 10.3" points to that plan section (and usually to the same heading below). Sources: [`plans/002`](../plans/002-database-schema-plan.md) (revision 3, `8a012f2`) §13, with `user_sessions` removed per [`plans/010`](../plans/010-supabase-integration-plan.md) (`ee34107`; SB-01–04, 07, 08 approved 2026-12-03); M1 identity ERD added per [`plans/022`](../plans/022-m1-identity-design-reconciliation.md#74-erd-m1). Where this file and a plan disagree, this file reflects the latest proposal; if you find a conflict, stop and report it (see [`README.md`](README.md)).

Three diagrams: a small one for the Gate 1 software MVP, the complete proposed logical schema, and the M1 identity slice (`022` §7.4). Diagram ends are logical; [`data-dictionary.md`](data-dictionary.md) is authoritative for nullability. None of these tables is implemented.

## 13. Entity Relationship Diagrams

### 13.1 Software MVP (Gate 1) — beginner-friendly

```mermaid
erDiagram
    CULTIVARS |o--o{ SAMPLES : "classifies"
    SAMPLES ||--o{ CAPTURE_SESSIONS : "is captured in"
    DEVICES |o--o{ CAPTURE_SESSIONS : "captures"
    CAPTURE_SESSIONS ||--o{ IMAGE_PAIRS : "contains"
    ASSETS ||--o{ IMAGE_PAIRS : "stores RGB and NIR originals"
    IMAGE_PAIRS ||--o{ JOB_QUEUE : "is queued for analysis"
    MODEL_ARTIFACTS ||--o{ JOB_QUEUE : "is requested by"
    JOB_QUEUE |o--o| ANALYSIS_RUNS : "publishes at most one"
    IMAGE_PAIRS ||--o{ ANALYSIS_RUNS : "is analysed by"
    ANALYSIS_RUNS ||--o{ PREDICTED_INSTANCES : "contains masks"
    ANALYSIS_RUNS ||--o{ KERNEL_MEASUREMENTS : "contains"
    ANALYSIS_RUNS ||--|| RUN_SEALS : "is sealed by"
    PREDICTED_INSTANCES ||--o{ KERNEL_MEASUREMENTS : "is measured as"

    SAMPLES {
        uuid id PK
        text sample_code UK
        uuid cultivar_id FK
    }
    IMAGE_PAIRS {
        uuid id PK
        uuid session_id FK
        char rgb_sha256 FK
        char nir_sha256 FK
        text qc_status
    }
    ANALYSIS_RUNS {
        uuid id PK
        uuid job_id FK
        uuid image_pair_id FK
        uuid model_artifact_id FK
        text quantification_paradigm
        float count_chalky_pct
        float mean_r_chalk
    }
    KERNEL_MEASUREMENTS {
        uuid id PK
        uuid run_id FK
        uuid instance_id FK
        text measurement_validity
        bigint grain_pixels
        bigint chalky_pixels
        float r_chalk
        bool is_chalky_at_050
    }
```

**How to read it.** A *sample* (bag of rice) is photographed in one or more *sessions*; each session holds *image pairs*, whose two original files are *assets* identified by SHA-256. To analyse a pair, the API creates a *job* naming a *model artifact*; the worker publishes at most one *analysis run* per job. A run contains *predicted instances* (kernel and chalk masks; possibly none, if nothing was detected) and one *kernel measurement* per kernel; its *seal* freezes the manifest and exports. A session may exist before its first upload, and imported edge runs have no job, so those ends are optional. Users, device credentials, calibration, attempts, sync and audit tables are omitted here for clarity. *(Diagram ends are logical; Section 7 is authoritative for nullability.)* `[CX-16]`

### 13.2 Complete proposed logical schema

```mermaid
erDiagram
    USERS ||--o| EVALUATORS : "may be"
    DEVICES ||--o{ DEVICE_CREDENTIALS : "authenticates with"
    DEVICES |o--o{ CALIBRATION_PROFILES : "is calibrated by"
    CULTIVARS |o--o{ SAMPLES : "classifies"
    SAMPLES ||--o{ CAPTURE_SESSIONS : "spans"
    DEVICES |o--o{ CAPTURE_SESSIONS : "acquires"
    CAPTURE_SESSIONS ||--o{ IMAGE_PAIRS : "records"
    ASSETS ||--o{ IMAGE_PAIRS : "original bytes"
    ASSETS ||--o{ MODEL_ARTIFACTS : "weights"
    IMAGE_PAIRS ||--o{ JOB_QUEUE : "enqueued"
    MODEL_ARTIFACTS ||--o{ JOB_QUEUE : "requested"
    JOB_QUEUE ||--o{ JOB_ATTEMPTS : "attempted"
    JOB_QUEUE |o--o| ANALYSIS_RUNS : "publishes once"
    IMAGE_PAIRS ||--o{ ANALYSIS_RUNS : "analysed by"
    MODEL_ARTIFACTS ||--o{ ANALYSIS_RUNS : "executed with"
    CALIBRATION_PROFILES o|--o{ ANALYSIS_RUNS : "scales"
    ANALYSIS_RUNS o|--o{ ANALYSIS_RUNS : "P2 reuses parent masks"
    ANALYSIS_RUNS ||--o{ PREDICTED_INSTANCES : "outputs"
    ANALYSIS_RUNS ||--|| RUN_SEALS : "sealed by"
    PREDICTED_INSTANCES o|--o{ PREDICTED_INSTANCES : "parent of chalk child"
    PREDICTED_INSTANCES ||--o{ KERNEL_MEASUREMENTS : "measured"
    ANALYSIS_RUNS ||--o{ KERNEL_MEASUREMENTS : "contains"
    DEVICES ||--o{ SYNC_INBOX : "uploads"
    IMAGE_PAIRS |o--o| SYNC_INBOX : "receipt for"
    SYNC_INBOX o|--o| ANALYSIS_RUNS : "delivered edge run"
    DEVICES ||--o{ SYNC_CONFLICTS : "conflicts"
    IMAGE_PAIRS ||--o{ REFERENCE_KERNELS : "reference footprints"
    EVALUATORS ||--o{ EVALUATOR_ASSIGNMENTS : "assigned"
    IMAGE_PAIRS ||--o{ EVALUATOR_ASSIGNMENTS : "assigned for"
    EVALUATOR_ASSIGNMENTS ||--o{ EVALUATOR_SUBMISSIONS : "yields"
    REFERENCE_KERNELS ||--o{ EVALUATOR_SUBMISSIONS : "judged"
    REFERENCE_KERNELS ||--o{ ADJUDICATIONS : "adjudicated"
    ADJUDICATIONS ||--|{ ADJUDICATION_INPUTS : "resolves"
    EVALUATOR_SUBMISSIONS ||--o{ ADJUDICATION_INPUTS : "input to"
    ANALYSIS_RUNS ||--o{ INSTANCE_REFERENCE_MATCHES : "evaluated"
    PREDICTED_INSTANCES o|--o{ INSTANCE_REFERENCE_MATCHES : "matched pred"
    REFERENCE_KERNELS o|--o{ INSTANCE_REFERENCE_MATCHES : "matched ref"
    ASSETS ||--o{ DATASET_VERSIONS : "manifest"
    DATASET_VERSIONS ||--o{ EVALUATION_REPORTS : "evaluated on"
    EVALUATION_REPORTS ||--|{ EVALUATION_METRICS : "reports"
    MODEL_ARTIFACTS o|--o{ EVALUATION_METRICS : "measured model"
```

Not drawn: `audit_events` (no foreign keys by design; it references entities by type and id), and asset links other than originals, weights and manifests. `[CX-16]`

### 13.3 Relationship summary (text)

| Relationship | Cardinality | Meaning and deletion behaviour |
|---|---|---|
| Cultivar → samples | 1 to many (optional) | Pilot samples may have no cultivar. Restrict. |
| Sample → capture sessions | 1 to many | A physical lot can be photographed many times. Restrict. |
| Device → capture sessions | 1 to many (optional) | Replay sessions may have no device. Restrict. |
| Session → image pairs | 1 to 0..many | A session exists before its first upload. Restrict. `[CX-16]` |
| Asset → image pairs | 1 to many | The same bytes could in principle be referenced twice; originals are never deleted. |
| Image pair → jobs, runs | 1 to many | Many models, configurations and paradigms may analyse one pair. |
| Job → run | 0..1 to 0..1 | Exactly one published run per successful job; failed jobs publish nothing; imported edge runs have no job. |
| Run → seal | 1 to 1 | The seal is written last in the publication transaction (PCH-13). |
| Pair → sync receipt | 1 to 0..1 | The receipt points to the pair (PCH-16). |
| Run → run (P2 source) | optional self-reference | A Paradigm 2 run may reuse the parent masks of a Stage-1 run (OD-04). |
| Run → instances → measurements | 1 to many; instance 1 to 0..1 per paradigm | Kernel IDs are **run-scoped**; independent runs never share kernel IDs. |
| Instance → child instances | self-reference | Assigned `chalky_region` children point to their parent kernel. |
| Image pair → reference kernels | 1 to many | Reference kernels are the run-independent anchor. **Cross-run correspondence** is expressed only through `instance_reference_matches` (each run matched to the same reference kernels), never by assuming equal kernel indices. |
| Evaluator → assignments → submissions | 1 to many | Submissions are immutable; adjudications are versioned. |
| Device → sync inbox / conflicts | 1 to many | Receipts and quarantine. |
| Dataset version → reports → metrics | 1 to many | Benchmarks for `/v1/benchmarks`. |

### M1 identity (proposed, `022` §7.4)

Proposed M1 slice ([`022` §7.4](../plans/022-m1-identity-design-reconciliation.md#74-erd-m1); not approved, not implementation-authorized). M2–M6 diagrams above are unchanged.

```mermaid
erDiagram
    USERS ||--o{ USERS : "created_by_user_id (admin-created rows)"
    USERS ||--o{ USERS : "deactivated_by_user_id"
    USERS ||--o{ ACCOUNT_PROVISIONING : "requested_by_user_id (Package P only)"
    USERS |o--o| ACCOUNT_PROVISIONING : "user_id set at completion (Package P only)"
    USERS {
        uuid id PK
        uuid auth_user_id UK "Supabase sub, immutable"
        text display_name
        text role "admin|researcher|operator|evaluator"
        bool is_active
        text creation_source "bootstrap|admin|recovery"
        smallint bootstrap_slot UK "1 or null"
        uuid created_by_user_id FK
        timestamptz created_at
        timestamptz updated_at
        timestamptz deactivated_at
        uuid deactivated_by_user_id FK
        int version
    }
    AUDIT_EVENTS {
        uuid id PK
        timestamptz occurred_at
        text actor_type "user|device|system"
        uuid actor_id "no FK (polymorphic)"
        text action
        text entity_type
        text entity_id
        text outcome "success|denied|error"
        text request_id "server-generated"
        json detail_json
    }
    ACCOUNT_PROVISIONING {
        uuid id PK "operation_id"
        uuid requested_by_user_id FK
        uuid idempotency_key
        text request_sha256
        text email_normalized
        text display_name
        text requested_role
        text state
        uuid auth_user_id
        uuid user_id FK
        int attempt_count
        text last_error_class
        timestamptz created_at
        timestamptz updated_at
        timestamptz completed_at
        int version
        timestamptz lease_expires_at
        boolean create_dispatched
    }
```

**Text equivalent.** `users` references itself twice (creator, deactivator). `audit_events` has no foreign keys: it names its actor and entity by type and ID. `account_provisioning` exists only in Package P (if M1-D4 is approved); it references the requesting admin and, the linked user or the conflicting existing user.
