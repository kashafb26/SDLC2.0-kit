---
name: backlog-generator
description: Turn a BRD, SDD and estimate into an INVEST backlog — user stories with typed child tasks (Frontend, Backend, Database, E2E/Playwright, Infra, Spike) and enablers, each with 2–4 testable acceptance criteria and sized at half a day or less — plus a wave plan showing dependencies, sequence, parallel work, critical path and wave exit criteria. Optionally creates GitHub Issues after preview and confirmation. Crisp by default: each fact once, no padding, detail level brief, standard (default) or full. Run only when explicitly invoked with /backlog-generator.
disable-model-invocation: true
argument-hint: "[BRD/SDD/EST ref (e.g. 42) or paths | 'github' to also create GitHub Issues] [detail: brief | standard | full]"
---

# Backlog Generator

Turn agreed requirements, design and estimate into work a developer can pick up: small, independent, testable issues, plus a **wave plan** showing what can run in parallel and what must wait.

## Phase hand-off (SDLC 2.0 — 03 Development)

- **Consumes:**
  - the BRD (`docs/requirements/brd/`): `US-`, `AC-`, `FR-`, `RULE-` and `TR-` IDs and MoSCoW priorities;
  - the SDD (`docs/design/`): `COMP-`, `API-` and `FLOW-` IDs, the data model and the deployment section;
  - the estimate (`docs/estimation/`): `WI-` work items, points, confidence and risks;
  - the coding standards (`docs/standards/CODING-STANDARDS.md`), for the Definition of Ready and Done.
- **Produces:** `docs/backlog/BACKLOG-<ref>-<slug>.md`, with stable IDs:
  - `STORY-NN`: user stories;
  - `TASK-NN.M`: typed tasks, children of `STORY-NN`;
  - `ENB-NN`: enablers;
  - `W1`, `W2`, …: waves.

  With the user's confirmation it can also create GitHub Issues.
- **Next:** each task is picked up, gets a spec (spec step) before any code, and is implemented and then reviewed against its ACs and the coding standards. Branches, commits and PRs cite the task ID.
- **IDs are permanent once the backlog is approved.** Re-planning appends IDs and marks dropped ones `Withdrawn`.

## Issue model

- **Story (`STORY-NN`):** the vertical, user-valuable slice, e.g. "Visitor gets a confirmation after sending a message". It has 2–4 acceptance criteria, which reuse the BRD's `AC-` IDs where they exist. A story isn't worked on directly; it's done when all its tasks are done and its ACs pass.
- **Task (`TASK-NN.M`):** one layer of a story, typed `FE`, `BE`, `DB`, `E2E`, `INFRA` or `SPIKE`. Each task is half a day or less, with 2–4 acceptance criteria. Use the template for its type in `references/issue-templates.md`.
- **Enabler (`ENB-NN`):** technical groundwork with no direct user outcome, such as project setup, CI or a shared component. Each one states which stories it enables and why it's needed. Keep enablers few, and challenge each one.

## INVEST: every issue must be

| | Rule | How to check it |
|---|---|---|
| **I**ndependent | One functional slice. Never several features combined. | Can it be built, reviewed and merged on its own? Its dependencies are explicit and few. |
| **N**egotiable | Describes **what**, not **how**. | Its ACs describe behaviour or outcome. Implementation choices go in the spec, not the issue; referencing design IDs (`API-03`) is fine. |
| **V**aluable | Delivers a demonstrable outcome. | A story shows a user-visible outcome. A task's outcome can be demonstrated within its story (e.g. "API returns 409 for a taken slot"). An enabler names the stories it unblocks. |
| **E**stimable | A developer can size it in minutes. | The scope is clear and its unknowns are resolved. Otherwise, add a `SPIKE` first. |
| **S**mall | Completable in one focused session, half a day at most. | If it's bigger, split it by behaviour, rule, state transition, data variation or happy path vs error path. Never split by "part 1 / part 2". |
| **T**estable | 2–4 specific, verifiable acceptance criteria. | Given/When/Then, each observable and pass/fail. No "works well" or "is fast" without a number. |

## Ground rule: don't assume, ask

1. **Ask before assuming** anything that changes the backlog's shape: team size and roles (which affects how many waves can run in parallel), whether the backlog should be created in GitHub, the release target, and unresolved design questions.
2. **Record every assumption** in **Assumptions** (`A-xx`).
3. **Use Open Questions** (`Q-xx`). A task blocked by an open question is marked `Blocked (Q-xx)` or preceded by a `SPIKE`.

## Do not do this

- **Don't add scope.** Every story and task traces to a BRD requirement, SDD element or estimate work item. Nothing comes from your own ideas. Anything the BRD or SDD lists as out of scope or `Won't` gets no issue.
- **Don't drop scope.** Every `Must` and `Should` FR, every BRD `AC-`, every SDD `COMP-` and `API-`, and every estimate `WI-` maps to at least one issue in the coverage matrix. A gap is either fixed or listed as an open question.
- **Don't write horizontal or combined issues.** "Build the whole backend" or "All UI for the feature" is the opposite of a slice.
- **Don't put the "how" in the issue.** No code, library choices or step-by-step implementation. Those belong in the spec, which is written when the task is picked up.
- **Don't re-estimate silently.** If the half-day tasks under a `WI-` add up to clearly more or less than its estimate, flag the difference. Don't change the estimate.
- **Don't create GitHub Issues without an explicit go-ahead** given after the user has seen the preview. It's outward-facing and hard to undo in bulk.
- **Don't rename domain terms.** Use the BRD and SDD names in titles and ACs (`Booking`, not `Reservation`).
- **Don't restate upstream documents.** A story cites the BRD requirement, rule and SDD element IDs it implements instead of copying their text; its acceptance criteria add only the checks the cited ones don't already give.

## Workflow

### 1. Read the inputs in full

Read the BRD, SDD and estimate, and the coding standards and Discovery Brief if they exist. If you're given a ref, look in the standard folders.

- **Missing pieces:**
  - **No estimate:** proceed, but there's no `WI-` coverage or points cross-check. Note it as an assumption.
  - **No SDD:** strongly recommend `/design-doc-generator` first, because tasks can't be typed by layer without a design. Ask whether to proceed.
  - **No BRD:** use the SDD's `REQ-` baseline.
- **Drafts:** if the inputs aren't approved, or have `Proposed` ADRs or open questions, tell the user and ask whether to proceed. Tasks that depend on an unresolved decision get a `SPIKE` or `Blocked` status.
- **If you can't access an input, ask for it.**

### 2. Slice into stories

From the BRD user stories and acceptance criteria, and the SDD flows, define stories as thin vertical slices. Start with the walking skeleton (the simplest end-to-end path), then add each rule, state transition, error path and variation as its own story where it's independently valuable. Keep the BRD's `US-` and `AC-` IDs.

### 3. Break stories into typed tasks

For each story, define the `DB`, `BE`, `FE`, `E2E` and `INFRA` tasks it needs, using the SDD's components, interfaces and data model. Each task:
- uses its type's template;
- has 2–4 Given/When/Then acceptance criteria;
- is sized `≤ ½ day`;
- traces to `COMP`, `API`, `FLOW`, `FR`, `AC`, `RULE`/`TR` and `WI` IDs.

Add `SPIKE` tasks (time-boxed, with a defined output) for low-confidence estimate items and `Proposed` ADRs. Add `ENB-` items only for genuine shared groundwork.

Run the **INVEST check** on every issue and fix the failures by splitting or rewording. Record the result in each issue (`INVEST: ✓`, or the reason for an exception).

### 4. Build the dependency graph and waves

- **Dependencies:** list each issue's real blockers. Common patterns:
  - DB schema → BE that uses it
  - API contract → FE and BE in parallel (agree the contract first, and the FE works against a mock)
  - FE + BE → E2E
  - INFRA/env → first deploy
  - SPIKE → the tasks it de-risks
- **Waves:** group the issues into dependency layers. Everything in a wave can run in parallel once the previous waves' blockers are done. Prefer moves that widen parallel work, such as contract-first or mocking. Respect MoSCoW: `Must` work goes in earlier waves, and `Could` work goes last.
- **Each wave has:**
  - a goal (what's demonstrable at the end of it);
  - its issues;
  - its parallel lanes (e.g. FE / BE / QA);
  - **exit criteria**: 2–4 verifiable checks, e.g. "W2: contact API deployed to preview; E2E smoke for STORY-01 passes; all W2 PRs merged".
- **Critical path:** the longest chain of dependencies, and what shortening it would take.
- **Capacity (if team info is given):** the issues per wave against the number of developers, and which roles are the bottleneck. Otherwise, ask, or leave it as an assumption.

### 5. Ask clarifying questions

Ask in one batch: team size and roles, whether to create GitHub Issues (and the repo, labels and milestones), the release target, and the open design questions that block tasks. Then **wait for the answers**. If you can't ask, record assumptions, block or spike the affected tasks, and don't create any GitHub Issues.

### 6. Write the backlog

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding; the `detail` level sets how much goes in. If the user didn't give one and you can ask, recommend a level from the context (brief for a demo or small change, standard for most work, full for a contract or hand-off); if you can't ask, use standard and say so.

Follow `references/backlog-template.md`, with the issue bodies following `references/issue-templates.md`. Include a Mermaid dependency graph colour-coded or grouped by wave.

### 7. Check before saving

- **Coverage:** every Must/Should FR, BRD `AC-`, SDD `COMP-`/`API-` and estimate `WI-` maps to an issue, and no issue lacks a trace.
- **INVEST:** every issue passes, or its exception is explained. Each has 2–4 ACs and is sized `≤ ½ day` (stories are the sum of their tasks).
- **Waves:** no issue depends on another issue in the same or a later wave. Every wave has exit criteria. The critical path is stated.
- **Names:** domain terms match the BRD and SDD.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 8. Save, then optionally create GitHub Issues

- **Save:** default `docs/backlog/BACKLOG-<ref>-<short-kebab-slug>.md`, using the BRD/SDD ref. Create the folder if needed. If the file already exists, this is a re-plan: confirm with the user, bump the version, add a change-log row and keep the IDs.
- **GitHub (only if the user asked for it):**
  1. Show a preview: issue count by type, labels (`type:fe`, `type:be`, `type:db`, `type:e2e`, `type:infra`, `type:spike`, `story`, `enabler`, `wave:W1`…), and milestones (one per wave).
  2. Ask for an explicit go-ahead.
  3. Create the labels and milestones if missing.
  4. Create stories first, then tasks, each referencing its parent story. Put the task list in the story body, or use sub-issues where available. Run `gh issue create --title … --body-file … --label … --milestone …`.
  5. Write each GitHub issue number back into the backlog file. Report anything that failed.
- **Don't commit unless asked.**

### 9. Report back

The path; the counts (stories, tasks by type, enablers, spikes); the number of waves, with each one's goal; the critical path; coverage gaps; any difference from the estimate's points; blocked tasks; unconfirmed assumptions; the top open questions; and the GitHub result, if issues were created. Don't paste the document. Include the document's word count.
