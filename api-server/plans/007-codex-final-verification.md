# 007 — Codex Final Targeted Verification of Revision 3

> **Status: PENDING — INDEPENDENT VERIFICATION NOT YET PERFORMED.**
> This file holds the place for Codex's final targeted verification of planning revision `8a012f2`. **Codex has not reviewed revision 3 yet.** Nothing here is a review result. The last independent verdict on record is still the one in [`005`](005-codex-viability-review.md) (addendum, on revision 2): **VIABLE WITH REQUIRED REVISIONS**.

## Metadata

| Field | Value |
|---|---|
| **Date** | 2026-12-03 |
| **Prepared by** | Claude (Planner), as a handoff record only |
| **Revision to verify** | `8a012f2f9f91811759b14c21c0f5eff643b12c7b` (revision 3 of 001–004, 006 §8) |
| **Comparison base** | `fc77448` (005 addendum: re-verification of revision 2) |
| **Blueprint baseline** | `project-blueprint` `4cc303d8baee68ce56d3505f91c78cf3b560929d` |
| **Review worktree** | Orca worktree `codex-final-verify-8a012f2` (branch `review/codex-final-verify-8a012f2`, at `8a012f2`) |

## 1. Why the Verification Is Pending

The human owner authorized one more focused Codex verification and asked for a **sandboxed, least-privilege** session. On the reviewing workstation, no such session could be started:

| Route | Result |
|---|---|
| Orca `agent launch --agent codex` | Orca appends its configured default `--dangerously-bypass-approvals-and-sandbox` (a global setting). There is no session-level override in `orca agent launch`. Changing global Orca settings was not authorized. |
| Codex native sandbox (`codex exec -s read-only` / `workspace-write`) | Fails before running any command. The host sets `kernel.apparmor_restrict_unprivileged_userns = 1`, so bubblewrap cannot create the user namespace Codex's Linux sandbox needs (`bwrap: setting up uid map: Permission denied`). |
| Codex legacy Landlock backend (`features.use_legacy_landlock`, listed by `codex features list`) | Also refused: "filesystem-restricted execution requires bubblewrap". |
| Per-command approval mode | Not offered: the installed CLI lists only `on-request` and `never` for `--ask-for-approval`. |
| Container isolation | Started, then stopped at the owner's direction as unnecessarily complex. All artifacts it created were removed; no credential copy had been made. |

Following the owner's instruction, the review is recorded as **pending**. The exact prompt and launch instructions are below so that the owner can run it. Codex's output will then be recorded here **verbatim, with attribution**, and committed in a separate commit.

**Orchestration exception for this task only:** Orca is unable to start a sandboxed Codex session on this host, so this one review runs through the Codex CLI directly. The permanent workflow is unchanged:
- Claude plans;
- AGY implements;
- Codex reviews;
- Orca orchestrates;
- humans approve.

## 2. How to Run the Verification

The prompt asks for a **read-only** review: Codex inspects files and returns its report as its final message, writing nothing.

1. **Allow Codex's sandbox to start.** This is a host security setting, so the decision is the owner's. Either temporarily allow unprivileged user namespaces (`sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0`, revert with `=1` afterwards), or install an AppArmor profile that permits `bwrap`. Without this step, `-s read-only` cannot run.
2. **Run Codex read-only in the review worktree.** If you want it Orca-visible, use an Orca terminal opened on that worktree:

   ```bash
   cd <orca workspaces>/documentation-and-architecture/codex-final-verify-8a012f2
   codex exec -s read-only -o <output file>.md - < <prompt file>.md
   ```

   `-s read-only`, `-o/--output-last-message` and reading the prompt from stdin (`-`) are all options listed by the installed `codex exec --help` (codex-cli 0.173.0).
3. Hand the output file to Claude, which records it below unchanged, plus a short reconciliation note in 006.

## 3. Review Prompt (verbatim; local paths replaced by placeholders)

````markdown
You are the INDEPENDENT REVIEWER (Codex) for GrainVision, performing the FINAL TARGETED VERIFICATION of planning revision 3. This is NOT a new comprehensive audit. Do NOT implement anything, create a database, run DDL or migrations, or redesign the project.

## Environment
You run with the read-only sandbox. You cannot write files. Do NOT try to create or commit anything. Return the complete verification report as your final message, in Markdown. The Planner records it verbatim, with attribution, as api-server/plans/007-codex-final-verification.md.

First run `git rev-parse HEAD` in the working directory. It must be 8a012f2f9f91811759b14c21c0f5eff643b12c7b; if not, stop and report.

## Scope boundary (use these as the limit of the review)
- Your earlier review: api-server/plans/005-codex-viability-review.md. Main body: 22 findings CX-01..CX-22 on d00cd60. Addendum: re-verification of 8ca7b63, with 9 CLOSED, 13 PARTIALLY CLOSED, and new findings CX-R01..CX-R09.
- Planner's resolution: api-server/plans/006-planning-reconciliation.md §8 (revision 3).
- What revision 3 changed: `git diff fc77448 8a012f2 -- api-server/plans/` (plans 002, 003, 004, 006, README).
- Baseline (read-only): the project-blueprint checkout listed under "Locations" below, at 4cc303d8baee68ce56d3505f91c78cf3b560929d. Use `git -C <blueprint> show 4cc303d:<path>`. Key pages: docs/reference/contracts.md, docs/backend/index.md, docs/qa/index.md, docs/project/gates.md, docs/project/decisions.md.
- Do not repeat the original 22-finding review. Do not reopen findings marked CLOSED in the addendum unless revision 3 introduced a regression affecting them.

## Verify
1. CX-R01..CX-R09: is each correctly addressed by the revision-3 text? Give concise evidence (document and section, and what the text now says).
2. The 13 findings PARTIALLY CLOSED in the addendum (CX-05, 06, 07, 08, 09, 10, 11, 12, 14, 15, 16, 21, 22). For each, decide whether it is adequately resolved, legitimately deferred to a later gate, or explicitly dependent on a human/adviser decision.
3. Whether revision 3 introduces any material regression. Check especially:
   - the rounded SQLite `db_now_ms()` and the strict live/expired boundary;
   - the fenced-failure control flow and uncertain-commit handling;
   - the run_seals trigger and grant inventory;
   - `parent_instance_run_id` and the redefinition of `detected_count` against the run summary equations;
   - per-device sync serialization and the canonical digest;
   - the evaluator asset route and authorization-before-501;
   - `capture_sessions` creator provenance and its CHECKs;
   - the per-table transition table and SQLite REPLACE handling;
   - backup/purge locking and offline GC;
   - `reference_snapshot_sha256` NOT NULL;
   - the adjudication_inputs requirement.
4. Whether any remaining technical issue prevents Gate 0 approval of the database and backend plans (as opposed to decisions humans must still make).
5. Whether unresolved matters are correctly classified as design defects, approval decisions, or later-stage requirements.

Do NOT mark anything closed solely because the Planner's documents say so. Check the actual text.

## Status vocabulary (use exactly these)
CLOSED · PARTIALLY CLOSED · OPEN · AWAITING HUMAN DECISION · DEFERRED TO LATER GATE

## Output (your final message only)
Return a Markdown report containing:
- Header line: "Status: INDEPENDENT FINAL TARGETED VERIFICATION — PLANNING ONLY (not implementation evidence)".
- Revision verified (8a012f2…), comparison base (fc77448), blueprint revision, sources inspected, commands run, and checks not performed with the reason.
- Table 1: CX-R01..CX-R09 — status, evidence (document + section), residual issue if any.
- Table 2: the 13 previously partial findings — status, evidence, classification (design defect / approval decision / later-stage requirement), and the owner decision ID where applicable (e.g. OD-04, OD-05, OD-16, OD-17, OD-18, OD-03, OD-10).
- New findings, if any, as CX-F01.. with severity (BLOCKER | MAJOR | MINOR | SUGGESTION), section, concern, evidence, required correction and verification approach. Report only material issues; do not pad.
- A "Gate 0 readiness" paragraph that separates:
  - remaining design defects;
  - human/adviser approval decisions;
  - later-gate requirements.
- Exactly one final planning verdict, chosen from:
  - "VIABLE — READY FOR HUMAN APPROVAL";
  - "VIABLE — READY FOR HUMAN APPROVAL, SUBJECT TO LISTED DECISIONS";
  - "VIABLE WITH REQUIRED REVISIONS";
  - "NOT YET VIABLE — MATERIAL DESIGN ISSUES".
- Counts per status and per severity.
- A closing note that a planning verdict is not evidence that implementation, experiments or hardware tests succeeded.

If you find a BLOCKER, report it clearly and stop. Do not begin an extended audit.

## Rules
The repository is PUBLIC:
- Do not write local machine paths: none starting with /home, /src, /mnt or ~. Refer to sources as repository/file/section.
- Do not write secrets, emails or copied private research text.

Do not run network commands. Your final message is the report itself, with no extra preamble.

## Locations (read-only)
- Review worktree (working directory): this directory, at 8a012f2
- project-blueprint checkout: <project-blueprint checkout> (read it with `git show 4cc303d:<path>`)
- Predecessor fork copies, if needed: <predecessor docs-and-architecture copy> and <predecessor api-server copy> (read them with `git show HEAD:<path>`)
- Research PDFs, if needed: <research folder>/Research_Design_tobe_Finalized.pdf and <research folder>/Form_PhilRice-Concept-Proposal.pdf (run `pdftotext -layout <file> -` and cite section numbers only)
````

## 4. Verification Result

*Pending. To be filled verbatim from Codex's output, with the command used, the date and the revision checked.*
