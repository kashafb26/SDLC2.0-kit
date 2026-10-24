# Test Plan Template

````markdown
# Test Plan: <Release / Feature Title>

## 1. Document Control
| Field | Value |
|---|---|
| Document ID | TEST-PLAN-<ref> |
| Version / status / date | 0.1 · Draft — pending QA and owner review · <YYYY-MM-DD> |
| Detail level | brief / standard / full |
| Traces to | BRD-<ref> vX · SDD-<ref> vX · EST-<ref> vX · BACKLOG-<ref> vX · STD vX (status of each) |

Change log — add from the second version: `| Version | Date | Change |`.
Approvals — one row per approver (QA lead, product owner; once approved, IDs are permanent): `| Name / role | Decision | Date |`, `Pending` until decided.

## 2. Scope
### 2.1 In Scope
Features (STORY / FR IDs) and NFRs (NFR IDs) in this release, by priority.
### 2.2 Out of Scope
Only what the BRD, SDD or user excluded (cite where). Undecided items go in §14.

## 3. Test Approach
### 3.1 Test Levels
| Level | What it proves | Tool (source) | Owner | Automated? |
|---|---|---|---|---|
| Unit / component | Rules, validation, UI states | <tool> (STD-TST-xx / Proposed Q-xx) | Dev | Yes |
| API / integration | Contracts, error cases, integrations | … | Dev / QA | … |
| E2E | Story ACs, user journeys | … | QA | … |
| Manual / exploratory | Usability, visual, edge exploration | — | QA | No |

### 3.2 Non-Functional Testing
Only for NFRs in the BRD or SDD:
| NFR | Type | Target (source) | Method / tool | Level |
|---|---|---|---|---|
| NFR-xx | Accessibility | WCAG 2.2 AA (BRD NFR-xx) | axe + manual screen reader | E2E / manual |
| NFR-yy | Performance | TBD (Q-xx) | … | … |

## 4. Risk-Based Prioritisation
| ID | Risk area | Covers (FR / AC / RULE / TR / COMP) | Likelihood | Impact | Depth |
|---|---|---|---|---|---|
| RA-01 | … | … | High | High | Full: all levels, negative and boundary cases, automated |

## 5. Traceability Summary
| Requirement | Risk area | Levels | Notes |
|---|---|---|---|
| AC-01.1 | RA-01 | E2E, component | |
| NFR-03 | RA-04 | Manual + config review | Not automatable: … |

Detailed `TC-` cases are in TEST-CASES-<ref>.

## 6. Environments
| ID | Environment | Purpose | Prerequisites (keys, sandboxes, seed data) | Status / source |
|---|---|---|---|---|
| ENV-01 | Local | Unit, component | — | Exists |
| ENV-02 | Preview / staging | API, E2E | Test keys for <service> | **Open (Q-xx)** |

## 7. Test Data
| ID | Data set | Used by | Source / generation | Privacy |
|---|---|---|---|---|
| TD-01 | Valid enquiry | E2E | Synthetic (`*@example.com`) | No real PII |

## 8. Entry and Exit Criteria
### 8.1 Entry criteria (testing can start)
- EC-01 …
### 8.2 Exit criteria per wave
| Wave | Exit criteria (from the backlog, plus test-specific ones) |
|---|---|
### 8.3 Release exit criteria (go / no-go)
- XC-01 All Must ACs pass (E2E or the level agreed in §5)
- XC-02 No open Blocker or Major defects. Known Minor defects are listed and accepted by the owner.
- XC-03 …

## 9. Defect Management
- **Severity:** Blocker / Major / Minor / Trivial, with definitions.
- **Priority:** P1–P3.
- **Workflow:** triage, fix, retest, close.
- **Where defects are logged.**
- **Bug report fields:** ID, title, environment, steps, expected, actual, evidence, severity, traces (AC/TC).

## 10. Schedule
Testing activities per wave (aligned with BACKLOG waves), including regression and the release check. "TBD" if there's no backlog.

## 11. Roles and Responsibilities
| Role | Responsibilities |
|---|---|

## 12. Testing Risks and Mitigations
| ID | Risk (to testing itself) | Mitigation |
|---|---|---|

## 13. Assumptions
| ID | Assumption | Impact if wrong | Related question |
|---|---|---|---|

## 14. Open Questions
| ID | Question | Ask (role) | Recommendation | Blocks |
|---|---|---|---|---|
````
