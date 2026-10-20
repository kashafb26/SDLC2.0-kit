# Review Template

````markdown
# Review: <ISSUE-ID> <issue title> (round <n>)

| Field | Value |
|---|---|
| Review ID | REVIEW-<issue-id>-<n> |
| Change | PR #<n> / branch `<name>` / diff `<path>` · base `<branch>` · <files> files, +<a>/−<d> lines |
| Issue | <ISSUE-ID> · Spec: SPEC-<issue-id> (status) · Standards: CODING-STANDARDS vX |
| Reviewer | <name / "Claude (code-review-checker)"> · <YYYY-MM-DD> |
| Checks run | lint ✓/✗/not run · tests ✓/✗/not run (commands) · /code-review: run / not run |
| **Verdict** | **Approve / Approve with comments / Request changes** |

## 1. Summary
Two to four sentences: what the change does, whether it meets the issue, and the main reasons for the verdict.

## 2. Acceptance Criteria Verification
| AC | Status | Implementation (file:line) | Test (file:line / name) | Notes |
|---|---|---|---|---|
| AC-1 | Met + tested | `components/Contact.jsx:42` | `e2e/contact.spec.js` "TASK-07.1 AC-1 …" | |
| AC-3 | Not met | `components/Contact.jsx:31` | — | id regenerated on every submit |

## 3. Findings

| # | Severity | Area | Location | Finding | Rule / AC / Spec | Suggested fix | Status |
|---|---|---|---|---|---|---|---|
| F-1 | Blocker | AC | `file:line` | … | AC-3 | … | Open |
| F-2 | Major | Standards | `file:line` | … | STD-LOG-02 | … | Open |
| F-3 | Major | Scope | `file` | … | Spec §5.1 | Move to a separate issue | Open |

Area is one of: AC · Spec · Standards · Scope · Tests · Security · Traceability · Process.
Status is one of: Open · Question · Resolved · Won't fix (agreed).

## 4. Spec Conformance
Deviations from the spec, each marked justified (where) or as a finding (F-x). "None" if fully conformant.

## 5. Scope Check
Files and hunks outside the spec's file list or the issue's ACs. "None" if clean.

## 6. Traceability and PR Hygiene
Branch name · commit messages · PR description (issue link, spec link, AC checklist) · size against the STD-GIT limit.

## 7. Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|

## 8. Open Questions (for the author)
| ID | Question | Related finding |
|---|---|---|
````
