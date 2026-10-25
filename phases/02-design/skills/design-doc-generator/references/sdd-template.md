# SDD Template and Conventions

Follow this structure and order. A section that doesn't apply is **omitted** and the rest are numbered consecutively, with no gaps; end the document with one line, `Omitted (not applicable): <section names>`. The detail levels and writing rules are in `concise-writing.md`; read it before writing.

## Conventions

**IDs** — stable and sequential within the document:
- `COMP-01` Component (new or modified building block: module, service, page, route, job)
- `ADR-01` Architecture decision (inside §6)
- `API-01` Interface (HTTP endpoint, server action, function/module contract, event, webhook)
- `FLOW-01` Key flow (sequence diagram)
- `REQ-01` Extracted requirement, used **only** when there's no BRD (§3)
- `A-01` Assumption, `R-01` Risk, `Q-01` Open Question

BRD IDs (`FR-`, `NFR-`, `TR-`, `RULE-`, `AC-`) are referenced as-is, never renumbered.

**ADR status** — `Accepted` (decided by the user, or an existing project convention: cite it), `Proposed` (your recommendation, awaiting confirmation; link an assumption and question), `Superseded by ADR-xx`.

**Origin tag** — for design elements not directly required: `BRD` (cite ID), `Codebase` (existing pattern; cite the file), `Inferred` (your design choice; assumption listed in §14).

**Don't restate the BRD.** Cite its IDs and Domain Model names; the design adds only what the BRD doesn't say (structure, technology, decisions). Implementation detail the BRD parked in its "Design inputs from source" appendix is decided here, as an ADR or a design element.

**Names** — entity, state and role names come from the BRD's Domain Model exactly. Technical casing and pluralisation are fine (`Booking` → `bookings` table, `BookingStatus` enum). Synonyms are not.

**Diagrams** — Mermaid (`flowchart`, `sequenceDiagram`, `erDiagram`, `stateDiagram-v2`). Label every element with the component, entity or state name used in the text.

---

## Template

````markdown
# Solution Design Document: <Feature / Change Title>

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | SDD-<ref> |
| Version / status | 0.1 · Draft — pending review |
| Date / prepared by | <YYYY-MM-DD> · <author / "Generated with Claude, to be reviewed"> |
| Detail level | brief / standard / full |
| Traces to | <BRD-<ref> vX (status) / "No BRD — see §3"> |

Change log — add from the second version: `| Version | Date | Change |`.

Approvals — one row per approver (e.g. Tech lead / Architect; once approved, IDs are permanent): `| Name / role | Decision | Date |`, `Pending` until decided.

## 2. Overview
### 2.1 Summary
2–4 sentences: what is being built and the shape of the solution.
### 2.2 Goals
What this design achieves, in terms of the BRD's business requirements (cite BR IDs).
### 2.3 Non-goals
Only what the BRD's Out of Scope or the user excluded (cite). Undecided items go in §15.

## 3. Requirements Baseline
- **With a BRD:** link it (path + version) and list the **design drivers**, the NFRs, constraints and rules that most shape the design (cite IDs). Don't restate all requirements; the matrix in §11 covers them.
- **Without a BRD:** the extracted requirements the design traces to:

| ID | Requirement | Priority | Origin |
|---|---|---|---|
| REQ-01 | ... | Must | Source (issue body) / Inferred |

## 4. Current Architecture
How the relevant parts of the system work today: stack, structure, data, auth, integrations, hosting. Cite files. "No existing codebase" if so.

## 5. Architecture Overview (High-Level Design)
### 5.1 Context / Container Diagram
```mermaid
flowchart LR
    User[Visitor] --> App[Next.js app]
    App --> Ext[(External service)]
```
### 5.2 Components

| ID | Component | Responsibility | Technology | New / Modified / Existing | Location | Traces to |
|---|---|---|---|---|---|---|
| COMP-01 | ... | ... | ... | New | `app/...` | FR-01, RULE-02 |

## 6. Key Design Decisions (ADRs)

### ADR-01: <decision title>
- **Status:** Accepted (user, <date>) / Accepted (existing convention: `file`) / Proposed (see A-0x, Q-0x)
- **Context:** the problem and the drivers (cite NFR/constraint IDs).
- **Options considered:** 1) … 2) … 3) … with pros and cons.
- **Decision:** …
- **Consequences:** what this makes easier or harder; follow-ups.

## 7. Detailed Design (Low-Level Design)

### 7.1 Data Model
Entities from the BRD Domain Model (exact names), with fields, types, constraints and relationships. "No persistent data" if applicable.

```mermaid
erDiagram
    Venue ||--o{ Space : has
```

| Entity | Field | Type | Constraints / Notes | Traces to |
|---|---|---|---|---|

Storage technology, migrations and data retention, if relevant.

### 7.2 State Management
For each BRD entity with a lifecycle: how the state is stored (e.g. enum field), and where each `TR-` transition is triggered and enforced.

| TR ID | From → To | Triggered by (COMP/API) | Enforced in | Guards (RULE IDs) | Side effects |
|---|---|---|---|---|---|

### 7.3 Business Rule Enforcement

| RULE ID | Enforced in (COMP) | Mechanism (validation, DB constraint, scheduled job, …) | On violation |
|---|---|---|---|

### 7.4 Interfaces

#### API-01: <name>
- **Type / operation:** e.g. `POST /api/bookings`, server action `createBooking()`, third-party call
- **Caller → provider:** COMP-xx → COMP-yy
- **Auth:** …
- **Request:** fields and types
- **Response:** success shape
- **Errors:** cases → status/code → user-facing behaviour
- **Traces to:** FR-xx, AC-xx.x

### 7.5 Key Flows

#### FLOW-01: <user story / scenario> (US-xx)
```mermaid
sequenceDiagram
    actor U as Visitor
    U->>COMP-01: ...
```
Include the main error paths.

### 7.6 UI Changes
Pages, components and states (loading, empty, error, success) that change. "No UI changes" if applicable.

### 7.7 Integrations
External services: purpose, interface, auth, limits and cost tier, and failure handling.

## 8. Cross-Cutting Concerns
How each relevant NFR is met (cite IDs). One line where a concern isn't affected.
- **Security:** authn/authz, input validation, secrets handling (by name only), data protection
- **Performance and scalability**
- **Reliability and error handling**
- **Observability:** logging, metrics, alerts
- **Accessibility**
- **Privacy and compliance**

## 9. Deployment and Configuration
Environment variables (names only), infrastructure changes, migrations, rollout (feature flags, order of steps), and rollback.

## 10. Impact on Existing System
Brownfield only; omit for a new system.

| File / Module | Change | Notes |
|---|---|---|
| `path/to/file` | Modified / New / Removed | ... |

## 11. Traceability Matrix
Every BRD ID (or REQ- ID) in scope, with no omissions.

| Requirement ID | Design elements | Notes |
|---|---|---|
| FR-01 | COMP-01, API-01, FLOW-01 | |
| RULE-03 | COMP-02 (§7.3) | |
| FR-07 | — | **Gap**: see Q-02 |

## 12. Risks and Technical Debt

| ID | Risk / debt | Likelihood | Impact | Mitigation |
|---|---|---|---|---|

## 13. Dependencies
New libraries and services (with version or tier), and other teams or systems this design depends on.

## 14. Assumptions

| ID | Assumption | Origin | Impact if wrong | Related question / ADR |
|---|---|---|---|---|
| A-01 | ... | Inferred / Unanswered question | ... | Q-01, ADR-02 |

## 15. Open Questions

| ID | Question | Recommended answer | Assumption used meanwhile | Owner |
|---|---|---|---|
| Q-01 | ... | ... | A-01 or — | Tech lead / Product owner |

## 16. Glossary
Only technical terms and acronyms a reader wouldn't know; omit the section if there are none. Domain terms are defined in the BRD; don't repeat them.
````
