# Test Cases Document Template

````markdown
# Test Cases: <Release / Feature Title>

## 1. Document Control
| Field | Value |
|---|---|
| Document ID | TEST-CASES-<ref> |
| Version / Status | 0.1 · Draft — pending QA review |
| Date | <YYYY-MM-DD> |
| Scope | <stories / FRs / "rules" / "lifecycle" covered in this document> |
| Traces to | BRD-<ref> vX · SDD-<ref> vX · BACKLOG-<ref> vX · TEST-PLAN-<ref> vX (or "No test plan — risk and levels derived, see §7") |

**Change log** · **Approvals**

## 2. Summary
- Cases: <n> (E2E <n>, API <n>, Component <n>, Unit <n>, Manual <n>)
- By type: Positive <n> · Negative <n> · Boundary <n> · State <n> · Decision <n> · NFR <n>
- Priority: P1 <n> · P2 <n> · P3 <n> · Automation candidates: <n>
- Blocked: <IDs> (Q-xx)

## 3. Test Conditions
| # | Condition | Source (AC / RULE / TR / NFR / API error) | Technique | Cases |
|---|---|---|---|---|

## 4. Test Cases
### <Group: STORY-xx / RULE-xx / Booking lifecycle>
(cases in the SKILL.md format)

## 5. Coverage Matrix
| Requirement | Cases | Gap / note |
|---|---|---|
| AC-04.3 | TC-001, TC-002 | |
| TR-05 | TC-031 (valid), TC-032 (invalid: Expired → Confirmed) | |
| RULE-04 | TC-040..TC-046 (boundaries 13/14/15 and 29/30/31 days) | |

## 6. Test Data Sets
Synthetic data sets used: users, emails (`@example.com`), seed records. Reuse the test plan's `TD-` IDs if a plan exists; otherwise define `TD-` sets here.

## 7. Assumptions
| ID | Assumption | Affects cases |
|---|---|---|

## 8. Open Questions
| ID | Question | Recommendation | Blocks cases |
|---|---|---|---|
````
