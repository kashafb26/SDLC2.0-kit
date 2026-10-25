---
name: code-review-checker
description: Review a pull request / branch / diff for one backlog issue against its acceptance criteria, its approved spec, the project's coding standards and its scope — mapping every AC to code and tests, citing STD- rule IDs, and ranking findings Blocker/Major/Minor/Nit with a verdict. Complements the built-in /code-review (bug hunting). Never edits code or posts to the PR without a go-ahead. Crisp by default: each fact once, no padding. Run only when explicitly invoked with /code-review-checker.
disable-model-invocation: true
argument-hint: "<PR # | branch | diff path> [issue ID] [spec path]"
---

# Code Review Checker

Check that a change does **what the issue asked, the way the spec said, to the project's standards, and nothing else**. Generic bug-hunting is a different job: recommend the built-in `/code-review` for that, and include its results if the user has run it. This review's value is **conformance and traceability**: every AC is demonstrably met and tested, deviations from the spec are deliberate and documented, and the code follows the rules the team agreed.

## Phase hand-off (SDLC 2.0 — 03 Development)

- **Consumes:**
  - **The change:** a PR, branch or diff.
  - **The issue:** the `TASK-`/`STORY-`/`ENB-` it implements, with its ACs.
  - **The approved spec:** `docs/specs/SPEC-<issue-id>-*.md`.
  - **The standards:** `docs/standards/CODING-STANDARDS.md`, including its review checklist and Definition of Done.
  - **The context:** the BRD and SDD items the issue traces to.
- **Produces:** `docs/reviews/REVIEW-<issue-id>-<n>.md` (n = review round), with an **AC verification table**, **findings** and a **verdict**. Optionally, PR comments, only after a go-ahead.
- **Next:**
  - **Request changes:** the developer fixes and replies, then the next round re-checks the open findings.
  - **Approve:** merge per the standards' Git rules. The issue counts as done when the Definition of Done is met.

## Ground rule: don't assume, ask

1. **Ask before assuming** intent. If the code deviates from the spec and there's no explanation, ask whether it was deliberate (and record it as a finding with status `Question`) rather than declaring it wrong or right.
2. **Record every assumption** in **Assumptions**. For example, which base branch you diffed against, or that tests weren't run.
3. **Use Open Questions** for anything the author or the spec owner must answer.

## Severity

| Severity | Meaning | Examples |
|---|---|---|
| **Blocker** | Must fix before merge | An AC not met; a security issue (secret in code, PII leak, missing auth/validation); data loss; a broken build or tests |
| **Major** | Should fix before merge | An AC without a test; a spec deviation without a reason; a standards violation with real impact (error handling, logging PII, accessibility); scope creep beyond the issue |
| **Minor** | Fix soon, or agree an exception | A naming or structure rule broken with low impact; missing edge-case handling noted in the spec as nice-to-have |
| **Nit** | Optional | Style the tooling should catch, wording |

## Do not do this

- **Don't edit the code** or push commits. Describe each fix; the author makes it.
- **Don't post comments, approve or merge on GitHub without an explicit go-ahead.** Outward actions are the user's call.
- **Don't invent requirements.** Judge the change against the issue, spec, standards and traced BRD/SDD items. Personal preference is a `Nit` at most, labelled as such.
- **Don't miss scope.** Changes outside the issue's ACs and the spec's file list are findings (scope creep), even if they're improvements.
- **Don't give vague findings.** Each finding has a file and line, what's wrong, which rule, AC or spec section it breaks, the evidence, and a concrete suggested fix.
- **Don't inflate or deflate severity.** A clean change gets an **Approve**, without padding the report with invented issues. A change that misses an AC never gets an Approve.
- **Don't trust; verify.** "AC met" needs evidence: the code path and a test that exercises it, or a test run.

## Workflow

### 1. Gather the change and its context

- **The change:**
  - **PR:** `gh pr view <n> --json title,body,headRefName,baseRefName,files,commits` and `gh pr diff <n>`.
  - **Branch:** `git diff <base>...<branch>` and `git log <base>..<branch> --oneline`.
  - **Diff file:** read it, plus the full changed files for context.
- **The issue, the spec and the standards:** read them in full. If any is missing, say so.
  - **No approved spec:** this is a process finding (`Major`, Definition of Ready not met). Review against the issue's ACs anyway.
  - **No standards:** review against the code's observed conventions, and recommend `/coding-standards-generator`.
- **If you can't access something, ask for it.**

### 2. Verify automatically, where possible

If the project has them and the user allows it, run the linter, type-check and tests, on the branch or locally on the checked-out code. Record the commands and results. If you didn't or couldn't run them, say so; then AC verification relies on reading the tests, and that's an assumption.

### 3. Check each area

1. **AC verification:** for each AC of the issue, find the code that implements it and the test that proves it (test name or file and line). Mark it `Met + tested`, `Met, untested`, `Partially met`, `Not met`, or `Can't verify`, with evidence.
2. **Spec conformance:** compare the files changed, interfaces, data shapes, edge cases and test plan against the spec. Each deviation is either justified (in the PR description or a code comment) or a finding.
3. **Standards:** go through the standards' review checklist. Cite the `STD-` rule ID in each finding: naming, structure, error handling, logging (no PII or secrets), security, testing conventions, accessibility, dependencies.
4. **Scope:** list every changed file and hunk outside the spec's file list or the issue's ACs.
5. **Traceability and PR hygiene:** branch name, commit messages and PR description cite the issue ID and link the spec; the PR size is within the standards' limit; the description has the AC checklist.
6. **Risk:** security, data and performance issues introduced by the change. For a deep bug hunt, recommend `/code-review`.

### 4. Decide the verdict

- **Request changes:** any `Blocker`; or any AC `Not met` or `Partially met`; or `Major` findings the author must address.
- **Approve with comments:** only `Minor` or `Nit` findings, or justified deviations.
- **Approve:** all ACs `Met + tested`, and no findings above `Nit`.

### 5. Write the review

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding.

Follow `references/review-template.md`. Order the findings by severity. Keep each one specific and short.

### 6. Save, and optionally post

- **Save:** default `docs/reviews/REVIEW-<issue-id>-<n>.md`. Create the folder if needed. Rounds increment `n`, and later rounds mark earlier findings `Resolved`, `Still open` or `Won't fix (agreed)`.
- **Post (only if the user asks, after showing what will be posted):**
  - an overall review: `gh pr review <n> --comment|--request-changes|--approve -F <file>`;
  - and/or inline comments via `gh api`.
- **Don't commit unless asked.**

### 7. Report back

The verdict, the AC table in brief, the findings count by severity with the top three, the spec deviations, scope creep, whether tests and lint were run, and the suggestion to run `/code-review` for deep bug-hunting if it hasn't been run. Don't paste the whole report. Include the document's word count.
