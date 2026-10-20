# Runbook Template

Use the sections the chosen size needs. **Lite** uses §1, §3 (as a checklist), §4 (short), §5, §6 and §9. **Full** uses all of them, plus §10 when a change request is asked for.

````markdown
# Runbook: <version> <title>

| Field | Value |
|---|---|
| Runbook ID | RUNBOOK-<version> |
| Size | Lite / Full, because … |
| Release | <version> · scope STORY-xx … · traces SDD-<ref> §9, EST-<ref>, BACKLOG W<n> |
| Target | <env(s)> · window <date/time, TZ / any time> · expected duration <…> |
| Deploy owner / approver | <names / TBD (Q-xx)> |
| Status | Draft — pending review · Readiness: RELEASE-READINESS-<version> (verdict) / not yet checked |

## 1. Overview
What's being released, how it's deployed (mechanism), and the riskiest part.

## 2. Prerequisites and Access
| Item | Needed for | Status / source |
|---|---|---|
| Access to <console/cluster> | STEP-03 | Confirmed / Open (Q-xx) |
| Secrets set: `NAME_ONE`, `NAME_TWO` (names only) | STEP-02 | … |
| Backup verified restorable | STEP-05 | … |

## 3. Pre-Deploy Checks
- [ ] CHK-01 Readiness verdict is Go / Go with conditions (cite)
- [ ] CHK-02 CI green on the release commit
- [ ] CHK-03 …

## 4. Deployment Steps
| ID | Step (who) | Command / action (no secrets) | Verify | Rollback | Duration |
|---|---|---|---|---|---|
| STEP-01 | Set env vars in <host> (Owner) | Add `NAME_ONE`, `NAME_TWO` to Production | Values present (names) in <host> settings | Remove the vars | 5 min |
| STEP-05 | **Irreversible:** run migration 0003 (DBA) | `<migrate command>` | Schema version = 0003; row counts match | **Irreversible.** Restore from backup taken in STEP-04 | 10 min |

Go/no-go checkpoints: list them between steps (e.g. "after STEP-04: confirm the backup").

## 5. Post-Deploy Verification
| ID | Check | Traces (TC / AC) | Expected | Who |
|---|---|---|---|---|
| SMK-01 | … | TC-001, AC-01.1 | … | QA |

## 6. Rollback Plan
- **Triggers:** e.g. error rate > X% for Y min (NFR-xx) / failed SMK-xx / TBD (Q-xx)
- **Decision owner:** …
- **Steps:** RB-01 … in reverse order
- **Data:** what can't be rolled back and how it's handled

## 7. Monitoring and Hypercare
What to watch (dashboards, logs, alerts, inboxes), how often, for how long, and who watches.

## 8. Communication
| When | Who to notify | Channel | Message |
|---|---|---|---|

## 9. Assumptions and Open Questions
| ID | Assumption / question | Affects | Recommendation |
|---|---|---|---|

## 10. Change Request (only if asked)
| Field | Value |
|---|---|
| Change summary | … |
| Risk | Low / Medium / High, because … |
| Impact | users, services, downtime |
| Rollback | §6 summary |
| Testing evidence | RELEASE-READINESS-<version> |
| Window | … |
| Approvers | … |
````
