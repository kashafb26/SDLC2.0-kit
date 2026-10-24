# Health Review Template

````markdown
# Health Review: <project> — <YYYY-MM-DD>

| Field | Value |
|---|---|
| Review ID | HEALTH-<YYYY-MM-DD> |
| Scope | Drift / Dependencies / both · documents reviewed (with versions) · code at <commit> |
| Previous review | HEALTH-<date> / none |
| Detail level | brief / standard / full |
| Checks run | `npm audit --json` (ok / failed: reason) · `npm outdated --json` (…) · … |

## 1. Summary
| Category | High | Medium | Low |
|---|---|---|---|
| Documentation drift | … | … | … |
| Dependencies & security | … | … | … |

2–4 sentences: overall health, the most important finding, and what to fix first.

## 2. Findings Register
| ID | Category | Finding | Evidence (both sides) | Impact | Severity | Effort | Recommended action | Decides | Traces |
|---|---|---|---|---|---|---|---|---|---|
| HF-01 | Drift: docs vs docs | Standards name Web3Forms `botcheck`; SDD retires Web3Forms | STD-SEC-05 (CODING-STANDARDS v0.1) vs SDD ADR-01 | The next spec follows the wrong rule | High | S | Revise STD-SEC-05 via `/coding-standards-generator` | Tech lead | STD-SEC-05, ADR-01 |

Categories: Drift — status/version · docs vs docs · docs vs code · broken trace · open action item; Deps — vulnerability · outdated · runtime EOL · unmaintained · secrets hygiene.

## 3. Planned Work (not drift)
Items documented but not built yet, confirmed as planned in the backlog. Listed so they aren't mistaken for drift.

## 4. Dependency and Security Detail
| Package | Current | Latest / fixed | Advisory (from tool output) | Severity | Direct / transitive |
|---|---|---|---|---|---|
Audits that couldn't run: listed here as **Not checked**, with the reason.

## 5. Follow-up from Previous Reviews and Incidents
| ID | Item | Status (Resolved / Open / Overdue) | Evidence |
|---|---|---|---|

## 6. Recommended Backlog Items
Grouped, backlog-ready items (title, outcome, ACs to verify the fix, traces) for the findings worth fixing now.

## 7. Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|

## 8. Open Questions
| ID | Question | Who decides | Affects findings |
|---|---|---|---|
````
