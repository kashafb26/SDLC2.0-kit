# Solution Design Document: Venue Booking Management

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | SDD-VEN-112 |
| Project | EventSpace platform |
| Version | 0.1 (Draft) |
| Status | Draft — pending review |
| Date | 2026-10-19 |
| Prepared by | Generated with Claude, to be reviewed |
| Traces to | BRD-VEN-112 v0.1 (Draft, pending stakeholder review; not approved, see A-01) |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-19 | Claude (generated) | Initial draft from BRD-VEN-112 v0.1. This was a non-interactive run, so clarifying questions couldn't be asked. Recommendations are recorded as `Proposed` ADRs and Assumptions (§14), and the questions stay open (§15). |

**Approvals** (fill in at review; once approved, IDs in this SDD are permanent)

| Name | Role | Decision (Approved / Changes requested) | Date |
|---|---|---|---|
| TBD | Tech lead / Architect | Pending | |
| TBD | Operations (Venue Partnerships) — BRD owner | Pending | |

## 2. Overview

### 2.1 Summary

Booking management is built as a **Booking module inside the existing EventSpace application** (ADR-01) on its relational database. A central **Booking State Machine** (COMP-04) performs every Booking transition in one database transaction, together with its guards, audit row and outbox event (ADR-07). Double-bookings are prevented by a database unique constraint on one `held_dates` row per Space and date (ADR-02). A once-a-minute **Scheduler sweeper** (ADR-03) drives the time-based transitions (72-hour expiry, In Progress, Completed, 24-hour Waitlist offer lapse). Deposits and refunds go through an online payment provider using authorise-then-capture (ADR-04). Invoices are rendered as PDF (ADR-05), and Organisers and Venue Managers are notified by email through a transactional outbox (ADR-06).

### 2.2 Goals

- **BR-01:** Organisers create and manage Bookings and Venue Managers manage them in the platform: COMP-03, COMP-13, COMP-14.
- **BR-02:** double-bookings are impossible by construction, not by convention: unique `held_dates(space_id, date)` plus atomic transitions (ADR-02, NFR-01).
- **BR-03:** all 8 Booking states and 11 transitions (TR-01 to TR-11) are enforced in one place (COMP-04, §7.2).
- **BR-04:** the Deposit is calculated by the system, taken before Confirmed, and refunds follow RULE-04 and RULE-05 exactly (COMP-06, COMP-07).
- **BR-05:** unpaid Provisional holds expire automatically within 5 minutes of their due time (COMP-09, NFR-02).
- **BR-06:** released dates are offered first-come-first-served to Waitlist Entries (COMP-08).
- **BR-07:** Venue Managers get a calendar of Bookings per Space (COMP-14, API-14).
- **BR-08:** exactly one PDF Invoice per Completed Booking (COMP-10).

### 2.3 Non-goals

From the BRD's Out of Scope (BRD §5.2):
- Integration with Xero or any accounting system. Invoices are PDF only (BRD §5.2, FR-24).
- Collecting the remaining balance beyond the Deposit, and multi-currency pricing (BRD §5.2). Amounts are GBP only.

*Not* non-goals, and still open: maintenance "Hold" on a Space (Q-13), Booking amendments (Q-17), migration of in-flight spreadsheet Bookings (Q-16).

## 3. Requirements Baseline

**Source:** `phases/02-design/skills/design-doc-generator/evals/inputs/BRD-VEN-112-venue-booking-management.md`, v0.1 (Draft). It covers BR-01 to BR-08, FR-01 to FR-42, NFR-01 to NFR-09, US-01 to US-13 (AC-01.1 to AC-13.2), TR-01 to TR-11 and RULE-01 to RULE-16. The full mapping is in §11.

**Design drivers** (the requirements that shape the architecture most):

| Driver | Why it shapes the design |
|---|---|
| BR-02, NFR-01, FR-13 (no double-bookings; atomic check-and-hold) | Requires a database-level uniqueness guarantee per Space and date, and transactional transitions (ADR-02, ADR-07) |
| NFR-02 (time-based transitions within 5 min, not lost or duplicated on restart) | Requires a durable, idempotent scheduler that uses the database as source of truth (ADR-03) |
| RULE-01 + FR-17/FR-18 (no Deposit after 72h; no Confirmed without Deposit) | Requires payment to be captured only while the hold is valid (ADR-04, authorise-then-capture) |
| RULE-06 + FR-34 to FR-37 (FCFS Waitlist, 24h offers) | Requires atomic release-and-offer and a date hold during the offer window (ADR-09) |
| NFR-03, NFR-04, RULE-02, RULE-04 (GBP to 2 dp; dates in Venue time zone) | Integer pence, documented rounding, and a time zone per Venue (ADR-10) |
| RULE-14, NFR-05 (Venue Managers only see assigned Venues) | One Access Policy component applied to every API and query (COMP-02) |
| RULE-11 (exactly one Invoice) + BRD §5.2 (PDF only, no Xero) | Unique Invoice per Booking; PDF rendering and storage (ADR-05) |
| Unknown existing stack (no codebase) | Every technology choice is a `Proposed` ADR. The design is described in stack-neutral terms (relational DB, HTTP/JSON API) (ADR-01) |

## 4. Current Architecture

**No existing codebase.** The project directory supplied (`workspaces/design-doc-generator-workspace/iteration-1/empty-project`) is empty: no README, `CLAUDE.md`, `docs/`, manifest, source, CI or IaC. The BRD also couldn't analyse the current system (BRD §3.1, §13, A-15).

So the following are **unknown** and are assumed (A-02) or asked (Q-02):
- Language, framework, database engine and hosting of the EventSpace platform.
- Whether Venues, Spaces, user accounts and the roles Organiser, Venue Manager and administrator already exist (BRD D-01). This design assumes user accounts and authentication exist (BRD A-15) and **adds** Venues, Spaces and Venue Manager assignments if they don't.
- Existing payment, email/notification, background job, object storage and PDF capabilities (BRD D-02, D-03, D-04).

This design is written so it can be built in any mainstream web stack with a relational database that supports transactions, unique constraints and row locks (`SELECT … FOR UPDATE [SKIP LOCKED]`; for example PostgreSQL 12+ or MySQL 8+). File paths in §10 are logical module paths, to be mapped onto the real repository layout once it's known.

## 5. Architecture Overview (High-Level Design)

### 5.1 Context / Container Diagram

```mermaid
flowchart LR
    Organiser([Organiser]) --> WebUI[EventSpace web UI<br/>COMP-13 Organiser screens<br/>COMP-14 Venue Manager screens<br/>COMP-15 Admin screens]
    VenueManager([Venue Manager]) --> WebUI
    Admin([Administrator]) --> WebUI
    WebUI -->|HTTPS JSON API-01..API-15| App[EventSpace application<br/>Booking module COMP-01..COMP-12]
    App --> DB[(Relational DB<br/>COMP-16)]
    Cron[[Platform cron / scheduler<br/>every 1 min]] -->|API-16| App
    App -->|hosted checkout, capture, refund| Pay[(Payment provider<br/>ADR-04)]
    Pay -->|signed webhooks API-08| App
    App -->|send email| Mail[(Email service<br/>ADR-06)]
    App -->|store / sign URL| Store[(Object storage<br/>Invoice PDFs, ADR-05)]
```

### 5.2 Components

All components are **New** and live in the Booking module of the EventSpace application (ADR-01), unless the EventSpace codebase turns out to already provide them (marked "New or Modified").

| ID | Component | Responsibility | Technology | New / Modified / Existing | Location (logical) | Traces to |
|---|---|---|---|---|---|---|
| COMP-01 | Venue & Space Administration | CRUD for Venues (incl. time zone) and Spaces (name, capacity, day rate); assign and unassign Venue Managers | Backend service + API-01, API-02 | New or Modified (BRD D-01) | `booking/admin/` | FR-01, FR-02, FR-04, US-01 |
| COMP-02 | Access Policy | Single authorisation point: `canViewBooking`, `canActAsVenueManager(venueId)`, `isOwningOrganiser`, `isAdmin`; also scopes list and calendar queries to assigned Venues | Backend module, called by every API handler and query | New | `booking/access/` | RULE-14, FR-03, FR-21, NFR-05, AC-01.2, AC-01.3 |
| COMP-03 | Booking Service | Application service for user commands: create Enquiry, accept Enquiry, cancel, mark No-Show, cancellation quote; validates input, calls COMP-02, COMP-04, COMP-06 | Backend service | New | `booking/bookings/` | FR-05 to FR-10, FR-20, FR-25 to FR-29 |
| COMP-04 | Booking State Machine | Transition table for TR-01 to TR-11; runs guards, locks the Booking row, applies state change, writes `booking_transitions` and outbox events in the same transaction | Backend domain module | New | `booking/domain/state-machine` | BR-03, TR-01 to TR-11, RULE-12, RULE-16, FR-42 |
| COMP-05 | Availability & Held Dates | Inserts and deletes `held_dates` rows (the double-booking guard); answers availability queries per Space and date range | Backend module + DB unique constraint | New | `booking/availability/` | BR-02, FR-08, FR-13, FR-30, NFR-01, RULE-13 |
| COMP-06 | Pricing & Refund Calculator | Pure functions: total booking value, Deposit, refund by tier and cancelling party; integer pence, half-up rounding, Venue-local day counts | Backend pure module (unit-tested) | New | `booking/domain/pricing` | FR-09, FR-16, FR-27, FR-28, RULE-02, RULE-04, RULE-05, NFR-03, NFR-04 |
| COMP-07 | Deposit & Payment Service | Creates Deposits; starts hosted checkout; handles provider webhooks (authorise → capture → TR-03); starts and tracks refunds; payment gateway adapter | Backend service + provider SDK (ADR-04) | New | `booking/payments/` | FR-17, FR-18, FR-31, TR-03, RULE-01, RULE-10 |
| COMP-08 | Waitlist Service | Join and leave the Waitlist; on date release, offers dates FCFS; accept and decline offers (TR-11); passes offers on | Backend service | New | `booking/waitlist/` | FR-32 to FR-38, RULE-06, RULE-15, TR-11, BR-06 |
| COMP-09 | Scheduler (Due-Transition Sweeper) | Every minute: TR-09 expiry, TR-04, TR-05, Waitlist offer lapse, hold-expiry reminders; one idempotent transaction per item | Backend job + platform cron (ADR-03) | New | `booking/jobs/sweeper` | NFR-02, FR-15, FR-19, FR-22, FR-37, FR-40 |
| COMP-10 | Invoice Generator | Creates the Invoice record on TR-05; renders the PDF; stores it in object storage; serves signed download URLs | Backend job + PDF library + object storage (ADR-05) | New | `booking/invoices/` | FR-23, FR-24, RULE-11, BR-08 |
| COMP-11 | Notification Dispatcher | Reads `outbox_events`, renders and sends emails, retries with backoff | Backend worker + email service (ADR-06) | New or Modified (BRD D-03) | `booking/notifications/` | FR-35, FR-40, FR-41 |
| COMP-12 | Audit Log | `booking_transitions` and `audit_events` writers and read API for admins | Backend module + DB tables | New | `booking/audit/` | FR-12, FR-29, FR-42, NFR-06 |
| COMP-13 | Organiser UI | Space availability, create Enquiry, my Bookings, pay Deposit, cancel (with refund quote), Waitlist join, leave and accept, Invoice download | Web UI in the platform's frontend | New | `web/booking/organiser/` | US-02, US-05, US-09, US-11, US-12, NFR-08 |
| COMP-14 | Venue Manager UI | Enquiry inbox, accept, cancel, mark No-Show, Provisional-limit overrides, calendar of Bookings per Space | Web UI | New | `web/booking/venue-manager/` | US-03, US-04, US-08, US-10, US-13, FR-39, NFR-08, NFR-09 |
| COMP-15 | Admin UI | Venue, Space and Venue Manager assignment screens | Web UI | New or Modified | `web/booking/admin/` | US-01, FR-04 |
| COMP-16 | Booking Schema & Migrations | Tables, enums and constraints in §7.1 | DB migrations in the platform's migration tool | New | `migrations/` | All data requirements (BRD §12) |

## 6. Key Design Decisions (ADRs)

Every ADR is `Proposed`: there's no codebase to take conventions from, and the user couldn't be asked (non-interactive run).

### ADR-01: Build Booking management as a module of the existing EventSpace application
- **Status:** Proposed (see A-02, Q-02)
- **Context:** No codebase is visible. BR-02 and NFR-01 need the availability check and the hold to be atomic. Venues, users and roles probably already exist in EventSpace (BRD A-15, D-01). The feature is a single bounded context for one operations team.
- **Options considered:**
  1. *Module inside the existing EventSpace application (modular monolith), same database.* Pros: reuses auth, users, deployment, observability; transitions and holds are one local DB transaction; least new infrastructure. Cons: shares release cadence with the rest of the platform; needs discipline to keep module boundaries.
  2. *Separate Booking microservice with its own database.* Pros: independent deploys and scaling. Cons: needs a copy or sync of users, Venues and roles; cross-service authz; distributed consistency for anything that spans services; more ops overhead for a modest workload.
  3. *Greenfield application (for example TypeScript/Node.js + PostgreSQL)* if EventSpace has no reusable backend. Pros: free choice. Cons: duplicates platform concerns; only worth it if there's nothing to build on.
- **Decision:** Option 1. Fallback to option 3 only if Q-02 shows there's no reusable backend.
- **Consequences:** COMP-01 to COMP-12 are internal modules with clear interfaces. The DB must support transactions, unique constraints and row locks (A-02). Splitting it out later stays possible because commands go through COMP-03, COMP-07 and COMP-08 and side effects through the outbox.

### ADR-02: Prevent double-bookings with a `held_dates` table that has a unique constraint per Space and date
- **Status:** Proposed (see A-03, Q-03)
- **Context:** BR-02, FR-13, NFR-01. A Space-date may be held by at most one holder (BRD A-01, exclusive holds). The guard must hold under concurrent Venue Manager accepts, Waitlist acceptances and scheduler runs.
- **Options considered:**
  1. *One row per held Space-date in `held_dates`, primary key `(space_id, date)`, inserted in the same transaction as the transition into Provisional (or the Waitlist offer); deleted on release.* Pros: portable to any RDBMS; the database rejects a conflict even if application code is wrong; the calendar and Waitlist matching can query it directly. Cons: one row per date (fine: Bookings are days, not years); rows must be kept in sync with state (done only in COMP-04 and COMP-08).
  2. *PostgreSQL `EXCLUDE USING gist (space_id WITH =, daterange WITH &&) WHERE state IN (...)` on `bookings`.* Pros: no extra table. Cons: PostgreSQL-only (stack unknown); harder to also cover Waitlist offer holds (ADR-09).
  3. *Application lock (`SELECT … FOR UPDATE` on the Space row) plus an overlap query.* Pros: no schema trick. Cons: correctness depends on every code path taking the lock; a missed path reintroduces double-bookings.
- **Decision:** Option 1, with both the Space row lock and the unique constraint; the constraint is the final guarantee. A unique-violation maps to `409 DATES_UNAVAILABLE`.
- **Consequences:** "Available" = no `held_dates` row for that Space and date. Enquiries never insert rows (RULE-13, FR-08). RULE-03 is still checked literally (§7.3), but under exclusive holds it can never be reached. This is flagged in Q-03 and R-01. If Q-03 is answered "non-exclusive", the unique key changes to cover only Confirmed and In Progress Bookings, and a new ADR supersedes this one.

### ADR-03: Time-based transitions with a database-driven sweeper triggered every minute
- **Status:** Proposed (see A-05, Q-02)
- **Context:** NFR-02: TR-09 (72h), TR-04, TR-05 and the Waitlist 24h lapse must run within 5 minutes and must not be lost or duplicated on restart. Hosting is unknown.
- **Options considered:**
  1. *Sweeper job every 1 minute (platform cron, Kubernetes CronJob, or the host's scheduled task) that queries due rows using indexed deadline columns and processes each one in its own transaction with `FOR UPDATE SKIP LOCKED`.* Pros: the DB is the single source of truth; restarts lose nothing (due rows are still due); safe to run concurrently; no new infrastructure. Cons: up to about 1 minute of latency (well within 5); polling cost (small, indexed).
  2. *Delayed job queue (for example a Redis-backed queue) with one job per deadline.* Pros: precise timing. Cons: new infrastructure; jobs must be cancelled or rescheduled when state changes; a lost job means a missed transition unless backed by a sweep anyway.
  3. *Cloud scheduler with one timer per deadline (for example AWS EventBridge Scheduler).* Pros: managed. Cons: cloud lock-in; thousands of timers to manage; still needs idempotency.
- **Decision:** Option 1.
- **Consequences:** Every time-based transition is idempotent: the guard is the current state plus the deadline. A health metric for "oldest overdue item age" is alerted at 3 minutes (§8). A missed cron run is self-healing on the next run.

### ADR-04: Deposits via an online payment provider's hosted checkout with authorise-then-capture
- **Status:** Proposed (see A-04, Q-04; BRD A-06, Q-07)
- **Context:** FR-17, FR-18, FR-31, RULE-01, RULE-10, NFR-05, BRD §12 (no card data stored). A Deposit must not be taken for an Expired or Cancelled Booking, even if the Organiser pays at hour 71:59 and the webhook arrives after the sweeper ran.
- **Options considered:**
  1. *Online provider (Stripe recommended: GBP, hosted Checkout, manual capture, refunds API, signed webhooks), authorise then capture.* The webhook "payment authorised" locks the Booking. If it's still Provisional and `now ≤ hold_expires_at`, the payment is captured and TR-03 is applied in that transaction. Otherwise the authorisation is voided (no money moves). Pros: RULE-01 is strict; card data never touches EventSpace (PCI SAQ-A); refunds are automated (FR-31). Cons: third-party fees; webhook handling; a capture call while holding a row lock (bounded by a 10s timeout).
  2. *Online provider with immediate capture,* and auto-refund if the Booking is no longer Provisional. Pros: simpler checkout. Cons: money moves and then has to be refunded; Organiser confusion; fees on refunded payments.
  3. *Manual recording by the Venue Manager (bank transfer).* Pros: no integration. Cons: RULE-01 depends on people; refunds are outside the system; weak audit (BR-04).
- **Decision:** Option 1, behind a `PaymentGateway` port (`createCheckout`, `capture`, `void`, `refund`, `verifyWebhook`) so the provider can be swapped. The provider's checkout session expiry is set to `min(hold_expires_at, provider max)`.
- **Consequences:** New third-party dependency, with secrets `PAYMENT_PROVIDER_API_KEY` and `PAYMENT_WEBHOOK_SECRET`. Refunds (FR-31) run asynchronously from the outbox with status tracking. If Q-04 picks manual recording, COMP-07 gets a `recordDepositPaid` command for Venue Managers instead, and this ADR is superseded.

### ADR-05: Invoice PDFs rendered by a code-level PDF library and stored in private object storage
- **Status:** Proposed (see A-12, A-19, Q-02, Q-10)
- **Context:** FR-23, RULE-11, BRD D-04, BRD §5.2 (PDF only).
- **Options considered:**
  1. *Code-level PDF library in the backend (for example PDFKit for Node, or the stack's equivalent).* Pros: lightweight, deterministic, no extra runtime. Cons: layout is written in code.
  2. *HTML template → PDF through headless Chromium.* Pros: rich templating. Cons: heavy runtime and memory; harder to run in some hosts.
  3. *Third-party PDF API.* Pros: nothing to host. Cons: Organiser personal data goes to another processor (NFR-07); per-document cost.
- **Storage:** private object storage bucket (S3-compatible; `INVOICE_STORAGE_BUCKET`), served through short-lived signed URLs after the COMP-02 check. Alternative: DB blob, which is simpler but bloats backups.
- **Decision:** Option 1 + private object storage.
- **Consequences:** The Invoice record is created in the TR-05 transaction (so "exactly one" is guaranteed by `UNIQUE(booking_id)`). The PDF is rendered asynchronously from the outbox and retried until it succeeds (§7.2).

### ADR-06: Notifications through a transactional outbox and email
- **Status:** Proposed (see A-16, Q-14; BRD A-11, Q-10)
- **Context:** FR-35 (Must: the Waitlist offer can't work without telling the Organiser), FR-40, FR-41 (Should). Emails must not be lost when the email service is down, and must not be sent for rolled-back transitions.
- **Options considered:**
  1. *Outbox table written in the same transaction as the state change; a worker (COMP-11) sends via the platform's existing email service, or a transactional email provider if there isn't one.* Pros: exactly the committed events are sent, with retries. Cons: one more worker loop.
  2. *Send email inline after commit.* Pros: simple. Cons: lost on crash between commit and send; slow requests.
  3. *Message broker (for example SQS or RabbitMQ).* Pros: scalable fan-out. Cons: new infrastructure for low volume.
- **Decision:** Option 1, email channel only.
- **Consequences:** The same outbox also drives refunds (COMP-07) and Invoice PDF rendering (COMP-10). Secret: `EMAIL_PROVIDER_API_KEY` (if a provider is added).

### ADR-07: One state machine with row locking, guards and in-transaction audit
- **Status:** Proposed (see A-02)
- **Context:** BR-03, FR-42, NFR-06, and the "don't flatten lifecycles" requirement: every TR must have one enforcement point.
- **Options considered:** 1) *Central transition table in COMP-04 (`from`, `to`, allowed actor, guard list), each command running `lock → check transition allowed → guards → mutate → audit → outbox` in one transaction.* 2) *State checks scattered across handlers.* Simpler at first, but transitions drift and audit gets missed. 3) *Workflow engine (for example Temporal).* Durable, but heavy new infrastructure for 11 transitions.
- **Decision:** Option 1. `bookings.version` is also used for optimistic concurrency on UI-initiated commands (stale screen → `409 STALE_BOOKING`).
- **Consequences:** Any code that changes `bookings.state` outside COMP-04 is a defect. A test enumerates every (state, command) pair against the table.

### ADR-08: Apply TR-04 (Confirmed → In Progress) at the end of the first booked date
- **Status:** Proposed (see A-06, Q-05; BRD A-02, Q-02)
- **Context:** TR-04 fires "when the first date is reached", but TR-10 (No-Show) is from Confirmed "where the Organiser didn't arrive on the first date". Taken literally, the Booking leaves Confirmed at the moment No-Show becomes knowable.
- **Options considered:** 1) *TR-04 at Venue-local midnight ending the first date.* No-Show is markable during the first date while the Booking is still Confirmed; the BRD's states and transitions are unchanged. 2) *TR-04 at the start of the first date, plus a new In Progress → No-Show transition.* This changes the BRD lifecycle (not allowed without a BRD change). 3) *TR-04 only when the Venue Manager confirms arrival.* Adds a manual step and an implicit state the BRD doesn't have.
- **Decision:** Option 1. `first_date_end_at` = first date + 1 day at 00:00 in the Venue time zone. The No-Show guard is `state = Confirmed AND venue_local_today ≥ first_date`.
- **Consequences:** On the first date the UI shows "Confirmed — event day 1". If a Venue Manager doesn't mark No-Show during the first date, the Booking progresses to In Progress and Completed (Q-05 asks if that's acceptable). For a one-day Booking, TR-04 and TR-05 run back to back at the same midnight, each audited.

### ADR-09: An outstanding Waitlist offer holds the released dates for its 24 hours
- **Status:** Proposed (see A-07, Q-06)
- **Context:** RULE-06, FR-34 to FR-37. Without a date hold, a Venue Manager could accept another Enquiry for the offered dates during the 24-hour window, so the FCFS offer would be meaningless and acceptance (TR-11) would often fail.
- **Options considered:** 1) *The offered Waitlist Entry holds the dates in `held_dates` (`waitlist_entry_id` holder); on acceptance the rows are moved to the new Booking; on lapse or decline they pass to the next Entry or are deleted.* 2) *No date hold;* acceptance fails if the dates were taken meanwhile.
- **Decision:** Option 1.
- **Consequences:** During an offer, the Space-dates show as unavailable on the calendar ("Waitlist offer") and in availability. This is a design interpretation of RULE-06, not a new rule, and it's confirmed in Q-06.

### ADR-10: Money as integer pence with half-up rounding; dates evaluated in the Venue's time zone
- **Status:** Proposed (see A-11, A-17, Q-09; BRD A-04)
- **Context:** NFR-03 (GBP, 2 dp, documented rounding), NFR-04 (Venue local time), RULE-02, RULE-04.
- **Options considered:** 1) *Integer pence everywhere, half-up rounding to the penny only where a percentage is applied; IANA time zone per Venue.* 2) *Decimal type with 2 dp.* Works, but behaves differently per language. 3) *Floating point.* Rejected: rounding errors.
- **Decision:** Option 1. `deposit = round_half_up(total × 25 / 100)`; 50% tier `= round_half_up(deposit × 50 / 100)`; top tier `= max(0, deposit − 5000)`. Venue `time_zone` defaults to `Europe/London`.
- **Consequences:** COMP-06 is a pure, exhaustively unit-tested module (including AC-05.1, AC-09.3 to AC-09.6 and boundaries). UI formats pence as £x,xxx.xx.

## 7. Detailed Design (Low-Level Design)

### 7.1 Data Model

Entity names follow the BRD Domain Model exactly: Venue, Space, Organiser, Venue Manager, Booking, Deposit, Invoice, Waitlist, Waitlist Entry. Organiser and Venue Manager are **roles of existing platform users** (A-02, BRD A-15), not separate tables. Three technical tables support the design: `held_dates` (ADR-02, ADR-09), `booking_transitions` and `audit_events` (FR-42, NFR-06), and `outbox_events` (ADR-06). They're implementation structures, not new domain concepts. `held_dates` is **not** the ops maintenance "Hold" (Q-13).

```mermaid
erDiagram
    Venue ||--|{ Space : has
    Venue ||--o{ VenueManagerAssignment : "is managed by"
    User ||--o{ VenueManagerAssignment : "Venue Manager"
    User ||--o{ Booking : "Organiser creates"
    Space ||--o{ Booking : "is for"
    Booking ||--o| Deposit : requires
    Booking ||--o| Invoice : produces
    Space ||--o{ Waitlist : "has"
    Waitlist ||--o{ WaitlistEntry : contains
    User ||--o{ WaitlistEntry : "Organiser joins"
    WaitlistEntry |o--o| Booking : "accepted offer creates"
    Space ||--o{ HeldDate : "dates held"
    Booking |o--o{ HeldDate : holds
    WaitlistEntry |o--o{ HeldDate : "offer holds"
    User ||--o{ ProvisionalLimitOverride : "Organiser granted"
    Venue ||--o{ ProvisionalLimitOverride : "scoped to"
    Booking ||--o{ BookingTransition : "audit"
```

(`WaitlistEntry` = Waitlist Entry, `VenueManagerAssignment` = `venue_managers` table, `HeldDate` = `held_dates` table; spaces removed for Mermaid only.)

**Enums**
- `booking_state`: `Enquiry`, `Provisional`, `Confirmed`, `InProgress` (In Progress), `Completed`, `Cancelled`, `Expired`, `NoShow` (No-Show). The API and UI display the BRD names exactly ("In Progress", "No-Show").
- `deposit_status`: `Due`, `Paid`. `refund_status`: `NotDue`, `Pending`, `Succeeded`, `Failed`.
- `waitlist_offer_status`: `Waiting`, `Offered`, `Accepted`, `PassedOn` (BRD A-07: waiting / offered / accepted / passed on).
- `cancelling_party`: `Organiser`, `VenueManager`. `actor_type`: `User`, `System`.

| Entity | Field | Type | Constraints / Notes | Traces to |
|---|---|---|---|---|
| Venue (`venues`) | id | uuid | PK | FR-01 |
| | name | text | not null | FR-01 |
| | time_zone | text (IANA) | not null, default `Europe/London` | NFR-04, ADR-10 |
| | created_at / updated_at | timestamptz | | |
| Space (`spaces`) | id | uuid | PK | FR-01 |
| | venue_id | uuid | FK → venues, not null | FR-01 |
| | name | text | not null; unique (venue_id, name) | FR-01 |
| | capacity | int | not null, > 0 | FR-01, RULE-08 |
| | day_rate_pence | int | not null, ≥ 0 | FR-01, RULE-02, NFR-03 |
| | active | bool | default true; inactive Spaces accept no new Enquiries | FR-01 (Inferred) |
| Venue Manager assignment (`venue_managers`) | venue_id, user_id | uuid, uuid | PK (venue_id, user_id); user must have Venue Manager role | FR-02, RULE-14 |
| | assigned_by, assigned_at | uuid, timestamptz | audit | FR-02 |
| Booking (`bookings`) | id | uuid | PK | FR-05 |
| | organiser_id | uuid | FK → users, not null | FR-05 |
| | space_id | uuid | FK → spaces, not null (exactly one Space) | RULE-09, FR-06 |
| | first_date, last_date | date | not null; check last_date ≥ first_date. Consecutive by construction (inclusive range) | RULE-09, FR-06 |
| | attendees | int | not null, > 0; ≤ Space capacity checked at TR-01, TR-02, TR-11 | RULE-08, FR-07 |
| | state | booking_state | not null | BR-03, §7.2 |
| | day_rate_pence | int | snapshot at TR-01, refreshed at TR-02 (A-20) | FR-09, BRD §12 |
| | total_value_pence | int | day_rate_pence × number of dates | FR-09, RULE-02 |
| | origin | enum `Enquiry` / `WaitlistOffer` | TR-01 vs TR-11 | TR-01, TR-11 |
| | waitlist_entry_id | uuid null | FK → waitlist_entries (set when origin = WaitlistOffer) | TR-11 |
| | provisional_at | timestamptz null | set on entering Provisional | FR-14 |
| | hold_expires_at | timestamptz null | provisional_at + 72h | RULE-01, FR-14 |
| | hold_reminder_sent_at | timestamptz null | idempotency for the reminder | FR-40 |
| | first_date_end_at | timestamptz | (first_date + 1 day) 00:00 Venue time zone; TR-04 due | ADR-08, NFR-04 |
| | last_date_end_at | timestamptz | (last_date + 1 day) 00:00 Venue time zone; TR-05 due | FR-22, NFR-04 |
| | cancelled_at, cancelled_by_user_id, cancelled_by_party, cancelled_from_state, cancellation_reason | timestamptz, uuid, cancelling_party, booking_state, text | set on TR-06/07/08 | FR-29 |
| | no_show_marked_by, no_show_marked_at | uuid, timestamptz | set on TR-10 | FR-20 |
| | version | int | optimistic concurrency (ADR-07) | NFR-01 |
| | created_at, updated_at | timestamptz | | |
| | *indexes* | | (state, hold_expires_at); (state, first_date_end_at); (state, last_date_end_at); (space_id, first_date, last_date); (organiser_id, state) | NFR-02, FR-39 |
| held_dates (technical) | space_id, date | uuid, date | **PK (space_id, date)**: the double-booking guard | BR-02, NFR-01, FR-13 |
| | booking_id | uuid null | FK → bookings | ADR-02 |
| | waitlist_entry_id | uuid null | FK → waitlist_entries | ADR-09 |
| | *check* | | exactly one of booking_id / waitlist_entry_id is non-null | |
| Deposit (`deposits`) | id | uuid | PK | FR-16 |
| | booking_id | uuid | FK, **unique** (one Deposit per Booking); created on entering Provisional | RULE-10 |
| | amount_pence | int | 25% of total_value_pence, half-up | RULE-02, FR-16 |
| | status | deposit_status | `Due` → `Paid` | FR-17, FR-18 |
| | payment_reference | text null | provider payment id; no card data stored | BRD §12, NFR-05 |
| | paid_at | timestamptz null | capture time | TR-03 |
| | refund_amount_pence | int null | set on TR-08 (a Provisional Booking has no paid Deposit, so TR-06 and TR-07 never refund) | FR-27, FR-28 |
| | refund_status | refund_status | `NotDue` default; `Pending` → `Succeeded` / `Failed` | FR-31 |
| | refund_reference, refunded_at | text, timestamptz | | FR-31 |
| Invoice (`invoices`) | id | uuid | PK | FR-23 |
| | booking_id | uuid | FK, **unique** (exactly one Invoice) | RULE-11, AC-07.3 |
| | invoice_number | text | unique, sequential `INV-000001` (Q-10) | FR-23 |
| | total_value_pence, deposit_paid_pence, balance_due_pence | int | per BRD A-09 / Q-10 | FR-23 |
| | issued_at | timestamptz | TR-05 time | FR-23 |
| | pdf_status | enum `Pending` / `Generated` / `Failed` | async render | ADR-05 |
| | pdf_object_key | text null | object storage key | ADR-05 |
| Waitlist (`waitlists`) | id | uuid | PK | FR-32 |
| | space_id, first_date, last_date | uuid, date, date | unique (space_id, first_date, last_date) | FR-32 |
| Waitlist Entry (`waitlist_entries`) | id | uuid | PK | FR-32 |
| | waitlist_id | uuid | FK → waitlists | FR-32 |
| | organiser_id | uuid | FK → users; one active (Waiting/Offered) Entry per Organiser per Waitlist (partial unique index, or app check if the DB lacks one) | FR-32 |
| | joined_at | timestamptz | FCFS order; not null | RULE-06, FR-34 |
| | offer_status | waitlist_offer_status | default `Waiting` | A-07 (BRD) |
| | offered_at, offer_expires_at | timestamptz null | offer_expires_at = offered_at + 24h | RULE-06, FR-35 |
| | resolved_at | timestamptz null | Accepted / PassedOn time | FR-37 |
| | booking_id | uuid null | the Booking created by TR-11 | TR-11 |
| | *index* | | (waitlist_id, offer_status, joined_at); (offer_status, offer_expires_at) | NFR-02 |
| RULE-07 override (`provisional_limit_overrides`) | id | uuid | PK | FR-12 |
| | organiser_id, venue_id | uuid, uuid | scope per Organiser per Venue (A-14) | RULE-07 |
| | granted_by_user_id, granted_at | uuid, timestamptz | not null | FR-12, AC-04.2 |
| | revoked_by_user_id, revoked_at | uuid, timestamptz null | one active (revoked_at null) per (organiser_id, venue_id) | FR-12 |
| booking_transitions (technical) | id, booking_id, transition_id (`TR-01`…), from_state (null for TR-01/TR-11), to_state, actor_type, actor_user_id, actor_role, occurred_at, details (json: e.g. refund, override used) | | append-only | FR-42, NFR-06 |
| audit_events (technical) | id, event_type (`OverrideGranted`, `OverrideRevoked`, `DepositPaid`, `RefundStatusChanged`, `InvoiceIssued`, `WaitlistOfferIssued`, `WaitlistOfferPassedOn`, …), subject ids, actor, occurred_at, details | | append-only | NFR-06, FR-12 |
| outbox_events (technical) | id, event_type, payload (json), created_at, available_at, attempts, processed_at, last_error | | processed by COMP-11/07/10 | ADR-06 |
| payment_webhook_events (technical) | provider_event_id (unique), received_at | | webhook idempotency | ADR-04 |

**Storage and retention:** the platform's relational database (ADR-01, ADR-02). Bookings, Deposits, refunds, Invoices and audit rows are financial records, kept for the retention period Finance sets (Q-16; until then, never deleted). Waitlist Entries are purged 30 days after their last date by a daily job (BRD §12, A-21). Invoice PDFs follow the Invoice retention.

### 7.2 State Management

Booking state is held in `bookings.state`. Every transition goes through COMP-04 (ADR-07) in one DB transaction:
`SELECT … FROM bookings WHERE id = ? FOR UPDATE` (the sweeper uses `SKIP LOCKED`) → check the transition is allowed from the current state for this actor → guards → mutate (`state`, timestamps, `held_dates`, Deposit) → insert `booking_transitions` → insert `outbox_events` → commit. A unique violation on `held_dates` rolls back and returns `409 DATES_UNAVAILABLE`.

```mermaid
stateDiagram-v2
    [*] --> Enquiry: TR-01 Organiser creates (API-04)
    [*] --> Provisional: TR-11 Organiser accepts Waitlist offer (API-13)
    Enquiry --> Provisional: TR-02 Venue Manager accepts (API-06)
    Provisional --> Confirmed: TR-03 Deposit captured (API-08)
    Provisional --> Expired: TR-09 sweeper, hold_expires_at passed
    Confirmed --> InProgress: TR-04 sweeper, first_date_end_at passed
    InProgress --> Completed: TR-05 sweeper, last_date_end_at passed + Invoice
    Enquiry --> Cancelled: TR-06 (API-09)
    Provisional --> Cancelled: TR-07 (API-09)
    Confirmed --> Cancelled: TR-08 (API-09) + refund
    Confirmed --> NoShow: TR-10 Venue Manager (API-10)
    Completed --> [*]
    Cancelled --> [*]
    Expired --> [*]
    NoShow --> [*]
```

| TR ID | From → To | Triggered by (COMP/API) | Enforced in | Guards (RULE IDs) | Side effects |
|---|---|---|---|---|---|
| TR-01 | (none) → Enquiry | Organiser, API-04 → COMP-03 | COMP-04 | Caller has Organiser role; Space active; `first_date ≥ venue_local_today`; `first_date ≤ last_date` (RULE-09); attendees ≤ capacity (RULE-08). **No** `held_dates` insert (RULE-13) | Snapshot day rate, total value; outbox `EnquiryCreated` → Venue Managers (FR-41) |
| TR-02 | Enquiry → Provisional | Venue Manager, API-06 → COMP-03 | COMP-04 + COMP-05 (DB unique) | COMP-02 assigned to the Venue (RULE-14); attendees ≤ **current** capacity (RULE-08, AC-03.3); RULE-03 limit unless an active override for (Organiser, Venue) (RULE-07); insert `held_dates` for every date (FR-13, A-01 (BRD)); RULE-13 | provisional_at = now, hold_expires_at = now + 72h (RULE-01); refresh day-rate snapshot; create Deposit `Due` (RULE-02); outbox `BookingProvisional` → Organiser (FR-40) |
| TR-03 | Provisional → Confirmed | Payment provider webhook "authorised", API-08 → COMP-07 | COMP-04 (called by COMP-07) | state = Provisional and now ≤ hold_expires_at (RULE-01); capture succeeds (RULE-10). Otherwise void the authorisation and leave the state unchanged (FR-18) | Deposit `Paid`, paid_at, payment_reference; outbox `BookingConfirmed` → Organiser and Venue Managers |
| TR-04 | Confirmed → In Progress | COMP-09 sweeper | COMP-04 | state = Confirmed and now ≥ first_date_end_at (ADR-08). A Booking marked No-Show is no longer Confirmed, so it's skipped (FR-19) | none (no notification required) |
| TR-05 | In Progress → Completed | COMP-09 sweeper | COMP-04 + COMP-10 | state = InProgress and now ≥ last_date_end_at; insert `invoices` row (UNIQUE booking_id, RULE-11) in the same transaction | outbox `RenderInvoicePdf` → COMP-10; outbox `BookingCompleted` with Invoice link → Organiser (FR-40). No accounting export (FR-24) |
| TR-06 | Enquiry → Cancelled | Organiser or Venue Manager, API-09 | COMP-04 | Owning Organiser, or Venue Manager of the Venue (RULE-12, RULE-14) | Record cancelling party etc. (FR-29); refund `NotDue`; outbox → the other party |
| TR-07 | Provisional → Cancelled | Organiser or Venue Manager, API-09 | COMP-04 + COMP-05 + COMP-08 | As TR-06 (RULE-12, RULE-14) | Delete `held_dates` for the Booking (FR-30); **in the same transaction** run Waitlist offer for the released dates (RULE-06, §7.3); Deposit `Due` → no refund (nothing paid); FR-29 fields; outbox |
| TR-08 | Confirmed → Cancelled | Organiser or Venue Manager, API-09 | COMP-04 + COMP-06 + COMP-05 + COMP-08 | As TR-06 (RULE-12, RULE-14) | Refund = COMP-06 (RULE-04 for Organiser, RULE-05 for Venue Manager); Deposit `refund_status = Pending` (or `NotDue` if £0); delete `held_dates`; Waitlist offer in the same transaction (RULE-06); outbox `IssueRefund` → COMP-07 (FR-31) and `BookingCancelled` → both parties |
| TR-09 | Provisional → Expired | COMP-09 sweeper | COMP-04 + COMP-05 + COMP-08 | state = Provisional and now > hold_expires_at, with the row lock taken via SKIP LOCKED so an in-flight capture (TR-03) wins (RULE-01) | Delete `held_dates`; Waitlist offer in the same transaction (RULE-06); outbox `BookingExpired` → Organiser and Venue Managers |
| TR-10 | Confirmed → No-Show | Venue Manager, API-10 | COMP-04 | Venue Manager of the Venue (RULE-14); state = Confirmed (RULE-16); venue_local_today ≥ first_date (ADR-08) | Per A-13: Deposit retained (refund `NotDue`), no Invoice, `held_dates` **not** deleted (no Waitlist release); outbox → Organiser |
| TR-11 | (Waitlist offer) → Provisional | Organiser, API-13 → COMP-08 | COMP-08 + COMP-04 | Waitlist Entry `Offered`, owned by caller, now ≤ offer_expires_at (RULE-06); attendees supplied ≤ capacity (RULE-08); RULE-03 unless override (RULE-07) | Create Booking (origin WaitlistOffer, attendees from request, A-08); move `held_dates` rows from waitlist_entry_id to booking_id; provisional_at/hold_expires_at = now + 72h (RULE-01); Deposit `Due`; Entry `Accepted`; outbox → Organiser and Venue Managers |

**Waitlist Entry offer status** (`waitlist_entries.offer_status`, BRD A-07), all changes in COMP-08:

| From → To | Trigger | Enforced in | Side effects |
|---|---|---|---|
| (none) → Waiting | Organiser joins (API-12) | COMP-08 | Guard RULE-15 (see §7.3) |
| Waiting → Offered | Dates released (TR-07, TR-08, TR-09) or a previous offer passed on | COMP-08, inside the releasing transaction | Insert `held_dates` with waitlist_entry_id (ADR-09); offer_expires_at = now + 24h; outbox `WaitlistOfferIssued` (FR-35) |
| Offered → Accepted | TR-11 | COMP-08 | See TR-11 |
| Offered → PassedOn | 24h elapsed (sweeper), Organiser declines (API-13), Organiser leaves (API-12 DELETE), or acceptance blocked by RULE-03 (A-09) | COMP-08 / COMP-09 | Delete the Entry's `held_dates`; offer to the next eligible Entry in the same transaction (FR-37); if none, dates stay available |
| Waiting → (deleted) | Organiser leaves (API-12 DELETE) | COMP-08 | none |

### 7.3 Business Rule Enforcement

| RULE ID | Enforced in (COMP) | Mechanism | On violation |
|---|---|---|---|
| RULE-01 | COMP-04 (TR-02/TR-11 set hold_expires_at); COMP-07 (capture only if now ≤ hold_expires_at, under row lock); COMP-09 (TR-09 when now > hold_expires_at) | Timestamp + row lock + sweeper (ADR-03, ADR-04) | Late payment: authorisation voided, `409 HOLD_EXPIRED` shown on the checkout return page; Booking Expired |
| RULE-02 | COMP-06 `depositFor(total)`; called at TR-02/TR-11 | Pure function, integer pence, half-up (ADR-10) | n/a (computed) |
| RULE-03 | COMP-04 guard on TR-02 and TR-11 | In the transaction: for each date d in the Booking, `COUNT(bookings WHERE organiser_id = O AND space_id = S AND state = Provisional AND d BETWEEN first_date AND last_date)`; reject if any count ≥ 2 and there's no active override. Note: under exclusive holds (ADR-02) this can't be reached (R-01, Q-03) | `422 PROVISIONAL_LIMIT_REACHED` (AC-03.2, AC-04.3); in TR-11 the offer passes on (A-09) |
| RULE-04 | COMP-06 `refundFor(deposit, party=Organiser, firstDate, cancelDateVenueLocal)` called in TR-08 | days = first_date − cancellation date (Venue time zone, calendar days); ≥ 31 → max(0, deposit − 5000); 14–30 → half-up(deposit × 0.5); ≤ 13 → 0 (A-11) | n/a; the quote is shown before confirming (API-09 GET) |
| RULE-05 | COMP-06 `refundFor(party=VenueManager)` → full Deposit when Deposit `Paid` | Pure function | n/a |
| RULE-06 | COMP-08 `offerReleasedDates(spaceId, dates)` called inside TR-07/TR-08/TR-09 transactions and on offer pass-on | Repeat: select the first `Waiting` Entry for the Space (ordered by `joined_at`, then id) whose **whole** date range overlaps the released dates and has no `held_dates` rows (A-09, full match); set Offered and insert holds; stop when no eligible Entry. 24h lapse by COMP-09 | Ineligible Entries stay Waiting |
| RULE-07 | COMP-03 override commands (API-11) + COMP-04 guard lookup | `provisional_limit_overrides` active row for (Organiser, Venue); grant and revoke only by a Venue Manager of that Venue (COMP-02); `audit_events` | `403` for an unassigned Venue Manager |
| RULE-08 | COMP-04 guard on TR-01, TR-02, TR-11; DB `CHECK attendees > 0` | Compare with **current** `spaces.capacity` at each transition | `422 CAPACITY_EXCEEDED` (AC-02.3, AC-03.3) |
| RULE-09 | Request schema in COMP-03 (API-04) + data model | One `space_id`; inclusive `first_date..last_date` makes dates consecutive by construction; the API accepts `{spaceId, firstDate, lastDate}` only; DB `CHECK last_date ≥ first_date` | `422 INVALID_DATE_RANGE` / schema error (AC-02.2) |
| RULE-10 | COMP-04 transition table: the only route into Confirmed is TR-03, called by COMP-07 after capture | Code structure + guard `deposit.status = Paid` | `409 INVALID_TRANSITION` |
| RULE-11 | COMP-10 + DB `UNIQUE(invoices.booking_id)`; Invoice created in the TR-05 transaction; no accounting integration exists | Constraint + idempotent PDF job | A duplicate insert is ignored (AC-07.3) |
| RULE-12 | COMP-04 transition table (cancel allowed from Enquiry, Provisional, Confirmed only) + COMP-02 (Organiser owner or Venue Manager of the Venue) | Transition table + policy | `409 INVALID_TRANSITION` (AC-09.7) / `403` |
| RULE-13 | COMP-05: `held_dates` inserted only in TR-02, TR-11 and Waitlist offers, never in TR-01 | Code structure; availability ignores Enquiries | n/a (AC-02.4) |
| RULE-14 | COMP-02 on every Venue Manager command and query (API-06, 09, 10, 11, 14, 15, Booking lists) | `EXISTS venue_managers(venue_id, user_id)`; list queries joined to `venue_managers` | `403 FORBIDDEN` (AC-01.3, AC-03.5, AC-08.2, AC-13.2) |
| RULE-15 | COMP-08 join (API-12) | In the transaction: reject if **no** requested date for the Space has a `held_dates` row | `409 SPACE_AVAILABLE` with a hint to create a Booking (AC-11.2) |
| RULE-16 | COMP-04 guard on TR-10 + COMP-02 | state = Confirmed; caller is a Venue Manager of the Venue; venue_local_today ≥ first_date (ADR-08) | `409 INVALID_TRANSITION` / `403` (AC-08.2, AC-08.3) |

### 7.4 Interfaces

All endpoints are HTTP JSON under `/api`, authenticated by the platform's existing session or token mechanism (A-02). Error body: `{ "error": { "code": "DATES_UNAVAILABLE", "message": "…", "details": {…} } }`. Money is in pence plus a formatted string. Dates are ISO `YYYY-MM-DD` (Venue local); instants are ISO-8601 UTC.

#### API-01: Manage Venues and Spaces
- **Type / operation:** `POST /api/admin/venues`, `PATCH /api/admin/venues/{venueId}`, `POST /api/admin/venues/{venueId}/spaces`, `PATCH /api/admin/spaces/{spaceId}`, `GET /api/venues/{venueId}`
- **Caller → provider:** COMP-15 → COMP-01
- **Auth:** admin role (A-15 / Q-15) for writes; any signed-in user for GET
- **Request:** Venue `{name, timeZone}`; Space `{name, capacity:int>0, dayRatePence:int≥0, active}`
- **Response:** the Venue with `spaces[]` `{id, name, capacity, dayRatePence, dayRate:"£1,000.00"}`
- **Errors:** validation → 422; duplicate Space name → 409 `DUPLICATE_NAME`; non-admin → 403. Capacity or rate changes don't alter existing Bookings' snapshots (A-20)
- **Traces to:** FR-01, FR-04, AC-01.1

#### API-02: Assign Venue Managers
- **Type / operation:** `PUT /api/admin/venues/{venueId}/managers/{userId}`, `DELETE …/managers/{userId}`, `GET /api/admin/venues/{venueId}/managers`
- **Caller → provider:** COMP-15 → COMP-01
- **Auth:** admin role
- **Request:** none (path); user must have the Venue Manager role
- **Response:** `204` / list `[{userId, name, assignedAt}]`
- **Errors:** user lacks role → 422 `NOT_A_VENUE_MANAGER`; non-admin → 403
- **Traces to:** FR-02, FR-03, AC-01.2

#### API-03: Space availability
- **Type / operation:** `GET /api/spaces/{spaceId}/availability?from=YYYY-MM-DD&to=YYYY-MM-DD` (max 366 days)
- **Caller → provider:** COMP-13 → COMP-05
- **Auth:** signed-in user
- **Response:** `{ dates: [{date, available: bool}] }`. No other Organiser's details are exposed (NFR-05, NFR-07)
- **Errors:** range too large → 422
- **Traces to:** FR-08, FR-13, AC-02.4, AC-11.1

#### API-04: Create Booking (Enquiry)
- **Type / operation:** `POST /api/bookings`
- **Caller → provider:** COMP-13 → COMP-03 → COMP-04 (TR-01)
- **Auth:** Organiser role
- **Request:** `{spaceId: uuid, firstDate: date, lastDate: date, attendees: int>0}`. One Space only (RULE-09)
- **Response:** `201 {id, state:"Enquiry", spaceId, firstDate, lastDate, numberOfDates, attendees, dayRatePence, totalValuePence, depositPreviewPence, datesCurrentlyAvailable: bool}`
- **Errors:** `422 INVALID_DATE_RANGE` (lastDate < firstDate, past date) (AC-02.2); `422 CAPACITY_EXCEEDED` (AC-02.3); `404` Space not found or inactive. If dates are currently held, the Enquiry is still created (FR-08 doesn't forbid it, A-15) and the UI offers the Waitlist (Q-18)
- **Traces to:** FR-05, FR-06, FR-07, FR-08, FR-09, TR-01, AC-02.1 to AC-02.4

#### API-05: Read Bookings
- **Type / operation:** `GET /api/bookings/{id}`, `GET /api/bookings?role=organiser|venue-manager&state=&venueId=`
- **Caller → provider:** COMP-13/14 → COMP-03
- **Auth:** COMP-02: owning Organiser, a Venue Manager of the Venue, or an admin
- **Response:** Booking with `state`, `holdExpiresAt`, `deposit {amountPence, status, refundAmountPence, refundStatus}`, `cancellation {party, at, fromState}`, `invoice {number, downloadUrl}`, `allowedActions[]` (derived from COMP-04, so the UI never offers an illegal action)
- **Errors:** `403` / `404`
- **Traces to:** FR-03, FR-14, NFR-05, AC-01.3

#### API-06: Accept Enquiry
- **Type / operation:** `POST /api/bookings/{id}/accept` with body `{version:int}`
- **Caller → provider:** COMP-14 → COMP-03 → COMP-04 (TR-02)
- **Auth:** Venue Manager of the Venue
- **Response:** `200` Booking (`state:"Provisional"`, `holdExpiresAt`, `deposit.amountPence`)
- **Errors:** `403` not assigned (AC-03.5); `409 DATES_UNAVAILABLE` (AC-03.4); `422 PROVISIONAL_LIMIT_REACHED` (AC-03.2); `422 CAPACITY_EXCEEDED` (AC-03.3); `409 INVALID_TRANSITION` (not Enquiry); `409 STALE_BOOKING`
- **Traces to:** FR-10, FR-11, FR-13, FR-14, TR-02, AC-03.1 to AC-03.5, AC-04.1, AC-04.3

#### API-07: Start Deposit payment
- **Type / operation:** `POST /api/bookings/{id}/deposit/checkout`
- **Caller → provider:** COMP-13 → COMP-07 → payment provider
- **Auth:** owning Organiser
- **Response:** `{checkoutUrl, expiresAt}`. The provider's hosted page; the session expiry is ≤ hold_expires_at
- **Errors:** `409 INVALID_TRANSITION` if not Provisional (AC-05.3); `409 HOLD_EXPIRED`; `502 PAYMENT_PROVIDER_UNAVAILABLE` (retry)
- **Traces to:** FR-16, FR-17, FR-18, AC-05.1, AC-05.3

#### API-08: Payment provider webhook
- **Type / operation:** `POST /api/webhooks/payments`
- **Caller → provider:** payment provider → COMP-07
- **Auth:** signature verified with `PAYMENT_WEBHOOK_SECRET`; idempotent by `provider_event_id`
- **Events handled:** payment authorised → capture and TR-03 (or void, see ADR-04); refund succeeded or failed → Deposit `refund_status`
- **Response:** `200` once recorded (also for duplicates); `400` bad signature
- **Traces to:** FR-17, FR-18, FR-31, TR-03, RULE-01, RULE-10, AC-05.2

#### API-09: Cancellation quote and cancel
- **Type / operation:** `GET /api/bookings/{id}/cancellation-quote` → `{refundPence, tier, daysBefore}`; `POST /api/bookings/{id}/cancel` with body `{version, reason?}`
- **Caller → provider:** COMP-13/14 → COMP-03 → COMP-06, COMP-04 (TR-06/07/08)
- **Auth:** owning Organiser or a Venue Manager of the Venue. The cancelling party is derived from the caller, not the request
- **Response:** Booking `state:"Cancelled"`, `cancellation{party, at, fromState}`, `deposit.refundAmountPence`, `refundStatus`
- **Errors:** `409 INVALID_TRANSITION` from In Progress, Completed, Expired, No-Show or Cancelled (AC-09.7); `403`; `409 STALE_BOOKING`
- **Traces to:** FR-25 to FR-31, TR-06, TR-07, TR-08, AC-09.1 to AC-09.7, AC-10.1 to AC-10.3

#### API-10: Mark No-Show
- **Type / operation:** `POST /api/bookings/{id}/no-show` with body `{version}`
- **Caller → provider:** COMP-14 → COMP-03 → COMP-04 (TR-10)
- **Auth:** Venue Manager of the Venue
- **Errors:** `403` (Organiser or unassigned, AC-08.2); `409 INVALID_TRANSITION` (not Confirmed, AC-08.3); `422 TOO_EARLY` (before the first date)
- **Traces to:** FR-20, FR-21, TR-10, AC-08.1 to AC-08.3

#### API-11: Provisional-limit override
- **Type / operation:** `POST /api/venues/{venueId}/provisional-limit-overrides` `{organiserId}`; `DELETE /api/venues/{venueId}/provisional-limit-overrides/{organiserId}`; `GET` list
- **Caller → provider:** COMP-14 → COMP-03
- **Auth:** Venue Manager of the Venue
- **Response:** `{organiserId, venueId, grantedBy, grantedAt}`
- **Errors:** `403`; `409 OVERRIDE_EXISTS`
- **Traces to:** FR-12, RULE-07, AC-04.1, AC-04.2

#### API-12: Waitlist join, list, leave
- **Type / operation:** `POST /api/waitlist-entries` `{spaceId, firstDate, lastDate}`; `GET /api/waitlist-entries?mine`; `DELETE /api/waitlist-entries/{id}`
- **Caller → provider:** COMP-13 → COMP-08
- **Auth:** Organiser (own Entries only)
- **Response:** `{id, spaceId, firstDate, lastDate, joinedAt, offerStatus, offerExpiresAt}`
- **Errors:** `409 SPACE_AVAILABLE` (RULE-15, AC-11.2); `409 ALREADY_ON_WAITLIST`; `422 INVALID_DATE_RANGE`
- **Traces to:** FR-32, FR-33, FR-38, AC-11.1, AC-11.2

#### API-13: Accept or decline a Waitlist offer
- **Type / operation:** `POST /api/waitlist-entries/{id}/accept` `{attendees:int>0}`; `POST /api/waitlist-entries/{id}/decline`
- **Caller → provider:** COMP-13 → COMP-08 → COMP-04 (TR-11)
- **Auth:** the Entry's Organiser
- **Response:** accept → `201` Booking (`state:"Provisional"`, `holdExpiresAt`, Deposit); decline → `204`
- **Errors:** `409 OFFER_NOT_ACTIVE` (lapsed or not offered); `422 CAPACITY_EXCEEDED` (can retry within the window); `422 PROVISIONAL_LIMIT_REACHED` (offer passes on, A-09) (AC-12.4)
- **Traces to:** FR-36, FR-37, TR-11, AC-12.2, AC-12.4

#### API-14: Calendar of Bookings per Space
- **Type / operation:** `GET /api/spaces/{spaceId}/calendar?from=&to=&includeClosed=false`
- **Caller → provider:** COMP-14 → COMP-03 (read model over `bookings`, `held_dates`, `waitlist_entries`)
- **Auth:** Venue Manager of the Venue (RULE-14)
- **Response:** `{space, bookings:[{id, firstDate, lastDate, organiser:{id, name}, state, holdExpiresAt}], waitlistOffers:[{firstDate, lastDate, offerExpiresAt}]}`. Cancelled and Expired are excluded unless `includeClosed=true`
- **Errors:** `403` (AC-13.2); range > 366 days → 422
- **Traces to:** FR-39, NFR-09, AC-13.1, AC-13.2

#### API-15: Download Invoice
- **Type / operation:** `GET /api/bookings/{id}/invoice` → `302` to a signed object storage URL (5-minute expiry)
- **Caller → provider:** COMP-13/14 → COMP-10
- **Auth:** owning Organiser or a Venue Manager of the Venue (FR-23, NFR-05)
- **Errors:** `404` no Invoice; `409 INVOICE_PENDING` while the PDF renders
- **Traces to:** FR-23, AC-07.2

#### API-16: Scheduler contract (internal)
- **Type / operation:** `runDueTransitions(now)` job entry point (CLI or command invoked by cron every minute)
- **Caller → provider:** platform cron → COMP-09
- **Behaviour:** in order, in batches of 100, each item in its own transaction with `FOR UPDATE SKIP LOCKED`: (1) TR-09 for `state=Provisional AND hold_expires_at < now`; (2) Waitlist offers with `offer_status=Offered AND offer_expires_at < now` → PassedOn + next offer; (3) TR-04 for `state=Confirmed AND first_date_end_at ≤ now`; (4) TR-05 for `state=InProgress AND last_date_end_at ≤ now`; (5) hold-expiry reminder 12h before `hold_expires_at` (`hold_reminder_sent_at IS NULL`). Emits the metric `sweeper.oldest_overdue_seconds`
- **Traces to:** NFR-02, FR-15, FR-19, FR-22, FR-37, FR-40

#### API-17: Outbox events (internal contract)
- **Type / operation:** `outbox_events.event_type` ∈ `EnquiryCreated`, `BookingProvisional`, `HoldExpiringSoon`, `BookingConfirmed`, `BookingCancelled`, `BookingExpired`, `BookingNoShow`, `BookingCompleted`, `WaitlistOfferIssued`, `IssueRefund`, `RenderInvoicePdf`
- **Caller → provider:** COMP-04/08/09 → COMP-11 (emails), COMP-07 (refunds), COMP-10 (PDF)
- **Behaviour:** at-least-once; consumers are idempotent (refund uses the provider idempotency key = deposit id; PDF render is skipped if `pdf_status = Generated`); backoff 1m, 5m, 30m, 2h, then `Failed` and alert
- **Traces to:** FR-31, FR-35, FR-40, FR-41, FR-23

### 7.5 Key Flows

#### FLOW-01: Organiser makes an Enquiry (US-02)
```mermaid
sequenceDiagram
    actor O as Organiser
    participant UI as COMP-13 Organiser UI
    participant BS as COMP-03 Booking Service
    participant SM as COMP-04 State Machine
    participant DB as COMP-16 DB
    O->>UI: choose Space, firstDate..lastDate, attendees
    UI->>BS: GET availability (API-03)
    UI->>BS: POST /api/bookings (API-04)
    BS->>BS: validate RULE-09 range, RULE-08 capacity
    alt invalid
        BS-->>UI: 422 INVALID_DATE_RANGE / CAPACITY_EXCEEDED
    else valid
        BS->>SM: TR-01
        SM->>DB: INSERT bookings (Enquiry, day rate, total) + booking_transitions + outbox EnquiryCreated
        Note over SM,DB: no held_dates insert (RULE-13)
        SM-->>UI: 201 Enquiry, totalValuePence
    end
```

#### FLOW-02: Venue Manager accepts an Enquiry, with the atomic hold (US-03, US-04)
```mermaid
sequenceDiagram
    actor VM as Venue Manager
    participant BS as COMP-03 Booking Service
    participant AP as COMP-02 Access Policy
    participant SM as COMP-04 State Machine
    participant AV as COMP-05 Held Dates
    participant DB as COMP-16 DB
    VM->>BS: POST /bookings/{id}/accept (API-06)
    BS->>AP: canActAsVenueManager(venueId)
    alt not assigned
        AP-->>VM: 403 (AC-03.5)
    end
    BS->>SM: TR-02
    SM->>DB: BEGIN; SELECT booking FOR UPDATE; SELECT space FOR UPDATE
    SM->>SM: state = Enquiry? attendees <= capacity (RULE-08)? RULE-03 count or override (RULE-07)?
    SM->>AV: hold(spaceId, dates, bookingId)
    AV->>DB: INSERT held_dates (space_id, date) x N
    alt unique violation (date held by another Booking or Waitlist offer)
        DB-->>SM: conflict
        SM->>DB: ROLLBACK
        SM-->>VM: 409 DATES_UNAVAILABLE (AC-03.4)
    else ok
        SM->>DB: UPDATE booking Provisional, hold_expires_at = now+72h; INSERT deposit Due (25%); transition; outbox BookingProvisional; COMMIT
        SM-->>VM: 200 Provisional (AC-03.1)
    end
```
Two Venue Managers accepting overlapping Enquiries at the same time: the second blocks on the Space row lock and then gets the unique violation → 409 (NFR-01).

#### FLOW-03: Deposit payment and confirmation, including a late payment (US-05)
```mermaid
sequenceDiagram
    actor O as Organiser
    participant PS as COMP-07 Deposit & Payment
    participant P as Payment provider
    participant SM as COMP-04 State Machine
    participant DB as COMP-16 DB
    O->>PS: POST deposit/checkout (API-07)
    PS->>P: create checkout (manual capture, amount = Deposit, expires <= hold_expires_at)
    P-->>O: hosted payment page
    O->>P: pays
    P->>PS: webhook payment authorised (API-08)
    PS->>DB: record provider_event_id (dedupe); BEGIN; SELECT booking FOR UPDATE
    alt Provisional and now <= hold_expires_at
        PS->>P: capture (10s timeout)
        alt capture ok
            PS->>SM: TR-03 (Deposit Paid, Confirmed, transition, outbox)
            SM->>DB: COMMIT
        else capture failed
            PS->>DB: ROLLBACK (stays Provisional; Organiser can retry)
        end
    else Expired / Cancelled / hold passed
        PS->>P: void authorisation (no money taken, AC-05.3)
        PS->>DB: COMMIT audit only
    end
```

#### FLOW-04: Hold expiry and release to the Waitlist (US-06, US-12)
```mermaid
sequenceDiagram
    participant C as Cron (every 1 min)
    participant SW as COMP-09 Sweeper
    participant SM as COMP-04 State Machine
    participant WL as COMP-08 Waitlist Service
    participant DB as COMP-16 DB
    C->>SW: runDueTransitions(now) (API-16)
    SW->>DB: SELECT Provisional bookings WHERE hold_expires_at < now FOR UPDATE SKIP LOCKED
    loop each due Booking (own transaction)
        SW->>SM: TR-09 -> Expired
        SM->>DB: DELETE held_dates WHERE booking_id
        SM->>WL: offerReleasedDates(space, dates)
        WL->>DB: first Waiting Entry by joined_at whose whole range is free
        alt eligible Entry
            WL->>DB: Entry Offered, offer_expires_at = now+24h, INSERT held_dates (waitlist_entry_id), outbox WaitlistOfferIssued
        else none
            Note over WL: dates stay available
        end
        SM->>DB: transition + outbox BookingExpired; COMMIT
    end
```

#### FLOW-05: Cancellation with refund (US-09, US-10)
```mermaid
sequenceDiagram
    actor U as Organiser or Venue Manager
    participant BS as COMP-03 Booking Service
    participant PR as COMP-06 Pricing & Refund
    participant SM as COMP-04 State Machine
    participant WL as COMP-08 Waitlist Service
    participant PS as COMP-07 Deposit & Payment
    participant P as Payment provider
    U->>BS: GET cancellation-quote (API-09)
    BS->>PR: refundFor(deposit, party, firstDate, today in Venue time zone)
    PR-->>U: refund amount + tier
    U->>BS: POST cancel
    BS->>SM: TR-06 / TR-07 / TR-08 (by current state; RULE-12, RULE-14)
    alt state not in Enquiry, Provisional, Confirmed
        SM-->>U: 409 INVALID_TRANSITION (AC-09.7)
    else ok
        SM->>SM: record party, time, fromState (FR-29); refund on Deposit if Paid (RULE-04 / RULE-05)
        SM->>WL: if dates were held: delete held_dates, offerReleasedDates (RULE-06)
        SM-->>U: 200 Cancelled
        SM-)PS: outbox IssueRefund (if refund > 0)
        PS->>P: refund(paymentRef, amount, idempotencyKey = deposit id)
        P-->>PS: webhook refund succeeded / failed -> refund_status
    end
```

#### FLOW-06: Waitlist offer accepted or lapsed (US-11, US-12)
```mermaid
sequenceDiagram
    actor O as Organiser (Entry E1)
    participant WL as COMP-08 Waitlist Service
    participant SM as COMP-04 State Machine
    participant SW as COMP-09 Sweeper
    participant DB as COMP-16 DB
    Note over O: email WaitlistOfferIssued with 24h deadline (FR-35)
    alt accepts within 24h
        O->>WL: POST accept {attendees} (API-13)
        WL->>DB: lock Entry; Offered and now <= offer_expires_at?
        WL->>SM: TR-11 guards RULE-08, RULE-03/RULE-07
        alt guards pass
            SM->>DB: INSERT Booking Provisional (+72h), Deposit Due; move held_dates to booking; Entry Accepted; COMMIT
            SM-->>O: 201 Provisional (AC-12.2)
        else RULE-03 blocked
            WL->>DB: Entry PassedOn, offer next Entry (A-09) (AC-12.4)
        else capacity
            WL-->>O: 422 CAPACITY_EXCEEDED (retry within window)
        end
    else 24h elapse or decline
        SW->>WL: lapse (API-16 step 2) / decline (API-13)
        WL->>DB: E1 PassedOn; delete E1 held_dates; offer E2 if eligible (AC-12.3)
    end
```

#### FLOW-07: Event progression, Invoice and No-Show (US-07, US-08)
```mermaid
sequenceDiagram
    actor VM as Venue Manager
    participant SM as COMP-04 State Machine
    participant SW as COMP-09 Sweeper
    participant IG as COMP-10 Invoice Generator
    participant S as Object storage
    opt during the first booked date (Venue local)
        VM->>SM: POST no-show (API-10), TR-10 if Confirmed (AC-08.1)
    end
    SW->>SM: first_date_end_at passed and still Confirmed -> TR-04 In Progress (AC-07.1)
    SW->>SM: last_date_end_at passed and In Progress -> TR-05 Completed
    SM->>SM: INSERT invoices (UNIQUE booking_id), outbox RenderInvoicePdf, BookingCompleted
    IG->>IG: skip if pdf_status = Generated (AC-07.3)
    IG->>S: render PDF and upload (no Xero, AC-07.4)
    IG->>IG: pdf_status = Generated
```

US-01 (setup) and US-13 (calendar) are single request/response reads and writes (API-01, API-02, API-14) and need no sequence diagram.

### 7.6 UI Changes

All screens are new (COMP-13/14/15), built in the platform's frontend framework (unknown, Q-02). Every screen has loading, empty, error and success states, and every action button comes from `allowedActions` (API-05).

| Screen | Users | Content and states |
|---|---|---|
| Space page: availability + "Request booking" | Organiser | Date-range picker showing available and unavailable dates (API-03); attendees with a capacity hint; live total and Deposit preview; if any date is unavailable: "Join Waitlist" as the primary action (RULE-15) with the Enquiry still allowed (Q-18); errors inline (422 codes) |
| My Bookings / Booking detail | Organiser | State badge with text label; hold countdown (`holdExpiresAt`) for Provisional; "Pay Deposit" (API-07); "Cancel" opens a confirmation showing the refund quote (API-09, R-03); Invoice download once Completed |
| My Waitlist | Organiser | Entries with status; an offer card with deadline, an attendees field, Accept and Decline; Leave |
| Enquiry inbox | Venue Manager | Enquiries for assigned Venues; Accept (with conflict and limit errors explained); Cancel with reason (declines, A-18) |
| Calendar of Bookings per Space | Venue Manager | Month and week grid plus an accessible list view (NFR-08); each Booking shows Organiser, dates and state, with the state shown by text label **and** pattern (Provisional hatched, Confirmed solid, In Progress solid + icon; NFR-09); Waitlist offer holds shown; click → Booking detail with Accept, Cancel and No-Show (No-Show shown only on or after the first date) |
| Provisional-limit overrides | Venue Manager | List, grant and revoke per Organiser for the Venue (API-11), showing who granted and when |
| Venue / Space / Venue Manager admin | Administrator | CRUD forms (API-01, API-02) |

### 7.7 Integrations

| Service | Purpose | Interface | Auth (by name) | Limits / cost tier | Failure handling |
|---|---|---|---|---|---|
| Payment provider (Stripe recommended, ADR-04) | Deposit checkout, capture, void, refund | `PaymentGateway` port; hosted checkout; webhooks (API-08) | `PAYMENT_PROVIDER_API_KEY`, `PAYMENT_WEBHOOK_SECRET` | Pay-as-you-go card fees; no monthly fee for the standard tier | Checkout failure → 502 and retry; capture failure → stays Provisional; refund failures retried, then `Failed` + ops alert (Q-19); webhooks deduplicated |
| Email (existing platform service or a transactional provider, ADR-06) | FR-35, FR-40, FR-41 | Outbox → COMP-11 | `EMAIL_PROVIDER_API_KEY` (if a provider is used) | Low volume (a few per Booking) | Retry with backoff; `Failed` after 5 attempts + alert; the state change is unaffected |
| Object storage (ADR-05) | Invoice PDFs | Put object; signed GET URL | `INVOICE_STORAGE_BUCKET`, storage credentials by platform convention | Negligible | Render job retried; `INVOICE_PENDING` shown meanwhile |
| Platform cron / scheduler (ADR-03) | Trigger API-16 every minute | Command or HTTP call with an internal token | `SCHEDULER_TOKEN` if HTTP | n/a | Self-healing on the next run; overdue alert |

No accounting integration (Xero) — BRD §5.2, FR-24.

## 8. Cross-Cutting Concerns

- **Security (NFR-05):** authentication is the platform's existing mechanism (A-02). Authorisation is centralised in COMP-02, and every query for Venue Manager screens is joined to `venue_managers` (RULE-14). Organisers see only their own Bookings, Deposits, Invoices and Waitlist Entries. Inputs are schema-validated (RULE-09). The cancelling party and actor are derived from the session, never from the request body. Webhook signatures are verified; no card data is stored (hosted checkout). Secrets are referenced only by env var name. Invoice URLs are signed and short-lived. Mutating endpoints have CSRF protection per the platform's convention.
- **Performance and scalability:** low volume (Venue bookings). Indexed deadline columns keep the sweeper O(due items). The calendar query is bounded to 366 days and indexed on `(space_id, first_date, last_date)`. Held-date inserts are N rows per Booking (N = number of dates).
- **Reliability and error handling (NFR-01, NFR-02):** atomic transitions (ADR-07); the DB unique guard (ADR-02); an idempotent sweeper with SKIP LOCKED (ADR-03); outbox at-least-once delivery with idempotent consumers (ADR-06); webhook dedupe (ADR-04). Optimistic `version` gives `409 STALE_BOOKING` for stale screens.
- **Observability:** structured log per transition (`bookingId`, `TR-xx`, from, to, actor). Metrics: `sweeper.oldest_overdue_seconds` (alert > 180s, NFR-02), `held_dates.conflict_count`, `refund.failed_count`, `outbox.failed_count`, `invoice.pdf_failed_count`. A daily invariant check query (two holding Bookings overlapping on one Space-date, which must be 0) supports OBJ-01, with an alert if it's non-zero.
- **Accessibility (NFR-08, NFR-09):** WCAG 2.1 AA. The calendar has a list-view alternative, is keyboard navigable, shows state by text plus pattern (not colour alone), and has 4.5:1 contrast. Countdowns and offer deadlines also show absolute times. Form errors are linked to their fields.
- **Privacy and compliance (NFR-07, NFR-06):** UK GDPR. Organiser data is used only for Booking, Waitlist and invoicing. Availability and the calendar don't expose other Organisers' data to Organisers. Payment data stays with the provider. Waitlist Entries are purged 30 days after their dates pass (A-21). Financial records and audit tables are retained per the Finance policy (Q-16). The payment provider is a data processor (DPA needed).
- **Correctness (NFR-03, NFR-04):** ADR-10. Integer pence with half-up rounding is documented here and in COMP-06 tests. Day counts and date deadlines use the Venue IANA time zone (DST handled by the time zone library). Hold and offer windows are absolute durations (72h, 24h) in UTC.

## 9. Deployment and Configuration

- **Environment variables (names only):** `PAYMENT_PROVIDER_API_KEY`, `PAYMENT_WEBHOOK_SECRET`, `EMAIL_PROVIDER_API_KEY` (if a new provider), `EMAIL_FROM_ADDRESS`, `INVOICE_STORAGE_BUCKET`, `SCHEDULER_TOKEN` (if the sweeper is HTTP-triggered), `BOOKING_FEATURE_ENABLED`.
- **Infrastructure:** a cron entry every minute for API-16; an outbox worker loop (can share the same job runner); a private object storage bucket; payment provider account and webhook endpoint registration; email sender domain (SPF/DKIM).
- **Migrations (COMP-16):** create enums and tables from §7.1 in dependency order: venues → spaces → venue_managers → bookings → held_dates → deposits → invoices → waitlists → waitlist_entries → provisional_limit_overrides → audit and outbox tables. If Venues and Spaces already exist (BRD D-01), the migration adds the missing columns (`time_zone`, `capacity`, `day_rate_pence`) instead.
- **Rollout:**
  1. Deploy the schema and code behind `BOOKING_FEATURE_ENABLED=false`.
  2. Admins set up Venues, Spaces and Venue Managers (US-01).
  3. Cut-over of in-flight spreadsheet Bookings, **pending Q-16**. Recommended: a one-off import of Confirmed and Provisional Bookings, which inserts `held_dates` (so conflicts surface at import) before go-live (R-06).
  4. Enable per Venue, with a payment provider test-mode dry run.
  5. Enable the sweeper last, after verifying hold expiry in staging.
- **Rollback:** disable the feature flag (UI and API return 404); the sweeper stops via the same flag. Data is kept. Refunds already issued are unaffected. The schema is additive, so no destructive rollback is needed.

## 10. Impact on Existing System

No codebase was available, so paths are logical (to be mapped to the real layout, Q-02).

| File / Module | Change | Notes |
|---|---|---|
| `booking/` (COMP-01 to COMP-12) | New | Booking module per ADR-01 |
| `web/booking/` (COMP-13 to COMP-15) | New | Organiser, Venue Manager and Admin screens |
| `migrations/` (COMP-16) | New | §7.1 schema |
| Users and roles | Modified (probably) | Needs Organiser, Venue Manager and administrator roles (A-02, Q-15) |
| Venue / Space data | New or Modified | Depends on BRD D-01 |
| Notification / email service | New or Modified | ADR-06 |
| Cron / job runner configuration | Modified | API-16 every minute; outbox worker |
| Spreadsheets / email process | Replaced (business process) | Cut-over per Q-16 |

## 11. Traceability Matrix

| Requirement ID | Design elements | Notes |
|---|---|---|
| BR-01 | COMP-01, COMP-03, COMP-13, COMP-14, COMP-15, API-01 to API-15 | |
| BR-02 | ADR-02, COMP-05, `held_dates` PK, FLOW-02 | Exclusive holds per A-03 / Q-03 |
| BR-03 | ADR-07, COMP-04, §7.2 | |
| BR-04 | COMP-06, COMP-07, ADR-04, ADR-10, FLOW-03, FLOW-05 | |
| BR-05 | COMP-09, ADR-03, TR-09, FLOW-04 | |
| BR-06 | COMP-08, ADR-09, FLOW-04, FLOW-06 | |
| BR-07 | COMP-14, API-14 | |
| BR-08 | COMP-10, ADR-05, FLOW-07 | |
| FR-01 | COMP-01, API-01, `venues`, `spaces` | |
| FR-02 | COMP-01, API-02, `venue_managers` | |
| FR-03 | COMP-02, API-05, API-14 | |
| FR-04 | COMP-01, COMP-15, API-01, API-02 | Admin role per A-15 / Q-15 |
| FR-05 | COMP-03, API-04, TR-01, FLOW-01 | |
| FR-06 | COMP-03 schema, `bookings` CHECK, RULE-09 (§7.3) | |
| FR-07 | COMP-04 guard (TR-01, TR-02, TR-11) | |
| FR-08 | COMP-05 (no hold at TR-01), API-03 | |
| FR-09 | COMP-06, API-04 response | |
| FR-10 | API-06, TR-02, FLOW-02 | |
| FR-11 | COMP-04 RULE-03 guard | Can't be reached under exclusive holds, see Q-03 / R-01 |
| FR-12 | API-11, `provisional_limit_overrides`, `audit_events` | Scope per A-14 / Q-12 |
| FR-13 | ADR-02, COMP-05, FLOW-02 | |
| FR-14 | `bookings.hold_expires_at`, API-05, COMP-13/14 countdown | |
| FR-15 | COMP-09, TR-09, FLOW-04 | |
| FR-16 | COMP-06, `deposits.amount_pence` | |
| FR-17 | COMP-07, API-07, API-08, FLOW-03 | Online payment per A-04 / Q-04 |
| FR-18 | COMP-07 guard + void, COMP-04 transition table | |
| FR-19 | COMP-09, TR-04, ADR-08 | Timing per A-06 / Q-05 |
| FR-20 | API-10, TR-10 | |
| FR-21 | COMP-02, COMP-04 TR-10 guard | |
| FR-22 | COMP-09, TR-05 | |
| FR-23 | COMP-10, API-15, ADR-05 | Content per A-12 / Q-10 |
| FR-24 | §2.3, §7.7: no accounting integration | |
| FR-25 | API-09, TR-06, TR-07, TR-08, FLOW-05 | |
| FR-26 | COMP-04 transition table | |
| FR-27 | COMP-06 RULE-04, API-09 quote | Boundaries per A-11 / Q-09 |
| FR-28 | COMP-06 RULE-05 | |
| FR-29 | `bookings.cancelled_*`, `deposits.refund_amount_pence` | |
| FR-30 | COMP-05 delete `held_dates` in TR-07, TR-08, TR-09 | |
| FR-31 | COMP-07, API-17 `IssueRefund`, API-08 | Failure process Q-19 |
| FR-32 | COMP-08, API-12, `waitlists`, `waitlist_entries` | |
| FR-33 | COMP-08 RULE-15 check, API-12 | |
| FR-34 | COMP-08 `offerReleasedDates`, FLOW-04 | Full match per A-09 / Q-08 |
| FR-35 | `offer_expires_at`, outbox `WaitlistOfferIssued`, COMP-11 | |
| FR-36 | API-13, TR-11, FLOW-06 | Attendees per A-08 / Q-07 |
| FR-37 | COMP-09 step 2, API-13 decline, FLOW-06 | |
| FR-38 | API-12 GET/DELETE, COMP-13 | |
| FR-39 | API-14, COMP-14 | |
| FR-40 | API-17 events, COMP-11, API-16 step 5 | |
| FR-41 | API-17 events, COMP-11 | |
| FR-42 | `booking_transitions`, COMP-12, ADR-07 | |
| NFR-01 | ADR-02, ADR-07, FLOW-02 | |
| NFR-02 | ADR-03, COMP-09, API-16, §8 metric | |
| NFR-03 | ADR-10, COMP-06 | |
| NFR-04 | ADR-10, `venues.time_zone`, `first_date_end_at`, `last_date_end_at` | |
| NFR-05 | COMP-02, §8 Security | |
| NFR-06 | `booking_transitions`, `audit_events` | Retention period open (Q-16) |
| NFR-07 | §8 Privacy | |
| NFR-08 | §7.6, §8 Accessibility | |
| NFR-09 | §7.6 calendar | |
| TR-01 to TR-11 | §7.2 table (each with trigger, enforcement, guards) | |
| RULE-01 to RULE-16 | §7.3 table (each with enforcement point) | RULE-03 effectively unreachable (Q-03) |
| US-01 (AC-01.1, AC-01.2, AC-01.3) | API-01, API-02, COMP-02 | |
| US-02 (AC-02.1 to AC-02.4) | API-04, API-03, FLOW-01 | |
| US-03 (AC-03.1 to AC-03.5) | API-06, FLOW-02 | |
| US-04 (AC-04.1 to AC-04.3) | API-11, RULE-03/RULE-07 guard | |
| US-05 (AC-05.1 to AC-05.3) | API-07, API-08, FLOW-03 | |
| US-06 (AC-06.1, AC-06.2) | API-16, FLOW-04 | |
| US-07 (AC-07.1 to AC-07.4) | API-16, COMP-10, FLOW-07 | |
| US-08 (AC-08.1 to AC-08.3) | API-10, FLOW-07, ADR-08 | |
| US-09 (AC-09.1 to AC-09.7) | API-09, COMP-06, FLOW-05 | |
| US-10 (AC-10.1 to AC-10.3) | API-09, FLOW-05 | |
| US-11 (AC-11.1, AC-11.2) | API-12, COMP-08 | |
| US-12 (AC-12.1 to AC-12.4) | COMP-08, API-13, FLOW-04, FLOW-06 | AC-12.4 handling per A-09 |
| US-13 (AC-13.1, AC-13.2) | API-14, COMP-14 | |
| Entities: Venue, Space, Organiser, Venue Manager, Booking, Deposit, Invoice, Waitlist, Waitlist Entry | §7.1 | Organiser and Venue Manager are user roles |
| States: Enquiry, Provisional, Confirmed, In Progress, Completed, Cancelled, Expired, No-Show | `booking_state` enum, §7.2 | |

**Not fully covered (partial pending answers):** FR-11/RULE-03 (designed, but unreachable under exclusive holds: Q-03); NFR-06 (retention period: Q-16); FR-31 (refund-failure operations process: Q-19). Nothing in the BRD is left without a design element.

## 12. Risks and Technical Debt

| ID | Risk / debt | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | RULE-03 conflicts with exclusive holds (BRD R-01). If Operations meant non-exclusive holds, ADR-02 changes | High | High | Resolve Q-03 before build; ADR-02 is isolated in COMP-05 |
| R-02 | The design is built against an unknown stack; component and file mapping may need rework | High | Medium | Q-02; the design is stack-neutral; ADR-01 |
| R-03 | Sweeper not running (cron misconfigured) leaves holds un-expired | Medium | High | Overdue metric alert at 3 min; self-healing; staging check before enabling |
| R-04 | Capture call while holding a row lock slows the sweeper for that row | Low | Low | 10s timeout; SKIP LOCKED means the sweeper skips it and retries on the next run |
| R-05 | Refund fails at the provider, so the Organiser isn't refunded | Low | Medium | Retries, `Failed` status, alert, ops procedure (Q-19) |
| R-06 | In-flight spreadsheet Bookings clash at go-live | Medium | High | Import before enabling, through `held_dates` (Q-16) |
| R-07 | A Venue Manager forgets to mark No-Show on the first date, so the Booking Completes and an Invoice is issued | Medium | Low | Day-1 reminder in the UI; Q-05 |
| R-08 | Waitlist offer emails go unseen, so dates are held for 24h for nothing | Medium | Low | Clear deadline in the email; FR-35 |
| R-09 | Venue time zone or capacity edited after Bookings exist | Low | Medium | Capacity rechecked at TR-02/TR-11 only; time zone changes recompute `*_date_end_at` for open Bookings in the same admin transaction |

## 13. Dependencies

- **EventSpace platform (internal, BRD D-01):** user accounts and authentication, roles (Organiser, Venue Manager, administrator), relational DB with transactions, unique constraints and `FOR UPDATE SKIP LOCKED`, a job runner or cron, a frontend framework. All unconfirmed (Q-02).
- **Payment provider (third-party, BRD D-02):** Stripe recommended (Checkout, manual capture, Refunds, webhooks), standard pay-as-you-go tier. Server SDK at the latest stable major for the stack.
- **Email (BRD D-03):** the existing platform service, or a transactional email provider (for example Postmark or Amazon SES), free or low tier.
- **PDF library (BRD D-04):** for example PDFKit (Node), or the stack's equivalent.
- **Object storage:** the platform's existing S3-compatible storage.
- **Time zone library:** the stack's IANA-aware date library.
- **People:** Operations (Q-03, Q-05, Q-06, Q-08, Q-11, Q-12, Q-17), Finance (Q-09, Q-10, Q-16, Q-19), Tech lead (Q-02).

## 14. Assumptions

| ID | Assumption | Origin | Impact if wrong | Related question / ADR |
|---|---|---|---|---|
| A-01 | Designed against draft BRD-VEN-112 v0.1 (not approved; open questions that affect the design remain) | Unanswered question | Revisions to §7 when the BRD changes | Q-01 |
| A-02 | No codebase was available. EventSpace has user accounts and auth, a relational DB with transactions, unique constraints and row locks, a cron or job runner, and a web frontend; Booking is built as a module in it | Unanswered question (BRD A-15) | Stack mapping, ADR-01, ADR-03 | Q-02, ADR-01, ADR-07 |
| A-03 | Provisional holds are exclusive per Space-date (BRD A-01); RULE-03 is still checked literally | Unanswered question | ADR-02, availability, Waitlist trigger | Q-03, ADR-02 |
| A-04 | Deposits are paid online through a provider with authorise-then-capture; refunds go through the provider (BRD A-06) | Unanswered question | COMP-07, API-07, API-08 | Q-04, ADR-04 |
| A-05 | A 1-minute sweeper is acceptable for the 5-minute tolerance (BRD A-13) | Inferred | ADR-03 | Q-02, ADR-03 |
| A-06 | TR-04 is applied at the end of the first booked date; No-Show is markable during the first date (BRD A-02) | Unanswered question | §7.2 timing | Q-05, ADR-08 |
| A-07 | An outstanding Waitlist offer holds the dates for 24h | Inferred | ADR-09; availability during offers | Q-06, ADR-09 |
| A-08 | The number of attendees is supplied when the Organiser accepts a Waitlist offer | Inferred (gap in BRD) | API-13; Waitlist Entry fields | Q-07 |
| A-09 | Waitlist: full-match only; TR-11 needs no Venue Manager acceptance; new 72h hold; RULE-03 block → offer passes on; capacity error → retry within window (BRD A-05, A-08) | Unanswered question | COMP-08 | Q-08 |
| A-10 | A Waitlist Entry whose offer lapsed or was declined isn't offered again | Inferred | COMP-08 | Q-08 |
| A-11 | Refund tiers: ≥ 31 days → Deposit − £50 (min £0); 14–30 → 50%; ≤ 13 → £0; calendar days in Venue time zone; half-up to the penny (BRD A-04) | Unanswered question | COMP-06 | Q-09, ADR-10 |
| A-12 | The Invoice shows total booking value, Deposit paid and balance due; the record is created at TR-05 and the PDF rendered asynchronously within minutes (BRD A-09) | Unanswered question | COMP-10 | Q-10, ADR-05 |
| A-13 | No-Show: Deposit retained, no Invoice, dates not released (BRD A-17) | Unanswered question | TR-10 side effects | Q-11 |
| A-14 | A RULE-07 override is per Organiser per Venue, unlimited until revoked, granted by that Venue's Venue Managers (BRD Q-14 suggestion) | Unanswered question | `provisional_limit_overrides`, API-11 | Q-12 |
| A-15 | An Enquiry may be created for dates that are currently held; the UI steers the Organiser to the Waitlist | Inferred | API-04, UI | Q-18 |
| A-16 | Notifications are email only (BRD A-11) | Unanswered question | COMP-11 | Q-14, ADR-06 |
| A-17 | Each Venue has an IANA time zone, defaulting to `Europe/London` | Inferred | NFR-04 | ADR-10 |
| A-18 | A Venue Manager declines an Enquiry by cancelling it with a reason (BRD A-03); no amendments in this phase | Unanswered question | New state or commands | Q-17 |
| A-19 | Private object storage is available for Invoice PDFs | Inferred | ADR-05 | Q-02 |
| A-20 | The day rate is snapshotted at TR-01 for display and refreshed at TR-02; later rate changes don't affect Provisional or later Bookings (BRD A-09, BRD §12) | Inferred | Pricing | Q-10 |
| A-21 | Waitlist Entries are purged 30 days after their last date | Inferred (BRD §12) | Retention job | Q-16 |

## 15. Open Questions

"BRD Q-xx" refers to the BRD's own open questions, which remain open there too.

| ID | Question | Why it matters | Recommended answer | Assumption used meanwhile | Owner |
|---|---|---|---|---|---|
| Q-01 | The BRD is a draft with open questions. Proceed with this SDD now, or wait for approval? | IDs here become permanent only after approval | Proceed; revise after BRD approval | A-01 | Product owner |
| Q-02 | What is the EventSpace stack: language, framework, DB engine, hosting, job runner, object storage, auth and roles? | All ADRs are Proposed against an unknown stack | Booking module in the existing app (ADR-01) | A-02, A-05, A-19 | Tech lead |
| Q-03 | Are holds exclusive? What is RULE-03 meant to limit? (BRD Q-01) | Defines ADR-02 and whether RULE-03/RULE-07 ever take effect | Exclusive holds; clarify RULE-03's intent | A-03 | Operations |
| Q-04 | Online Deposit payment via a provider (authorise-then-capture), or manual recording? (BRD Q-07) | Scope of COMP-07 and integrations | Online, Stripe | A-04 | Operations / Finance |
| Q-05 | When can No-Show be marked? Is it acceptable that a forgotten No-Show leads to Completed with an Invoice? (BRD Q-02) | TR-04/TR-10 timing | TR-04 at end of first date (ADR-08) | A-06 | Operations |
| Q-06 | Does a Waitlist offer hold the dates during its 24h? | FCFS fairness vs availability for other Enquiries | Yes (ADR-09) | A-07 | Operations |
| Q-07 | Where does the number of attendees come from for a Booking created by a Waitlist offer? | RULE-08 needs it; a Waitlist Entry doesn't hold it | Ask at acceptance | A-08 | Operations |
| Q-08 | Waitlist matching and acceptance details (BRD Q-05); is a passed-on Entry re-offered? | COMP-08 logic | Per A-09, A-10 | A-09, A-10 | Operations |
| Q-09 | Refund boundaries, time zone and rounding (BRD Q-04) | Refund amounts at the edges | Per A-11 | A-11 | Operations / Finance |
| Q-10 | Invoice content, numbering format and day-rate snapshot point (BRD Q-08) | Invoice correctness | Per A-12, A-20; `INV-000001` | A-12, A-20 | Finance |
| Q-11 | No-Show consequences (BRD Q-09) | TR-10 side effects | Per A-13 | A-13 | Operations / Finance |
| Q-12 | RULE-07 override scope (BRD Q-14) | Data model and API-11 | Per A-14 | A-14 | Operations |
| Q-13 | Is the maintenance "Hold" in scope for this phase? (BRD Q-06) | Would need dates blocked without a Booking. `held_dates` could take a third holder type | Not this phase unless confirmed | — | Operations |
| Q-14 | Notification channels and email service/provider (BRD Q-10) | COMP-11 | Email via the existing service | A-16 | Product owner |
| Q-15 | Who administers Venues, Spaces and Venue Manager assignments? (BRD Q-11) | Role model for API-01/02 | An Operations admin role | A-02 | Operations |
| Q-16 | Retention periods, success targets and migration of in-flight Bookings (BRD Q-12) | NFR-06, rollout step 3 | Finance policy; import before go-live | A-21 | Operations / Finance |
| Q-17 | Amendments, cancelling In Progress Bookings, and Venue Manager decline (BRD Q-03, Q-13) | Possible new transitions | None this phase; decline = cancel with reason | A-18 | Operations |
| Q-18 | Should an Enquiry be allowed for dates that are currently held? | API-04 behaviour; the BRD is silent | Allow, steer to the Waitlist | A-15 | Operations |
| Q-19 | What's the operations process when a provider refund fails after retries? | FR-31 completeness | Alert Finance; manual refund recorded against the Deposit | — | Finance |

## 16. Glossary

| Term | Meaning |
|---|---|
| ADR | Architecture Decision Record |
| Authorise-then-capture | Card payment flow where funds are reserved first and taken (captured) only after a server-side check |
| Held dates (`held_dates`) | Technical table with one row per Space-date currently held by a Booking or Waitlist offer; not the ops maintenance "Hold" |
| Outbox (transactional outbox) | A table written in the same transaction as a state change and processed afterwards, so side effects happen exactly for committed changes |
| Sweeper | The scheduled job that applies time-based transitions (API-16) |
| SKIP LOCKED | A row-locking option that lets concurrent workers skip rows another transaction holds |
| Half-up rounding | Rounding .5 of a penny up to the next penny |
| IANA time zone | A named time zone such as `Europe/London`, which accounts for daylight saving time |
| Modular monolith | One deployable application organised into modules with clear internal boundaries |
