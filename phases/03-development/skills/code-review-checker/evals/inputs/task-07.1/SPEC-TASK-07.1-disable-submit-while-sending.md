# Spec: TASK-07.1 Submit button is disabled while sending

| Field | Value |
|---|---|
| Spec ID | SPEC-TASK-07.1 |
| Issue | TASK-07.1 (FE, W3) · Parent: STORY-07 |
| Status | Approved (Kashaf, 2026-10-20) |
| Version | 1.0 · 2026-10-20 |
| Traces to | FR-12, AC-04.3, COMP-01, SDD §7.2, §7.6, WI-10 |
| Standards | CODING-STANDARDS v0.1 |
| Branch | feat/TASK-07.1-disable-submit |

## 1. Goal
Visitors can't send the same enquiry twice by double-clicking, and they can see that sending is in progress.

## 2. Acceptance Criteria (verbatim)
- **AC-1** Given a submission in progress, when the visitor clicks submit again, then no second request is sent.
- **AC-2** Given the sending state, when inspected, then the button is `disabled`, has `aria-busy="true"` and reads "Sending…".
- **AC-3** Given an error, when the visitor retries, then the request carries the same `submissionId`; after a success, the next fill gets a new one.

## 3. Readiness
Depends on TASK-01.7 (done: the form posts to `/api/contact` with `submissionId`). Size ≤ ½ day.

## 4. Current State
`app/components/Contact.jsx` has `status` state (`idle | sending | success | error`) and `submissionId` state, created once and renewed after success. The button has no disabled state.

## 5. Approach
### 5.1 Changes by file
| File | New / Modified | Change |
|---|---|---|
| `app/components/Contact.jsx` | Modified | Derive `isSending` from `status`; guard `onSubmit`; button `disabled`, `aria-busy` and label |
| `app/components/Contact.test.jsx` | New | Tests for AC-1..AC-3 (STD-TST-01, STD-TST-04) |

### 5.2 Interfaces
No API change. `const isSending = status === 'sending'` (derived, with no new state).

### 5.3 Behaviour per AC
- **AC-1** → `onSubmit` returns early when `isSending`; the button is disabled.
- **AC-2** → `<button disabled={isSending} aria-busy={isSending}>`, with the label `Sending…` while sending.
- **AC-3** → keep using the `submissionId` from state, and don't regenerate it per submit. It's renewed only on success (existing behaviour).

### 5.4 Edge cases
| Case | Handling | In scope? |
|---|---|---|
| Enter key while sending | Same guard in `onSubmit` | Yes (AC-1) |
| Network error | Status becomes `error` and the button re-enables | Yes |

## 6. Applicable Standards
STD-NAM-02 / STD-NAM-03 (`isSending`), STD-ERR-04 (explicit states, disabled while sending), STD-LOG-01 / STD-LOG-02 (no `console.log`, no form contents in logs), STD-TST-01 / STD-TST-04 (Vitest, tests named with AC IDs), STD-A11Y-05, STD-GIT-01 / STD-GIT-02.

## 7. Test Plan
| AC | Type | File | Test name |
|---|---|---|---|
| AC-1 | Component | `app/components/Contact.test.jsx` | `TASK-07.1 AC-1: a second click while sending sends no second request` |
| AC-2 | Component | same | `TASK-07.1 AC-2: while sending the button is disabled, aria-busy and reads "Sending…"` |
| AC-3 | Component | same | `TASK-07.1 AC-3: a retry after an error reuses the submissionId; a success renews it` |

## 8. Risks and Rollback
None beyond reverting the PR.

## 9. Out of Scope / Follow-ups
None.

## 10. Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|
| A-01 | Vitest and Testing Library are set up (per STD-TST-01) | The tests can't run until they are |

## 11. Open Questions
None.

## 12. Approval
| Name | Decision | Date |
|---|---|---|
| Kashaf | Approved | 2026-10-20 |
