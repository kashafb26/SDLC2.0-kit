# Discovery Brief Template and Conventions

Follow this structure and order. Keep headings even when a section is short; write one line saying why if there's nothing to record yet.

## Conventions

**IDs** — stable and sequential within the brief:
- `SRC-01` Source (input document, email, ticket set, interview)
- `PAIN-01` Pain point, `GOAL-01` Goal, `MET-01` Success metric
- `PER-01` Persona, `WF-01` Current workflow
- `CON-01` Constraint, `CAND-01` Requirement candidate
- `DEC-01` Decision already made, `A-01` Assumption, `Q-01` Open question, `R-01` Risk

**Evidence** — every finding cites `SRC-xx` (with a pointer such as "email 2026-10-03 from Owner" or "notes §2") or `Interview (YYYY-MM-DD, <role>)`. Short verbatim quotes are encouraged for key statements. Strip personal details from them.

**Confidence** — `Evidence` (stated directly, or by more than one source), `Single source`, `Assumed` (must have an `A-` entry).

**Attribution** — record whose view a finding is (by role). Conflicting views are kept side by side and linked to an open question.

---

## Template

````markdown
# Discovery Brief: <Initiative Name>

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | DISC-<initiative-slug> |
| Initiative | <name> |
| Version | 0.1 (Draft) |
| Status | Draft — discovery in progress |
| Date | <YYYY-MM-DD> |
| Prepared by | <author / "Generated with Claude, to be reviewed"> |
| Discovery mode | Live interview / Interview guide issued / Documents only |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | <date> | <author> | Initial brief from SRC-01..SRC-0n |

**Approvals** (fill in at review; once approved, IDs in this brief are permanent)

| Name | Role | Decision (Approved / Changes requested) | Date |
|---|---|---|---|
| <TBD> | Sponsor / Product owner | Pending | |

## 2. Executive Summary
3–5 sentences: the initiative, the core problem, who it affects, what success looks like, and how ready it is for requirements.

## 3. Sources

| ID | Source | Type | Date | Participants (roles) | Location |
|---|---|---|---|---|---|
| SRC-01 | Kickoff meeting notes | Meeting notes | ... | Owner, Front-desk lead | `path` / link |

## 4. Context and Problem
### 4.1 Current Situation
How things work today and why the initiative is being considered now.
### 4.2 Pain Points

| ID | Pain point | Who experiences it | Frequency / impact (as stated) | Evidence | Confidence |
|---|---|---|---|---|---|
| PAIN-01 | ... | PER-01 | "≈20 calls a day" (SRC-02) / TBD | SRC-01 notes §2 | Evidence |

## 5. Goals and Success Metrics

| ID | Goal | Owner (role) | Evidence |
|---|---|---|---|
| GOAL-01 | ... | Owner | SRC-03 |

| ID | Metric | For goal | Baseline | Target | Evidence |
|---|---|---|---|---|---|
| MET-01 | ... | GOAL-01 | TBD (Q-02) | TBD (Q-02) | ... |

## 6. Stakeholders

| Stakeholder (role) | Interest / what they care about | Influence (High/Med/Low) | Involvement | Evidence |
|---|---|---|---|---|

## 7. Personas

### PER-01: <persona name in the customer's terms>
- **Who:** role, context, how many (if known)
- **Goals:** …
- **Pains:** PAIN-xx, …
- **Behaviours and needs:** channels, skills, constraints (e.g. accessibility)
- **Confidence:** Evidence / Single source / Proto-persona (assumed, A-xx)
- **Evidence:** SRC-xx, Interview …

## 8. Current Workflows

### WF-01: <workflow name>
Actors: … · Trigger: … · Frequency: …

1. Step (actor) — pain points: PAIN-xx
2. …

Optional Mermaid flowchart for longer flows:
```mermaid
flowchart LR
    A[Customer calls] --> B[Front desk checks diary]
```

Desired outcome (not solution): what should be different for the people in this flow.

## 9. Constraints

| ID | Constraint | Type (Budget / Timeline / Technical / Regulatory / Organisational / Other) | Hard or soft | Evidence |
|---|---|---|---|---|

## 10. Scope Statements
### 10.1 Explicitly In Scope
Only what stakeholders stated (cite).
### 10.2 Explicitly Out of Scope
Only what stakeholders excluded (cite). Undecided items go in §16.

## 11. Ideas Raised (not decisions)

| Idea | Raised by (role) | Underlying need | Evidence | Status |
|---|---|---|---|---|
| "Build a mobile app" | Owner | Reduce phone load (PAIN-01) | SRC-01 | Idea; to evaluate in requirements/design |

## 12. Requirement Candidates

### CAND-01: <short title>
- **Problem:** … (PAIN-xx)
- **Personas:** PER-xx · **Goals:** GOAL-xx · **Metrics:** MET-xx
- **Evidence:** SRC-xx, Interview …
- **Known constraints:** CON-xx
- **Blocking questions:** Q-xx
- **Readiness:** Ready for BRD / Needs discovery (what's missing)
- **Next step:** `/brd-generator docs/discovery/DISC-<slug>.md` (CAND-01) or interview <role> about Q-xx

## 13. Decisions Log

| ID | Decision | Made by (role) | Date | Evidence |
|---|---|---|---|---|

## 14. Assumptions Log

| ID | Assumption | Confidence | Impact if wrong | How to validate | Related question |
|---|---|---|---|---|---|
| A-01 | ... | Low/Med/High | ... | Ask <role> / data | Q-01 |

## 15. Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|

## 16. Open Questions

| ID | Question | Ask (role) | Why it matters | Suggested answer | Assumption meanwhile | Blocks |
|---|---|---|---|---|---|---|
| Q-01 | ... | Owner | ... | ... | A-01 or — | CAND-01 |

## 17. Glossary (customer's terms)

| Term (as the customer uses it) | Meaning | Evidence |
|---|---|---|

## Appendix A: Interview Record
For each round, the date, participant (role), and a summary of the questions and answers. Include it only when interviews took place.
````
