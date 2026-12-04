# M1 identity review corrections

> **Proposed.** Technical review corrections are ready for independent
> verification once this proposal and its evidence are published. Owner,
> frontend and QA approvals remain outstanding. M1 implementation,
> hosted access, Gate 0 and Gate 1 retain their existing approval status.

The starting point is [technical review 6172957755](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#pullrequestreview-6172957755)
of documentation head `95cc06170b68ff800b1a42920f3d678fc6902c11`, base
`4b89e0840cc814f2bf482467bf075bf16ecadbd6`. Requirements remain pinned
to `project-blueprint@4cc303d8baee68ce56d3505f91c78cf3b560929d`.
The relevant implementation baseline is
`api-server@a79432e7a680da297793b37fd967c46793bbfd98`. Plan 016 stays
historical at its original bytes. [Plan 022](022-m1-identity-design-reconciliation.md)
is the corrected proposal.

| Original finding | Severity | Corrected proposal and affected files | Acceptance evidence still required | Owner decision | Status |
|---|---|---|---|---|---|
| [GV-D01](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098641) | Blocking | 022 §6 and database migration/security/Supabase specs use a pre-provisioned retained role, with per-database grants and operator-only cluster checks | Two databases setting up concurrently, independent cleanup, effective login and missing/mismatched role | D3, TP-4 | Corrected proposal |
| [GV-D02](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098664) | Major | 022 R-01/§6.4 and migration/dictionary separate PostgreSQL schema discovery from SQLite comparison and exclude version metadata | No-diff upgrade/downgrade, injected owned drift and unrelated schema control | D1, D3 | Corrected proposal |
| [GV-D03](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098682) | Blocking | 022 §9, auth spec and shared UoW define one guard for API/CLI, versions and bounded verification | Two-engine API/CLI interleavings, provider freshness and rollback | D1, D8 | Corrected proposal |
| [GV-D04](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098704) | Blocking for P | 022 §§7–8, dictionary/ERD and P fixtures define lease fence, one-way creation permission, terminal outcomes and current-user completed replay | Stale completion, crash before send, response loss, late marker and terminal replay. Fixtures provide static examples | D4–D6, TP-3 | Corrected proposal conditional on P |
| [GV-D05](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098733) | Major | 022 §8.2, auth/API notes and L fixtures define provider recheck, savepoint/reread and conditional current-row match | Same and different actor collisions, edited/inactive row and outage retries. Static witnesses in manifest | D4–D6 | Corrected proposal |
| [GV-D06](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098752) | Blocking for freeze | 022 §11, notes and fixture use containing body location from #27 at b5950dc. Validator scans full response for synthetic keys/values | Independent backend re-review and merge, then M1 nested and primitive redaction regressions | D6 | Corrected proposal; backend dependency open |
| [GV-D07](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098776) | Major | 022 §11, API design and fixtures use fixed malformed JSON, otherwise role gate before schema/lookup | Integrated missing/invalid/wrong-role and admin matrix against pinned FastAPI | D6 | Corrected proposal |
| [GV-D08](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098799) | Major for P | 022 §8.3 and notes distinguish creation, mailbox proof, pending confirmation and linked 201. No follow-up marker write | Fake flow locally, followed by separately authorized provider proof of atomic marker and existing-account onboarding | D4–D6 | Corrected proposal conditional on provider evidence |
| [GV-D09](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098817) | Major | 022 §14 and [interface 024](024-m1-identity-implementation-interface.md) capture records, UoW, locking, ports, owners, fakes and sequencing | Joint stub review, #3 overlap reconciliation, #7 integration | D1–D9 as applicable by issue | Corrected proposal |
| [GV-D10](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098841) | Minor | 022 §7.3 and dictionary retain immutable email/display name and derived replay data under M1. Future schema/maintenance waits for OD-10 | Separate retention, exception and replay-expiry decision; no M1 purge | D4, later OD-10 | Corrected proposal |
| [GV-D11](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#discussion_r4787098864) | Major | 022 §10, auth spec and JWT fixtures distinguish failed versus successful cooldown, stale boundary and fixed diagnostics | Controlled clocks, key-set rotation and outage, omission of unverified kid | TP-1/2, D6 | Corrected proposal |

[Tracked validation](../../tools/m1-identity/README.md) covers the proposed
fixture set, hashes, links, diagrams and schema summaries. It does not
establish runtime behavior. The blueprint, application branches and
previous approval records remain authoritative within their existing scopes.

Targeted re-review [6173432869](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#pullrequestreview-6173432869)
resolved GV-D01–D05 and GV-D07–D11. GV-D06 verification against the merged
backend, new finding GV-D12 and minor findings N-01–N-05 are recorded in
[025](025-m1-identity-finalization-record.md).
