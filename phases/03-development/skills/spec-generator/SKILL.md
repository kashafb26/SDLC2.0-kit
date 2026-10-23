---
name: spec-generator
description: Write a technical spec for one backlog issue (TASK/STORY/ENB) before any code is written — approach, files to change, interfaces and data shapes, edge cases, applicable coding standards, and a test plan with at least one test per acceptance criterion — grounded in the current code and the SDD, and gated on approval. Crisp by default: each fact once, no padding. Run only when explicitly invoked with /spec-generator.
disable-model-invocation: true
argument-hint: "<issue ID (e.g. TASK-07.1) | GitHub issue # | backlog path + ID>"
---

# Spec Generator

Before writing code for an issue, write down **how** it will be built and **how we'll know it works**, and get that approved. A spec catches misunderstandings, scope creep and missing tests while they're still cheap: a 20-minute read instead of a rewritten PR. The issue says *what*; the spec says *how*. The code then follows the spec, and the review checks the code against both.

## Phase hand-off (SDLC 2.0 — 03 Development)

- **Consumes:**
  - **The issue:** one `TASK-`, `STORY-` or `ENB-` from `docs/backlog/BACKLOG-*.md`, or a GitHub issue created from it, with its acceptance criteria and traces.
  - **The design and requirements:** the SDD elements it traces to (`COMP-`, `API-`, the data model, `FLOW-`) and the BRD rules and ACs.
  - **Project context:** the coding standards (`docs/standards/CODING-STANDARDS.md`) and the current code.
- **Produces:** `docs/specs/SPEC-<issue-id>-<slug>.md`, with status `Draft`, then `Approved`. Implementation starts only on an `Approved` spec.
- **Next:**
  - **Implementation** follows the spec on a branch named per the standards. Commits and the PR cite the issue ID and link the spec.
  - **Review** (`code-review-checker`) checks the code against the spec, the ACs and the standards.

## Ground rule: don't assume, ask

1. **Ask before assuming** anything that changes the approach or the tests: unclear ACs, a design detail the SDD leaves open, a choice between two reasonable implementations, or test tooling that doesn't exist yet.
2. **Record every assumption** in **Assumptions** (`A-xx`).
3. **Use Open Questions** (`Q-xx`). A spec with an open question that blocks the approach stays `Draft — blocked`.

## Do not do this

- **Don't write the implementation.** Signatures, data shapes, short pseudocode and file or function names are fine; full functions and components are not. The spec should take minutes to read and leave the coding to the developer.
- **Don't expand scope.** The spec covers this issue's ACs and nothing else. Note related improvements you notice (bugs, refactors) under "Out of scope / follow-ups" rather than folding them in.
- **Don't contradict the design.** If the SDD's interface, data model or decision doesn't work in practice, raise it as an open question (and a design change request). Don't quietly design around it.
- **Don't introduce new dependencies or patterns silently.** A new library, tool or pattern not already in the project or the SDD needs a question, and must follow the standards' dependency rules (`STD-DEP-*`).
- **Don't skip tests.** Every AC gets at least one test (or, if it truly can't be automated, a documented manual check with the reason). Test names cite the AC ID.
- **Don't spec a blocked issue as if it were ready.** If the issue is `Blocked (Q-xx)` or its dependencies aren't done, say so and ask whether to proceed. If yes, record the assumption you're specifying against.
- **Don't let an oversized issue through.** If the work is clearly more than half a day, recommend a split along the backlog's slicing rules before specifying.

## Workflow

### 1. Read the issue and its context in full

- **The issue:**
  - **Backlog ID:** read the issue block in the backlog, including its traces, dependencies and status.
  - **GitHub issue:** `gh issue view <n> --comments`.
  - **If you can't access it, ask for it.**
- **Its parent story,** if it's a task: for the user outcome and the story's ACs.
- **Every traced item:** the SDD sections (`COMP`, `API`, data model, `FLOW`, rule enforcement, error cases) and the BRD ACs and rules.
- **The coding standards:**
  - **If they exist,** pick the rules that apply to this change (naming, errors, logging, security, testing, accessibility).
  - **If they don't,** say so, recommend `/coding-standards-generator`, and follow the code's observed conventions.
- **The current code:** read the files you expect to change, and their callers and tests. A spec that doesn't match the actual code is worse than none.

### 2. Check readiness (Definition of Ready)

Check that:
- the ACs are clear (2–4, testable);
- the dependencies are done or mockable;
- the traces are present;
- the issue's status isn't blocked;
- the size is half a day or less.

For each gap, ask.

### 3. Design the change

- **Files:** list the files to add or modify, with what changes in each.
- **Interfaces:** the exact function, component or endpoint signatures, and the request, response and data shapes. Reuse the SDD's names.
- **Behaviour per AC:** how each AC will be satisfied.
- **Edge cases and errors:** empty, invalid, duplicate, concurrent, network failure, permission. Note which are in scope (traced to ACs or SDD error cases) and which are follow-ups.
- **Applicable standards:** the `STD-` rule IDs this change must meet, with a one-line note where it matters.
- **Test plan:** a table of AC → tests, giving type (unit, integration, E2E), file and test name (citing the AC ID). Add any manual checks, with the reason they can't be automated.
- **Risks and rollback,** where relevant: feature flag, migration rollback, config.

### 4. Ask clarifying questions

Ask in one batch: ambiguities in the ACs, implementation choices with trade-offs (give a recommendation), missing tooling, readiness gaps. Use AskUserQuestion for questions with clear options if it's available. Then **wait for the answers**. If you can't ask, record assumptions, keep the status `Draft`, and list the questions.

### 5. Write the spec

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding.

Follow `references/spec-template.md`. Keep it short: usually 1–2 pages (about 500–900 words) for a half-day task. Findings that block or change the work (an unfinished dependency, a conflict between the standards and the design) are one line each in Open Questions with the recommended answer, not paragraphs; the Approach is the only place for the *how*.

### 6. Check before saving

- Every AC (verbatim, with its ID) has an approach and at least one test.
- Every file path exists, or is clearly marked new. The signatures match the SDD's interfaces and the existing code.
- No full implementation code, and nothing outside the issue's ACs except under follow-ups.
- Every assumption and open question is recorded. The status is right: `Draft`, `Draft — blocked`, or `Approved` only when the user approved it.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 7. Save and ask for approval

- **Save:** default `docs/specs/SPEC-<issue-id>-<short-kebab-slug>.md`. Create the folder if needed. If the spec already exists, update it: bump the version, add a change-log row and keep its history.
- **Approval:**
  1. Ask the user to review and approve.
  2. On approval, set the status to `Approved (<who>, <date>)`.
  3. If changes are requested, revise and ask again.
- **Don't commit unless asked.**

### 8. Report back

The path, the status, a 2–3 sentence summary of the approach, the files to change, the AC-to-test mapping in brief, the applicable standards, the open questions and any recommended split. Remind the user that coding starts once the spec is approved. Include the document's word count.
