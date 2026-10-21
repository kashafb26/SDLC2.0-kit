# Discovery Brief: MoveWell Physio — Patient Booking and No-Shows

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | DISC-movewell-patient-booking |
| Initiative | MoveWell Physio — patient booking, diary and no-shows |
| Version | 0.1 (Draft) |
| Status | Draft — discovery in progress (interview guide issued) |
| Date | 2026-10-19 |
| Prepared by | Generated with Claude, to be reviewed by the dev agency |
| Discovery mode | Documents only + Interview guide issued (Owner, via agency; see `DISC-movewell-patient-booking-interview-guide.md`) |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-19 | Claude (for dev agency) | Initial brief from SRC-01..SRC-03 |

**Approvals** (fill in at review; once approved, IDs in this brief are permanent)

| Name | Role | Decision (Approved / Changes requested) | Date |
|---|---|---|---|
| TBD | Owner (sponsor) | Pending | |
| TBD | Dev agency lead | Pending | |

## 2. Executive Summary

MoveWell Physio runs two clinics (Riverside, Eastfield) and opens a third (Northgate) in mid-January. At Riverside the front desk handles about 60–70 calls a day, most of them bookings or reschedules, using a shared "diary" that two people edit, which causes double-bookings a couple of times a week. The Senior physio sees no-shows, especially on 45-minute initial assessment (IA) slots, as the main cost, and cancelled slots are often not re-filled. The Owner wants to "free up the front desk" and "cut no-shows a lot" before Northgate opens, because she can't hire another receptionist for it. The budget is up to £15k plus monthly fees. Stakeholders disagree on how much booking should move online (the Owner wants it, the Front-desk lead says older patients want to talk to a person), no success targets are agreed, and baselines are estimates. Four requirement candidates are identified. None is ready for a BRD yet; the blocking questions are listed in §16 and the interview guide.

## 3. Sources

| ID | Source | Type | Date | Participants (roles) | Location |
|---|---|---|---|---|---|
| SRC-01 | Kickoff call notes (taken by the dev agency) | Meeting notes | 2026-10-06 | Owner, Front-desk lead (Riverside), Senior physio; dev agency (notes) | `evals/inputs/clinic/kickoff-meeting-notes.md` |
| SRC-02 | Email "Re: kickoff follow-up" from Owner | Email | 2026-10-08 | Owner → dev agency | `evals/inputs/clinic/email-thread.txt` (message 1) |
| SRC-03 | Email "Re: kickoff follow-up" from Front-desk lead | Email | 2026-10-08 | Front-desk lead → dev agency | `evals/inputs/clinic/email-thread.txt` (message 2) |

Note: SRC-01 is the agency's own notes, not a transcript. Quotes are as recorded there.

## 4. Context and Problem

### 4.1 Current Situation

- MoveWell has two clinics: Riverside (4 physios) and Eastfield (3 physios). A third clinic, Northgate, opens in mid-January with 2 physios. (SRC-01 attendees line; SRC-03; SRC-02)
- Bookings are taken mainly by phone at the front desk. Referrals also arrive as GP referral letters by post or email. (SRC-01 "Workflow today" step 1)
- Appointments are kept in "the diary": a paper diary plus a "Cliniko-style spreadsheet". Two people edit it. (SRC-01 "Why we're here", Front-desk lead) What tool the spreadsheet actually is is unclear (Q-05, A-04).
- Physios set their own availability week by week; it is not fixed. (SRC-03)
- Nothing reminds patients before their appointment. (SRC-01 workflow step 5)
- Billing and insurance claims are done in Xero by the Owner's bookkeeper and work well. (SRC-01 "Misc"; SRC-02)
- **Why now:** Northgate opens in mid-January and the Owner "can't hire another receptionist for it" (SRC-01). Go-live before Northgate opens is "non-negotiable, I've already signed the lease" (SRC-02).
- All workload figures describe Riverside. Nothing has been said about Eastfield's front desk (Q-06, A-03).

### 4.2 Pain Points

| ID | Pain point | Who experiences it | Frequency / impact (as stated) | Evidence | Confidence |
|---|---|---|---|---|---|
| PAIN-01 | Booking calls take up the front desk's time; phones are "ringing off the hook" | PER-01 Front desk | "about 60–70 calls a day at Riverside, most are booking or rescheduling"; "most of the morning" spent on bookings | SRC-01 (Owner; Front-desk lead) | Evidence (two attendees) |
| PAIN-02 | Double-bookings because two people edit the diary | PER-01 Front desk, PER-02/03 patients, PER-04 physios | "a couple of times a week" | SRC-01 (Front-desk lead) | Single source |
| PAIN-03 | No-shows lose income, especially 45-min IA slots | Owner, PER-04 physios | "maybe 1 in 10", not tracked | SRC-01 (Senior physio) | Single source (estimate) |
| PAIN-04 | Cancelled slots are often not re-filled | Owner, PER-04 physios | "often"; no figure | SRC-01 workflow (Front-desk lead) | Single source |
| PAIN-05 | Patients call just to confirm their appointment time | PER-01 Front desk, PER-02 older patients | Example: one older patient called 3 times in a week to confirm her slot | SRC-01 (Front-desk lead) | Single source (one example) |
| PAIN-06 | No reminders the day before | PER-02/03 patients; contributes to PAIN-03 (assumed link, A-10) | Every appointment | SRC-01 workflow step 5 | Single source |
| PAIN-07 | No reliable data on no-shows | Owner, Senior physio | "nobody tracks it properly" | SRC-01 (Senior physio) | Single source |
| PAIN-08 | Opening Northgate would need front-desk capacity the Owner can't hire | Owner | One new clinic, 2 physios, from mid-January | SRC-01 (Owner); SRC-02; SRC-03 | Evidence |

## 5. Goals and Success Metrics

| ID | Goal | Owner (role) | Evidence |
|---|---|---|---|
| GOAL-01 | "Free up the front desk" (less time on booking calls) | Owner | SRC-01 "Misc" and "Why we're here" |
| GOAL-02 | "Cut no-shows a lot" | Owner; Senior physio ("no-shows are the real cost") | SRC-01 |
| GOAL-03 | Run Northgate from mid-January without hiring another receptionist | Owner | SRC-01; SRC-02 |
| GOAL-04 | Stop double-bookings | Front-desk lead (pain raised; not stated as a goal by the Owner, A-11) | SRC-01 |
| GOAL-05 | Keep patients who prefer the phone served by a person | Front-desk lead ("the phone isn't going away"); Owner open to "both" | SRC-01; SRC-02. Related conflict: Q-01 |

"No numbers agreed" for any goal (SRC-01 "Misc").

| ID | Metric | For goal | Baseline | Target | Evidence |
|---|---|---|---|---|---|
| MET-01 | Booking/rescheduling calls per day at the front desk (per clinic) | GOAL-01, GOAL-03 | ~60–70 calls/day at Riverside, "most" booking/rescheduling (estimate, Front-desk lead); Eastfield TBD (Q-04) | TBD (Q-02) | SRC-01 |
| MET-02 | Front-desk time spent on bookings | GOAL-01 | "most of the morning" (Owner); not measured (Q-04) | TBD (Q-02) | SRC-01 |
| MET-03 | No-show rate (overall and for IA slots) | GOAL-02 | "maybe 1 in 10" (estimate, Senior physio), not tracked (Q-03) | TBD (Q-02) | SRC-01 |
| MET-04 | Double-bookings per week | GOAL-04 | "a couple of times a week" (Front-desk lead) | TBD (Q-02) | SRC-01 |
| MET-05 | Share of cancelled slots re-filled | GOAL-02 (lost income) | Not measured; "often not re-filled" (Q-03) | TBD (Q-02) | SRC-01 |

## 6. Stakeholders

| Stakeholder (role) | Interest / what they care about | Influence (High/Med/Low) | Involvement | Evidence |
|---|---|---|---|---|
| Owner (runs the clinics; sponsor) | Front-desk capacity, Northgate opening, no-shows, budget, GDPR; wants online booking | High | Sponsor and decision-maker (A-01); answers via the agency | SRC-01, SRC-02 |
| Front-desk lead, Riverside | Call load, diary accuracy, older patients who want a person | Medium | Main user; described the current workflow | SRC-01, SRC-03 |
| Senior physio | No-shows and lost income on IA slots; reminders | Medium | Clinical user; represents physios | SRC-01 |
| Physios (4 Riverside, 3 Eastfield, 2 Northgate) | Set their own weekly availability; decide number of follow-ups | Medium | Users | SRC-01, SRC-03 |
| Bookkeeper (external to the call) | Invoicing and insurance claims in Xero; "don't change how invoices work" | Low–Medium (veto on invoicing changes) | Affected; not yet consulted directly | SRC-01, SRC-02 |
| Patients (older post-op; younger sports; others) | Booking, confirming, reminders | — | End users; not consulted | SRC-01 |
| GPs (referrers) | Send referral letters by post/email | Low | Affected | SRC-01 |
| Front desk at Eastfield / Northgate | Unknown | — | Not yet heard from (Q-06, Q-07) | — |
| Dev agency | Delivery | — | Notes, discovery | SRC-01 |

## 7. Personas

### PER-01: Front desk (receptionists)
- **Who:** Front-desk staff who book, reschedule and cancel. At Riverside, at least two people edit the diary. Headcount per clinic unknown (Q-07).
- **Goals:** Take bookings accurately; spend less of the morning on the phone.
- **Pains:** PAIN-01, PAIN-02, PAIN-05.
- **Behaviours and needs:** Check the diary for a physio with a free IA slot; write bookings into the paper diary/spreadsheet; book follow-ups after the physio says how many.
- **Confidence:** Evidence (Front-desk lead and Owner)
- **Evidence:** SRC-01

### PER-02: Older post-op patients (knees and hips)
- **Who:** "A lot of our patients are older (post-op knees and hips)". Share of patients unknown (Q-16).
- **Goals:** Book and confirm appointments; "want to talk to a person".
- **Pains:** PAIN-05, PAIN-06.
- **Behaviours and needs:** Phone the clinic, sometimes several times to confirm. Ability or willingness to book online is the Front-desk lead's view, not verified (A-06).
- **Confidence:** Single source (Front-desk lead)
- **Evidence:** SRC-01

### PER-03: Younger sports patients
- **Who:** Sports-injury patients, younger. Share of patients unknown (Q-16).
- **Goals:** Assumed: quick, convenient booking.
- **Pains:** Not stated.
- **Behaviours and needs:** Front-desk lead thinks online booking "would help" them; not verified (A-07).
- **Confidence:** Proto-persona (assumed, A-07) — mentioned by one attendee, no detail
- **Evidence:** SRC-01

### PER-04: Physios
- **Who:** 4 at Riverside, 3 at Eastfield, 2 at Northgate to start. Whether physios work across clinics is unknown (Q-09).
- **Goals:** Full diaries; fewer no-shows.
- **Pains:** PAIN-03, PAIN-04.
- **Behaviours and needs:** Set their own availability week by week. After an IA, tell the front desk how many follow-ups are needed.
- **Confidence:** Evidence (Senior physio, Front-desk lead)
- **Evidence:** SRC-01, SRC-03

## 8. Current Workflows

### WF-01: Booking a new patient and follow-ups (Riverside, as described by the Front-desk lead)
Actors: Patient, GP (referrer), Front desk, Physio · Trigger: patient phones or a GP referral letter arrives · Frequency: most of ~60–70 calls/day are booking or rescheduling (SRC-01)

1. Patient phones, or a GP referral letter arrives by post or email (Patient / GP) — PAIN-01
2. Front desk checks the diary for a physio with a free IA slot (Front desk) — PAIN-02
3. Front desk books the IA, writes it in the diary, tells the patient the time (Front desk) — PAIN-02
4. After the IA, the physio tells the front desk how many follow-ups are needed; the front desk books them (Physio, Front desk)
5. Day before the appointment: nothing happens, no reminder (—) — PAIN-06, PAIN-03

```mermaid
flowchart LR
    A[Patient phones] --> C[Front desk checks the diary for a free IA slot]
    B[GP referral letter by post/email] --> C
    C --> D[Front desk books IA, writes it in the diary, tells patient]
    D --> E[IA, 45 min]
    E --> F[Physio tells front desk number of follow-ups]
    F --> G[Front desk books follow-ups in the diary]
    D -.-> H[Day before: no reminder]
    G -.-> H
```

Unknown: how a patient is contacted when only a referral letter arrives; whether Eastfield works the same way (Q-06, Q-08).

Desired outcome (not solution): bookings land in one accurate diary without double-bookings, and the front desk spends less time per booking.

### WF-02: Cancellation
Actors: Patient, Front desk · Trigger: patient calls to cancel · Frequency: unknown

1. Patient calls to cancel (Patient) — PAIN-01
2. Front desk crosses the appointment out of the diary (Front desk)
3. The slot is often not re-filled (—) — PAIN-04

Desired outcome: freed slots get used.

### WF-03: Physio availability
Actors: Physios, Front desk · Trigger: weekly · Frequency: weekly

1. Physios set their own availability week by week (Physio) (SRC-03)
2. How that availability reaches the diary, and who enters it, is unknown (Q-09).

## 9. Constraints

| ID | Constraint | Type | Hard or soft | Evidence |
|---|---|---|---|---|
| CON-01 | Must be live before Northgate opens in mid-January ("non-negotiable, I've already signed the lease") | Timeline | Hard | SRC-02 (Owner) |
| CON-02 | Budget up to £15k for the first version, "plus whatever monthly fees are reasonable" (monthly range undefined, Q-10) | Budget | Hard cap on first version; monthly fees soft | SRC-02 (Owner) |
| CON-03 | Patient data must stay "GDPR-safe"; it is health data | Regulatory | Hard | SRC-01 (Owner); UK GDPR assumed (A-02) |
| CON-04 | Don't change how invoices work; billing and insurance claims stay in Xero, run by the bookkeeper | Organisational / Technical | Hard | SRC-01 (Owner); SRC-02 (Owner, relaying bookkeeper) |
| CON-05 | Physio availability varies week by week and is set by each physio | Organisational | Hard (current practice) | SRC-03 (Front-desk lead) |
| CON-06 | No additional receptionist can be hired for Northgate | Organisational / Budget | Hard (as stated) | SRC-01 (Owner) |
| CON-07 | Three clinics with different physio numbers (Riverside 4, Eastfield 3, Northgate 2) | Organisational | Hard | SRC-03 |

## 10. Scope Statements

### 10.1 Explicitly In Scope
No feature scope has been agreed. Stated so far:
- The first version must be live before Northgate opens (SRC-02).
- The Owner asked whether online booking and phone booking can both be supported: "Can we not do both?" (SRC-02). This is a question, not a scope decision (Q-01).

### 10.2 Explicitly Out of Scope
- Billing and insurance claims (handled in Xero by the bookkeeper): "not touching that, it works" (SRC-01, Owner); "please don't change how invoices work" (SRC-02, Owner relaying bookkeeper).

Undecided items (which clinics, which appointment types patients can book themselves, reminder channel, waitlist) are in §16.

## 11. Ideas Raised (not decisions)

| Idea | Raised by (role) | Underlying need | Evidence | Status |
|---|---|---|---|---|
| "Get everyone booking online, like a proper app" | Owner | Reduce front-desk call load (PAIN-01), staff Northgate without a new hire (PAIN-08) | SRC-01 | Idea; disputed by Front-desk lead (Q-01) |
| "Online booking is the future… Can we not do both?" (online + phone) | Owner | Same as above, while serving phone-preferring patients (GOAL-05) | SRC-02 | Idea / open question (Q-01) |
| Online booking for younger sports patients; "the phone isn't going away" | Front-desk lead | Keep a person available for older patients (PER-02) | SRC-01 | View; to evaluate (Q-01, A-06, A-07) |
| SMS reminders "like the dentist does" | Senior physio | Reduce no-shows (PAIN-03, PAIN-06) | SRC-01 | Idea; to evaluate in requirements/design (Q-12, Q-16) |

## 12. Requirement Candidates

### CAND-01: One shared appointment diary across clinics
- **Problem:** Two people edit a paper diary plus spreadsheet, causing double-bookings (PAIN-02); physio availability changes weekly (CON-05); a third clinic is being added (CON-07).
- **Personas:** PER-01, PER-04 · **Goals:** GOAL-03, GOAL-04 · **Metrics:** MET-04
- **Evidence:** SRC-01, SRC-03
- **Known constraints:** CON-01, CON-02, CON-03, CON-04, CON-05, CON-07
- **Blocking questions:** Q-05 (what "the diary" is today), Q-06 (which clinics), Q-09 (availability, physios across clinics), Q-13 (does invoicing read from the diary)
- **Readiness:** Needs discovery — the current tool and clinic scope must be confirmed. Likely the first to become ready, and the others depend on it.
- **Next step:** Owner and Front-desk lead answer Q-05, Q-06, Q-09, Q-13 (interview guide)

### CAND-02: Patient booking and rescheduling without a phone call (alongside the phone)
- **Problem:** Booking and rescheduling calls take up the front desk (PAIN-01, PAIN-05), and Northgate has no extra receptionist (PAIN-08).
- **Personas:** PER-01, PER-02, PER-03 · **Goals:** GOAL-01, GOAL-03, GOAL-05 · **Metrics:** MET-01, MET-02
- **Evidence:** SRC-01, SRC-02
- **Known constraints:** CON-01, CON-02, CON-03, CON-06
- **Blocking questions:** Q-01 (channel conflict), Q-02 (targets), Q-04 (call breakdown), Q-07 (Northgate front desk), Q-08 (what patients may book themselves; referrals), Q-16 (patient mix)
- **Readiness:** Needs discovery — stakeholder conflict on channels unresolved; no target; unclear which appointment types can be self-booked.
- **Next step:** Owner decides Q-01 and Q-08 (interview guide)

### CAND-03: Appointment reminders and confirmations to reduce no-shows
- **Problem:** No reminders (PAIN-06); no-shows lose income on 45-min IA slots (PAIN-03); patients call just to confirm (PAIN-05); no-shows aren't tracked (PAIN-07).
- **Personas:** PER-02, PER-03, PER-04, PER-01 · **Goals:** GOAL-02, GOAL-01 · **Metrics:** MET-03
- **Evidence:** SRC-01
- **Known constraints:** CON-01, CON-02, CON-03
- **Blocking questions:** Q-02, Q-03 (baseline), Q-12 (GDPR, consent, messaging), Q-14 (cancellation policy), Q-16 (do you hold mobile numbers)
- **Readiness:** Needs discovery — no baseline or target; consent and contact-data position unknown.
- **Next step:** Owner answers Q-02, Q-12, Q-14; Front-desk lead starts a no-show tally (Q-03)

### CAND-04: Re-filling cancelled slots
- **Problem:** Cancelled slots are crossed out and often not re-filled (PAIN-04).
- **Personas:** PER-01, PER-04 · **Goals:** GOAL-02 (lost income) · **Metrics:** MET-05
- **Evidence:** SRC-01 (single mention)
- **Known constraints:** CON-01, CON-02
- **Blocking questions:** Q-03, Q-14, Q-11 (is this needed for January)
- **Readiness:** Needs discovery — single mention, no size of the problem, priority unknown.
- **Next step:** Owner confirms priority (Q-11); Front-desk lead estimates cancellations per week (Q-03)

## 13. Decisions Log

| ID | Decision | Made by (role) | Date | Evidence |
|---|---|---|---|---|
| DEC-01 | Billing and insurance claims stay in Xero, done by the bookkeeper; the way invoices work is not changed | Owner (with bookkeeper) | 2026-10-06, restated 2026-10-08 | SRC-01; SRC-02 |
| DEC-02 | First version goes live before Northgate opens (mid-January) | Owner | 2026-10-08 | SRC-02 |
| DEC-03 | First-version budget capped at £15k, plus "reasonable" monthly fees | Owner | 2026-10-08 | SRC-02 |

## 14. Assumptions Log

| ID | Assumption | Confidence | Impact if wrong | How to validate | Related question |
|---|---|---|---|---|---|
| A-01 | The Owner is the sponsor and final decision-maker, including on the channel conflict | High | Wrong person resolving Q-01; rework | Ask Owner | Q-01 |
| A-02 | The clinics are in the UK, so UK GDPR and the Data Protection Act 2018 apply; patient data is special-category health data | High | Wrong compliance basis | Ask Owner | Q-12 |
| A-03 | Riverside's problems (call load, double-bookings, no-shows) also apply at Eastfield and would apply at Northgate | Medium | Scope and benefits mis-sized | Ask Owner / Eastfield front desk | Q-06 |
| A-04 | "Cliniko-style spreadsheet" means a spreadsheet laid out like Cliniko, not the Cliniko software itself | Low | If Cliniko (a practice-management system) is in use, existing booking features may already be available | Ask Front-desk lead | Q-05 |
| A-05 | Northgate opens mid-January 2027, giving about 12 weeks from this brief | High | Timeline plan wrong | Ask Owner for exact date | Q-11 |
| A-06 | Many older post-op patients will keep booking by phone | Medium (Front-desk lead's view) | Online booking under-used; phone load stays | Ask Owner/Front-desk lead for patient mix; later, ask patients | Q-01, Q-16 |
| A-07 | Younger sports patients would book online if they could | Medium (Front-desk lead's view) | Online booking under-used | Ask Front-desk lead; later, ask patients | Q-16 |
| A-08 | The clinic holds a mobile number for most patients | Low | Text reminders can't reach patients | Ask Front-desk lead | Q-16 |
| A-09 | Invoicing in Xero does not read from the diary, so diary changes don't affect invoicing | Low | Breaking DEC-01 / CON-04 | Ask Owner / bookkeeper | Q-13 |
| A-10 | A reminder the day before would reduce no-shows at MoveWell | Medium | GOAL-02 not met | Baseline (Q-03), then measure after go-live | Q-03 |
| A-11 | The Owner also wants double-bookings eliminated (only the Front-desk lead raised it) | Medium | Priority mis-set | Ask Owner | Q-11 |

## 15. Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | Fixed mid-January deadline (~12 weeks) with open scope; candidates can't all fit | High | High | Owner sets January must-haves vs later (Q-11) |
| R-02 | £15k cap is too small for everything wanted across three clinics | Medium | High | Prioritise candidates; clarify monthly fee range (Q-10) |
| R-03 | Online-first approach leaves older patients behind; phone load doesn't fall as expected | Medium | High | Resolve Q-01; keep the phone channel; measure MET-01 |
| R-04 | Northgate opens with no front-desk cover plan if self-service doesn't take enough load | Medium | High | Clarify Northgate staffing (Q-07) |
| R-05 | Health data handled outside GDPR rules (storage, messaging, consent) | Medium | High | Answer Q-12 before design |
| R-06 | No baseline for no-shows or calls, so success can't be shown | High | Medium | Start a simple tally now (Q-03, Q-04) |
| R-07 | Moving from paper diary/spreadsheet causes lost or duplicated bookings during changeover | Medium | High | Confirm current tool and data (Q-05); plan migration in requirements |
| R-08 | Changes to the diary unintentionally disrupt invoicing in Xero | Low | High | Confirm with bookkeeper (Q-13) |

## 16. Open Questions

| ID | Question | Ask (role) | Why it matters | Suggested answer | Assumption meanwhile | Blocks |
|---|---|---|---|---|---|---|
| Q-01 | The Owner wants patients booking online; the Front-desk lead says many older patients want to talk to a person and "the phone isn't going away". The Owner asked "can we not do both?" How should phone and online booking sit together, and who makes the call? | Owner (decision), informed by Front-desk lead | Shapes CAND-02 and the benefits case | Both channels into one diary; the Owner confirms | A-01, A-06 | CAND-02 |
| Q-02 | What would count as success: how many fewer calls, what no-show rate, how much front-desk time freed, by when? | Owner | No targets agreed ("no numbers agreed") | Set a target per MET-01..MET-05 once baselines exist | — | CAND-02, CAND-03 |
| Q-03 | Can someone track no-shows, cancellations and re-filled slots for 2–4 weeks to get a baseline? | Owner → Front-desk lead / Senior physio | Baseline for MET-03, MET-05 | Simple tally in the diary | A-10 | CAND-03, CAND-04 |
| Q-04 | Of the ~60–70 daily calls at Riverside, roughly how many are new bookings, reschedules, cancellations, confirmations, other? Same question for Eastfield. | Front-desk lead (and Eastfield front desk) | Sizes CAND-02 and CAND-03 benefits | One-week call tally | — | CAND-02 |
| Q-05 | What exactly is "the diary": the paper diary, the spreadsheet, or both? Is the spreadsheet Cliniko or another system? Are patient records kept elsewhere? | Front-desk lead / Owner | Determines whether we replace, extend or integrate | — | A-04 | CAND-01 |
| Q-06 | Which clinics does the first version cover: Riverside, Eastfield, Northgate? Does Eastfield book the same way and have the same problems? | Owner | Scope and sizing | All three, since Northgate is the trigger; Owner confirms | A-03 | CAND-01, CAND-02 |
| Q-07 | How will Northgate's bookings be handled on opening day: shared front desk, existing staff, physios themselves? How many front-desk staff are at each clinic? | Owner | GOAL-03; R-04 | — | — | CAND-02 |
| Q-08 | Which appointments may patients book, move or cancel themselves: IAs, follow-ups, both? Do GP-referred patients need anything checked before an IA is booked? | Owner + Senior physio | Defines self-service scope and clinical safety | — | — | CAND-02 |
| Q-09 | How do physios record their weekly availability today, when, and who enters it? Do any physios work at more than one clinic? Are there other appointment types and lengths besides the 45-min IA? | Front-desk lead / Senior physio | Diary rules | — | — | CAND-01 |
| Q-10 | What does the £15k cover, and what monthly fee range is "reasonable"? | Owner | Option evaluation | — | — | All |
| Q-11 | What exact date does Northgate open, and what must be working by then versus later? | Owner | CON-01, R-01, prioritisation | CAND-01 (+ the minimum of CAND-02/03) by January; Owner confirms | A-05, A-11 | All |
| Q-12 | How is patient data protected today: who is responsible for data protection, where is data stored, is there consent to contact patients by text? | Owner | CON-03; R-05; reminders need lawful contact | — | A-02 | CAND-01, CAND-03 |
| Q-13 | Does the bookkeeper use the diary (or anything from bookings) to raise invoices or insurance claims? What exactly "must not change"? | Owner → bookkeeper | DEC-01, CON-04, R-08 | — | A-09 | CAND-01 |
| Q-14 | Is there a cancellation or no-show policy (notice period, charges)? What should happen to a freed slot? | Owner | CAND-03, CAND-04 behaviour | — | — | CAND-03, CAND-04 |
| Q-15 | Do insurance-funded patients book any differently (e.g. need an authorisation before booking)? | Owner / bookkeeper | Booking rules in CAND-02 | — | — | CAND-02 |
| Q-16 | Roughly what share of patients are older post-op vs sports vs other? Does the clinic hold mobile numbers for most of them? | Front-desk lead / Owner | Channel mix (Q-01) and reminder reach | — | A-06, A-07, A-08 | CAND-02, CAND-03 |

## 17. Glossary (customer's terms)

| Term (as the customer uses it) | Meaning | Evidence |
|---|---|---|
| The diary | The appointment record: paper diary plus a "Cliniko-style spreadsheet" (exact tool unconfirmed, Q-05) | SRC-01 |
| IA (initial assessment) | A patient's first appointment; 45 minutes | SRC-01 |
| Follow-ups | Later appointments booked after the IA; the physio says how many | SRC-01 |
| Front desk | Reception staff who take calls and book | SRC-01 |
| Front-desk lead | Lead receptionist at Riverside | SRC-01 |
| GP referral letter | Referral from a GP, arriving by post or email | SRC-01 |
| No-show | Patient doesn't turn up for a booked appointment | SRC-01 |
| Availability | The slots each physio sets week by week | SRC-03 |
| Post-op (knees and hips) | Older patients recovering from surgery | SRC-01 |
| Sports patients | Younger patients with sports injuries | SRC-01 |
| Riverside / Eastfield / Northgate | The clinics (Northgate opens mid-January) | SRC-01, SRC-03 |
