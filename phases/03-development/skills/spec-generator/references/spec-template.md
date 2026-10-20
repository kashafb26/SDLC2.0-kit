# Spec Template

````markdown
# Spec: <ISSUE-ID> <issue title>

| Field | Value |
|---|---|
| Spec ID | SPEC-<issue-id> |
| Issue | <ISSUE-ID> (type, wave) · Parent: STORY-xx · GitHub #<n> if any |
| Status | Draft / Draft — blocked (Q-xx) / Approved (<who>, <date>) |
| Version | 0.1 · <YYYY-MM-DD> |
| Traces to | FR-xx, AC-xx.x, RULE-xx, COMP-xx, API-xx, FLOW-xx, WI-xx |
| Standards | CODING-STANDARDS vX (or "none — following observed conventions") |
| Branch | <per STD-GIT, e.g. feat/TASK-07.1-disable-submit> |

## 1. Goal
One or two sentences: the outcome of this issue, in user or domain terms.

## 2. Acceptance Criteria (verbatim from the issue)
- **AC-1** …
- **AC-2** …

## 3. Readiness
Dependencies (done / mocked / pending), blockers, and the size check (≤ ½ day, or a recommended split).

## 4. Current State
What the relevant code does today (files and functions read), and anything surprising.

## 5. Approach
### 5.1 Changes by file
| File | New / Modified | Change |
|---|---|---|
| `path/to/file` | Modified | … |

### 5.2 Interfaces and data shapes
Signatures, props, request and response shapes, schema changes. Use the SDD names. No full implementations.

### 5.3 Behaviour per AC
- **AC-1** → how it's satisfied (component, state, check).
- **AC-2** → …

### 5.4 Edge cases and errors
| Case | Handling | In scope? |
|---|---|---|

## 6. Applicable Standards
| Rule | Why it applies here |
|---|---|
| STD-NAM-xx | … |

## 7. Test Plan
| AC | Test type | File | Test name (cites AC) |
|---|---|---|---|
| AC-1 | E2E | `e2e/contact.spec.js` | `TASK-07.1 AC-1: second click sends no request` |

Manual checks (if any): what, how, and why it isn't automated.

## 8. Risks and Rollback
Feature flag, migration rollback, config toggles. "None beyond reverting the PR" if so.

## 9. Out of Scope / Follow-ups
Related issues noticed but not done here (bugs, refactors, design questions).

## 10. Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|

## 11. Open Questions
| ID | Question | Recommendation | Blocks |
|---|---|---|---|

## 12. Approval
| Name | Decision | Date | Notes |
|---|---|---|---|
````
