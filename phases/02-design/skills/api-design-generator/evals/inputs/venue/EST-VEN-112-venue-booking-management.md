# Estimate: Venue Booking Management

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | EST-VEN-112 |
| Project | EventSpace platform |
| Version | 0.1 (Draft) |
| Status | Draft — for team refinement |
| Date | 2026-10-19 |
| Prepared by | Generated with Claude, to be reviewed |
| Traces to | SDD-VEN-112 v0.1 (Draft — pending review; all 10 ADRs `Proposed`), BRD-VEN-112 v0.1 (Draft, pending stakeholder review) |

**Change log**

| Version | Date | Author | Change (and reason for any re-estimate) |
|---|---|---|---|
| 0.1 | 2026-10-19 | Claude (generated) | Initial estimate from SDD-VEN-112 v0.1. Non-interactive run: clarifying questions couldn't be asked. The questions stay open in §11, dependent numbers are `TBD` or rest on logged assumptions (§10). |

**Approvals** (once approved, IDs are permanent)

| Name | Role | Decision | Date |
|---|---|---|---|
| TBD | Delivery lead | Pending | |
| TBD | Product owner (Operations, Venue Partnerships) | Pending | |

## 2. Summary

| Measure | Estimate | Confidence | Basis |
|---|---|---|---|
| Size | **207 points** most likely (range 187–267), plus a visible contingency of 41 points (20%). Must 187 (169–244), Should 15, Conditional 5 (3–8) | Low–Medium | §5 |
| Forecast | **TBD — needs team velocity and sprint length (Q-02)**. The arithmetic is set up in §6 | — | §6 |
| Deadline fit | **Unknown** — no deadline in the BRD or the request (Q-04) | — | §6 |
| Infrastructure cost | **£289.00/month, £3,468.00/year** on-prem (dev + staging + prod), £0 one-off. Provisional: quantities rest on a proposed sizing (A-06, A-07, A-09). Object storage, payment provider fees and email are `TBD` | Low (prices: High, from user; quantities: Low) | §7 |
| Delivery risk | **High** | Medium | §8 |

Top drivers of uncertainty:
1. **Unknown EventSpace stack and hosting** (SDD Q-02 → Q-05 here): whether Booking is a module on VMs that already exist on your VMware cluster (ADR-01) or needs new VMs, and how much of roles, Venues and Spaces already exists. It drives the 1–8 range on WI-06, the 3–8 ranges on WI-03 and WI-50, and whether the infrastructure cost is £289/month or much less.
2. **Core design questions still open in a draft SDD/BRD**: exclusive holds vs RULE-03 (SDD Q-03 → Q-13), online vs manual Deposits (SDD Q-04 → Q-14) and the Waitlist rules (SDD Q-06/Q-08). Together they drive the spread on WI-12, WI-15, WI-19, WI-21, WI-25 and WI-26 (27 of the 60 points between the most-likely total and the high end).
3. **On-prem specifics the design leaves open**: inbound internet access for payment webhooks (Q-09), S3-compatible object storage for Invoice PDFs (Q-08), an email relay (Q-10) and the monitoring stack (Q-11).

## 3. Estimation Basis

| Input | Value | Source |
|---|---|---|
| Story-point reference stories | **Proposed anchors, not calibrated:** 1 = add one validated field or a config switch with a test; 3 = one validated, authorised HTTP API endpoint with unit and API tests (e.g. API-11 grant/revoke/list an override); 8 = a transactional workflow with row locking, guards and concurrency tests (e.g. the COMP-04 transition engine) | Proposed (A-02), team to calibrate (Q-03) |
| Velocity | **TBD** | TBD (Q-02) |
| Sprint length, team | **TBD** (length, number of developers, availability, holidays) | TBD (Q-02) |
| Deadline | **None stated** (BRD has no date; request has none) | TBD (Q-04) |
| Environments | dev, staging, prod | User, 2026-10-19; SDD §9 rollout uses staging |
| Hosting | On-prem, the organisation's VMware cluster; existing load balancer | User, 2026-10-19 |
| Database | PostgreSQL, supported in-house (fits SDD A-02 / §4: PostgreSQL 12+) | User, 2026-10-19 |
| Load assumptions | "Low volume (Venue bookings)" — no figures for users, Bookings per month, Venues or Spaces | SDD §8; figures TBD (Q-06) |
| Pricing basis | Internal unit costs: VM £45/month per 2 vCPU / 4 GB RAM; block storage £0.08 per GB-month; PostgreSQL £0 (in-house support); backup £20/month per server; load balancer £0 (exists). Currency GBP; tax treatment not stated (A-08) | User, 2026-10-19 |

## 4. Scope of the Estimate

- **Included:** all of SDD-VEN-112 v0.1: components COMP-01 to COMP-16 (§5.2), ADR-01 to ADR-10 as proposed (§6), the data model (§7.1), state management TR-01 to TR-11 and Waitlist offer states (§7.2), rule enforcement RULE-01 to RULE-16 (§7.3), interfaces API-01 to API-17 (§7.4), flows FLOW-01 to FLOW-07 (§7.5), UI (§7.6), integrations (§7.7), cross-cutting concerns (§8), deployment, rollout and rollback (§9). Plus provisioning the three environments the user asked for, on-prem.
- **Excluded:** Xero / accounting integration and balance collection beyond the Deposit, multi-currency (SDD §2.3, BRD §5.2, FR-24). Labour cost (not in scope for this skill). Payment provider fees and email provider charges are running costs but are `TBD` (Q-12), not excluded.
- **Not estimated, undecided (§11):** the maintenance "Hold" on a Space (SDD Q-13 → Q-16), Booking amendments and cancelling In Progress Bookings (SDD Q-17 → Q-16). If either comes into scope it's new work.
- **Conditional:** the one-off import of in-flight spreadsheet Bookings (SDD §9 rollout step 3, pending SDD Q-16 → Q-15) is estimated (WI-53) but shown separately in the totals.
- **Design gaps found (raised as questions, not estimated):**
  - The SDD assumes the payment provider can reach `POST /api/webhooks/payments` (API-08) and the app can call the provider. On-prem, that needs inbound internet exposure through the existing load balancer and firewall, and outbound egress (Q-09). Only the registration step is in the design (WI-52).
  - ADR-05 assumes "the platform's existing S3-compatible storage". It isn't known whether the VMware estate has one (Q-08).
  - The SDD says email goes through the platform's existing service or a provider; an on-prem SMTP relay and SPF/DKIM for the sender domain are not confirmed (Q-10).
  - §8 metrics and alerts need a monitoring stack; none is named for the on-prem estate (Q-11).

## 5. Work Breakdown and Story Points

Priority comes from the BRD MoSCoW of the requirements each item delivers. Where an item delivers both Must and Should requirements, it is counted as Must. Points are relative to the proposed anchors in §3 and are a draft for planning poker.

### Epic 0 — Spikes (unknowns)

| ID | Work item | Type | Delivers (COMP / API / FR / RULE) | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-01 | Spike: map the design onto the EventSpace stack — language, framework, PostgreSQL version, job runner, auth/roles, existing Venue/Space data, frontend; confirm module layout (§10 logical paths) | Spike | ADR-01, SDD Q-02, A-02 | 3 (time-boxed) | — | — | — | Resolves Q-05, Q-17; narrows WI-03, WI-06, WI-50. Must |
| WI-02 | Spike: Stripe test-mode prototype of authorise-then-capture, void, refund and signed webhooks reaching the on-prem cluster | Spike | ADR-04, API-07, API-08 | 3 (time-boxed) | — | — | WI-52 (network path) | Resolves part of Q-09, narrows WI-19, WI-21. Must |

### Epic 1 — Data (COMP-16)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-03 | Domain schema migrations: enums; `venues` (time_zone), `spaces`, `venue_managers`, `bookings` (checks, indexes), `held_dates` (PK space_id+date, holder check), `deposits`, `invoices` (unique booking_id, number sequence), `waitlists`, `waitlist_entries` (partial unique index), `provisional_limit_overrides` — or ALTERs if Venues/Spaces exist | Data | COMP-16, §7.1, FR-01, FR-02, FR-13, RULE-09, RULE-10, RULE-11 | 5 | 3–8 | Low | WI-01 | Range: new tables vs altering existing ones (BRD D-01). Must |
| WI-04 | Technical tables: `booking_transitions`, `audit_events`, `outbox_events`, `payment_webhook_events` (unique provider_event_id) | Data | COMP-16, ADR-06, ADR-07, API-08 | 2 | — | Medium | WI-03 | Must |

### Epic 2 — Access and administration (COMP-01, COMP-02, COMP-15)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-05 | COMP-02 Access Policy: `canViewBooking`, `canActAsVenueManager`, `isOwningOrganiser`, `isAdmin`; list/calendar query scoping by `venue_managers` | Feature | COMP-02, RULE-14, FR-03, NFR-05, AC-01.2, AC-01.3 | 5 | — | Medium | WI-03, WI-06 | Must |
| WI-06 | Organiser, Venue Manager and administrator roles in the platform's auth (SDD §10 "Modified (probably)") | Feature | A-02 (SDD), FR-04, SDD Q-15 | 3 | 1–8 | Low | WI-01 | 1 if roles exist, 8 if the role model must be built. Must |
| WI-07 | COMP-01 / API-01: Venue and Space CRUD (time zone, capacity, day rate, active), duplicate-name check; recompute `first_date_end_at` / `last_date_end_at` for open Bookings when a Venue time zone changes (SDD R-09 mitigation) | Feature | COMP-01, API-01, FR-01, FR-04, AC-01.1, NFR-04 | 5 | — | Medium | WI-03, WI-05 | Must |
| WI-08 | COMP-01 / API-02: assign, unassign, list Venue Managers (role check) | Feature | COMP-01, API-02, FR-02, AC-01.2 | 2 | — | Medium | WI-06 | Must |
| WI-09 | COMP-15 Admin UI: Venue, Space and Venue Manager assignment screens | Feature | COMP-15, US-01, FR-04 | 5 | — | Medium | WI-07, WI-08 | Must |

### Epic 3 — Booking core domain (COMP-03, COMP-04, COMP-05, COMP-06)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-10 | COMP-06 Pricing & Refund Calculator: total, Deposit, refund tiers by party, integer pence, half-up, Venue-local day counts; exhaustive boundary tests (AC-05.1, AC-09.3 to AC-09.6, AC-10.1) | Feature | COMP-06, ADR-10, RULE-02, RULE-04, RULE-05, FR-09, FR-16, FR-27, FR-28, NFR-03, NFR-04 | 3 | — | Medium | — | Boundaries per SDD A-11 (Q-09 open). Must |
| WI-11 | COMP-04 State Machine engine: transition table (TR-01 to TR-11, actors, guards), `lock → allowed → guards → mutate → booking_transitions → outbox` in one transaction, `version` optimistic concurrency (`409 STALE_BOOKING`), `allowedActions` derivation, (state, command) enumeration test | Feature | COMP-04, ADR-07, BR-03, RULE-10, RULE-12, RULE-16, FR-26, FR-42 | 8 | — | Medium | WI-04 | Must |
| WI-12 | COMP-05 Availability & Held Dates: hold/release, move rows between holders, unique violation → `409 DATES_UNAVAILABLE`; API-03 availability (max 366 days, no other Organiser data) | Feature | COMP-05, ADR-02, API-03, BR-02, FR-08, FR-13, FR-30, NFR-01, RULE-13 | 5 | 5–13 | Low | WI-03 | ADR-02 depends on SDD Q-03 (exclusive holds). If holds are non-exclusive, ADR-02 is superseded. Must |
| WI-13 | COMP-03 / API-04 Create Enquiry (TR-01): schema validation (RULE-09), capacity (RULE-08), Space active, day-rate snapshot, total, Deposit preview, `datesCurrentlyAvailable` | Feature | COMP-03, API-04, FLOW-01, TR-01, FR-05 to FR-09, AC-02.1 to AC-02.4 | 3 | — | Medium | WI-11 | Must |
| WI-14 | API-05 Read Bookings: detail and role-scoped lists (Organiser, Venue Manager, admin) with Deposit, cancellation, Invoice and `allowedActions` | Feature | API-05, FR-03, FR-14, NFR-05 | 3 | — | Medium | WI-05, WI-11 | Must |
| WI-15 | API-06 Accept Enquiry (TR-02): Space row lock, current capacity, RULE-03 count + override lookup (RULE-07), held_dates insert, Deposit `Due`, 72h hold, day-rate refresh | Feature | API-06, FLOW-02, TR-02, FR-10, FR-11, FR-13, FR-14, RULE-01, RULE-03, RULE-07, RULE-08, AC-03.1 to AC-03.5, AC-04.1, AC-04.3 | 5 | 5–8 | Low | WI-11, WI-12, WI-10 | RULE-03 meaning open (SDD Q-03, R-01). Must |
| WI-16 | API-11 Provisional-limit override: grant, revoke, list; `audit_events` OverrideGranted/Revoked | Feature | API-11, RULE-07, FR-12, AC-04.2 | 3 | 2–5 | Low | WI-05 | Override scope open (SDD Q-12). Must |
| WI-17 | API-09 Cancellation quote and cancel (TR-06/07/08): party derived from session, FR-29 fields, refund via COMP-06, refund status, held_dates release, Waitlist offer in the same transaction, outbox `IssueRefund` / `BookingCancelled`; VM decline = cancel with reason | Feature | API-09, FLOW-05, TR-06, TR-07, TR-08, FR-25 to FR-30, RULE-04, RULE-05, RULE-12, AC-09.1 to AC-09.7, AC-10.1 to AC-10.3 | 5 | — | Medium | WI-10, WI-12, WI-25 | Must |
| WI-18 | API-10 Mark No-Show (TR-10): Confirmed + `venue_local_today ≥ first_date` guard, `422 TOO_EARLY`, A-13 side effects (Deposit retained, dates not released) | Feature | API-10, TR-10, ADR-08, FR-20, FR-21, RULE-16, AC-08.1 to AC-08.3 | 2 | 2–3 | Low | WI-11 | Timing and consequences open (SDD Q-05, Q-11). Must |

### Epic 4 — Deposits and payments (COMP-07)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-19 | `PaymentGateway` port + Stripe adapter: `createCheckout`, `capture`, `void`, `refund`, `verifyWebhook`; secrets wiring | Integration | COMP-07, ADR-04, §7.7 | 5 | 3–8 | Low | WI-02 | If SDD Q-04 = manual recording, this is replaced by a `recordDepositPaid` command (smaller). Must |
| WI-20 | API-07 Start Deposit checkout: Provisional-only, session expiry = min(hold_expires_at, provider max), `409 HOLD_EXPIRED`, `502` retry | Integration | API-07, FR-16, FR-17, AC-05.1, AC-05.3 | 3 | — | Medium | WI-19 | Must |
| WI-21 | API-08 Payment webhook: signature check, dedupe by `provider_event_id`, authorised → lock Booking → capture (10s timeout) → TR-03, or void when Expired/Cancelled/hold passed; refund succeeded/failed → `refund_status` | Integration | API-08, FLOW-03, TR-03, FR-17, FR-18, FR-31, RULE-01, RULE-10, AC-05.2, AC-05.3 | 8 | 5–13 | Low | WI-19, WI-11 | Hardest race in the design (late payment vs sweeper). Must |
| WI-22 | Refund processing: outbox `IssueRefund` consumer, idempotency key = deposit id, retries, `Failed` + ops alert | Integration | COMP-07, API-17, FR-31 | 3 | 3–5 | Low | WI-19, WI-33 | Failure process open (SDD Q-19). Must |

### Epic 5 — Waitlist (COMP-08)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-23 | API-12 join Waitlist: RULE-15 check (`409 SPACE_AVAILABLE`), one active Entry per Organiser per Waitlist, Waitlist find-or-create | Feature | COMP-08, API-12, FR-32, FR-33, RULE-15, AC-11.1, AC-11.2 | 3 | — | Medium | WI-12 | Must (FR-32) |
| WI-24 | API-12 list own Entries and leave (Waiting → deleted; Offered → PassedOn + next offer) | Feature | API-12, FR-38 | 2 | — | Medium | WI-25 | Should |
| WI-25 | `offerReleasedDates`: FCFS by `joined_at`, full-match only, offer holds in `held_dates`, 24h expiry, pass-on loop, `WaitlistOfferIssued` outbox; called inside TR-07/08/09 and on pass-on | Feature | COMP-08, ADR-09, RULE-06, FR-34, FR-35, FR-37, FLOW-04, FLOW-06, AC-06.2, AC-12.1, AC-12.3 | 8 | 5–13 | Low | WI-12 | ADR-09 and matching rules open (SDD Q-06, Q-08). Must |
| WI-26 | API-13 accept (TR-11: attendees, RULE-08, RULE-03/07, move held_dates, new 72h hold, Deposit `Due`, Entry Accepted; RULE-03 block → pass on) and decline | Feature | API-13, TR-11, FR-36, FR-37, AC-12.2, AC-12.4 | 5 | 3–8 | Low | WI-25, WI-11 | Attendees source open (SDD Q-07). Must |

### Epic 6 — Scheduler (COMP-09)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-27 | API-16 sweeper entry point: CLI/command, batches of 100, one transaction per item with `FOR UPDATE SKIP LOCKED`, feature-flag gate, `sweeper.oldest_overdue_seconds` metric | Feature | COMP-09, ADR-03, API-16, NFR-02 | 3 | — | Medium | WI-11 | Must |
| WI-28 | Sweeper steps: (1) TR-09 expiry + release + Waitlist offer, (2) offer lapse → PassedOn + next, (3) TR-04 at `first_date_end_at`, (4) TR-05 + Invoice row in the same transaction | Feature | COMP-09, TR-04, TR-05, TR-09, FR-15, FR-19, FR-22, FR-37, FLOW-04, FLOW-07, AC-06.1, AC-07.1, AC-07.3 | 5 | — | Medium | WI-27, WI-25, WI-31 | Must |
| WI-29 | Sweeper step (5): hold-expiry reminder 12h before `hold_expires_at` (`HoldExpiringSoon`) | Feature | API-16, FR-40 | 1 | — | High | WI-27 | Should |
| WI-30 | Daily purge of Waitlist Entries 30 days after their last date | Data | §7.1 retention, SDD A-21, NFR-07 | 2 | — | Medium | WI-27 | Must (NFR-07) |

### Epic 7 — Invoices (COMP-10)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-31 | COMP-10 Invoice: number sequence `INV-000001`, record fields, PDF render with a code-level library (outbox `RenderInvoicePdf`, skip if Generated), upload to private object storage | Feature | COMP-10, ADR-05, FR-23, FR-24, RULE-11, BR-08, AC-07.2 to AC-07.4 | 5 | 5–8 | Low | WI-33, Q-08 | Content open (SDD Q-10); on-prem object storage unknown (Q-08). Must |
| WI-32 | API-15 Invoice download: COMP-02 check, `302` to 5-minute signed URL, `409 INVOICE_PENDING` | Feature | API-15, FR-23 | 2 | 2–3 | Low | WI-31 | Signed URLs depend on the storage (Q-08). Must |

### Epic 8 — Notifications (COMP-11)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-33 | Outbox worker (COMP-11 loop): poll `outbox_events`, route to email / refund / PDF consumers, backoff 1m/5m/30m/2h, `Failed` + alert, at-least-once with idempotent consumers | Feature | COMP-11, ADR-06, API-17 | 5 | — | Medium | WI-04 | Shared by WI-22 and WI-31. Must |
| WI-34 | Email channel: integrate the existing service or a provider, sender address, `WaitlistOfferIssued` email with the 24h deadline | Integration | COMP-11, FR-35, ADR-06 | 3 | 2–5 | Low | WI-33 | Which email service from on-prem is open (Q-10, SDD Q-14). Must |
| WI-35 | Remaining email templates: `EnquiryCreated`, `BookingProvisional`, `HoldExpiringSoon`, `BookingConfirmed`, `BookingCancelled`, `BookingExpired`, `BookingNoShow`, `BookingCompleted` (with Invoice link), recipients per FR-40/FR-41 | Feature | API-17, FR-40, FR-41 | 3 | — | Medium | WI-34 | Should |

### Epic 9 — Audit (COMP-12)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-36 | COMP-12 `audit_events` writers (DepositPaid, RefundStatusChanged, InvoiceIssued, WaitlistOfferIssued/PassedOn) and the admin read API for transitions and audit events | Feature | COMP-12, FR-42, NFR-06 | 3 | — | Medium | WI-11 | `booking_transitions` writes are in WI-11. Should |

### Epic 10 — Organiser UI (COMP-13)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-37 | Space page: availability date-range picker (API-03), attendees with capacity hint, live total and Deposit preview, "Request booking" (API-04), "Join Waitlist" when dates unavailable, inline 422 errors | Feature | COMP-13, US-02, US-11, FR-05 to FR-09, FR-32 | 5 | — | Medium | WI-12, WI-13, WI-23 | Must |
| WI-38 | My Bookings and Booking detail: state badge, hold countdown with absolute time, Pay Deposit (API-07 redirect and return page incl. `HOLD_EXPIRED`), Cancel with refund quote, Invoice download | Feature | COMP-13, US-05, US-09, FR-14, FR-17, FR-23, FR-25 | 5 | — | Medium | WI-14, WI-17, WI-20, WI-32 | Must |
| WI-39 | My Waitlist: Entries with status, offer card (deadline, attendees, Accept, Decline), Leave | Feature | COMP-13, US-12, FR-36, FR-37, FR-38 | 3 | — | Medium | WI-24, WI-26 | Must (FR-36) |

### Epic 11 — Venue Manager UI (COMP-14)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-40 | Enquiry inbox and Booking actions: Accept (conflict / limit / capacity errors explained), Cancel with reason, No-Show (shown on or after first date, "Confirmed — event day 1" label) | Feature | COMP-14, US-03, US-08, US-10, FR-10, FR-20, FR-25 | 5 | — | Medium | WI-15, WI-17, WI-18 | Must |
| WI-41 | API-14 calendar read model over `bookings`, `held_dates`, `waitlist_entries` (366-day bound, `includeClosed`) | Feature | API-14, FR-39, AC-13.1, AC-13.2 | 3 | — | Medium | WI-05, WI-12 | Must |
| WI-42 | Calendar UI: month and week grid per Space, Waitlist offer holds, click-through to Booking detail | Feature | COMP-14, US-13, FR-39, BR-07 | 5 | 5–8 | Low | WI-41 | Frontend framework unknown (Q-05). Must |
| WI-43 | Calendar accessibility: list-view alternative, keyboard navigation, state as text **and** pattern, 4.5:1 contrast | Feature | NFR-08, NFR-09, §7.6 | 3 | — | Medium | WI-42 | Should |
| WI-44 | Provisional-limit overrides screen: list, grant, revoke, who/when | Feature | COMP-14, US-04, FR-12 | 2 | — | Medium | WI-16 | Must |

### Epic 12 — Cross-cutting quality

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-45 | Security: CSRF on mutating endpoints per platform convention, schema validation review, actor/party from session only, secrets by env var name, authorisation test matrix (403 for every Venue Manager endpoint, Organiser ownership) | Test | §8 Security, NFR-05, RULE-14 | 3 | — | Medium | WI-05 | Must |
| WI-46 | Observability: structured transition log; metrics `sweeper.oldest_overdue_seconds` (alert > 180s), `held_dates.conflict_count`, `refund.failed_count`, `outbox.failed_count`, `invoice.pdf_failed_count`; daily double-booking invariant query with alert | Infra | §8 Observability, NFR-02, OBJ-01 | 3 | 3–5 | Low | WI-27, WI-33 | On-prem monitoring stack unknown (Q-11). Must |
| WI-47 | Accessibility audit (WCAG 2.1 AA) of Organiser and Venue Manager screens and fixes | Test | NFR-08, §8 Accessibility | 3 | — | Medium | WI-37 to WI-44 | Should |
| WI-48 | Concurrency and reliability tests: two Venue Managers accepting overlapping Enquiries, Waitlist accept vs accept, late payment vs sweeper, duplicate webhooks, sweeper restart / parallel runs, outbox redelivery | Test | NFR-01, NFR-02, ADR-02, ADR-03, ADR-04, ADR-06 | 5 | — | Medium | WI-15, WI-21, WI-28 | Must |
| WI-49 | End-to-end acceptance tests for US-01 to US-13 (AC-01.1 to AC-13.2) in staging, incl. Stripe test mode and DST/time-zone cases | Test | All US / AC, NFR-03, NFR-04 | 5 | — | Medium | All feature items | Must |

### Epic 13 — Deployment and release (on-prem)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-50 | Provision dev, staging and prod on the VMware cluster: app and PostgreSQL VMs per §7, PostgreSQL install/config, backups for prod, register with the existing load balancer (TLS) | Infra | §9 Infrastructure, INF-01 to INF-12 | 5 | 3–8 | Low | WI-01 | 3 if Booking deploys onto existing EventSpace VMs (ADR-01), 8 if new VMs and DB servers (Q-05). Must |
| WI-51 | Deployment configuration: env vars (`PAYMENT_PROVIDER_API_KEY`, `PAYMENT_WEBHOOK_SECRET`, `EMAIL_*`, `INVOICE_STORAGE_BUCKET`, `SCHEDULER_TOKEN`, `BOOKING_FEATURE_ENABLED`), cron every minute for API-16, outbox worker process, Invoice bucket, per-Venue enablement and flag-based rollback | Infra | §9 Environment variables, Infrastructure, Rollback, API-16 | 3 | — | Medium | WI-50 | Must |
| WI-52 | Payment provider account and webhook endpoint registration; sender domain SPF/DKIM | Infra | §9 Infrastructure, ADR-04, ADR-06 | 2 | 2–5 | Low | WI-50 | Needs inbound internet path to on-prem (Q-09) and DNS access (Q-10). Must |
| WI-53 | One-off import of in-flight Confirmed and Provisional spreadsheet Bookings through `held_dates` (conflicts surface at import) | Data | §9 Rollout step 3, SDD R-06 | 5 | 3–8 | Low | WI-12, WI-03 | **Conditional** on SDD Q-16 (→ Q-15). Spreadsheet format unknown |
| WI-54 | Release: staged rollout (deploy dark, admin setup, Stripe test-mode dry run, enable per Venue, enable sweeper last after staging verification), runbook, rollback rehearsal | Release | §9 Rollout, Rollback | 3 | — | Medium | WI-49, WI-51 | Must |

### Totals

| Priority | Points (most likely) | Range |
|---|---|---|
| Must | 187 | 169–244 |
| Should | 15 (WI-24, WI-29, WI-35, WI-36, WI-43, WI-47) | 15–15 |
| Could | 0 | — |
| Conditional (pending Q-15) | 5 (WI-53) | 3–8 |
| **Total** | **207** | **187–267** |
| Contingency (separate, §6) | +41 (20% of 207) | — |

Range = sum of the low and high values; for items without a range, the point value is used at both ends. Spikes are counted at their time-boxed size.

## 6. Delivery Forecast

**Forecast TBD — needs the team's velocity, sprint length and availability (Q-02).** The totals in points stand.

Once velocity is known (low `vL` to high `vH` points per sprint), the forecast is:
- Best case: 187 ÷ `vH` sprints
- Likely: 207 ÷ mid(`vL`, `vH`) sprints
- Worst case: 267 ÷ `vL` sprints
- Contingency: **+41 points (20% of 207)** = +41 ÷ mid-velocity sprints, because the SDD and BRD are drafts, all 10 ADRs are `Proposed`, there's no codebase, and two possible scope additions (maintenance Hold, amendments: Q-16) are not estimated. Shrink it as Q-05, Q-13 and Q-14 are answered.
- Must-only scope (if a deadline forces a cut): 187 (169–244) points; the Should items are 15 points.

**Deadline fit: Unknown** — the BRD and the request give no date (Q-04).

**Sequencing / critical path** (independent of velocity):
1. WI-01, WI-02 spikes → WI-03, WI-04 schema → WI-11 state machine → WI-12 held dates.
2. Then three streams in parallel: booking commands (WI-13 to WI-18), payments (WI-19 to WI-22), Waitlist (WI-23 to WI-26).
3. Sweeper (WI-27, WI-28) needs WI-25 and WI-31; Invoice (WI-31) needs the outbox worker (WI-33).
4. UIs (WI-37 to WI-44) can start against API contracts once WI-11 lands.
5. WI-48, WI-49 → WI-54 release. WI-50/WI-52 (environments, webhook path) should start early: the Stripe spike (WI-02) needs the inbound path in dev or staging.

The longest dependency chain is WI-01 → WI-03 → WI-11 → WI-12 → WI-25 → WI-28 → WI-48 → WI-49 → WI-54.

## 7. Infrastructure Cost

Deployment model: **On-prem**, the organisation's VMware cluster, three environments (User, 2026-10-19). Currency GBP. Prices are the internal unit costs the user gave on 2026-10-19; tax treatment not stated, taken as internal charges with no VAT (A-08).

**Quantities are provisional.** No load figures exist (SDD §8 says "low volume"), and it isn't known whether EventSpace already runs on this cluster (ADR-01). The sizing below is a proposed minimum tied to the design (A-06, A-07, A-09): one application VM runs the API, the outbox worker and the 1-minute cron (SDD §9: "can share the same job runner"); PostgreSQL runs on its own VM in staging and prod; dev runs both on one VM. Each VM is one unit of 2 vCPU / 4 GB RAM.

| ID | Resource | Purpose (COMP) | Env | Sizing / quantity | Unit price (source, date) | Monthly | One-off | Notes |
|---|---|---|---|---|---|---|---|---|
| INF-01 | Application VM | COMP-01 to COMP-15 (API, UI, outbox worker, cron for API-16) | prod | 1 × (2 vCPU / 4 GB) (A-06) | £45 per 2 vCPU / 4 GB per month (User, 2026-10-19) | £45.00 | — | A second VM for availability adds £45.00 (+£20.00 if backed up); not required by any NFR (Q-06) |
| INF-02 | PostgreSQL VM | COMP-16 | prod | 1 × (2 vCPU / 4 GB) (A-06) | £45 (User, 2026-10-19) | £45.00 | — | PostgreSQL licence/support £0 (User, 2026-10-19) |
| INF-03 | Block storage | INF-01 OS + app | prod | 50 GB (A-06) | £0.08 per GB-month (User, 2026-10-19) | £4.00 | — | |
| INF-04 | Block storage | INF-02 database + Invoice PDFs if stored on disk | prod | 100 GB (A-06) | £0.08 per GB-month (User, 2026-10-19) | £8.00 | — | Invoice PDF storage: see INF-12 |
| INF-05 | Backup | INF-01, INF-02 | prod | 2 servers (A-07) | £20 per server per month (User, 2026-10-19) | £40.00 | — | |
| INF-06 | Application VM | as INF-01 | staging | 1 × (2 vCPU / 4 GB) | £45 (User, 2026-10-19) | £45.00 | — | Same shape as prod so the sweeper can be verified before go-live (SDD §9 step 5) |
| INF-07 | PostgreSQL VM | COMP-16 | staging | 1 × (2 vCPU / 4 GB) | £45 (User, 2026-10-19) | £45.00 | — | |
| INF-08 | Block storage | INF-06, INF-07 | staging | 50 GB + 50 GB = 100 GB (A-06) | £0.08 per GB-month (User, 2026-10-19) | £8.00 | — | Backup of staging not assumed (A-07): +£40.00/month if wanted |
| INF-09 | Combined app + PostgreSQL VM | all | dev | 1 × (2 vCPU / 4 GB) (A-06) | £45 (User, 2026-10-19) | £45.00 | — | |
| INF-10 | Block storage | INF-09 | dev | 50 GB (A-06) | £0.08 per GB-month (User, 2026-10-19) | £4.00 | — | |
| INF-11 | Load balancer | Routes HTTPS to app VMs, incl. API-08 webhooks | all | existing | £0 (User, 2026-10-19) | £0.00 | — | Inbound internet path for webhooks to be confirmed (Q-09) |
| INF-12 | Private object storage for Invoice PDFs | COMP-10, ADR-05 | all | TBD | TBD (Q-08) | TBD | TBD | If no S3-compatible store exists, the cost and design option change (Q-08) |
| INF-13 | Payment provider (Stripe, ADR-04) | COMP-07 | prod | per Deposit transaction and refund | TBD — no price given, Booking volume unknown (Q-12) | TBD | — | SDD §7.7: pay-as-you-go, no monthly fee on the standard tier |
| INF-14 | Email service / provider | COMP-11 | prod (+ staging test) | a few emails per Booking (SDD §7.7) | TBD (Q-10, Q-12) | TBD | — | £0 if the existing platform service or an internal SMTP relay is used |
| INF-15 | Monitoring / alerting | §8 Observability | prod | — | TBD (Q-11) | TBD | — | Assumed existing |

| Environment | Monthly | Annual | One-off |
|---|---|---|---|
| prod (INF-01 to INF-05) | £142.00 | £1,704.00 | £0.00 |
| staging (INF-06 to INF-08) | £98.00 | £1,176.00 | £0.00 |
| dev (INF-09, INF-10) | £49.00 | £588.00 | £0.00 |
| **Total (known items)** | **£289.00** | **£3,468.00** | **£0.00** |
| Not yet costed | INF-12 to INF-15: TBD | TBD | TBD |

Arithmetic: prod = 45 + 45 + (50 + 100) × 0.08 + 2 × 20 = 90 + 12 + 40 = £142.00; staging = 45 + 45 + 100 × 0.08 = £98.00; dev = 45 + 50 × 0.08 = £49.00. Annual = monthly × 12.

**Cost drivers and sensitivity:**
- **Biggest swing — reuse vs new VMs (Q-05):** ADR-01 builds Booking as a module of the existing EventSpace application. If EventSpace already runs in dev, staging and prod on this cluster, the incremental cost could fall to the extra disk and any VM upsizing — potentially only a few pounds a month — instead of £289.00.
- Each extra 2 vCPU / 4 GB unit (scale-up or a second app VM): +£45.00/month (£540/year); +£20.00/month if it's a separately backed-up server.
- Backing up staging (2 servers): +£40.00/month; dev: +£20.00/month.
- Storage: every extra 100 GB is £8.00/month. Bookings, held_dates and audit rows are small; Invoice PDFs are the main growth (every 1 GB stored = £0.08/month at block storage rates). Financial records are kept indefinitely until Finance sets a retention period (SDD Q-16), so storage only grows.
- The 1-minute sweeper and outbox worker poll indexed columns and add negligible load (SDD §8); they don't need a separate VM at this volume.
- No free tiers apply on-prem. PostgreSQL and the load balancer are £0.

**TBD items:** INF-12 object storage (Q-08), INF-13 payment fees (Q-12), INF-14 email (Q-10, Q-12), INF-15 monitoring (Q-11). The sizing behind INF-01 to INF-10 needs load figures (Q-06) and the hosting answer (Q-05).

## 8. Delivery Risk Assessment

**Overall rating: High**, because the estimate rests on a draft SDD and BRD with every ADR `Proposed`, there's no codebase to confirm the stack, the core double-booking model (holds vs RULE-03) is unresolved, and the most complex items (payment webhook race, Waitlist offers) depend on a third-party integration that must reach an on-prem cluster. Velocity and deadline are unknown, so schedule risk can't be assessed.

| ID | Risk | Source (ADR / Q / dependency) | Likelihood | Impact | Effect on estimate (points / sprints / cost) | Mitigation |
|---|---|---|---|---|---|---|
| R-01 | Holds turn out to be non-exclusive (RULE-03 meant literally), so ADR-02 is superseded and held-dates, accept, Waitlist and calendar logic change | ADR-02 Proposed, SDD Q-03, SDD R-01 → Q-13 | High | High | +8 to +16 pts (WI-12, WI-15, WI-25, WI-41 to their high ends or beyond) | Resolve Q-13 before sprint 1; ADR-02 is isolated in COMP-05 |
| R-02 | EventSpace stack, roles and Venue data differ from the design's assumptions | ADR-01 Proposed, SDD Q-02, A-05 → Q-05, Q-17 | High | Medium | Up to +14 pts (WI-03, WI-06, WI-42, WI-50 at their high ends); infra cost from ~£0 to £289/month | Spike WI-01 first |
| R-03 | Payment provider webhooks can't reach the on-prem cluster, or egress to the provider is blocked | ADR-04, design gap → Q-09 | Medium | High | Blocks WI-02, WI-21, WI-52; +2 to +5 pts for network work, plus lead time for firewall changes | Raise the network change at kick-off; WI-02 spike tests the path |
| R-04 | Deposits are recorded manually instead of online | ADR-04, SDD Q-04 → Q-14 | Low | Medium | About −10 pts (WI-19 to WI-22 shrink, WI-02 dropped) but FR-31 refunds move outside the system | Confirm Q-14 before building Epic 4 |
| R-05 | No S3-compatible object storage on-prem | ADR-05, A-19 (SDD) → Q-08 | Medium | Medium | +2 to +3 pts (WI-31, WI-32 high end); INF-12 cost TBD | Confirm early; ADR-05's fallback (DB blob) needs an ADR change, not a silent switch |
| R-06 | Waitlist rules change (offer holds, matching, re-offer, attendees) | ADR-09 Proposed, SDD Q-06 to Q-08 | Medium | Medium | +5 to +8 pts (WI-25, WI-26 high end) | Resolve with Operations before Epic 5 |
| R-07 | Late payment vs sweeper race and duplicate webhooks are hard to get right | ADR-04, FLOW-03, NFR-01 | Medium | High | WI-21 at 13 pts; defects here mean money taken for Expired Bookings | WI-48 concurrency tests; Stripe test-mode dry run (WI-54) |
| R-08 | In-flight spreadsheet Bookings must be imported and clash at go-live | SDD R-06, Q-16 → Q-15 | Medium | High | +3 to +8 pts (WI-53) if confirmed | Decide Q-15; import through `held_dates` before enabling |
| R-09 | Scope additions not estimated: maintenance Hold, amendments, cancelling In Progress | SDD Q-13, Q-17 → Q-16 | Medium | Medium | Unknown — new work outside this estimate (part of the 20% contingency) | Confirm out of scope for this phase |
| R-10 | Sweeper cron not running or not unique-safe on the on-prem VMs leaves holds un-expired | ADR-03, SDD R-03 | Medium | High | None in points (covered by WI-27, WI-46); operational risk | Overdue alert at 180s; staging verification before enabling (WI-54) |
| R-11 | Velocity and deadline unknown, so delivery can't be checked against a date | Q-02, Q-04 | High | Medium | Forecast TBD | Answer Q-02 and Q-04; recalculate §6 |
| R-12 | Email from on-prem (relay, SPF/DKIM) not available, so FR-35 Waitlist offers can't be delivered | ADR-06 → Q-10 | Low | High | +2 pts (WI-34 high end); possible provider cost (INF-14) | Confirm the relay early |

## 9. Coverage Matrix

| Design element | Work items | Notes |
|---|---|---|
| COMP-01 Venue & Space Administration | WI-07, WI-08 | Incl. time-zone change recompute (SDD R-09) |
| COMP-02 Access Policy | WI-05, WI-45 | |
| COMP-03 Booking Service | WI-13, WI-14, WI-15, WI-16, WI-17, WI-18 | |
| COMP-04 Booking State Machine | WI-11 | Transitions used by WI-13 to WI-18, WI-21, WI-26, WI-28 |
| COMP-05 Availability & Held Dates | WI-12 | |
| COMP-06 Pricing & Refund Calculator | WI-10 | |
| COMP-07 Deposit & Payment Service | WI-19, WI-20, WI-21, WI-22 | |
| COMP-08 Waitlist Service | WI-23, WI-24, WI-25, WI-26 | |
| COMP-09 Scheduler | WI-27, WI-28, WI-29, WI-30 | |
| COMP-10 Invoice Generator | WI-31, WI-32 | |
| COMP-11 Notification Dispatcher | WI-33, WI-34, WI-35 | |
| COMP-12 Audit Log | WI-11 (`booking_transitions`), WI-36 | |
| COMP-13 Organiser UI | WI-37, WI-38, WI-39 | |
| COMP-14 Venue Manager UI | WI-40, WI-42, WI-43, WI-44 | |
| COMP-15 Admin UI | WI-09 | |
| COMP-16 Booking Schema & Migrations | WI-03, WI-04 | |
| API-01 | WI-07 | |
| API-02 | WI-08 | |
| API-03 | WI-12 | |
| API-04 | WI-13 | |
| API-05 | WI-14 | |
| API-06 | WI-15 | |
| API-07 | WI-20 | |
| API-08 | WI-21 | |
| API-09 | WI-17 | |
| API-10 | WI-18 | |
| API-11 | WI-16 | |
| API-12 | WI-23, WI-24 | |
| API-13 | WI-26 | |
| API-14 | WI-41 | |
| API-15 | WI-32 | |
| API-16 | WI-27, WI-28, WI-29 | |
| API-17 | WI-33, WI-22, WI-31, WI-35 | |
| FLOW-01 | WI-13, WI-37 | |
| FLOW-02 | WI-15, WI-12 | |
| FLOW-03 | WI-20, WI-21 | |
| FLOW-04 | WI-28, WI-25 | |
| FLOW-05 | WI-17, WI-22 | |
| FLOW-06 | WI-26, WI-28 | |
| FLOW-07 | WI-18, WI-28, WI-31 | |
| ADR-01 | WI-01, WI-50 | Proposed |
| ADR-02 | WI-12, WI-03 | Proposed; R-01 |
| ADR-03 | WI-27, WI-28 | Proposed |
| ADR-04 | WI-02, WI-19 to WI-22 | Proposed; R-03, R-04 |
| ADR-05 | WI-31, WI-32 | Proposed; R-05 |
| ADR-06 | WI-33, WI-34 | Proposed |
| ADR-07 | WI-11 | Proposed |
| ADR-08 | WI-18, WI-28 | Proposed (SDD Q-05) |
| ADR-09 | WI-25 | Proposed; R-06 |
| ADR-10 | WI-10, WI-03 | Proposed |
| Data model §7.1 (all tables, enums, constraints, indexes) | WI-03, WI-04 | |
| Retention: Waitlist purge §7.1 | WI-30 | |
| State management §7.2 (TR-01 to TR-11, offer states) | WI-11, WI-13 to WI-18, WI-21, WI-25, WI-26, WI-28 | |
| Rule enforcement §7.3 (RULE-01 to RULE-16) | WI-10 to WI-18, WI-21, WI-23, WI-25, WI-26, WI-31 | |
| UI §7.6 (7 screens) | WI-09, WI-37 to WI-44 | |
| Integrations §7.7 (payment, email, object storage, cron) | WI-19 to WI-22, WI-34, WI-31, WI-27, WI-51, WI-52 | |
| §8 Security | WI-45, WI-05 | |
| §8 Performance (indexes, bounded queries) | WI-03, WI-41, WI-12 | |
| §8 Reliability | WI-11, WI-27, WI-33, WI-21, WI-48 | |
| §8 Observability | WI-46 | Monitoring stack: Q-11 |
| §8 Accessibility | WI-43, WI-47 | |
| §8 Privacy | WI-30, WI-45 | DPA with payment provider is a contract task, not dev work |
| §8 Correctness | WI-10, WI-49 | |
| §9 Environment variables | WI-51 | |
| §9 Infrastructure (cron, worker, bucket, provider account, SPF/DKIM) | WI-50, WI-51, WI-52 | |
| §9 Migrations | WI-03, WI-04 | |
| §9 Rollout steps 1–5 | WI-54, WI-53 (step 3, conditional) | Step 2 (admin data entry) is business activity |
| §9 Rollback | WI-51, WI-54 | |
| §10 Users and roles (Modified) | WI-06 | |
| Maintenance Hold (SDD Q-13), amendments (SDD Q-17) | — | **Not in design**; Q-16 |
| Inbound webhook path, object storage, email relay, monitoring on-prem | — (WI-52 covers registration only) | **Gaps**: Q-08 to Q-11 |

## 10. Assumptions

| ID | Assumption | Effect if wrong | Related question |
|---|---|---|---|
| A-01 | Estimated against **draft** SDD-VEN-112 v0.1 and BRD-VEN-112 v0.1; the user's request to estimate is taken as the go-ahead | Items revisited when the SDD/BRD are approved; IDs stay | Q-01 |
| A-02 | Proposed anchor stories (§3) stand in for team reference stories | All point values scale with the team's calibration | Q-03 |
| A-03 | Every `Proposed` ADR (ADR-01 to ADR-10) is taken as decided; dependent items are Low confidence | See R-01, R-04 to R-06 | Q-13, Q-14 |
| A-04 | The SDD's own assumptions (SDD A-01 to A-21) hold, including exclusive holds, online Deposits, full-match Waitlist and email only | See R-01, R-04, R-06 | Q-13, Q-14 |
| A-05 | The database is PostgreSQL (User, 2026-10-19); the rest of the stack is a mainstream web stack with a cron/job runner | WI-01 spike adjusts WI-03, WI-06, WI-42, WI-50 | Q-05 |
| A-06 | Proposed on-prem sizing: prod and staging each 1 app VM + 1 PostgreSQL VM, dev 1 combined VM, all 2 vCPU / 4 GB; disks 50 GB (app, dev, staging DB) and 100 GB (prod DB); outbox worker and cron run on the app VM; no second prod app VM | Each extra unit +£45/month; each 100 GB +£8/month | Q-06 |
| A-07 | Only prod servers are backed up (2 × £20) | Staging backup +£40/month, dev +£20/month | Q-07 |
| A-08 | The VM unit price excludes disk (block storage charged separately) and covers the OS; internal charges carry no VAT | Monthly totals change | Q-07 |
| A-09 | Infrastructure is costed as dedicated VMs for the Booking module (an upper bound under ADR-01) | If Booking shares existing EventSpace VMs, cost could fall to near £0 incremental | Q-05 |
| A-10 | The existing load balancer can serve the new VMs and terminate TLS at no extra cost (User, 2026-10-19), including the public webhook route | WI-52 grows; possible new network cost | Q-09 |
| A-11 | Labour cost is excluded | — | — |
| A-12 | Contingency is 20% of most-likely points, kept separate | Forecast range shifts | Q-02 |
| A-13 | Stripe is the provider (ADR-04); its fees are per transaction and not costed here | INF-13 stays TBD | Q-12 |

## 11. Open Questions

| ID | Question | Ask (role) | Affects (WI / INF / forecast) | Suggested answer |
|---|---|---|---|---|
| Q-01 | SDD-VEN-112 and BRD-VEN-112 are v0.1 drafts with every ADR `Proposed`. Proceed with this estimate against the drafts, or wait for approval? | Product owner | Whole estimate (A-01) | Proceed; re-estimate after approval |
| Q-02 | What is the team's velocity (a range from recent sprints), sprint length, team size and availability (holidays, other commitments)? | Delivery lead | §6 forecast, contingency in sprints | — (must come from the team) |
| Q-03 | Does the team have reference stories (1, 3, 8 points)? If not, do the proposed anchors in §3 work? | Delivery lead / team | All WI points | Use the §3 anchors, calibrate in planning poker |
| Q-04 | Is there a target go-live date or deadline? | Product owner (Operations) | §6 deadline fit | — |
| Q-05 | Does EventSpace already run on the VMware cluster in dev, staging and prod? Will the Booking module deploy onto those VMs and database (ADR-01) or onto new ones? What are the stack, job runner, frontend, and do roles and Venue/Space data exist? (SDD Q-02, BRD D-01) | Tech lead / infrastructure | WI-01, WI-03, WI-06, WI-42, WI-50; INF-01 to INF-10 | Deploy onto existing EventSpace VMs if they exist; then cost only incremental disk/upsizing |
| Q-06 | What load should prod be sized for (Venues, Spaces, Bookings per month, peak users)? Does prod need a second app VM for availability? | Operations / infrastructure | INF-01, INF-02, INF-04, A-06 | 1 app + 1 DB VM of 2 vCPU / 4 GB is enough for "low volume"; add a second app VM only if there's an availability target |
| Q-07 | Does the VM price include the OS disk? Which servers need the £20 backup (prod only, or staging too)? Are internal prices quoted ex-VAT? | Infrastructure / Finance | INF-03 to INF-10, A-07, A-08 | Disk separate; back up prod only; no VAT on internal charges |
| Q-08 | Is there private S3-compatible object storage on the VMware estate for Invoice PDFs (ADR-05)? What does it cost? | Infrastructure | WI-31, WI-32, INF-12 | Use existing S3-compatible storage (e.g. MinIO) if available |
| Q-09 | Can the payment provider reach `POST /api/webhooks/payments` from the internet through the existing load balancer, and can the app call the provider's API outbound? | Infrastructure / network | WI-02, WI-21, WI-52, R-03 | Expose only the webhook path publicly, restricted and signature-verified |
| Q-10 | How will email be sent from on-prem (existing EventSpace service, internal SMTP relay, or a provider)? Who manages SPF/DKIM for the sender domain? (SDD Q-14) | Tech lead / infrastructure | WI-34, WI-52, INF-14 | Existing platform email service |
| Q-11 | Which monitoring and alerting stack covers the on-prem VMs for the §8 metrics and alerts? | Infrastructure | WI-46, INF-15 | The existing one |
| Q-12 | What are the payment provider fees and any email provider charges, and the expected Deposit/refund volume, to cost INF-13 and INF-14? | Finance | INF-13, INF-14 | Use the provider's current published UK pricing with a date |
| Q-13 | Are Provisional holds exclusive, and what is RULE-03 meant to limit? (SDD Q-03, BRD Q-01) | Operations | WI-12, WI-15, WI-25, WI-41; R-01 | Exclusive holds (as designed) |
| Q-14 | Online Deposit payment via a provider, or manual recording? (SDD Q-04, BRD Q-07) | Operations / Finance | WI-02, WI-19 to WI-22; R-04 | Online, Stripe (as designed) |
| Q-15 | Will in-flight spreadsheet Bookings be imported before go-live, and in what format? (SDD Q-16) | Operations | WI-53 (Conditional, 5 pts) | Yes, import Confirmed and Provisional via `held_dates` |
| Q-16 | Are the maintenance "Hold" (SDD Q-13) and Booking amendments / In Progress cancellation (SDD Q-17) out of scope for this phase? | Operations | Not estimated; contingency; R-09 | Out of scope this phase |
| Q-17 | Who administers Venues and Spaces, and does an admin role exist? (SDD Q-15) | Operations / tech lead | WI-06, WI-09 | An Operations admin role |
