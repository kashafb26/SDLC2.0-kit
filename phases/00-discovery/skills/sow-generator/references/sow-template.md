# Scoping / SoW Template

Both modes use the same structure. In **Scoping** mode, §6 may show options, and §7 and §8 use ranges or TBD with their basis. In **SoW** mode, everything is firm and traced to the BRD and estimate.

````markdown
# <Scoping Document | Statement of Work>: <Engagement name>

## 1. Document Control
| Field | Value |
|---|---|
| Document ID | SOW-<ref> |
| Mode | Scoping / SoW |
| Detail level | brief / standard / full |
| Client | <client name / TBD (Q-xx)> |
| Delivery organisation | <agency / consultancy> |
| Version / status / date | 0.1 · Draft — not for signature · <YYYY-MM-DD> |
| Traces to | DISC-<slug> vX · BRD-<ref> vX · SDD-<ref> vX · EST-<ref> vX (as available, with status) |
| Governing agreement | MSA / contract <ref, date> or TBD (Q-xx) |
| Commercials | Per separate commercial proposal <ref> (not in this document) |

Change log — add from the second version: `| Version | Date | Change |`.
Signatures — one row per signatory (client and delivery; once signed, IDs are permanent): `| Name / role | Decision | Date |`, `Pending` until signed.

## 2. Background
The client's situation and why this engagement exists (from discovery).

## 3. Objectives and Success Measures
| Objective | Measure (MET-/BR-) | Target | Source |
|---|---|---|---|

## 4. Constraints
Budget envelope (as stated by the client, e.g. "up to £15k, SRC-02"), deadlines, technical, regulatory and organisational limits. Cite the source of each.

## 5. Approach (summary)
How the work will be done: phases (discovery, design, build, test, release), and the working model at a high level. Only as known.

## 6. Scope
### 6.1 In Scope
| Item | Traces (CAND / BR / FR / COMP) |
|---|---|
### 6.2 Options (Scoping mode only)
| Option | Includes | Indicative effort / timeline (basis) | Trade-offs |
|---|---|---|---|
### 6.3 Out of Scope
Only explicit exclusions, with their source. Undecided items go in §15.

## 7. Deliverables
| ID | Deliverable | Format / handover | Delivers (traces) | Acceptance criteria | Accepted by |
|---|---|---|---|---|---|
| DLV-01 | … | … | CAND-01 / FR-02 | AC-01.1–01.3 pass in UAT; … | Client product owner |

## 8. Milestones and Timeline
| ID | Milestone | Deliverables | Target (date / relative / TBD) | Basis |
|---|---|---|---|---|
| MS-01 | … | DLV-01 | End of W2 / TBD (Q-xx) | EST-<ref> §6 / BACKLOG W2 |

## 9. Roles and Responsibilities
### 9.1 Delivery team
| Role | Responsibilities | Allocation |
|---|---|---|
### 9.2 Client team
| Role | Responsibilities | Decision authority |
|---|---|---|

## 10. Client Responsibilities and Dependencies
| ID | Client provides / does | Needed by | Impact if late |
|---|---|---|---|
| CR-01 | Admin access to <system> | MS-01 | Day-for-day delay to MS-01 |

## 11. Assumptions
| ID | Assumption | Impact if wrong | Source |
|---|---|---|---|

## 12. Acceptance Process
How deliverables are submitted, the review window (TBD or as agreed), what counts as acceptance (including deemed acceptance only if the user specifies it), and how rejected items are handled.

## 13. Governance and Communication
Status cadence, steering, escalation path, decision log, reporting.

## 14. Change Control
1. Change request raised (by whom, how)
2. Impact assessed (scope, effort, timeline, risk) by the delivery team
3. Approved or rejected by <client role>
4. Recorded as a new SoW version and change-log row (`CHG-` change reference)

## 15. Risks
| ID | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|

## 16. Open Questions
| ID | Question | Ask (client / delivery) | Blocks |
|---|---|---|---|

## 17. Legal and Commercial
- **Legal:** this document is governed by <MSA / contract, TBD>. Liability, IP, confidentiality, warranties and termination are as per that agreement. **Legal review required.**
- **Commercial:** pricing and payment terms are in <commercial proposal ref / TBD>.
````
