# Change Request Template

````markdown
# Change Request CHG-<nn>: <short title>

## 1. Document Control
| Field | Value |
|---|---|
| Change ID | CHG-<nn> |
| Status | Proposed / Approved / Rejected / Withdrawn / Deferred |
| Detail level | brief / standard / full |
| Requested by | <role, organisation> on <date>, via <email / ticket / meeting> (SRC) |
| Prepared by | <role> on <date> |
| Agreed baseline | SOW-<ref> vX · BRD-<ref> vX · SDD-<ref> vX · EST-<ref> vX · BACKLOG-<ref> vX |
| Decision | Pending — <deciders> / <decision> by <role> on <date> via <channel> |

Change log — add from the second version: `| Version | Date | Change |`.

## 2. The Request
What was asked, in the requester's words (short quote) and restated as behaviour. Why it's wanted and by when, if stated.

## 3. Classification
| Ask | Summary | Classification | Evidence (agreed text) | Disposition |
|---|---|---|---|---|
| ASK-1 | Show the thank-you message on mobile | Defect | BRD AC-04.1; SOW DLV-06 | Fix under existing scope: bug on STORY-06 |
| ASK-2 | Send submissions to Slack | New scope | Not in SOW §6.1; not in BRD FRs | Assessed below |

Classifications: **New scope** · **Clarification** · **Defect** (already required by agreed ACs) · **Scoped option** (already listed in the SoW).

## 4. Options and Impact (new scope)
Numbered, so they can't be confused with the SoW's own options. Only alternatives that genuinely exist.

### Option 1: <as asked>
| Area | Impact | Evidence / basis |
|---|---|---|
| Scope | Adds FR-xx (proposed), DLV-xx changes, STORY-xx new | |
| Effort | 5–8 points (comparable: WI-07 = 5) / TBD (spike) | EST anchors §3 |
| Schedule | Affects MS-03, MS-04; shift TBD (no velocity, EST Q-06) | |
| Client dependencies | New CR-xx: provide Slack webhook and channel approval by W3 | |
| Risks | Personal data leaves the store into Slack (privacy); new secret to manage | |
| Tests | New TC-xx for … | |

### Option 2: <reduced> · Option 3: <defer> · Option 4: <swap for existing scope> (as applicable)
…

## 5. Comparison and Recommendation
| Option | Effort | Milestones affected | Key risk | Recommended? |
|---|---|---|---|---|

Recommendation and why. Commercial impact is handled under the commercial agreement; no pricing here.

## 6. Documents to Revise (after approval only)
| Document | Change | Skill |
|---|---|---|
| SOW-<ref> | Change-log row citing CHG-<nn>; DLV/MS updates | `/sow-generator` |

## 7. Decision Needed
| Decider (role) | Must confirm | Needed by |
|---|---|---|

## 8. Claims to Confirm
Statements in the request about agreements, approvals or cost (e.g. "agreed on the call", "no extra cost") that aren't in the agreed documents. Quote, source, and who must confirm.

## 9. Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|

## 10. Open Questions
| ID | Question | Ask (role) | Blocks |
|---|---|---|---|
````

## Change log format (`docs/changes/CHANGE-LOG.md`)

````markdown
# Change Log

| ID | Title | Requested (by, date) | Classification | Status | Decision (by, date, channel) | Incorporated in |
|---|---|---|---|---|---|---|
| CHG-01 | Slack notifications | Client sponsor, 2026-10-20 | New scope | Proposed | Pending | — |
````
