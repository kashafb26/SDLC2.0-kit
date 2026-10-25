# Status Report Template

## Default RAG criteria (use the engagement's own if it has them)

| Area | Green | Amber | Red |
|---|---|---|---|
| Schedule | Every milestone forecast on or before plan, or no dated plan and the current wave's exit criteria are on track | A milestone at risk, or forecast TBD while a dated milestone is within two reporting periods | A milestone will be missed, or the critical path is blocked with no resolution date |
| Scope | No unapproved changes being worked; change requests decided on time | Change requests pending past their needed-by date, or scope ambiguity affecting current work | Work proceeding on unapproved scope, or scope dispute blocking progress |
| Quality | Done items verified; no open High findings or failing tests on done work | Verification lagging behind build; open Medium findings | Open High findings, failing tests on released or accepted work, or an unresolved incident |
| Risks | No High risks without an owner and mitigation | A High risk with mitigation in progress | A High risk has become an issue, or has no owner |
| Client dependencies | Client actions on time | A client action overdue with a workaround | A client action overdue and blocking the critical path |

**Overall:** the worst area unless the reasons say otherwise, stated explicitly.

## Internal version

````markdown
# Status Report: <engagement> — <period> (INTERNAL)

| Field | Value |
|---|---|
| Report ID | STATUS-<YYYY-MM-DD> |
| Period | <from> to <to> |
| Prepared by | <role> on <date> |
| Overall | 🟢 Green / 🟠 Amber / 🔴 Red — <one-line reason> |
| Evidence gathered | `gh issue list …` (ok / failed: reason) · `git log --since …` · documents read |
| Previous report | STATUS-<date> / none |
| Detail level | brief / standard / full |

## 1. Summary
3–5 sentences: where we are, what changed, the top ask.

## 2. Status by Area
| Area | RAG | Reason (evidence) |
|---|---|---|
| Schedule | | |
| Scope | | |
| Quality | | |
| Risks | | |
| Client dependencies | | |

RAG disagreement (if any): evidence says <x>, <role> says <y> — Q-xx.

## 3. Milestones
| ID | Milestone | Planned | Forecast | Status | Reason / evidence |
|---|---|---|---|---|---|
| MS-02 | Core build on Preview | End of W4 (date TBD) | TBD (no velocity) | At risk | TASK-05.2 blocked on CR-03 |

## 4. Progress This Period
**Done (evidenced)**
| Item | Evidence |
|---|---|
| TASK-01.3 Relay appends a row | PR #41 merged 2026-10-15; TASK-01.8 E2E passed |

**Built, not yet verified** · **In progress** · **Blocked** (on what, since when)

**Reported but not evidenced:** <item> — reported by <role>; evidence needed: <what>.

Progress measure (if computed): <points done> of <points planned> (<basis>).

## 5. Next Period
Planned work, by wave or story, and what it depends on.

## 6. Issues
| ID | Issue | Impact | Owner (role) | Action | Due |
|---|---|---|---|---|---|

## 7. Risks
| ID | Risk | Likelihood / impact | Change since last report | Owner | Mitigation |
|---|---|---|---|---|---|

## 8. Decisions Needed
| ID | Decision | From (role) | Needed by | Impact of delay |
|---|---|---|---|---|

## 9. Client Actions
| ID | Action (CR-) | Due | Status | Impact if late |
|---|---|---|---|---|

## 10. Change Requests
| ID | Title | Status | Decision needed by |
|---|---|---|---|

## 11. Follow-up of Previous Actions
| ID | Action | Owner | Status (Done / Open / Overdue) | Evidence |
|---|---|---|---|---|

## 12. Internal Notes (not in the client version)
Internal-only context: budget or effort burn, team issues, commercial points.

## 13. Withheld from the Client Version
| Item | Why withheld |
|---|---|

## 14. Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|

## 15. Open Questions
| ID | Question | Ask (role) | Affects |
|---|---|---|---|
````

## Client version

Same structure as sections 1–11 (titles without "INTERNAL"), with internal-only content removed and wording kept factual and blame-free. Add at the top, until the user confirms: `Draft — review before sending`.
