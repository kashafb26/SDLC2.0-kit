# Discovery Brief: Harbour Physio Online Booking

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | DISC-harbour-physio |
| Version / status | 1.0 · Approved |
| Date / prepared by | 2026-10-01 · delivery team |
| Discovery mode | Live interview |
| Detail level | standard |

Approvals: `| Practice Manager | Approved | 2026-10-01 |`

## 2. Summary
Harbour Physio takes bookings by phone. The Practice Manager wants patients to book online, get reminders and let the front desk see the diary. Three candidates are ready; payments needs more discovery.

## 3. Sources

| ID | Source | Type | Date | Participants (roles) | Location |
|---|---|---|---|---|---|
| SRC-01 | Requirements specification v0.2 | Document | 2026-09-28 | Practice Manager, engineering | `clinic-booking-spec.md` |
| SRC-02 | Interview round 1 | Interview | 2026-09-30 | Practice Manager | this brief |

## 6. Stakeholders and Personas

| ID | Stakeholder / persona | Interest, goals and pains | Influence | Evidence / confidence |
|---|---|---|---|---|
| PER-01 | Practice Manager | Fewer phone calls; sole approver | High | SRC-02 |
| PER-02 | Patient | Book without phoning; reminders | Med | SRC-01 |
| PER-03 | Front-desk staff | One view of the day; book for phone-ins | Med | SRC-01 |

## 11. Requirement Candidates

| ID | Candidate | Personas | Goals | Blocking questions | Readiness |
|---|---|---|---|---|---|
| CAND-01 | Online booking for patients | PER-02 | Fewer calls | — | Ready for BRD |
| CAND-02 | Appointment reminders | PER-02 | Fewer missed appointments | — | Ready for BRD |
| CAND-03 | Front-desk diary | PER-03 | One view of the day | — | Ready for BRD |
| CAND-04 | Online payment | PER-02 | Pay at booking | Q-01 | Needs discovery (no provider or pricing decided) |

## 12. Decisions Log

| ID | Decision | Made by (role) | Date | Evidence |
|---|---|---|---|---|
| DEC-01 | Online payment is deferred until a provider is chosen | Practice Manager | 2026-09-30 | SRC-02 |

## 14. Open Questions

| ID | Question | Ask (role) | Why it matters | Suggested answer | Assumption meanwhile | Blocks |
|---|---|---|---|---|---|---|
| Q-01 | Which payment provider, and what fee per booking? | Practice Manager | Scope of CAND-04 | Defer | None | CAND-04 |
