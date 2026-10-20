# Release Readiness Template

````markdown
# Release Readiness: <version>

| Field | Value |
|---|---|
| Release | <version> · scope: STORY-xx, … · last release <tag/date> · target <env> |
| Date checked | <YYYY-MM-DD> · re-check n |
| Release owner | <name / TBD (Q-xx)> |
| Criteria source | TEST-PLAN-<ref> vX §8.3 / Default criteria (no test plan, A-01) |
| **Verdict** | **Go / Go with conditions / No-go** |

## 1. Summary
2–4 sentences: the verdict and why. Name the blocking items.

## 2. Criteria
| Criterion | Status | Evidence | Gap / note |
|---|---|---|---|
| XC-01 All Must ACs pass | Not met | `results.csv` TC-017 Fail (AC-01.1) | BUG-21 |
| XC-02 No open Blocker/Major | Not met | BUG-21 (Major, open) | |
| XC-05 NFR-04 accessibility | Not evidenced | TC-015 not run | Q-02 |

Status is one of: Met · Not met · Not evidenced · Waived (by whom, date, reason).

## 3. Test Results
- Executed <n>/<total> · Pass <n> · Fail <n> · Blocked <n> · Not run <n>. By priority: P1 <pass>/<total>, P2 …
- Failed and not-run P1/P2 cases, with the ACs they leave unproven.

### AC Coverage
| AC (Must) | Cases | Result | Status |
|---|---|---|---|

## 4. Defects
| ID | Severity | Status | Affects (AC / TC) | Blocks release? |
|---|---|---|---|---|

## 5. Reviews, CI and Approvals
- **Code reviews per task in scope:** final verdicts, and any left at Request changes.
- **CI:** status on the release commit (run link).
- **Documents:** approval status of the BRD, SDD, backlog, test plan and runbook.
- **Scope drift:** merged changes not in the release scope.

## 6. Conditions (if Go with conditions)
| ID | Condition | Owner | Due |
|---|---|---|---|

## 7. Known Issues
| ID | Issue | Impact for users | Workaround | Tracked in |
|---|---|---|---|---|

## 8. Release Notes
### What's new (user-facing)
- …
### Known issues
- KI-xx …
### Internal
- **Changes:** STORY / TASK, PR #, short description
- **Configuration and env vars:** names only
- **Migrations / breaking changes / dependencies**
- **Not user-facing:** chores, refactors

## 9. Evidence Needed to Change the Verdict
Each missing artifact, who can provide it, and which criterion it unblocks.

## 10. Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|

## 11. Open Questions
| ID | Question | Ask (role) | Affects |
|---|---|---|---|
````
