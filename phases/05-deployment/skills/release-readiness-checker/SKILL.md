---
name: release-readiness-checker
description: Decide whether a release is ready to ship — an evidence-based go/no-go report that checks the test plan's exit criteria (or sensible defaults) against actual test results, CI checks, open defects, code reviews, document approvals and the runbook, marks anything without proof "Not evidenced", and includes user-facing and internal release notes. Can create a DRAFT GitHub release only after an explicit go-ahead. Crisp by default: each fact once, no padding. Run only when explicitly invoked with /release-readiness-checker.
disable-model-invocation: true
argument-hint: "<version (e.g. v1.1.0)> [ref] [evidence paths: test results, defects, CI]"
---

# Release Readiness Checker

Answer one question with evidence: **is this release ready to ship?** Release decisions go wrong when "probably fine" stands in for proof. Tests are assumed run, defects are assumed minor, approvals are assumed given. This skill checks each criterion against an artifact, says plainly what is unproven, and gives a verdict the release owner can sign.

## Phase hand-off (SDLC 2.0 — 05 Deployment)

- **Consumes:**
  - **Test plan** (optional): exit criteria (`XC-`) and entry criteria (`EC-`).
  - **Test cases and results:** the `TC-` cases with their priorities, plus test results (CI runs, JUnit or Playwright reports, test-tool exports, manual run logs).
  - **Defects:** the defect list (GitHub issues, CSV or tracker export).
  - **Reviews:** the code reviews (`REVIEW-` verdicts).
  - **Backlog:** story and task status for the release scope.
  - **Document approvals:** the approval status of the BRD, SDD, backlog and test plan.
  - **Runbook:** the deployment runbook, if one exists.
  - **Security review** (optional): the latest `SECREVIEW-` with its security gate (Go, Go with conditions, No-go) from `security-review-generator`.
  - **Release notes source:** the merged PRs and commits since the last release.
- **Produces:** `docs/release/RELEASE-READINESS-<version>.md`, containing:
  - the verdict (**Go**, **Go with conditions** or **No-go**);
  - a criteria table with evidence;
  - known issues (`KI-`);
  - conditions (`CND-`);
  - release notes.

  If you ask for it and give a go-ahead, it also creates a **draft** GitHub release.
- **Next:** on Go, the runbook (`deployment-runbook-generator`) is executed by the people who own the deploy. On No-go, the blocking items go back to Development or Testing.

## Ground rule: don't assume, ask

1. **Ask before assuming** the release scope (version, stories, last tag), where evidence lives, who the release owner is, and which risks they have accepted.
2. **Record every assumption** in **Assumptions** (`A-xx`).
3. **Use Open Questions** (`Q-xx`) for missing evidence or decisions.
4. **Nothing is `Met` without evidence.** Each criterion is one of:
   - `Met`: cite the artifact (file, run link, issue, review).
   - `Not met`: cite what failed.
   - `Not evidenced`: no artifact was found or provided.
   - `Waived`: a named person accepted the risk, with the date and reason, given by the user. You can't waive anything yourself.

## Do not do this

- **Don't infer results.** "The PR says tests pass" is a claim, not evidence. Prefer the CI run or report itself. If only the claim exists, mark the criterion `Not evidenced (claim only)`.
- **Don't soften the verdict.** Any failing P1 test, open Blocker or Major defect, unmet `Must` AC or unmet release exit criterion means **No-go**, unless a named owner has waived it. Missing evidence for a critical criterion is also No-go. So is a security No-go in the latest `SECREVIEW-` for this release, whether or not a test plan exists; its conditions (`SCND-`) carry over as release conditions.
- **Don't invent criteria thresholds.** Use the test plan's `XC-` criteria. With no plan, use the defaults below and say so; don't make up coverage percentages.
- **Don't let release notes overclaim.** User-facing notes describe what users can now do, in their terms, and never mention unreleased or failing features. Known issues are listed honestly.
- **Don't publish anything.** A draft GitHub release is the only outward action, and only after you've seen the notes and given an explicit go-ahead. Never publish, tag a final release, merge or deploy.
- **Don't copy secrets or personal data** from logs, defects or CI output into the report.
- **Don't repeat evidence.** State each criterion's evidence once in the criteria table; the verdict and release notes cite criterion IDs.

## Default criteria (when there is no test plan)

Use these and record them in Assumptions. A test plan isn't required.

1. **ACs:** all `Must` ACs in scope pass, with test or run evidence.
2. **Tests:** no failed P1 test cases. P2 failures have an owner decision.
3. **Defects:** no open Blocker or Major defects.
4. **Reviews:** every merged change in scope has an approving code review (`Approve` or `Approve with comments`), and no review in scope is left at `Request changes` without a later approval.
5. **CI:** green on the release commit or branch.
6. **NFRs:** each in-scope NFR has check evidence, or an accepted waiver.
7. **Deployment:** a deployment plan or runbook exists for releases that need more than an automatic deploy.
8. **Security:** when a security review with `signoff` exists for this release, its gate is Go, or Go with conditions whose conditions are met. With no security review, record it as `Not evidenced` for a release handling personal data or exposed to the internet, and suggest `/security-review-generator signoff`.

## Workflow

### 1. Establish the release scope

Gather:
- the version;
- the stories and tasks in scope;
- the last release tag or date;
- the target environment;
- the release owner.

Find the evidence yourself where you can:
- `gh release list` and `git tag` for the last release;
- `git log <last-tag>..HEAD`, or `gh pr list --state merged --search "merged:>YYYY-MM-DD"`, for changes;
- `gh pr checks` or `gh run list` for CI;
- `gh issue list --label bug` for defects.

These are all read-only. **If you can't access evidence, ask for it**, and mark the affected criteria `Not evidenced` until it arrives.

### 2. Read the criteria and the evidence in full

Read:
- the test plan's `XC-` and `EC-` criteria (or use the defaults above);
- the test cases and their results;
- the defects;
- the reviews;
- the approval tables in the documents;
- the backlog status;
- the runbook.

Map each result to its `TC-` ID, and each `TC-` ID to the ACs it covers.

### 3. Evaluate each criterion

For each criterion:
1. Set its status.
2. Cite the evidence.
3. Note any gap.

Also check:
- **Coverage:** every in-scope `Must` AC has a passing test. Blocked or not-run cases leave their ACs `Not evidenced`.
- **Defects:** severity and status, and whether any open defect affects a `Must` AC.
- **Scope drift:** merged changes that aren't in the release scope.

### 4. Decide the verdict

- **No-go** if any of these hold, unless a named owner has waived it:
  - a criterion is `Not met`;
  - a critical criterion is `Not evidenced`;
  - there's an open Blocker or Major defect;
  - a P1 test failed.
- **Go with conditions** when only non-critical items are open. Each condition (`CND-`) has an owner and a deadline, and the release owner accepts them explicitly.
- **Go** when everything is `Met` or `Waived`.

### 5. Write the release notes

From the merged changes in scope, mapped to stories:
- **User-facing:** what's new or changed for users, in plain language, with known issues (`KI-`).
- **Internal:**
  - the changes by story or task, with PR links;
  - configuration and environment variable changes (names only);
  - migrations;
  - breaking changes;
  - dependencies.

Leave out-of-scope changes (e.g. `chore` PRs) out of the user-facing notes, but list them internally.

### 6. Ask clarifying questions

Ask in one batch: missing evidence, risk acceptances (waivers), and the scope or owner if unclear. Then **wait for the answers**. If you can't ask, keep items `Not evidenced` and the verdict as the rules give it.

### 7. Write the report

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding.

Follow `references/readiness-template.md`.

Before saving, run `python3 scripts/doc_stats.py <the report>`; each criterion's evidence is stated once and the release notes don't repeat the criteria table.

### 8. Save, and optionally draft the GitHub release

- **Save:** default `docs/release/RELEASE-READINESS-<version>.md`. Create the folder if needed. Re-checks update the same file, with a change-log row.
- **Draft release:** only if you asked for one, after you've seen the notes and given a go-ahead:
  1. Run `gh release create <version> --draft --title "<version>" --notes-file <notes.md>`.
  2. Report the draft URL.

  Never publish.
- **Commits:** don't commit unless asked.

### 9. Report back

- **Verdict:** with the top reasons.
- **Criteria summary:** the counts of Met, Not met, Not evidenced and Waived.
- **Blocking items:** each with an owner, if known.
- **Conditions:** each with an owner and a deadline.
- **Known issues.**
- **Evidence to provide:** what you still need to supply to change the verdict.
- **Draft release status.**

Don't paste the whole report.
- the document's word count
