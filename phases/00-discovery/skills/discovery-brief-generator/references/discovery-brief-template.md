# Discovery Brief Template and Conventions

One brief covers one initiative. Follow the section order below. A section with nothing to record is **omitted** (don't write a heading to say so) and the rest are numbered consecutively, with no gaps; end the brief with one line, `Omitted (not applicable): <section names>`. The detail levels (`brief`, `standard`, `full`) and the writing rules are in `concise-writing.md`; read it before writing.

## Conventions

**IDs** — stable and sequential within the brief:
- `SRC-01` Source (input document, email, ticket set, interview round)
- `PAIN-01` Pain point, `GOAL-01` Goal, `MET-01` Success metric
- `PER-01` Persona or stakeholder, `WF-01` Current workflow
- `CON-01` Constraint, `CAND-01` Requirement candidate
- `DEC-01` Decision, `A-01` Assumption, `Q-01` Open question, `R-01` Risk

**Evidence** — every finding cites `SRC-xx` with a short pointer ("email 2026-10-03", "notes §2"). Interview rounds are sources: `SRC-03` is "Interview round 2, 2026-10-22, Owner". A short verbatim quote is welcome for a key statement; strip personal details from it.

**Confidence** — the default is `Evidence` (stated directly, or by more than one source). Mark only the exceptions: `Single source`, or `Assumed` (which must have an `A-` entry).

**Attribution** — record whose view a finding is (by role). Conflicting views are kept side by side and linked to an open question.

**Decisions Log** — only decisions that change scope, priority, the solution, a constraint or the approach, with who made them and the evidence. Answers that simply fill a gap are cited as evidence on the finding they support; they are not decisions.

---

## Template

````markdown
# Discovery Brief: <Initiative Name>

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | DISC-<initiative-slug> |
| Version / status | 0.1 · Draft — discovery in progress |
| Date / prepared by | <YYYY-MM-DD> · <author / "Generated with Claude, to be reviewed"> |
| Discovery mode | Live interview / Interview guide issued / Documents only |
| Detail level | brief / standard / full |

Change log — add from the second version: `| Version | Date | Change |`.
Approvals — one row per approver (once approved, IDs are permanent): `| Name / role | Decision | Date |`, `Pending` until decided.

## 2. Summary
At most 5 lines: the initiative, the core problem, who it affects, what success looks like, and how ready it is for requirements.

## 3. Sources

| ID | Source | Type | Date | Participants (roles) | Location |
|---|---|---|---|---|---|
| SRC-01 | Kickoff meeting notes | Meeting notes | ... | Owner, Front-desk lead | `path` / link |

## 4. Context and Problem
At most 8 lines on how things work today and why the initiative is being considered now.

| ID | Pain point | Who experiences it | Frequency / impact (as stated) | Evidence |
|---|---|---|---|---|
| PAIN-01 | ... | PER-01 | "≈20 calls a day" / TBD | SRC-01 |

## 5. Goals and Success Metrics

| ID | Goal | Owner (role) | Metric | Baseline | Target | Evidence |
|---|---|---|---|---|---|---|
| GOAL-01 | ... | Owner | MET-01 ... | TBD (Q-02) | TBD (Q-02) | SRC-03 |

## 6. Stakeholders and Personas

| ID | Stakeholder / persona (customer's terms) | Interest, goals and pains | Influence | Evidence / confidence |
|---|---|---|---|---|
| PER-01 | ... | Goals ...; pains PAIN-xx; needs ... | High / Med / Low | SRC-01 · Proto-persona (A-04) |

## 7. Current Workflows
Only the workflows that matter to the initiative.

### WF-01: <workflow name>
Actors · trigger · frequency. Numbered steps with the actor and the pain point (PAIN-xx) at each. A Mermaid flowchart only when the flow has more than about six steps. Desired outcome (not solution), in a line.

## 8. Constraints

| ID | Constraint | Type (budget / timeline / technical / regulatory / organisational) | Hard or soft | Evidence |
|---|---|---|---|---|

## 9. Scope Statements
**In scope** — only what stakeholders stated (cite). **Out of scope** — only what they excluded (cite). Undecided items go in §14.

## 10. Ideas Raised (not decisions)

| Idea | Raised by (role) | Underlying need | Evidence |
|---|---|---|---|

## 11. Requirement Candidates
A table first, then one short block per candidate. Candidates are coherent problem areas. They all feed **one** BRD as capabilities, so write each so it can be scoped on its own, without restating shared context.

| ID | Candidate | Personas | Goals | Blocking questions | Readiness |
|---|---|---|---|---|---|
| CAND-01 | ... | PER-01 | GOAL-01 | Q-03 | Ready for BRD |

Per candidate: the problem (PAIN-xx), the evidence (SRC-xx), the constraints that apply (CON-xx), and, if not ready, what is missing. Readiness is `Ready for BRD` or `Needs discovery`.

## 12. Decisions Log

| ID | Decision | Made by (role) | Date | Evidence |
|---|---|---|---|---|

## 13. Assumptions

| ID | Assumption | Confidence | Impact if wrong | Validate by | Question |
|---|---|---|---|---|---|

## 14. Open Questions

Say why it matters once: if an assumption covers the question, its *Impact if wrong* (§13) is the reason, so cite it (`A-01`) and don't repeat it here; add a short reason only for a question with no assumption.

| ID | Question | Ask (role) | Suggested answer | Assumption meanwhile | Blocks |
|---|---|---|---|---|---|

## Optional sections (include only when they apply)

**Risks** — only risks that would change a decision: `| ID | Risk | Likelihood / impact | Mitigation |`.

**Glossary** — only customer terms a reader wouldn't know: `| Term (as the customer uses it) | Meaning | Evidence |`. Downstream documents reuse this vocabulary.

**Appendix A: Interview record** — `full` detail only, or when the user asks: for each round, the date, participant (role) and a summary of the questions and answers. By default the sources, findings and Decisions Log carry this.

Omitted (not applicable): <section names>
````
