# Business Requirements Document: Venue Booking Management

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | BRD-VEN-112 |
| Project | EventSpace platform |
| Version | 0.1 (Draft) |
| Status | Draft, pending stakeholder review |
| Date | 2026-10-19 |
| Prepared by | Generated with Claude, to be reviewed |
| Source | `phases/01-requirements/skills/brd-generator/evals/inputs/VEN-112-venue-booking-spec.md` (VEN-112, requested by Operations, Venue Partnerships team) |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-19 | Claude (generated) | Initial draft from VEN-112 requirement spec. Clarifying questions could not be asked (non-interactive run): suggested answers are recorded as Assumptions (§15) and the questions stay open in §17. |

## 2. Executive Summary

Organisers book event Spaces by emailing Venue Managers, and Deposits, confirmations and cancellations are tracked in spreadsheets. This has led to 9 double-bookings last quarter. VEN-112 asks for Booking management inside the EventSpace platform. It covers the full Booking lifecycle (Enquiry → Provisional → Confirmed → In Progress → Completed, plus Cancelled, Expired and No-Show), Deposits, tiered cancellation refunds, a first-come-first-served Waitlist, PDF Invoices and a per-Space calendar for Venue Managers. The expected outcome is one system of record for Bookings that prevents double-bookings and enforces the business rules automatically.

## 3. Background and Problem Statement

### 3.1 Current State

- **Business process (Source §1):** Organisers email Venue Managers to book event spaces. Confirmations, Deposits and cancellations are tracked in spreadsheets.
- **System:** Current-state analysis of the EventSpace codebase wasn't possible. The working directory provided for this BRD is empty: no README, docs, manifest or source code. The existing platform's data model, auth/roles, payment capability and notification capability are unknown (see D-01 to D-04 and A-15).

### 3.2 Problem / Opportunity

- Double-bookings happened **9 times last quarter** (Source §1), which damages Organiser trust and Venue relationships.
- Deposit, cancellation and refund decisions are made by hand in spreadsheets, so rules (hold periods, refund tiers) are applied inconsistently and can't be audited.
- When a Space is freed up there's no structured way to offer it to other interested Organisers, so revenue is lost.
- Bringing Booking management into the platform lets the business enforce availability, the lifecycle and the rules in one place.

## 4. Business Objectives and Success Metrics

| ID | Objective | Success Metric / KPI | Target | Origin |
|---|---|---|---|---|
| OBJ-01 | Eliminate double-bookings of Spaces | Number of double-bookings per quarter (baseline: 9 last quarter) | 0 after go-live (TBD, see Q-12 / A-14) | Source §1 (baseline); target Inferred |
| OBJ-02 | Move Booking management off email and spreadsheets | % of Bookings for onboarded Venues managed in the platform | TBD, see Q-12 | Inferred |
| OBJ-03 | Apply Deposit and refund rules consistently | % of Organiser cancellations of Confirmed Bookings whose refund matches RULE-04 | 100% (system-calculated) | Inferred |
| OBJ-04 | Re-let released dates via the Waitlist | % of released dates with a matching Waitlist Entry that are re-booked | TBD, see Q-12 | Inferred |

## 5. Scope

### 5.1 In Scope

- Venues with one or more Spaces (capacity, day rate) and assigning Venue Managers to Venues.
- Booking creation by Organisers for one Space over one or more consecutive dates.
- The full Booking lifecycle: Enquiry, Provisional, Confirmed, In Progress, Completed, Cancelled, Expired, No-Show, with all transitions in §7.3.
- The 72-hour Provisional hold and automatic expiry.
- Deposit calculation (25%) and recording Deposit payment.
- Cancellation by Organiser or Venue Manager with tiered refund calculation.
- Waitlist and Waitlist Entries, with first-come-first-served offers and a 24-hour acceptance window.
- The Venue Manager's override of the Provisional limit (RULE-03 / RULE-07).
- Capacity validation of attendees.
- Invoice generation as **PDF** on completion.
- A calendar of all Bookings per Space for Venue Managers.

### 5.2 Out of Scope

- **Integration with Xero for Invoices.** Invoices are generated as PDF only (Source §5).
- Maintenance "Hold" on a Space. The source is unsure whether it's the same as Provisional (Source §5). It isn't modelled as a separate concept in this draft pending Q-06; it's **not** declared out of scope by the source, so it may come back into scope.
- Payment of the remaining balance beyond the Deposit, and multi-currency pricing. The source doesn't mention them (see Q-08, A-09).

## 6. Stakeholders and Users

| Stakeholder / Persona | Role / Interest | Involvement |
|---|---|---|
| Operations (Venue Partnerships team) | Requester; wants double-bookings eliminated and manual tracking removed | Approver |
| Organiser | Creates Bookings, pays Deposits, cancels, joins the Waitlist, accepts Waitlist offers | User |
| Venue Manager | Manages Bookings for assigned Venues: accepts Enquiries, cancels, marks No-Show, overrides RULE-03, views the calendar | User |
| Finance / accounts (assumed) | Consumes Invoices and refund amounts | Informed (Inferred) |
| Platform administrator (assumed) | Sets up Venues and Spaces and assigns Venue Managers | Maintainer (Inferred, see Q-11) |
| EventSpace engineering team | Builds and maintains the feature | Maintainer |

## 7. Domain Model

All names below are the source's own terms. Some managers call the calendar the "reservation calendar" (Source §5). This BRD uses "calendar of Bookings" so it doesn't imply a separate "Reservation" entity. Ops' "Hold" is **not** treated as a synonym of Provisional (see Q-06).

### 7.1 Entities

| Entity (source name) | Definition (per source) | Key attributes | Origin |
|---|---|---|---|
| Venue | A place that has one or more Spaces and is managed by one or more Venue Managers | Name, assigned Venue Managers | Source §2 |
| Space | A bookable part of a Venue (e.g. "Main Hall", "Terrace") | Name, Venue, capacity, day rate | Source §2 |
| Organiser | The user who creates Bookings and can join the Waitlist | Identity and contact details (Inferred) | Source §2 |
| Venue Manager | The user who manages the Bookings for the Venues they're assigned to | Assigned Venues | Source §2 |
| Booking | An Organiser's booking of one Space for one or more consecutive dates, moving through the lifecycle in §7.3 | Organiser, Space, dates (consecutive), number of attendees, state, total booking value, hold expiry (when Provisional), cancelling party, refund amount | Source §2, §3, §4 |
| Deposit | The payment required before a Booking can be Confirmed: 25% of the total booking value | Booking, amount, paid status/date, refund amount | Source §2, §4 rules 2, 4, 5 |
| Invoice | The document a Booking produces when it's Completed; PDF only in this phase | Booking, amount (see Q-08), PDF file, issue date | Source §2, §3, §5 |
| Waitlist | The queue for a Space and dates that weren't available, which an Organiser can join | Space, dates | Source §2, §4 rule 6 |
| Waitlist Entry | Created when an Organiser joins the Waitlist for a Space and dates; it's offered released dates in first-come-first-served order | Organiser, Space, dates, joined timestamp (FCFS order), offer status, offer expiry (24h) | Source §2, §4 rule 6 |

*Note:* the source describes a Waitlist **offer** (rule 6) but doesn't name it as an entity. In this BRD it's an attribute/state of a Waitlist Entry, not a new entity (A-07).

### 7.2 Relationships

| Entity | Relationship | Entity | Cardinality | Origin |
|---|---|---|---|---|
| Venue | has | Space | 1 → 1..many | Source §2 |
| Venue | is managed by | Venue Manager | many ↔ many (a Venue can have several Venue Managers; a Venue Manager can be assigned to several Venues) | Source §2 ("Venues they are assigned to", "several Venue Managers") |
| Organiser | creates | Booking | 1 → 0..many | Source §2 |
| Booking | is for | Space | many → exactly 1 | Source §2 |
| Booking | covers | date | 1 → 1..many consecutive dates | Source §2 |
| Booking | requires | Deposit | 1 → 1 (before Confirmed) | Source §2 |
| Booking | produces | Invoice | 1 → 0..1 (exactly one when Completed) | Source §2 |
| Organiser | joins | Waitlist (for a Space and dates) | 1 → 0..many | Source §2 |
| Waitlist | contains | Waitlist Entry | 1 → 0..many, ordered by join time | Source §2, §4 rule 6 |
| Waitlist Entry | belongs to | Organiser; Space and dates | many → 1 | Source §2 |
| Waitlist Entry | on accepted offer, creates | Booking (Provisional) | 1 → 0..1 | Source §4 rule 6 |

### 7.3 Lifecycle States and Transitions

**Booking states:** `Enquiry` → `Provisional` → `Confirmed` → `In Progress` → `Completed`; also `Cancelled`, `Expired`, `No-Show`. Terminal states: `Completed`, `Cancelled`, `Expired`, `No-Show`.

| State | Meaning (per source) |
|---|---|
| Enquiry | Created by the Organiser; dates aren't yet reserved |
| Provisional | The Venue Manager has accepted the Enquiry; the dates are held for the Organiser |
| Confirmed | The Deposit has been paid |
| In Progress | The event has started (first booked date reached) |
| Completed | The last booked date has passed; Invoice generated |
| Cancelled | Cancelled by the Organiser or Venue Manager from Enquiry, Provisional or Confirmed |
| Expired | A Provisional Booking whose hold lapsed without a Deposit |
| No-Show | A Confirmed Booking where the Organiser didn't arrive on the first date (marked by the Venue Manager) |

```mermaid
stateDiagram-v2
    [*] --> Enquiry: Organiser creates Booking
    [*] --> Provisional: Organiser accepts Waitlist offer
    Enquiry --> Provisional: Venue Manager accepts Enquiry
    Provisional --> Confirmed: Deposit paid (within 72h)
    Provisional --> Expired: 72h hold lapses without Deposit
    Confirmed --> InProgress: first booked date reached
    InProgress --> Completed: last booked date passed / Invoice generated
    Enquiry --> Cancelled: Organiser or Venue Manager cancels
    Provisional --> Cancelled: Organiser or Venue Manager cancels
    Confirmed --> Cancelled: Organiser or Venue Manager cancels
    Confirmed --> NoShow: Venue Manager marks No-Show
    Completed --> [*]
    Cancelled --> [*]
    Expired --> [*]
    NoShow --> [*]
```

(`InProgress` = In Progress, `NoShow` = No-Show; spaces and hyphens removed for Mermaid syntax only.)

| ID | From state | Trigger / event | To state | Actor | Guard (rule) | Origin |
|---|---|---|---|---|---|---|
| TR-01 | (none) | Organiser creates a Booking for one Space and one or more consecutive dates | Enquiry | Organiser | RULE-08, RULE-09, RULE-13 | Source §2, §3 |
| TR-02 | Enquiry | Venue Manager accepts the Enquiry; dates are held | Provisional | Venue Manager | RULE-03 (unless RULE-07 override), RULE-08, RULE-13, RULE-14, dates available (A-01) | Source §3 |
| TR-03 | Provisional | Deposit is paid | Confirmed | Organiser (payment) / system | RULE-01 (within 72h), RULE-02, RULE-10 | Source §3, §4 |
| TR-04 | Confirmed | First booked date reached | In Progress | System | Q-02 (No-Show timing) | Source §3 |
| TR-05 | In Progress | Last booked date has passed; Invoice is generated | Completed | System | RULE-11 | Source §3 |
| TR-06 | Enquiry | Organiser or Venue Manager cancels | Cancelled | Organiser / Venue Manager | RULE-12, RULE-14 | Source §3 |
| TR-07 | Provisional | Organiser or Venue Manager cancels; held dates released | Cancelled | Organiser / Venue Manager | RULE-12, RULE-14, RULE-06 (release to Waitlist) | Source §3, §4 rule 6 |
| TR-08 | Confirmed | Organiser or Venue Manager cancels; refund calculated; dates released | Cancelled | Organiser / Venue Manager | RULE-04 (Organiser), RULE-05 (Venue Manager), RULE-12, RULE-14, RULE-06 | Source §3, §4 |
| TR-09 | Provisional | 72-hour hold lapses without the Deposit being paid; dates released | Expired | System | RULE-01, RULE-06 | Source §3, §4 rule 1 |
| TR-10 | Confirmed | Venue Manager marks that the Organiser didn't arrive on the first date | No-Show | Venue Manager | RULE-14, RULE-16 | Source §3 |
| TR-11 | (none, from a Waitlist Entry offer) | Offered Organiser accepts the Waitlist offer within 24 hours | Provisional | Organiser | RULE-06, RULE-03 (A-08), RULE-08 | Source §4 rule 6 |

**Waitlist Entry offer handling** (from Source §4 rule 6; the source doesn't name these states, so they're described rather than formalised. See A-07):
waiting → offered (dates released, Entry is first in order) → accepted (creates a Provisional Booking via TR-11), or → passed on (24h elapsed or declined; the offer moves to the next Waitlist Entry).

### 7.4 Business Rules

| ID | Rule (as stated in source) | Applies to | Origin |
|---|---|---|---|
| RULE-01 | A Provisional Booking holds the dates for **72 hours**. If the Deposit isn't paid within 72 hours the Booking becomes Expired and the dates are released. | Booking / TR-03, TR-09 | Source §4 rule 1 |
| RULE-02 | The Deposit is **25% of the total booking value** (day rate × number of dates). | Deposit / TR-03 | Source §4 rule 2 |
| RULE-03 | An Organiser may have at most **2 Provisional Bookings for the same Space on the same date**. | Booking / TR-02, TR-11 | Source §4 rule 3 |
| RULE-04 | Cancellation of a Confirmed Booking by the Organiser: more than 30 days before the first date, Deposit refunded minus a £50 admin fee; 14–30 days before, 50% of the Deposit refunded; less than 14 days before, no refund. | Deposit / TR-08 | Source §4 rule 4 |
| RULE-05 | Cancellation by the Venue Manager always refunds the Deposit in full. | Deposit / TR-06, TR-07, TR-08 | Source §4 rule 5 |
| RULE-06 | When dates are released (Cancelled or Expired), Waitlist Entries for that Space and those dates are offered the dates in **first-come-first-served** order. The offered Organiser has 24 hours to accept, which creates a Provisional Booking for them; otherwise the offer passes to the next Waitlist Entry. | Waitlist Entry / TR-07, TR-08, TR-09, TR-11 | Source §4 rule 6 |
| RULE-07 | A Venue Manager may override RULE-03 (source rule 3) for a specific Organiser. | Booking / TR-02, TR-11 | Source §4 rule 7 |
| RULE-08 | The number of attendees on a Booking must not exceed the Space capacity. | Booking / TR-01, TR-02, TR-11 | Source §4 rule 8 |
| RULE-09 | A Booking is for **one** Space for **one or more consecutive** dates. | Booking / TR-01 | Source §2 |
| RULE-10 | A Booking requires a Deposit before it can be Confirmed. | Booking, Deposit / TR-03 | Source §2, §3 |
| RULE-11 | A Booking produces **one** Invoice when it's Completed; Invoices are generated as PDF only (no Xero integration in this phase). | Invoice / TR-05 | Source §2, §3, §5 |
| RULE-12 | A Booking can be Cancelled only from Enquiry, Provisional or Confirmed, and only by the Organiser or a Venue Manager. | Booking / TR-06, TR-07, TR-08 | Source §3 |
| RULE-13 | An Enquiry doesn't reserve dates; a Provisional Booking holds the dates for the Organiser. | Booking / TR-01, TR-02 | Source §3 |
| RULE-14 | A Venue Manager manages only the Bookings for the Venues they're assigned to. | Booking / TR-02, TR-06, TR-07, TR-08, TR-10 | Source §2 |
| RULE-15 | An Organiser can join the Waitlist for a Space and dates only when that Space isn't available for the requested dates. | Waitlist Entry | Source §2 |
| RULE-16 | No-Show applies only to a Confirmed Booking where the Organiser didn't arrive on the first date, and it's marked by the Venue Manager. | Booking / TR-10 | Source §3 |

### 7.5 Roles and Permissions

| Role (source name) | Can | Cannot | Origin |
|---|---|---|---|
| Organiser | Create a Booking (Enquiry); pay the Deposit; cancel own Booking from Enquiry, Provisional or Confirmed; join the Waitlist when a Space isn't available; accept a Waitlist offer within 24h | Accept an Enquiry; mark No-Show; override RULE-03; act on other Organisers' Bookings (Inferred) | Source §2, §3, §4 |
| Venue Manager | For assigned Venues only: accept Enquiries; cancel Bookings from Enquiry, Provisional or Confirmed (full Deposit refund); mark No-Show; override RULE-03 for a specific Organiser; view the calendar of all Bookings per Space | Manage Bookings for Venues they aren't assigned to | Source §2, §3, §4, §5 |
| System (automated) | Expire Provisional Bookings after 72h; move Confirmed → In Progress → Completed by date; generate Invoices; issue and pass on Waitlist offers | (not applicable) | Source §3, §4 |
| Administrator (not in source) | Set up Venues and Spaces; assign Venue Managers to Venues | (not applicable) | Inferred (A-12, Q-11) |

## 8. Business Requirements

| ID | Business Requirement | Priority | Origin |
|---|---|---|---|
| BR-01 | The business needs Organisers to book Spaces and Venue Managers to manage those Bookings inside the EventSpace platform instead of by email and spreadsheets. | Must | Source §1 |
| BR-02 | The business needs double-bookings of a Space to be prevented. | Must | Source §1 |
| BR-03 | The business needs the Booking lifecycle (Enquiry, Provisional, Confirmed, In Progress, Completed, Cancelled, Expired, No-Show) to be tracked and enforced. | Must | Source §3 |
| BR-04 | The business needs Deposits to be collected before Bookings are Confirmed, and refunds on cancellation to follow the stated policy consistently. | Must | Source §2, §4 rules 2, 4, 5 |
| BR-05 | The business needs dates held but not secured by a Deposit to be released automatically after the hold period. | Must | Source §4 rule 1 |
| BR-06 | The business needs released dates to be offered fairly to Organisers waiting for them. | Must | Source §2, §4 rule 6 |
| BR-07 | The business needs Venue Managers to have visibility of all Bookings for each Space they manage. | Must | Source §5 |
| BR-08 | The business needs an Invoice produced for each Completed Booking. | Must | Source §2, §3, §5 |

## 9. Functional Requirements

### 9.1 Venues, Spaces and Venue Managers

| ID | Requirement | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-01 | The system shall store Venues, each with one or more Spaces, where each Space has a name, a capacity and a day rate. | Must | BR-01 | Source §2 |
| FR-02 | The system shall allow one or more Venue Managers to be assigned to a Venue, and a Venue Manager to be assigned to more than one Venue. | Must | BR-01, RULE-14 | Source §2 |
| FR-03 | The system shall allow a Venue Manager to view and act on only the Bookings for Spaces of Venues they're assigned to. | Must | BR-01, RULE-14 | Source §2 |
| FR-04 | The system shall provide a way for an authorised administrator to create and maintain Venues and Spaces and to manage Venue Manager assignments. | Must | BR-01 | Inferred (A-12) |

### 9.2 Booking creation and Enquiry

| ID | Requirement | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-05 | The system shall allow an Organiser to create a Booking for exactly one Space for one or more consecutive dates, with a number of attendees; the Booking is created in state Enquiry. | Must | BR-01, TR-01, RULE-09 | Source §2, §3 |
| FR-06 | The system shall reject a Booking whose dates aren't consecutive or that covers more than one Space. | Must | TR-01, RULE-09 | Source §2 |
| FR-07 | The system shall reject a Booking (on creation and on any transition into Provisional) when the number of attendees exceeds the Space capacity. | Must | TR-01, TR-02, TR-11, RULE-08 | Source §4 rule 8 |
| FR-08 | The system shall not reserve or hold dates for a Booking in Enquiry; an Enquiry doesn't make a Space unavailable. | Must | TR-01, RULE-13 | Source §3 |
| FR-09 | The system shall calculate and show the total booking value as the Space day rate × number of dates. | Must | BR-04, RULE-02 | Source §4 rule 2 |

### 9.3 Provisional hold

| ID | Requirement | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-10 | The system shall allow a Venue Manager to accept an Enquiry for an assigned Venue, moving the Booking to Provisional and holding its dates for the Organiser. | Must | BR-03, TR-02, RULE-13, RULE-14 | Source §3 |
| FR-11 | The system shall prevent a transition into Provisional that would give an Organiser more than 2 Provisional Bookings for the same Space on the same date, unless a Venue Manager override (FR-12) applies to that Organiser. | Must | TR-02, TR-11, RULE-03 | Source §4 rule 3 |
| FR-12 | The system shall allow a Venue Manager to override the Provisional limit (RULE-03) for a specific Organiser, and shall record who granted the override and when. | Must | TR-02, TR-11, RULE-07 | Source §4 rule 7 (recording: Inferred) |
| FR-13 | The system shall prevent a transition into Provisional when any requested date for that Space is already held or booked by another Booking that holds dates (Provisional, Confirmed or In Progress). | Must | BR-02, TR-02, TR-11 | Inferred from Source §1 (see A-01, Q-01) |
| FR-14 | The system shall record a hold expiry time of 72 hours after the Booking enters Provisional and show it to the Organiser and Venue Manager. | Must | BR-05, RULE-01 | Source §4 rule 1 |
| FR-15 | The system shall automatically move a Provisional Booking to Expired when the Deposit hasn't been paid within 72 hours, and release its dates. | Must | BR-05, TR-09, RULE-01 | Source §3, §4 rule 1 |

### 9.4 Deposit and confirmation

| ID | Requirement | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-16 | The system shall calculate the Deposit as 25% of the total booking value (day rate × number of dates). | Must | BR-04, RULE-02 | Source §4 rule 2 |
| FR-17 | The system shall let the Organiser pay the Deposit (or let it be recorded as paid, per Q-07) for a Provisional Booking whose hold hasn't expired, and on payment move the Booking to Confirmed. | Must | BR-04, TR-03, RULE-01, RULE-10 | Source §3 (payment mechanism: see Q-07, A-06) |
| FR-18 | The system shall not allow a Booking to become Confirmed without a paid Deposit, and shall not accept a Deposit for a Booking that is Expired or Cancelled. | Must | TR-03, RULE-10, RULE-01 | Source §2, §3 |

### 9.5 Event progression, No-Show and Invoice

| ID | Requirement | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-19 | The system shall automatically move a Confirmed Booking to In Progress when its first booked date is reached, unless it's been marked No-Show. | Must | BR-03, TR-04 | Source §3 (No-Show interaction: A-02, Q-02) |
| FR-20 | The system shall allow a Venue Manager of the Venue to mark a Confirmed Booking as No-Show when the Organiser didn't arrive on the first date. | Must | BR-03, TR-10, RULE-14, RULE-16 | Source §3 |
| FR-21 | The system shall prevent a No-Show from being recorded by anyone other than a Venue Manager of that Venue, or from any state other than Confirmed (subject to Q-02). | Must | TR-10, RULE-16 | Source §3 |
| FR-22 | The system shall automatically move an In Progress Booking to Completed once its last booked date has passed. | Must | BR-03, TR-05 | Source §3 |
| FR-23 | The system shall generate exactly one Invoice, as a PDF, when a Booking becomes Completed, and make it available to the Organiser and Venue Managers of the Venue. | Must | BR-08, TR-05, RULE-11 | Source §2, §3, §5 (access: Inferred) |
| FR-24 | The system shall not send Invoices to Xero or any accounting system in this phase. | Must | RULE-11 | Source §5 |

### 9.6 Cancellation and refunds

| ID | Requirement | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-25 | The system shall allow the Organiser of a Booking, or a Venue Manager of its Venue, to cancel the Booking when it's in Enquiry, Provisional or Confirmed, moving it to Cancelled. | Must | BR-03, TR-06, TR-07, TR-08, RULE-12, RULE-14 | Source §3 |
| FR-26 | The system shall prevent cancellation of a Booking in In Progress, Completed, Expired, No-Show or Cancelled. | Must | RULE-12 | Source §3 (A-03, Q-13) |
| FR-27 | When an Organiser cancels a Confirmed Booking, the system shall calculate the Deposit refund from the number of days before the first booked date: more than 30 days, Deposit minus £50 admin fee; 14 to 30 days, 50% of the Deposit; less than 14 days, no refund. | Must | BR-04, TR-08, RULE-04 | Source §4 rule 4 (boundaries: A-04, Q-04) |
| FR-28 | When a Venue Manager cancels a Booking for which a Deposit has been paid, the system shall set the refund to the full Deposit. | Must | BR-04, TR-08, RULE-05 | Source §4 rule 5 |
| FR-29 | The system shall record, for each Cancelled Booking, who cancelled it (Organiser or Venue Manager), when, the state it was cancelled from, and the refund amount. | Must | BR-04, TR-06, TR-07, TR-08 | Inferred (A-10) |
| FR-30 | The system shall release a Booking's held dates when it moves to Cancelled from Provisional or Confirmed, or to Expired. | Must | BR-05, TR-07, TR-08, TR-09, RULE-01, RULE-06 | Source §4 rules 1, 6 |
| FR-31 | The system shall carry out or initiate the refund calculated by FR-27/FR-28 and record its status. | Must | BR-04, RULE-04, RULE-05 | Inferred (mechanism: Q-07, A-06) |

### 9.7 Waitlist

| ID | Requirement | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-32 | When a Space isn't available for an Organiser's requested dates, the system shall allow the Organiser to join the Waitlist for that Space and those dates, creating a Waitlist Entry with a join timestamp. | Must | BR-06, RULE-15 | Source §2 |
| FR-33 | The system shall not allow an Organiser to join the Waitlist for a Space and dates that are available (the Organiser should create a Booking instead). | Should | RULE-15 | Source §2 |
| FR-34 | When dates for a Space are released (FR-30), the system shall offer them to the matching Waitlist Entries for that Space and those dates in first-come-first-served order of join time, one Waitlist Entry at a time. | Must | BR-06, TR-07, TR-08, TR-09, RULE-06 | Source §4 rule 6 (matching of partial dates: A-05, Q-05) |
| FR-35 | The system shall give the offered Organiser 24 hours to accept the offer, and notify them of the offer and its deadline. | Must | BR-06, RULE-06 | Source §4 rule 6 (notification: Inferred) |
| FR-36 | When the offered Organiser accepts within 24 hours, the system shall create a Provisional Booking for that Organiser for that Space and those dates, with a new 72-hour hold, subject to RULE-03 and RULE-08. | Must | BR-06, TR-11, RULE-06, RULE-01, RULE-03, RULE-08 | Source §4 rule 6 (hold start and rule checks: A-08, Q-05) |
| FR-37 | When the offered Organiser doesn't accept within 24 hours (or declines), the system shall pass the offer to the next Waitlist Entry in order, and leave the dates available if there are no further Entries. | Must | BR-06, RULE-06 | Source §4 rule 6 (decline/no Entries: Inferred) |
| FR-38 | The system shall allow an Organiser to view and leave their Waitlist Entries. | Should | BR-06 | Inferred |

### 9.8 Calendar, notifications and audit

| ID | Requirement | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-39 | The system shall provide Venue Managers with a calendar of all Bookings per Space for their assigned Venues, showing each Booking's dates, Organiser and state. | Must | BR-07, RULE-14 | Source §5 |
| FR-40 | The system shall notify the Organiser when their Booking changes state (Provisional, Confirmed, Cancelled, Expired, No-Show, Completed with Invoice) and shortly before a Provisional hold expires. | Should | BR-01, BR-05 | Inferred (A-11) |
| FR-41 | The system shall notify the Venue Managers of a Venue when an Enquiry is created, and when a Booking is Confirmed, Cancelled or Expired. | Should | BR-01 | Inferred (A-11) |
| FR-42 | The system shall keep an audit history of every Booking state transition, recording the from-state, to-state, actor (user or system) and timestamp. | Should | BR-03, BR-04 | Inferred (A-10) |

## 10. User Stories and Acceptance Criteria

### US-01: Set up Venues, Spaces and Venue Managers
As an administrator, I want to set up Venues with their Spaces and assign Venue Managers so that Bookings can be made and managed. *(Traces to FR-01, FR-02, FR-03, FR-04)*

- **AC-01.1** Given a Venue with Spaces "Main Hall" (capacity 200, day rate £1,000) and "Terrace", when the Venue is viewed, then both Spaces are listed with their capacity and day rate.
- **AC-01.2** Given Venue Managers VM-A and VM-B are both assigned to Venue X, when either signs in, then each can see and manage Bookings for Venue X's Spaces. *(RULE-14)*
- **AC-01.3** Given VM-A isn't assigned to Venue Y, when VM-A tries to view or act on a Booking for a Space of Venue Y, then access is denied. *(RULE-14)*

### US-02: Make an Enquiry
As an Organiser, I want to request a Space for one or more consecutive dates so that the Venue Manager can consider my Booking. *(Traces to FR-05, FR-06, FR-07, FR-08, FR-09)*

- **AC-02.1** Given a Space with day rate £1,000, when an Organiser creates a Booking for 3 consecutive dates with attendees within capacity, then a Booking in state Enquiry is created with total booking value £3,000. *(TR-01, RULE-09)*
- **AC-02.2** Given an Organiser selects non-consecutive dates or two Spaces, when they submit, then the Booking is rejected with an explanation. *(RULE-09)*
- **AC-02.3** Given a Space with capacity 100, when an Organiser submits a Booking with 120 attendees, then the Booking is rejected with a capacity error. *(RULE-08)*
- **AC-02.4** Given a Booking in Enquiry for dates D1–D2, when another Organiser checks availability for the same Space and dates, then the dates are still shown as available. *(RULE-13)*

### US-03: Accept an Enquiry (Provisional hold)
As a Venue Manager, I want to accept an Enquiry so that the dates are held for the Organiser while they pay the Deposit. *(Traces to FR-10, FR-11, FR-13, FR-14)*

- **AC-03.1** Given a Booking in Enquiry for an assigned Venue whose dates are free, when the Venue Manager accepts it, then it moves to Provisional, its dates are held, and a hold expiry 72 hours later is recorded. *(TR-02, RULE-13, RULE-01)*
- **AC-03.2** Given an Organiser already has 2 Provisional Bookings for Space S on date D and no override, when a Venue Manager tries to accept a third Enquiry from that Organiser for S on D, then the transition is blocked with a message citing the limit. *(RULE-03)*
- **AC-03.3** Given a Booking in Enquiry whose attendees exceed the Space capacity (for example, after a capacity change), when the Venue Manager tries to accept it, then the transition is blocked. *(RULE-08)*
- **AC-03.4** Given date D for Space S is already held by another Organiser's Provisional or Confirmed Booking, when a Venue Manager tries to accept an overlapping Enquiry, then the transition is blocked. *(TR-02; A-01)*
- **AC-03.5** Given a Venue Manager isn't assigned to the Booking's Venue, when they try to accept the Enquiry, then access is denied. *(RULE-14)*

### US-04: Override the Provisional limit
As a Venue Manager, I want to override the 2-Provisional limit for a specific Organiser so that trusted Organisers can hold more options. *(Traces to FR-11, FR-12)*

- **AC-04.1** Given a Venue Manager has granted an override for Organiser O, when an Enquiry from O would become a third Provisional Booking for Space S on date D, then the transition to Provisional is allowed. *(RULE-07, RULE-03, TR-02)*
- **AC-04.2** Given an override is granted, when it's saved, then the granting Venue Manager, the Organiser and the timestamp are recorded. *(RULE-07)*
- **AC-04.3** Given Organiser P has no override, when P's Booking would exceed the limit, then it's still blocked. *(RULE-03, RULE-07)*

### US-05: Pay the Deposit and confirm
As an Organiser, I want to pay the Deposit so that my Booking is Confirmed. *(Traces to FR-16, FR-17, FR-18)*

- **AC-05.1** Given a Provisional Booking for 2 dates at £1,000 day rate, when the Deposit is shown, then it's £500 (25% of £2,000). *(RULE-02)*
- **AC-05.2** Given a Provisional Booking 70 hours into its hold, when the Deposit is paid, then the Booking moves to Confirmed. *(TR-03, RULE-01, RULE-10)*
- **AC-05.3** Given a Booking in Enquiry, Expired or Cancelled, when anyone tries to confirm it or pay a Deposit, then it's rejected. *(RULE-10, RULE-01)*

### US-06: Expire unpaid holds
As the business, I want unpaid Provisional holds to expire automatically so that Spaces aren't blocked indefinitely. *(Traces to FR-14, FR-15, FR-30)*

- **AC-06.1** Given a Provisional Booking whose Deposit hasn't been paid, when 72 hours have elapsed since it became Provisional, then it moves to Expired and its dates are released. *(TR-09, RULE-01)*
- **AC-06.2** Given a Booking has Expired and Waitlist Entries exist for the same Space and dates, when it expires, then the first Waitlist Entry is offered the dates. *(TR-09, RULE-06)*

### US-07: Event progresses and completes with Invoice
As the business, I want Bookings to progress automatically through the event and produce an Invoice so that billing happens without manual tracking. *(Traces to FR-19, FR-22, FR-23, FR-24)*

- **AC-07.1** Given a Confirmed Booking that hasn't been marked No-Show, when its first booked date is reached, then it moves to In Progress. *(TR-04)*
- **AC-07.2** Given an In Progress Booking, when its last booked date has passed, then it moves to Completed and exactly one PDF Invoice is generated for it. *(TR-05, RULE-11)*
- **AC-07.3** Given a Completed Booking with an Invoice, when the completion job runs again, then no second Invoice is created. *(RULE-11)*
- **AC-07.4** Given an Invoice is generated, when the process finishes, then nothing is sent to Xero. *(RULE-11)*

### US-08: Mark No-Show
As a Venue Manager, I want to mark a Booking as No-Show when the Organiser doesn't arrive on the first date, so that the record reflects what happened. *(Traces to FR-20, FR-21)*

- **AC-08.1** Given a Confirmed Booking at an assigned Venue whose Organiser didn't arrive on the first date, when the Venue Manager marks No-Show, then it moves to No-Show. *(TR-10, RULE-16; timing relative to TR-04 per A-02)*
- **AC-08.2** Given an Organiser or an unassigned Venue Manager, when they try to mark No-Show, then it's rejected. *(RULE-16, RULE-14)*
- **AC-08.3** Given a Booking in Enquiry or Provisional, when a Venue Manager tries to mark No-Show, then it's rejected. *(RULE-16)*

### US-09: Organiser cancels a Booking
As an Organiser, I want to cancel my Booking and get the right refund so that I'm treated according to the published policy. *(Traces to FR-25, FR-26, FR-27, FR-29, FR-30, FR-31)*

- **AC-09.1** Given an Organiser's Booking in Enquiry, when they cancel it, then it moves to Cancelled with no refund due. *(TR-06, RULE-12)*
- **AC-09.2** Given an Organiser's Provisional Booking, when they cancel it, then it moves to Cancelled and its held dates are released. *(TR-07, RULE-12, RULE-06)*
- **AC-09.3** Given a Confirmed Booking with a £500 Deposit and a first date 45 days away, when the Organiser cancels, then it moves to Cancelled and the refund is £450 (Deposit minus £50 admin fee). *(TR-08, RULE-04)*
- **AC-09.4** Given a Confirmed Booking with a £500 Deposit and a first date 20 days away, when the Organiser cancels, then the refund is £250 (50%). *(TR-08, RULE-04)*
- **AC-09.5** Given a Confirmed Booking with a first date 10 days away, when the Organiser cancels, then the refund is £0. *(TR-08, RULE-04)*
- **AC-09.6** Given a first date exactly 30 days away and, separately, exactly 14 days away, when the Organiser cancels, then the refund is 50% of the Deposit in both cases. *(RULE-04; boundary per A-04)*
- **AC-09.7** Given a Booking in In Progress, Completed, Expired, No-Show or Cancelled, when the Organiser tries to cancel, then it's rejected. *(RULE-12)*

### US-10: Venue Manager cancels a Booking
As a Venue Manager, I want to cancel a Booking at my Venue so that I can handle Venue-side problems, with the Organiser fully refunded. *(Traces to FR-25, FR-28, FR-29, FR-30)*

- **AC-10.1** Given a Confirmed Booking with a £500 Deposit and a first date 5 days away, when a Venue Manager of the Venue cancels it, then it moves to Cancelled and the refund is £500. *(TR-08, RULE-05)*
- **AC-10.2** Given a Booking in Enquiry or Provisional, when a Venue Manager of the Venue cancels it, then it moves to Cancelled. *(TR-06, TR-07, RULE-12)*
- **AC-10.3** Given any cancellation, when it completes, then the cancelling party, time, previous state and refund amount are recorded. *(RULE-04, RULE-05)*

### US-11: Join the Waitlist
As an Organiser, I want to join the Waitlist when a Space isn't available for my dates so that I can get them if they're released. *(Traces to FR-32, FR-33, FR-38)*

- **AC-11.1** Given Space S is held by a Provisional or Confirmed Booking on dates D1–D2, when an Organiser requests S for D1–D2, then they're offered the option to join the Waitlist, and doing so creates a Waitlist Entry with a join timestamp. *(RULE-15)*
- **AC-11.2** Given Space S is available on the requested dates, when an Organiser tries to join the Waitlist, then they're directed to create a Booking instead. *(RULE-15)*

### US-12: Receive and accept a Waitlist offer
As a waitlisted Organiser, I want to be offered released dates in turn and have 24 hours to accept so that the process is fair. *(Traces to FR-34, FR-35, FR-36, FR-37)*

- **AC-12.1** Given Waitlist Entries E1 (joined first) and E2 for Space S and dates D1–D2, when those dates are released by a cancellation or expiry, then E1's Organiser is offered them first, with a 24-hour deadline. *(RULE-06, TR-07, TR-08, TR-09)*
- **AC-12.2** Given E1's Organiser accepts within 24 hours, when they accept, then a Provisional Booking is created for them with a 72-hour hold, and E2 isn't offered the dates. *(TR-11, RULE-06, RULE-01)*
- **AC-12.3** Given E1's Organiser doesn't accept within 24 hours, when the 24 hours elapse, then the offer passes to E2. *(RULE-06)*
- **AC-12.4** Given accepting the offer would breach the Provisional limit or capacity, when E1's Organiser accepts, then the acceptance is blocked and the offer handling follows Q-05. *(RULE-03, RULE-08, TR-11)*

### US-13: Calendar of Bookings per Space
As a Venue Manager, I want a calendar of all Bookings per Space so that I can see availability and avoid conflicts. *(Traces to FR-39)*

- **AC-13.1** Given Bookings in various states for Space S at an assigned Venue, when the Venue Manager opens S's calendar, then every Booking is shown on its dates with its Organiser and state.
- **AC-13.2** Given a Venue Manager isn't assigned to a Venue, when they try to open the calendar for its Spaces, then access is denied. *(RULE-14)*

## 11. Non-Functional Requirements

| ID | Category | Requirement | Priority | Origin |
|---|---|---|---|---|
| NFR-01 | Reliability / Data integrity | The system shall make the availability check and the date hold for a transition into Provisional atomic, so that two concurrent acceptances can't hold the same Space and date. | Must | Inferred from Source §1 (double-bookings) |
| NFR-02 | Reliability | Time-based transitions (Expired at 72h, In Progress, Completed, Waitlist offer lapse at 24h) shall run within 5 minutes of their due time, and shall not be lost or duplicated if the system restarts. | Must | Inferred (5-minute tolerance: A-13, Q-12) |
| NFR-03 | Correctness | Monetary amounts (total booking value, Deposit, refunds, Invoice) shall be calculated in GBP to 2 decimal places, with rounding rules documented. | Must | Inferred (£ from Source §4 rule 4; A-09) |
| NFR-04 | Correctness | Date-based rules (hold expiry, first/last booked date, refund day counts) shall be evaluated in the Venue's local time zone. | Must | Inferred (A-04) |
| NFR-05 | Security | Only the owning Organiser, Venue Managers assigned to the Venue, and administrators shall be able to view or change a Booking, Deposit or Invoice. | Must | Source §2 (RULE-14); Organiser restriction Inferred |
| NFR-06 | Auditability | State transitions, overrides (RULE-07), refunds and Invoice generation shall be retained in an audit history for at least the financial record retention period. | Should | Inferred (A-10) |
| NFR-07 | Privacy / Compliance | Organiser personal data shall be handled under UK GDPR, used only for Booking, Waitlist and invoicing purposes. | Must | Inferred (UK context from £) |
| NFR-08 | Accessibility | Organiser- and Venue-Manager-facing screens (Booking, Waitlist, calendar) shall meet WCAG 2.1 AA. | Should | Inferred |
| NFR-09 | Usability | The calendar shall show Booking state so that held dates (Provisional) can be told apart from Confirmed and In Progress at a glance. | Should | Inferred |

## 12. Data Requirements

- **New data stored:** Venues, Spaces (capacity, day rate), Venue Manager assignments, Bookings (dates, attendees, state, hold expiry, cancellation details), Deposits (amount, payment and refund status), Invoices (PDF files), Waitlist and Waitlist Entries (join time, offer status and expiry), RULE-07 overrides, and the transition audit history.
- **Personal data:** Organiser and Venue Manager identity and contact details; payment references if Deposits are taken online (card data must not be stored by the platform if a payment provider is used, see D-02).
- **Price snapshot:** the day rate used for the total booking value and Deposit should be captured on the Booking when it's created or accepted, so later rate changes don't alter existing Bookings (A-09, Q-08).
- **Retention:** Bookings, Deposits, refunds and Invoices are financial records; their retention period is to be set by Finance (Q-12). Waitlist Entries can be purged after their dates have passed (Inferred).
- **Ownership:** Operations (Venue Partnerships) owns Venue and Space data; Booking data is shared between the Organiser and the Venue's Venue Managers.

## 13. Impact on Existing System

Current-state analysis wasn't possible: the project directory supplied is empty, so impacts are described at the level of capability, not files.

| Area / Component | Impact | Notes |
|---|---|---|
| Venue / Space data | New or Modified | Unknown whether the platform already stores Venues and Spaces (D-01) |
| Users and roles (Organiser, Venue Manager) | New or Modified | Needs the Venue Manager ↔ Venue assignment and role-based access (D-01) |
| Booking lifecycle and scheduler | New | Time-based transitions and Waitlist offers need a reliable scheduler (NFR-02) |
| Payments (Deposit, refunds) | New | Depends on Q-07 / D-02 |
| Notifications | New or Modified | Depends on D-03 |
| Invoice PDF generation | New | PDF only; no Xero (Source §5) |
| Venue Manager calendar UI | New | Calendar of Bookings per Space |
| Existing spreadsheets / email process | Replaced | Migration of in-flight Bookings: see Q-12 |

## 14. Dependencies and Constraints

### 14.1 Dependencies

| ID | Dependency | Type (internal/external/third-party) | Notes |
|---|---|---|---|
| D-01 | Existing EventSpace user accounts, roles and Venue data | Internal | Not visible; codebase unavailable |
| D-02 | Payment provider for Deposits and refunds (if paid online) | Third-party | Depends on Q-07 |
| D-03 | Email / notification service | Internal or third-party | Needed for FR-35, FR-40, FR-41 |
| D-04 | PDF generation capability | Internal or third-party | For FR-23 |
| D-05 | Finance input on Invoice content and retention | Internal | Q-08, Q-12 |

### 14.2 Constraints

- Invoices are generated as **PDF only**; Xero integration is out of scope for this phase (Source §5).
- Business rule values are fixed by the source: a 72-hour hold, a 25% Deposit, a limit of 2 Provisional Bookings, refund tiers at 30 and 14 days, a £50 admin fee and a 24-hour Waitlist offer window (Source §4).
- Currency is GBP (£) (Source §4 rule 4).

## 15. Assumptions

These were all made because clarifying questions couldn't be asked in this run. Each one uses the suggested answer to a question in §17.

| ID | Assumption | Origin | Impact if wrong | Related question |
|---|---|---|---|---|
| A-01 | A Provisional hold is exclusive: while a Space-date is held by a Provisional, Confirmed or In Progress Booking, no other Booking can enter Provisional for it (FR-13). RULE-03 is still enforced literally per Organiser, Space and date. | Unanswered question | If Provisional holds aren't exclusive (several Organisers can hold the same date and the first Deposit wins), FR-13, AC-03.4, NFR-01 and the Waitlist "not available" definition all change | Q-01 |
| A-02 | A Booking moves to In Progress on its first booked date, but a Venue Manager can still mark No-Show on that first date (the transition to In Progress is applied after the first date ends, or No-Show is also allowed from In Progress on the first date). | Unanswered question | The state machine and the scheduler timing for TR-04 / TR-10 would change | Q-02 |
| A-03 | A Venue Manager declines an unwanted Enquiry by cancelling it (Enquiry → Cancelled); no separate "Rejected" state is added. | Unanswered question | A new state and transition would be needed | Q-03 |
| A-04 | Refund tiers count calendar days from the cancellation date to the first booked date in the Venue's time zone; "more than 30" means 31 or more, "14–30" includes both 14 and 30, and "less than 14" means 13 or fewer. If the Deposit is less than £50, the refund in the top tier is £0, not negative. | Unanswered question | Refunds at the boundaries would be wrong | Q-04 |
| A-05 | A Waitlist Entry is offered released dates only when **all** its requested dates are released for that Space; partial releases aren't offered. | Unanswered question | Waitlist matching logic (FR-34) changes | Q-05 |
| A-06 | Deposits are paid online through a payment provider, and refunds are initiated through the same provider. | Unanswered question | If Deposits are recorded manually by Venue Managers, FR-17 and FR-31 change and D-02 disappears | Q-07 |
| A-07 | A Waitlist offer is modelled as status fields on the Waitlist Entry (waiting / offered / accepted / passed on), not as a separate entity. | Inferred | A design detail only; it doesn't change requirements | — |
| A-08 | Accepting a Waitlist offer creates a Provisional Booking directly (no Venue Manager acceptance needed), starts a new 72-hour hold, and is subject to RULE-03 and RULE-08. | Unanswered question | Changes TR-11 guards and the hold start | Q-05 |
| A-09 | The Invoice is for the total booking value (day rate × dates) and shows the Deposit already paid; prices are in GBP; the day rate is captured on the Booking when it becomes Provisional. | Unanswered question | Invoice content and pricing would need rework | Q-08 |
| A-10 | Recording the cancelling party, refund amounts and the transition audit history is needed for finance and disputes. | Inferred | Lower: would cut FR-29, FR-42, NFR-06 | — |
| A-11 | Organisers and Venue Managers need notifications for state changes, hold expiry and Waitlist offers (the 24-hour offer can't work without one). | Inferred | Lower: FR-40, FR-41 could be dropped, but FR-35 still needs a notification | Q-10 |
| A-12 | An administrator role (for example, Operations) sets up Venues and Spaces and assigns Venue Managers. | Unanswered question | Ownership of setup screens changes | Q-11 |
| A-13 | A tolerance of 5 minutes for time-based transitions is acceptable. | Inferred | NFR-02 target changes | Q-12 |
| A-14 | The success target for double-bookings is 0 per quarter after go-live. | Inferred | OBJ-01 target changes | Q-12 |
| A-15 | The EventSpace platform already has user accounts for Organisers and Venue Managers; the codebase wasn't available to confirm this. | Inferred (no codebase) | Additional account and role work would be needed | — |
| A-16 | The ops team's maintenance "Hold" isn't the same thing as Provisional and isn't modelled in this BRD. | Unanswered question | If it's needed, a way to block Space dates without a Booking must be added | Q-06 |
| A-17 | When a Booking becomes No-Show, the Deposit is retained (no refund), no Invoice is generated, and the remaining dates aren't released to the Waitlist. | Unanswered question | Refund, Invoice and Waitlist behaviour for No-Show would change | Q-09 |

## 16. Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | RULE-03 conflicts with exclusive date holds (Q-01); building the wrong model would let double-bookings continue or block valid Bookings | High | High | Resolve Q-01 before design; NFR-01 atomic hold |
| R-02 | Scheduler failures leave Bookings un-expired or offers un-passed, blocking Spaces | Medium | High | NFR-02; monitoring and idempotent jobs |
| R-03 | Refund boundary or rounding disputes with Organisers | Medium | Medium | Confirm Q-04; show the refund amount before the Organiser confirms cancellation |
| R-04 | No-Show and In Progress timing conflict (Q-02) causes inconsistent states | Medium | Medium | Resolve Q-02; enforce in the state machine |
| R-05 | The "Hold" vs Provisional terminology confusion leads ops to misuse Provisional for maintenance | Medium | Medium | Resolve Q-06; train users on terms |
| R-06 | In-flight Bookings held in spreadsheets at go-live are double-booked during migration | Medium | High | Plan a migration/cut-over (Q-12) |
| R-07 | Waitlist offers aren't seen within 24 hours, so dates go unused | Medium | Low | Notifications (FR-35); reminders |

## 17. Open Questions

All of these were clarifying questions that couldn't be asked in this non-interactive run. Q-01 to Q-08 were the batch to ask before writing; the rest would have gone straight to Open Questions.

| ID | Question | Why it matters | Suggested answer | Assumption used meanwhile | Owner |
|---|---|---|---|---|---|
| Q-01 | Rule 3 lets an Organiser have up to 2 Provisional Bookings for the same Space on the same date, but §3 says a Provisional Booking "holds" the dates. Can two Provisional Bookings (same or different Organisers) exist for the same Space and date? If so, what happens when one pays the Deposit? | It defines what "held" and "available" mean, the double-booking guard and the Waitlist trigger; it's the core of BR-02 | Holds are exclusive across Organisers; clarify what rule 3 is meant to limit | A-01 | Operations (Venue Partnerships) |
| Q-02 | A Confirmed Booking becomes In Progress when the first date is reached, but No-Show is marked on a Confirmed Booking on the first date. When exactly can a Venue Manager mark No-Show, and which state does the Booking leave? | Defines the TR-04 / TR-10 timing; as written they conflict | Allow No-Show during the first date; apply In Progress once the first date ends or once the Venue Manager confirms arrival | A-02 | Operations |
| Q-03 | Can a Venue Manager decline an Enquiry? The lifecycle has no "Rejected" state. | Without one, declines are recorded as cancellations | Use Cancelled by the Venue Manager, with a reason | A-03 | Operations |
| Q-04 | How are refund tier boundaries counted (calendar days, time zone, is exactly 30 or exactly 14 days in the 50% tier)? What if the Deposit is less than £50? | Determines refund amounts at the edges | Calendar days in Venue time; 14 and 30 inclusive in the 50% tier; minimum refund £0 | A-04 | Operations / Finance |
| Q-05 | Waitlist matching: are partial date releases offered? Does accepting an offer skip Venue Manager acceptance, start a new 72h hold, and is it subject to rule 3 and capacity? What happens if acceptance is blocked? | Defines FR-34 and FR-36 behaviour | Full-match only; skip Venue Manager acceptance; new 72h hold; rules 3 and 8 apply; pass to the next Entry if blocked | A-05, A-08 | Operations |
| Q-06 | Is the ops "Hold" on a Space for maintenance the same as Provisional? If not, is blocking Space dates for maintenance in scope for this phase? | Could add a new concept (blocking without a Booking) | Not the same; confirm whether it's needed in this phase | A-16 | Operations |
| Q-07 | How is the Deposit paid and refunded: online through a payment provider, or recorded manually by the Venue Manager? | Large scope and integration difference | Online payment provider | A-06 | Operations / Finance |
| Q-08 | What does the Invoice contain: the total booking value, or the balance after the Deposit? Is the remaining balance collected in the platform? Is the day rate fixed at Booking time? | Defines Invoice content and pricing | Total value less the Deposit already paid; balance collected outside the platform; day rate captured on the Booking | A-09 | Finance |
| Q-09 | On No-Show: is the Deposit retained, is an Invoice produced, and are the remaining dates released to the Waitlist? | No-Show consequences aren't stated | Deposit retained; no Invoice; dates not released | A-17 | Operations / Finance |
| Q-10 | Which notifications are required, and through which channels? | Scope of FR-35, FR-40, FR-41 | Email for the events listed in FR-40 and FR-41 | A-11 | Product owner |
| Q-11 | Who sets up Venues and Spaces and assigns Venue Managers? | Role and permission scope | Operations staff with an admin role | A-12 | Operations |
| Q-12 | Targets and operations: success-metric targets (OBJ-01 to OBJ-04), scheduler tolerance, financial retention period, and migration of existing spreadsheet Bookings at go-live. | Needed for measurable objectives and cut-over | 0 double-bookings; 5-minute tolerance; retention per Finance policy; import in-flight Bookings before go-live | A-13, A-14 | Operations / Finance |
| Q-13 | Can a Booking be changed after creation (dates, attendees), and can an In Progress Booking be cancelled? | The source doesn't mention amendments; cancellation is limited to 3 states | No amendments in this phase (cancel and rebook); no cancellation from In Progress | A-03 | Operations |
| Q-14 | What exactly does a RULE-07 override cover (all Spaces or one Space, a new limit or unlimited, permanent or time-bound), and can any Venue Manager grant it or only those of the Venue concerned? | Defines FR-12 | Per Organiser, for Spaces of the granting Venue Manager's Venues, unlimited until revoked | — | Operations |

## 18. Glossary

| Term | Definition |
|---|---|
| Venue | A place with one or more Spaces, managed by one or more Venue Managers (Source §2) |
| Space | A bookable part of a Venue, e.g. "Main Hall", "Terrace", with a capacity and a day rate (Source §2) |
| Organiser | The person who creates Bookings for Spaces and can join the Waitlist (Source §2) |
| Venue Manager | The person who manages the Bookings for the Venues they're assigned to (Source §2) |
| Booking | An Organiser's booking of one Space for one or more consecutive dates (Source §2) |
| Deposit | 25% of the total booking value; required before a Booking can be Confirmed (Source §2, §4) |
| Invoice | Produced once when a Booking is Completed; PDF only in this phase (Source §2, §5) |
| Waitlist | The list an Organiser joins for a Space and dates that aren't available (Source §2) |
| Waitlist Entry | An Organiser's place on the Waitlist for a Space and dates; offered released dates first-come-first-served (Source §2, §4) |
| Enquiry | Booking state: created by the Organiser; dates not yet reserved (Source §3) |
| Provisional | Booking state: the Venue Manager has accepted the Enquiry; dates held for 72 hours (Source §3, §4) |
| Confirmed | Booking state: the Deposit has been paid (Source §3) |
| In Progress | Booking state: the event has started (first booked date reached) (Source §3) |
| Completed | Booking state: the last booked date has passed; Invoice generated (Source §3) |
| Cancelled | Booking state: cancelled by the Organiser or Venue Manager from Enquiry, Provisional or Confirmed (Source §3) |
| Expired | Booking state: a Provisional Booking whose hold lapsed without a Deposit (Source §3) |
| No-Show | Booking state: a Confirmed Booking where the Organiser didn't arrive on the first date, marked by the Venue Manager (Source §3) |
| Total booking value | Day rate × number of dates (Source §4 rule 2) |
| Calendar of Bookings | The Venue Manager's view of all Bookings per Space; some managers call it the "reservation calendar" (Source §5) |
| "Hold" (ops usage) | Ops' term for blocking a Space for maintenance; unclear whether it's the same as Provisional (Source §5; see Q-06) |

## Appendix A: Source Requirement

Verbatim from `VEN-112-venue-booking-spec.md`:

> # VEN-112: Venue Booking Management — Requirement Spec
>
> **Requested by:** Operations (Venue Partnerships team)
> **Product:** EventSpace platform
>
> ## 1. Background
> Organisers currently email Venue Managers to book event spaces, and confirmations, deposits and cancellations are tracked in spreadsheets. Double-bookings happened 9 times last quarter. We need booking management inside the platform.
>
> ## 2. Domain
> - A **Venue** has one or more **Spaces** (e.g. "Main Hall", "Terrace"). Each Space has a capacity and a day rate.
> - An **Organiser** creates a **Booking** for one Space for one or more consecutive dates.
> - A **Venue Manager** manages the Bookings for the Venues they are assigned to. A Venue can have several Venue Managers.
> - A Booking requires a **Deposit** before it can be confirmed. A Booking produces one **Invoice** when it is Completed.
> - When a Space is not available for the requested dates, the Organiser can join the **Waitlist** for that Space and dates, which creates a **Waitlist Entry**.
>
> ## 3. Booking lifecycle
> A Booking moves through these states:
>
> - **Enquiry**: created by the Organiser; dates are not yet reserved.
> - **Provisional**: the Venue Manager accepts the Enquiry; the dates are held for the Organiser.
> - **Confirmed**: the Deposit has been paid.
> - **In Progress**: the event has started (first booked date reached).
> - **Completed**: the last booked date has passed; Invoice is generated.
> - **Cancelled**: cancelled by the Organiser or Venue Manager from Enquiry, Provisional or Confirmed.
> - **Expired**: a Provisional Booking whose hold lapsed without a Deposit.
> - **No-Show**: a Confirmed Booking where the Organiser did not arrive on the first date (marked by the Venue Manager).
>
> ## 4. Business rules
> 1. A Provisional Booking holds the dates for **72 hours**. If the Deposit is not paid within 72 hours the Booking becomes Expired and the dates are released.
> 2. The Deposit is **25% of the total booking value** (day rate × number of dates).
> 3. An Organiser may have at most **2 Provisional Bookings for the same Space on the same date**.
> 4. Cancellation of a Confirmed Booking by the Organiser:
>    - more than 30 days before the first date: Deposit refunded minus a £50 admin fee
>    - 14–30 days before: 50% of the Deposit refunded
>    - less than 14 days before: no refund
> 5. Cancellation by the Venue Manager always refunds the Deposit in full.
> 6. When dates are released (Cancelled or Expired), Waitlist Entries for that Space and those dates are offered the dates in **first-come-first-served** order. The offered Organiser has 24 hours to accept, which creates a Provisional Booking for them; otherwise the offer passes to the next Waitlist Entry.
> 7. A Venue Manager may override rule 3 for a specific Organiser.
> 8. The number of attendees on a Booking must not exceed the Space capacity.
>
> ## 5. Notes
> - The Venue Manager sees a calendar of all Bookings per Space (some managers call it the "reservation calendar").
> - The ops team sometimes talks about putting a "Hold" on a Space for maintenance; not sure if this is the same as Provisional.
> - Out of scope for this phase: integration with Xero for Invoices. Invoices are generated as PDF only.
