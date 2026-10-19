# BRD Template and Conventions

Follow this structure and order. Keep headings even when a section is short; write "Not applicable — <reason>" if it truly doesn't apply.

## Conventions

**IDs** — stable and sequential within the document:
- `OBJ-01` Business objective (with its success metric)
- `BR-01` Business Requirement (the *why*: business need/outcome)
- `FR-01` Functional Requirement (what the system must do)
- `NFR-01` Non-Functional Requirement (quality attributes)
- `US-01` User Story, `AC-01.1` its acceptance criteria
- `TR-01` Lifecycle transition, `RULE-01` Business rule (Domain Model, §7). FRs and ACs that enforce a transition or rule cite its ID in "Traces to"
- `A-01` Assumption, `R-01` Risk, `Q-01` Open Question, `D-01` Dependency

**Priority** — MoSCoW: `Must`, `Should`, `Could`, `Won't (this release)`.

**Origin tag** — every requirement row and assumption carries one: `Source` (stated in input; add a pointer like "issue body", "comment by @x", "§2 of file", or "clarified by user"), `Inferred` (reasoned addition, needs confirmation; its underlying assumption must be listed in §15), `Codebase` (from current implementation; cite the file).

**Assumptions vs. Open Questions** — nothing is assumed silently. Every assumption the BRD relies on is listed in §15 Assumptions. Every detail still needing stakeholder input is listed in §17 Open Questions. When work proceeds on a default while a question is open, the question and the assumption reference each other (`Q-02` ↔ `A-03`).

**Wording** — requirements use "The system shall…" (FR/NFR) or "The business needs…" (BR); one testable statement per row; avoid vague words unless quantified.

**Acceptance criteria** — Given / When / Then, each independently testable.

---

## Template

````markdown
# Business Requirements Document: <Feature / Change Title>

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | BRD-<ref> |
| Project | <project name> |
| Version | 0.1 (Draft) |
| Status | Draft — pending stakeholder review |
| Date | <YYYY-MM-DD> |
| Prepared by | <author / "Generated with Claude, to be reviewed"> |
| Source | <issue URL / ticket key / file path / "Provided in chat"> |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | <date> | <author> | Initial draft from <source> |

**Approvals** (fill in at review; once approved, IDs in this BRD are permanent)

| Name | Role | Decision (Approved / Changes requested) | Date |
|---|---|---|---|
| <TBD> | Business owner / Product owner | Pending | |

## 2. Executive Summary
2–4 sentences: what is requested, why it matters, and the expected outcome.

## 3. Background and Problem Statement
### 3.1 Current State
How the relevant part of the system works today (from the codebase/docs; cite files). If unknown, say so.
### 3.2 Problem / Opportunity
The pain point or opportunity driving the request, in business terms.

## 4. Business Objectives and Success Metrics

| ID | Objective | Success Metric / KPI | Target | Origin |
|---|---|---|---|---|
| OBJ-01 | ... | ... | ... (or "TBD — see Q-0x") | Source/Inferred |

## 5. Scope
### 5.1 In Scope
- ...
### 5.2 Out of Scope
Only items the source or the user explicitly excluded (cite where). Undecided items go in §17 Open Questions, not here.
- ...

## 6. Stakeholders and Users

| Stakeholder / Persona | Role / Interest | Involvement |
|---|---|---|
| ... | ... | Approver / User / Maintainer / Informed |

## 7. Domain Model
Use the **exact entity, state and role names from the source requirement**. Never substitute synonyms. Capture every entity, relationship, lifecycle state, transition and business rule the source states, however many there are. If the requirement introduces no domain concepts (e.g. a purely visual change), write "Not applicable — <reason>".

### 7.1 Entities

| Entity (source name) | Definition (per source) | Key attributes | Origin |
|---|---|---|---|
| Booking | ... | ... | Source (§2 of file) |

### 7.2 Relationships

| Entity | Relationship | Entity | Cardinality | Origin |
|---|---|---|---|---|
| Venue | has | Space | 1 → many | Source |

### 7.3 Lifecycle States and Transitions
One block per entity that has a lifecycle.

**<Entity> states:** `State A` → `State B` → ... (list all, including terminal states)

Optional diagram (useful when there are many states):

```mermaid
stateDiagram-v2
    [*] --> StateA
    StateA --> StateB: event
```

| ID | From state | Trigger / event | To state | Actor | Guard (rule) | Origin |
|---|---|---|---|---|---|---|
| TR-01 | ... | ... | ... | ... | RULE-01 or — | Source |

### 7.4 Business Rules

| ID | Rule (as stated in source) | Applies to | Origin |
|---|---|---|---|
| RULE-01 | ... | Booking / TR-03 | Source (comment by @x) |

### 7.5 Roles and Permissions
Only if the source defines roles or permissions; otherwise "Not applicable".

| Role (source name) | Can | Cannot | Origin |
|---|---|---|---|

## 8. Business Requirements

| ID | Business Requirement | Priority | Origin |
|---|---|---|---|
| BR-01 | The business needs ... | Must | Source (issue body) |

## 9. Functional Requirements

| ID | Requirement | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-01 | The system shall ... | Must | BR-01 | Source |

## 10. User Stories and Acceptance Criteria

### US-01: <short title>
As a <persona>, I want <capability> so that <benefit>. *(Traces to FR-01, FR-02)*

- **AC-01.1** Given ..., when ..., then ...
- **AC-01.2** Given ..., when ..., then ...

## 11. Non-Functional Requirements

| ID | Category | Requirement | Priority | Origin |
|---|---|---|---|---|
| NFR-01 | Performance / Security / Accessibility / Usability / Reliability / Compliance / Maintainability | The system shall ... | Should | Inferred |

## 12. Data Requirements
Storage, retention, ownership and privacy (PII) of the entities in §7; don't redefine them here. Write "No new data is stored" if applicable.

## 13. Impact on Existing System

| Area / Component | Impact | Notes |
|---|---|---|
| `path/to/file` | Modified / New / Unaffected | ... |

## 14. Dependencies and Constraints
### 14.1 Dependencies
| ID | Dependency | Type (internal/external/third-party) | Notes |
|---|---|---|---|
### 14.2 Constraints
Technical, budget, regulatory, timeline constraints known from the input or codebase.

## 15. Assumptions

Every assumption the BRD relies on, including defaults used for unanswered questions. "None" only if all points were confirmed.

| ID | Assumption | Origin | Impact if wrong | Related question |
|---|---|---|---|---|
| A-01 | ... | Inferred / Unanswered question | ... | Q-01 or — |

## 16. Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | ... | Low/Med/High | Low/Med/High | ... |

## 17. Open Questions

Every detail that still needs stakeholder input, including clarification questions the user didn't answer.

| ID | Question | Why it matters | Suggested answer | Assumption used meanwhile | Owner |
|---|---|---|---|---|---|
| Q-01 | ... | ... | ... | A-01 or — | Product owner / TBD |

## 18. Glossary
Other domain terms, acronyms and jargon used in this BRD. Entities, states and roles are already defined in §7; don't repeat them.

| Term | Definition |
|---|---|

## Appendix A: Source Requirement
Include only when the source has no durable link (e.g. pasted text, or a ticket pasted into chat): the original text verbatim, including relevant comments, so reviewers can check the BRD against it. If Document Control links to a durable source (issue URL, file in the repo), omit this appendix.
````
