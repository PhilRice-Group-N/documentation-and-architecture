# 003 — GV-A04 diagnostic closure

## Metadata

| Field | Value |
|---|---|
| Date | 2026-12-04 (Manila) |
| Source repository and branch | `PhilRice-Group-N/api-server`, `fix/3-secure-startup-diagnostics` → `main` |
| Issue and implementation PR | [Issue #3](https://github.com/PhilRice-Group-N/api-server/issues/3) (`BE-M1-02`), [PR #27](https://github.com/PhilRice-Group-N/api-server/pull/27) |
| Independently reviewed head | [`43fbed6776bf171e046ef975b518e811a98bb4fc`](https://github.com/PhilRice-Group-N/api-server/commit/43fbed6776bf171e046ef975b518e811a98bb4fc) |
| Backend merge commit | [`3de74420a5ddae6c9910209bc6118ec7e53f5534`](https://github.com/PhilRice-Group-N/api-server/commit/3de74420a5ddae6c9910209bc6118ec7e53f5534), 2026-12-03 16:08:47 UTC |
| Requirements | `BE-OBJ-01`, `DO-3.1`, `DO-4.1`, `GV-ARCH-03`, `GV-TEST-01`. [Approved backend blueprint at `4cc303d8baee68ce56d3505f91c78cf3b560929d`](https://github.com/PhilRice-Group-N/project-blueprint/blob/4cc303d8baee68ce56d3505f91c78cf3b560929d/docs/backend/index.md#L257) and [configuration proposal 016 §10](https://github.com/PhilRice-Group-N/documentation-and-architecture/blob/f588089c595004cca6b171b81f24f8ea6c51f6d8/api-server/plans/016-corrected-m1-implementation-readiness.md#10-configuration-and-secret-handling-includes-gv-a04) as referenced by issue #3 |
| Status | **Independently verified and merged** within the scope of `BE-M1-02`. [Final Codex technical review](https://github.com/PhilRice-Group-N/api-server/pull/27#pullrequestreview-6173435010). Documentation review and merge remain pending. |

## Summary of changes

[Audit 012](../plans/012-wg1-independent-audit.md) found raw input in structured Pydantic diagnostics. [Reviews 018](../plans/018-wg1-final-targeted-reverification.md) and [019](../plans/019-wg1-independently-verified-closures.md) verified the earlier correction for tested settings-validation paths. [Owner record 020](../plans/020-wg1-final-human-approval-record.md) retained the engine-parsing caveat, and [clarification 021](../plans/021-wg1-local-postgres-fallback-clarification.md) covered the separate local test fallback.

Malformed URLs with supported schemes could pass settings validation and reach SQLAlchemy or libpq, where exceptions could include credential-bearing fragments. The HTTP 422 handler returned raw Pydantic details, exposing invalid values and failing to serialize some custom-validator errors. PR #27 adds a shared URL-validation boundary and a structured 422 response that omits submitted input fields. The existing Alembic baseline `0000_baseline` and Supabase-managed schema filter were preserved.

## Technical findings and disposition

| Independent finding | Verified correction |
|---|---|
| [Unknown PostgreSQL option names](https://github.com/PhilRice-Group-N/api-server/pull/27#discussion_r4786869765) | The shared parser validates SQLAlchemy-translated connection parameters. Unknown names are rejected before a connection in both Alembic modes. Complete output omits the name, and the parser and engine error have no unsafe cause or context. |
| [Unknown JSON property names in 422 locations](https://github.com/PhilRice-Group-N/api-server/pull/27#discussion_r4786869830) | `extra_forbidden` reports the containing model path, preserving nested indexes and declared-field locations. Independent checks verified that the unknown name and invalid submitted values are absent from the complete response. |
| [Malformed values for recognized PostgreSQL options](https://github.com/PhilRice-Group-N/api-server/pull/27#discussion_r4787203048) | Shared preflight rejects malformed documented mode values, including those for `sslmode`, `gssencmode`, and `target_session_attrs` supplied through the URL or effective connection options. Online Alembic replaces remaining PostgreSQL connection-acquisition driver errors with a fixed, unchained diagnostic. |

GitHub records all three review threads as resolved. The backend merge has parents `a79432e7a680da297793b37fd967c46793bbfd98` and the reviewed head listed above. Its tree `6c66667a1bebe9fd2e9a8f0ce1a49ed270d6ab89` is identical to the reviewed head's tree, establishing that the merge introduced no additional implementation changes.

## Owner authorization and review

Independent **human peer approval was not obtained**. The project owner provided the following statement for this record (recorded verbatim):

> I confirm that I authorized the manual merge of backend PR #27 on December 4, 2026, Philippine time, based on the successful independent Codex technical review and passing CI.
>
> This was a one-time exception to human peer approval for PR #27 only.

GitHub records the merge at `2026-12-03T16:08:47Z` (`2026-12-04 00:08` Philippine time). No GitHub approval review exists for PR #27, and none is implied here.

**Reviewer attribution.** A separate Codex review agent performed the independent technical review. It had not written the PR #27 implementation. Its reviews were published through the repository owner's GitHub account (`jones21312321313213`), which also authored and merged PR #27. It was an independent AI technical review, not independent human peer approval.

GitHub records `jones21312321313213` as the manual merge actor. The exception applies only to backend PR #27. The permanent AI pipeline and peer-review policy remain in effect, including the review process for this documentation. [Backend merge timeline](https://github.com/PhilRice-Group-N/api-server/pull/27) · [Independent technical verdict](https://github.com/PhilRice-Group-N/api-server/pull/27#pullrequestreview-6173435010)

## Testing results

**Evidence class:** Software Fixtures. The independent run used synthetic inputs and disposable local resources. The pinned implementation uses Python 3.12, SQLAlchemy 2.0.58 and psycopg 3.3.9.

| Evidence | Verified result |
|---|---|
| [Final independent Codex review](https://github.com/PhilRice-Group-N/api-server/pull/27#pullrequestreview-6173435010) | Ruff lint and formatting passed. The full suite passed **167 tests**, with 10 Starlette deprecation warnings, on SQLite and disposable PostgreSQL **16.15**. The independent probes covered URL precedence, valid multi-host failover, guarded preflight, and native libpq acquisition failure. |
| [Pre-merge PR CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/47143754749) | Ruff passed and **167 tests passed**, with 10 warnings, on SQLite and PostgreSQL **17.12**. Docker verified UID **999** and PyTorch absence. The checked-out PR merge tree at `af112e3512c5d977762e21f29591b89391f81e42` matches the reviewed head. |
| [Post-merge main CI](https://github.com/PhilRice-Group-N/api-server/actions/runs/47147096070) | Both jobs checked out the actual merge `3de74420a5ddae6c9910209bc6118ec7e53f5534`. [Lint and test](https://github.com/PhilRice-Group-N/api-server/actions/runs/47147096070/job/144398002670) verified Ruff and **167 passing tests**, with 10 warnings, on SQLite and PostgreSQL **17.12**. [Docker](https://github.com/PhilRice-Group-N/api-server/actions/runs/47147096070/job/144398002167) measured UID **999** and confirmed PyTorch absence. |

## Integration impact

The HTTP 422 envelope and request-ID correlation are preserved. Each validation item has `type`, `loc`, and `msg` and omits `input`, `ctx`, and `url`. A top-level `extra_forbidden` item has `loc: ["body"]`. Custom-validator `ValueError` details now serialize as HTTP 422. The issue #2 workstream received the merged evidence for GV-D06 and can verify its dependency. Its M1 design and fixture stay provisional. [GV-D06 coordination](https://github.com/PhilRice-Group-N/documentation-and-architecture/pull/7#issuecomment-7384505609) · [Merged regression](https://github.com/PhilRice-Group-N/api-server/blob/3de74420a5ddae6c9910209bc6118ec7e53f5534/tests/test_diagnostic_redaction.py#L523)

## Known limitations

- Offline Alembic SQL generation can still accept settings libpq validates only when connecting, including some authentication settings and TLS combinations. The independent reviewer accepted this within issue #3's scope because the online acquisition boundary safely handles the relevant native driver errors and valid configurations remain compatible.
- The redaction guarantee applies to the verified diagnostic paths. Raw Pydantic `ValidationError.errors()` with inputs enabled retains input in memory. Client-supplied dictionary keys can still appear in some 422 locations, and UUID parsing can identify one invalid character and its offset.
- Custom validators must use static or schema-derived messages and avoid interpolating submitted values. Credential policy TP-5 remains a separate owner decision.

## Remaining work

- Independently review and merge this documentation record, then close [issue #3](https://github.com/PhilRice-Group-N/api-server/issues/3). It remains open pending that merge.
- Issue #2 owns its dependency disposition and remaining M1 decisions. Gate 0, Gate 1, M1 authorization, and hosted Supabase retain their existing status under the [approval index](../APPROVALS.md).

## Related architecture documents

- [Configuration, Environments and Secrets](../architecture/configuration-and-environments.md)
- [API error handling](../architecture/api-design.md#11-error-handling)
