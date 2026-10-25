# BRD Template and Conventions

One BRD covers one initiative or change, however many capabilities it has. Follow the section order below. A section that doesn't apply is **omitted** and the rest are numbered consecutively (don't write a heading just to say "N/A"); end the document with one line, `Omitted (not applicable): <section names>`. The detail levels (`brief`, `standard`, `full`) and the writing rules are in `concise-writing.md`; read it before writing.

## Detail levels for a BRD

| Level | Sections and rows |
|---|---|
| `brief` | Document control, Summary, Scope, Domain Model (all entities, states, transitions, rules, each with its check), Business Requirements, Functional Requirements only where no story, rule or transition covers the behaviour, User Stories only for distinct user goals (at most two ACs each), NFRs that are stated or critical, Assumptions, Open Questions, and Appendix A if the source has implementation detail. No Origin column (mark `[I]`, `[C]`, `[U]` in the text), no Background, Objectives table, Stakeholders (unless several roles), or Risks below High |
| `standard` | The full template below. Origin column on BR, FR, NFR and Assumptions. Narrative within its caps |
| `full` | `standard` plus every optional section, a pointer in every Origin cell, filled change log and approvals, and all risks |

## Conventions

**IDs** — stable and sequential across the whole BRD (one numbering, so an ID never means two things):
- `OBJ-01` Business objective, `BR-01` Business Requirement (the *why*), `FR-01` Functional Requirement (what the system does), `NFR-01` Non-Functional Requirement
- `US-01` User Story, `AC-01.1` its acceptance criteria
- `TR-01` Lifecycle transition, `RULE-01` Business rule (Domain Model, §7)
- `A-01` Assumption, `R-01` Risk, `Q-01` Open Question, `D-01` Dependency
- Capabilities keep the Discovery Brief's `CAND-xx` IDs. Without a Discovery Brief, name them `CAP-01`, and only if there is more than one.

**Priority** — MoSCoW: `Must`, `Should`, `Could`, `Won't (this release)`.

**Origin marks** — in tables that have an Origin column (BR, FR, NFR, Assumptions): `S` stated in the source (add a pointer of at most four words if it helps, e.g. `S §3.2`), `I` inferred (needs confirming; its assumption is in §13), `C` from the current codebase (cite the file), `U` clarified by the user. Tables without the column (objectives, Domain Model, rules) are `S` unless an item is marked `[I]`, `[C]` or `[U]` in its text. `brief` drops the column and marks only `[I]`, `[C]` and `[U]` items.

**Say each behaviour once**
- A business rule or transition in §7 is *not* repeated as an FR, and **its check lives in its own row** (the *Check* column: one Given / When / Then line, or an `AC-` ID when a story's criterion already checks it). Don't write a separate AC that only tests a rule or transition.
- A user story states a goal; its ACs cover the user-facing flow: normally one to four, each a condition no rule's check already covers. An FR is written only for a system behaviour not already carried by a rule, a transition or a story's ACs.
- Requirements are implementation-neutral. Technology, API, protocol, library and deployment detail from the source goes in the "Design inputs from source" appendix, unless the source states it as a business constraint (then it is a Constraint, §12).

**Assumptions vs. Open Questions** — nothing is assumed silently. Every assumption is in §13; every detail still needing stakeholder input is in §15. When work proceeds on a default while a question is open, they cite each other (`Q-02` ↔ `A-03`).

**Wording** — "The system shall…" (FR/NFR), "The business needs…" (BR); one testable statement per row; no vague words unless quantified. Acceptance criteria are Given / When / Then, each independently testable, one or two lines.

---

## Template

````markdown
# Business Requirements Document: <Initiative / Feature Title>

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | BRD-<ref> |
| Version / status | 0.1 · Draft — pending stakeholder review |
| Date / prepared by | <YYYY-MM-DD> · <author / "Generated with Claude, to be reviewed"> |
| Source | <issue URL / ticket key / file path / DISC-<slug> (candidates covered) / "Provided in chat"> |
| Detail level | brief / standard / full |

Change log — add from the second version: `| Version | Date | Change |`.
Approvals — one row per approver (once approved, IDs are permanent): `| Name / role | Decision | Date |`, `Pending` until decided.

## 2. Summary
At most 5 lines: what is requested, why, and the expected outcome.

## 3. Background and Problem
At most 8 lines: how the relevant part works today (cite files if there is a codebase; say if unknown) and the problem in business terms. With a Discovery Brief, link it instead of retelling it.

## 4. Objectives and Success Metrics

| ID | Objective | Metric | Target |
|---|---|---|---|
| OBJ-01 | ... | ... | ... (or `TBD — Q-0x`) |

## 5. Scope
### 5.1 In scope
Capabilities (one line each; with a Discovery Brief, its `CAND-xx` IDs, and only candidates marked ready).
### 5.2 Out of scope
Only what the source or the user explicitly excluded (cite where). Undecided items go in §15, not here.

## 6. Stakeholders, Roles and Permissions

| Stakeholder / role (source name) | Interest | Can | Cannot |
|---|---|---|---|
Fill "Can / Cannot" only where the source defines permissions.

## 7. Domain Model
Written **once** for the whole initiative, using the **source's exact entity, state and role names**. Include every entity, relationship, state, transition and rule the source states, each as one compact row. A capability adds only what is new; it does not redefine.

### 7.1 Entities and relationships

| Entity (source name) | Definition | Key attributes | Relates to (cardinality) |
|---|---|---|---|
| Booking | ... | ... | Space (many → 1); Organiser (many → 1) |

### 7.2 Lifecycle states and transitions
Per entity with a lifecycle: `State A` → `State B` → … (list all states, including terminal ones). Add a Mermaid `stateDiagram-v2` only when there are six or more states or branching.

| ID | From | Event | To | Actor | Guard (rule) | Check |
|---|---|---|---|---|---|---|
| TR-01 | ... | ... | ... | ... | RULE-01 or — | Given ..., then ... (or AC-id) |

### 7.3 Business rules

| ID | Rule (as stated in the source) | Applies to | Check |
|---|---|---|---|
| RULE-01 | ... | Booking / TR-03 | Given ..., then ... (or AC-id) |

## 8. Business Requirements

| ID | Business requirement | Priority | Origin |
|---|---|---|---|
| BR-01 | The business needs ... | Must | S |

## 9. Functional Requirements
Group under `### CAND-xx <name>` only when the BRD has more than one capability.

| ID | The system shall ... | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-01 | ... | Must | BR-01 | S |

## 10. User Stories and Acceptance Criteria
Grouped by capability the same way.

### US-01: <short title>
As a <persona>, I want <capability> so that <benefit>. *(FR-01)*
- **AC-01.1** Given ..., when ..., then ...

## 11. Non-Functional Requirements

| ID | Category | Requirement | Priority | Origin |
|---|---|---|---|---|
| NFR-01 | Performance / Security / Accessibility / Reliability / Compliance / ... | The system shall ... (measurable, or `TBD — Q-0x`) | Should | I |

## 12. Constraints, Dependencies and Data

| ID | Item | Type (constraint / dependency / data) | Notes |
|---|---|---|---|
Technical, budget, regulatory and timeline limits; internal, external and third-party dependencies; and, in a line or two, retention, ownership and PII for the entities in §7 (don't redefine them).

## 13. Assumptions

| ID | Assumption | Origin | Impact if wrong | Question |
|---|---|---|---|---|
| A-01 | ... | I | ... | Q-01 or — |

## 14. Risks
Only risks that would change a decision.

| ID | Risk | Likelihood / impact | Mitigation |
|---|---|---|---|

## 15. Open Questions

Say why it matters once: if an assumption covers the question, its *Impact if wrong* (§13) is the reason, so cite it (`A-01`) and don't repeat it here; add a short reason only for a question with no assumption.

| ID | Question | Suggested answer | Assumption meanwhile | Owner |
|---|---|---|---|---|
| Q-01 | ... | ... | A-01 or — (reason, if none) | Product owner |

## Optional sections (include only when they apply)

**Impact on Existing System** — brownfield only: `| Area / component | Impact (new / modified / unaffected) | Notes |`.

**Glossary** — only terms and acronyms a reader wouldn't know; entities, states and roles are already in §7.

**Appendix A: Design inputs from source** — implementation detail the source states (technology, APIs, protocols, libraries, environment variables, file layout, deployment steps) that doesn't belong in a requirement. One cited line each, for the design phase.

| # | Detail (one line) | Source pointer | For (design / runbook / test) |
|---|---|---|---|

**Appendix B: Source requirement** — only when the source has no durable link (pasted text): the original text verbatim.

Omitted (not applicable): <section names>
````
