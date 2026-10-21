# Runbook: v1.0.0 Venue Booking Management (VEN-112)

| Field | Value |
|---|---|
| Runbook ID | RUNBOOK-v1.0.0 |
| Size | **Full**, because the release has new database schema (COMP-16 migrations), on-prem servers on the VMware cluster, a once-a-minute scheduled job (API-16 sweeper) and an outbox worker, a payment provider integration that needs inbound webhooks and outbound egress through the firewall / load balancer, an email sender domain (SPF/DKIM), object storage for Invoice PDFs, a possible one-off data import, a staged per-Venue enablement, and a CAB change request |
| Release | v1.0.0 · scope: SDD-VEN-112 v0.1 COMP-01 to COMP-16 (all of BRD-VEN-112 BR-01 to BR-08) · traces SDD-VEN-112 §9 (Deployment and Configuration), §7.7 (Integrations), §8 (Observability); EST-VEN-112 §7 (INF-01 to INF-15), Epic 13 (WI-50 to WI-54); BRD-VEN-112 §10 (acceptance criteria). No backlog, test plan, test cases or readiness report were supplied (A-01) |
| Target | prod on the organisation's on-prem VMware cluster, behind the existing load balancer, PostgreSQL (EST-VEN-112 §3) · window `<change window date/time, Europe/London>` TBD (Q-04) · expected duration: about 3 h in-window (STEP-07 to STEP-17), plus per-Venue enablement over the following days (STEP-18) |
| Deploy owner / approver | `<deploy owner>` / `<change approver>`: TBD (Q-03, Q-12) |
| Status | Draft — pending review · Readiness: not yet checked (no RELEASE-READINESS-v1.0.0 report). SDD and BRD are still v0.1 drafts with all ADRs `Proposed` (CHK-02) |

## 1. Overview

**What's released:** the Booking module of the EventSpace application (SDD ADR-01): Venue/Space admin, Bookings with the 8-state lifecycle, the `held_dates` double-booking guard, Deposits through the payment provider (Stripe recommended, authorise-then-capture, ADR-04), cancellation refunds, the Waitlist, Invoice PDFs in private object storage, email notifications through a transactional outbox, and the Venue Manager calendar.

**How it's deployed:** onto prod on the on-prem VMware cluster. EST-VEN-112 sizes prod as one application VM (API, UI, outbox worker and the 1-minute cron, INF-01) and one PostgreSQL VM (INF-02), with backups (INF-05), routed through the existing load balancer (INF-11). Whether Booking goes onto the existing EventSpace VMs or new ones is still open (Q-01). The deploy mechanism (CI/CD pipeline, config management, or manual) is unknown, so commands are placeholders (Q-02).

**Rollout order (SDD §9, kept as designed):** deploy schema and code dark (`BOOKING_FEATURE_ENABLED=false`) → admins set up Venues, Spaces and Venue Managers → import in-flight spreadsheet Bookings (conditional) → enable per Venue after a payment provider test-mode dry run → enable the sweeper last.

**Riskiest parts:**
1. **Inbound webhooks to on-prem.** Deposits only reach Confirmed if the payment provider can call `POST /api/webhooks/payments` through the firewall and load balancer (EST R-03). Unconfirmed (Q-06).
2. **Turning on live money and the sweeper.** From STEP-16 real Deposits are captured, refunds issued and emails sent; from STEP-17 the sweeper expires holds and offers dates to the Waitlist. None of that can be undone by a code rollback.
3. **Design still draft.** Exclusive holds vs RULE-03 (SDD Q-03) and online vs manual Deposits (SDD Q-04) are unresolved; the build may not match what Operations expects.

## 2. Prerequisites and Access

| Item | Needed for | Status / source |
|---|---|---|
| Prod VMs on the VMware cluster: app VM (INF-01) and PostgreSQL VM (INF-02) with disks (INF-03, INF-04), or confirmation that Booking deploys onto the existing EventSpace VMs | STEP-01, STEP-09 | Open (Q-01). EST WI-50 |
| Hostnames / VM names: `<prod-app-vm>`, `<prod-db-vm>`, public URL `<prod-base-url>` | All steps | Open (Q-01). Not in any input; not invented |
| Deploy mechanism and who has access (VMware vCenter, VM shell, DB admin, load balancer config, CI/CD) | STEP-08 to STEP-12 | Open (Q-02, Q-03) |
| Firewall / load balancer change: inbound HTTPS from the payment provider to `/api/webhooks/payments` only; outbound HTTPS from the app VM to the payment provider API | STEP-02, STEP-14 | Open (Q-06, EST Q-09). Needs its own network change lead time |
| Outbound email path (existing EventSpace email service, internal SMTP relay, or provider) and DNS access for SPF/DKIM of the sender domain | STEP-04 | Open (Q-07, EST Q-10) |
| Private S3-compatible object storage bucket for Invoice PDFs | STEP-03 | Open (Q-08, EST Q-08). If none exists, ADR-05 must change before release, not here |
| Monitoring / alerting stack able to receive the SDD §8 metrics and alerts | STEP-05, §7 | Open (Q-09, EST Q-11) |
| Secrets and env vars set (names only): `PAYMENT_PROVIDER_API_KEY`, `PAYMENT_WEBHOOK_SECRET`, `EMAIL_PROVIDER_API_KEY` (only if a provider is used), `EMAIL_FROM_ADDRESS`, `INVOICE_STORAGE_BUCKET` plus storage credentials by platform convention, `SCHEDULER_TOKEN` (only if the sweeper is HTTP-triggered), `BOOKING_FEATURE_ENABLED` | STEP-06 | Open. Secret store location TBD (Q-02) |
| Payment provider live account (Stripe recommended), with permission to register a webhook endpoint | STEP-14 | Open (SDD Q-04, EST Q-14) |
| Prod PostgreSQL backup (INF-05) **verified restorable**, plus a VMware snapshot of the app VM | STEP-08 | Open (Q-05). Backup product and restore time unknown |
| CAB approval of the change request (§10) | CHK-01 | Open (Q-12) |
| Staging (INF-06, INF-07) running the same v1.0.0 artefact, with E2E tests (WI-49), the sweeper verified and a rollback rehearsal (WI-54) | CHK-05, CHK-06, STEP-17 | Open (no test evidence supplied) |

## 3. Pre-Deploy Checks

- [ ] CHK-01 CAB has approved the change request (§10), and the change ID `<change-id>` is recorded here (Q-12).
- [ ] CHK-02 SDD-VEN-112 and BRD-VEN-112 are approved, or the product owner has accepted releasing against the drafts in writing. In particular SDD Q-03 (exclusive holds / RULE-03) and SDD Q-04 (online vs manual Deposits) are answered and v1.0.0 matches the answers.
- [ ] CHK-03 `/release-readiness-checker` verdict for v1.0.0 is Go or Go with conditions (none exists yet).
- [ ] CHK-04 CI is green on the v1.0.0 tag, and the artefact deployed to staging is the exact artefact going to prod (same version / checksum).
- [ ] CHK-05 Staging evidence: E2E acceptance tests for US-01 to US-13 passed (EST WI-49), including the Stripe test-mode flow (authorise, capture, void after hold expiry, refund) and DST / time-zone cases.
- [ ] CHK-06 Staging evidence: the sweeper ran for at least `<n>` hours (Q-11), expired a test Provisional hold within 5 minutes (NFR-02, AC-06.1), and `sweeper.oldest_overdue_seconds` stayed < 180 s. A rollback rehearsal (RB-01 to RB-04) was done in staging (EST WI-54).
- [ ] CHK-07 Migrations were run on a copy of prod data (or staging restored from a prod backup) and the down-migration was tested; whether Venues/Spaces already exist (BRD D-01) is known, so it's clear whether the migration creates or alters those tables (SDD §9).
- [ ] CHK-08 Network change for webhooks and payment-provider egress is implemented and tested from outside (Q-06).
- [ ] CHK-09 Email path and SPF/DKIM for `EMAIL_FROM_ADDRESS`'s domain are in place (Q-07).
- [ ] CHK-10 Object storage bucket exists, is private, and the app VM can write and generate signed URLs (Q-08).
- [ ] CHK-11 Monitoring alerts are configured and routed to the on-call person (§7) (Q-09).
- [ ] CHK-12 Clock sync (NTP) is working on the prod app and DB VMs, and the OS / runtime time-zone data is current. Holds, offers and TR-04/TR-05 are time-driven (NFR-02, NFR-04).
- [ ] CHK-13 Decision on in-flight spreadsheet Bookings (SDD Q-16 / EST Q-15) is made; if importing, the import file is frozen and validated in staging.
- [ ] CHK-14 Deploy owner, DB admin, network contact, rollback decision owner and on-call are named and available for the whole window (Q-03, Q-10).
- [ ] CHK-15 Stakeholders notified of the window (§8).

## 4. Deployment Steps

Commands in `<angle brackets>` are placeholders: the deploy mechanism, hosts and migration tool are not stated in any input (Q-01, Q-02). Nothing here has been executed.

### Phase A — Preparation (days before the window)

| ID | Step (who) | Command / action (no secrets) | Verify | Rollback | Duration |
|---|---|---|---|---|---|
| STEP-01 | Provision or confirm prod VMs (Infrastructure) — **Blocked (Q-01)** | On the VMware cluster: either confirm the existing EventSpace prod app and DB VMs have capacity, or create `<prod-app-vm>` (INF-01, 2 vCPU / 4 GB, 50 GB) and `<prod-db-vm>` (INF-02, 2 vCPU / 4 GB, 100 GB) per EST A-06; install PostgreSQL; enable backup (INF-05) | VMs reachable by the deploy owner; PostgreSQL accepting connections from the app VM only; backup job listed for both VMs | Power off and delete new VMs (no data yet) | per Infra lead time |
| STEP-02 | Network change for payments (Network) — **Blocked (Q-06)** | Load balancer: route `<prod-base-url>/api/webhooks/payments` to the app VM(s), TLS terminated on the existing LB. Firewall: allow inbound HTTPS to that path only; allow outbound HTTPS from the app VM to the payment provider API | From outside the network, `HTTPS POST <prod-base-url>/api/webhooks/payments` gets an HTTP response from the app (404 is fine while the flag is off), not a timeout; from the app VM, an outbound TLS connection to the provider API succeeds | Remove the LB route and firewall rules | per network lead time |
| STEP-03 | Create Invoice PDF storage (Infrastructure) — **Blocked (Q-08)** | Create private bucket `<invoice-bucket>` on the on-prem S3-compatible store; credentials for the app by platform convention | Test write and signed-URL read from the app VM; anonymous read is refused | Delete the empty bucket and credentials | 30 min |
| STEP-04 | Email sender set-up (Infrastructure / DNS owner) — **Blocked (Q-07)** | Configure the sender for `EMAIL_FROM_ADDRESS` on the chosen path (existing service / relay / provider); publish SPF and DKIM records | DNS lookup shows SPF/DKIM; a test email from the app VM arrives at an internal mailbox and passes SPF/DKIM | Remove the DNS records / sender config | 1 h + DNS propagation |
| STEP-05 | Monitoring and alerts (Ops) — **Blocked (Q-09)** | Create alerts for `sweeper.oldest_overdue_seconds` > 180 s, `outbox.failed_count` > 0, `refund.failed_count` > 0, `invoice.pdf_failed_count` > 0, `held_dates.conflict_count` (watch only), daily double-booking invariant query ≠ 0 (SDD §8) | Test alert reaches the on-call channel | Delete the alerts | 1 h |
| STEP-06 | Set prod configuration and secrets (Deploy owner) | Set `BOOKING_FEATURE_ENABLED=false`, `PAYMENT_PROVIDER_API_KEY`, `PAYMENT_WEBHOOK_SECRET` (set in STEP-14 once the endpoint exists), `EMAIL_FROM_ADDRESS`, `EMAIL_PROVIDER_API_KEY` (if used), `INVOICE_STORAGE_BUCKET`, `SCHEDULER_TOKEN` (if HTTP-triggered) in `<secret store / env file>` (Q-02). Values never go in this runbook or the change ticket | Names present in the prod config; `BOOKING_FEATURE_ENABLED` reads `false` | Remove the new variables | 20 min |

### Phase B — Change window

**Go/no-go 1 (start of window):** CHK-01 to CHK-15 ticked, STEP-01 to STEP-06 verified, all named people present. Otherwise stop and reschedule.

| ID | Step (who) | Command / action (no secrets) | Verify | Rollback | Duration |
|---|---|---|---|---|---|
| STEP-07 | Announce start (Deploy owner) | Post the "starting" message (§8) | Message posted | n/a | 2 min |
| STEP-08 | Backup and snapshot (DB admin, Infrastructure) | Take a full PostgreSQL backup of the prod EventSpace database with `<backup tool>`; take a VMware snapshot of `<prod-app-vm>`; record the backup ID and time here | Backup completed, size plausible, and a restore of it was tested (CHK-07 or Q-05); snapshot listed in vCenter | Delete the snapshot after hypercare (keep the backup per retention) | 30 min |

**Go/no-go 2 (after STEP-08):** backup ID recorded and restore confirmed. No migration without it.

| ID | Step (who) | Command / action (no secrets) | Verify | Rollback | Duration |
|---|---|---|---|---|---|
| STEP-09 | Run COMP-16 migrations (DB admin) — **Reversible only until STEP-15** | `<migration tool> migrate up` to the v1.0.0 target. Additive only (expand): enums and tables in SDD §9 order (venues → spaces → venue_managers → bookings → held_dates → deposits → invoices → waitlists → waitlist_entries → provisional_limit_overrides → audit, outbox, payment_webhook_events), or added columns on existing venues/spaces (BRD D-01) | Migration version = v1.0.0 target; all tables, the `held_dates` PK `(space_id, date)`, `UNIQUE(invoices.booking_id)`, `UNIQUE(deposits.booking_id)` and the indexes exist; existing EventSpace tables unchanged except the added columns; row counts of existing tables match pre-migration | Before STEP-15 (no Booking data): `<migration tool> migrate down` to the previous version. After real Bookings exist: **do not** run down; leave the additive schema (SDD §9) and use RB-01. Full restore from STEP-08 only as RB-06 | 10–15 min |
| STEP-10 | Deploy application v1.0.0 dark (Deploy owner) | `<deploy command / pipeline job>` for v1.0.0 to `<prod-app-vm>` with `BOOKING_FEATURE_ENABLED=false`; if more than one app VM, drain from the load balancer one at a time (Q-01) | App healthy behind the LB; version endpoint / logs show v1.0.0; existing EventSpace pages and APIs behave as before (SMK-01); Booking UI and APIs return 404 | Redeploy the previous build `<previous version>` (RB-04); or revert to the STEP-08 VM snapshot if the deploy broke the VM | 20 min |
| STEP-11 | Install outbox worker and sweeper cron, sweeper **not yet scheduled** (Deploy owner) | Start the outbox worker process `<worker command>` under the platform's process manager. Add the API-16 cron entry `<cron schedule: every 1 min> <sweeper command>` **commented out / disabled** (enabled in STEP-17). See Q-13 on how flag vs cron interact | Worker running, idle, no errors; cron entry present but disabled; no `booking_transitions` rows created | Stop and remove the worker and the cron entry | 10 min |
| STEP-12 | Dark verification (Deploy owner, QA) | Run SMK-01 and check logs for errors from the Booking module | SMK-01 passes; no new error spike in the existing app's logs | RB-04 | 15 min |
| STEP-13 | Admin set-up of Venues, Spaces and Venue Managers (Operations admin) — **Blocked (Q-14)** | Create Venues (with IANA `time_zone`), Spaces (capacity, day rate) and Venue Manager assignments (US-01) for the pilot Venue(s) `<pilot venue list>` (Q-10). SDD §9 has this happen while the flag is off, but the flag makes UI and API return 404; how admins reach these screens dark is open | SMK-02 (AC-01.1) and SMK-03 (AC-01.2, AC-01.3) pass for the pilot Venue | Delete the created Venue/Space/assignment rows via admin screens (no Bookings yet) | 30 min per Venue |
| STEP-14 | Register the live payment webhook (Deploy owner with payment provider account owner) — **Blocked (Q-06, SDD Q-04)** | In the provider dashboard (live mode), add endpoint `<prod-base-url>/api/webhooks/payments` for payment-authorised and refund-succeeded/failed events; store its signing secret as `PAYMENT_WEBHOOK_SECRET` and restart the app per `<config reload>` | Endpoint listed as enabled in the provider dashboard; provider "send test event" reaches the app (logs show the request; a 404 while flag is off proves the network path) and, once enabled, signature verification passes | Disable / delete the endpoint in the provider dashboard and remove the secret | 20 min |
| STEP-15 | **Conditional, Irreversible once go-live data is added on top:** import in-flight spreadsheet Bookings (Operations, Deploy owner) — **Blocked (Q-15)** | Run `<import tool>` with the validated file for Confirmed and Provisional Bookings, inserting `held_dates` so conflicts surface (SDD §9 step 3, EST WI-53). Tag rows with an import batch ID | Import report: rows in = rows created + rows rejected; every rejected row (conflict) has an owner to resolve; invariant query (no overlapping holds) = 0 | Delete rows by import batch ID before STEP-16; after STEP-16, correct row by row, or RB-06 as last resort. Safeguard: STEP-08 backup + import dry run in staging (CHK-13) | 30–60 min |

**Go/no-go 3 (before STEP-16) — last point with no customer-visible or financial effect.** Decision owner confirms: SMK-01 to SMK-03 passed, STEP-14 verified, import (if any) reconciled, on-call and Finance contact ready. From STEP-16 real money moves and real emails go out.

| ID | Step (who) | Command / action (no secrets) | Verify | Rollback | Duration |
|---|---|---|---|---|---|
| STEP-16 | **Irreversible side effects from here:** enable for the pilot Venue(s) (Deploy owner) — **Blocked (Q-13, Q-16)** | Set `BOOKING_FEATURE_ENABLED=true` per SDD §9 step 4. SDD says "enable per Venue" but defines one global flag; how per-Venue enablement works is open (Q-13). Precede with the payment provider test-mode dry run SDD §9 requires; where (staging vs prod with test keys) is open (Q-16) | SMK-04 to SMK-10 pass on the pilot Venue with the agreed internal test Organiser account | RB-01 (flag off). **Captured Deposits, refunds and sent emails can't be undone**; they are handled per §6 Data | 60 min incl. smoke |
| STEP-17 | **Irreversible state changes:** enable the sweeper last (Deploy owner) | Enable the cron entry from STEP-11 (SDD §9 step 5), only after CHK-06 staging verification | SMK-11: `sweeper.oldest_overdue_seconds` < 180 s for 15 min; the cron log shows one run per minute; no duplicate transitions in `booking_transitions` | Disable the cron entry (RB-02). Transitions already applied (Expired, In Progress, Completed, Waitlist offers, Invoices) stay. Safeguard: staging verification (CHK-06) and go/no-go 3 | 20 min |
| STEP-18 | Enable remaining Venues in waves (Operations, Deploy owner) — after the pilot has run cleanly for `<n days>` (Q-11) | Admin set-up (as STEP-13) then enable per Venue (as STEP-16) for each wave `<wave list>` | SMK-02, SMK-04, SMK-12 per Venue; no alerts | RB-01 for that Venue (if per-Venue control exists, Q-13) | per wave |
| STEP-19 | Close the window (Deploy owner) | Post the "complete" message (§8); update the CAB ticket with the result | Ticket updated; hypercare started (§7) | n/a | 5 min |

## 5. Post-Deploy Verification

No test plan or test cases (`TC-`) exist for VEN-112, so smoke checks trace to BRD acceptance criteria. Checks that create a Booking use an internal test Organiser account and the pilot Venue (Q-17). Any real Deposit taken in SMK-07 is refunded in full by SMK-08.

| ID | Check | Traces (TC / AC) | Expected | Who |
|---|---|---|---|---|
| SMK-01 | Existing EventSpace sign-in, key pages and APIs work after the dark deploy | Regression (no TC) | Same behaviour as before; no new errors; Booking routes 404 while the flag is off | QA |
| SMK-02 | View the pilot Venue as admin | AC-01.1 | Spaces listed with capacity and day rate | Operations admin |
| SMK-03 | Assigned Venue Manager can see the Venue's Bookings; an unassigned Venue Manager is denied | AC-01.2, AC-01.3, AC-13.2 | Assigned: access; unassigned: 403 | QA |
| SMK-04 | Test Organiser creates a 3-day Enquiry on a free Space | AC-02.1 | Enquiry created; total = 3 × day rate | QA |
| SMK-05 | Venue Manager accepts it | AC-03.1 | Provisional; dates held; hold expiry = +72 h shown | QA |
| SMK-06 | Second test Enquiry for overlapping dates is accepted by a Venue Manager | AC-03.4 | Blocked with `409 DATES_UNAVAILABLE` | QA |
| SMK-07 | Test Organiser pays the Deposit through the live hosted checkout | AC-05.2 (FR-17) | Webhook received and signature verified; Booking Confirmed; Deposit `Paid` | QA + payment account owner |
| SMK-08 | Venue Manager cancels the Confirmed test Booking | AC-10.1, AC-10.3 | Cancelled; refund = full Deposit; refund `Pending` → `Succeeded` via webhook; cancelling party, time, previous state recorded | QA |
| SMK-09 | Pay attempt on the Cancelled test Booking | AC-05.3 | Rejected; no money taken | QA |
| SMK-10 | Notification emails for SMK-05, SMK-07, SMK-08 arrive | FR-40, FR-41 | Emails delivered from `EMAIL_FROM_ADDRESS`, passing SPF/DKIM; `outbox.failed_count` = 0 | QA |
| SMK-11 | Sweeper healthy after STEP-17; a test Provisional hold created with a short due time is not possible in prod, so check the metric and logs | NFR-02 (AC-06.1 verified in staging, CHK-06) | `sweeper.oldest_overdue_seconds` < 180 s; one run per minute; no errors | Ops |
| SMK-12 | Venue Manager opens the calendar for a pilot Space | AC-13.1 | Bookings shown on their dates with Organiser and state | QA |
| SMK-13 | Double-booking invariant query | NFR-01, OBJ-01 | 0 overlapping holds | DB admin |

Not smoke-testable at deploy (needs real time to pass): AC-07.1, AC-07.2 (In Progress, Completed, Invoice PDF) and AC-12.1 to AC-12.3 (Waitlist offer lapse). They are watched in hypercare (§7).

## 6. Rollback Plan

- **Triggers** (any one):
  - Double-booking invariant query ≠ 0 or any `held_dates` integrity error (NFR-01, OBJ-01): **immediate RB-01**.
  - `sweeper.oldest_overdue_seconds` > 180 s and not recovering within `<n>` min (NFR-02, SDD §8): RB-02, then RB-01 if not fixed.
  - Deposits captured for a Booking that is not Provisional, or captured after hold expiry (RULE-01): **immediate RB-01**.
  - SMK-01 fails (existing EventSpace broken): RB-04.
  - Any of SMK-02 to SMK-10, SMK-12, SMK-13 fails and can't be fixed within `<n>` min: RB-01.
  - `refund.failed_count`, `outbox.failed_count` or `invoice.pdf_failed_count` rising: investigate; rollback threshold TBD (Q-11).
  - Application error rate / latency threshold: TBD (Q-11). No NFR gives one.
- **Decision owner:** `<rollback decision owner>` TBD (Q-03); deploy owner acts on their call. Outside the window, the on-call engineer may run RB-01 / RB-02 without waiting.
- **Steps** (reverse order; stop at the first one that resolves the problem):

| ID | Action | Undoes | Verify |
|---|---|---|---|
| RB-01 | Set `BOOKING_FEATURE_ENABLED=false` (or disable the affected Venue if per-Venue control exists, Q-13); reload config | STEP-16, STEP-18 | Booking UI/API return 404; existing app fine. Data kept (SDD §9) |
| RB-02 | Disable the sweeper cron entry; stop the outbox worker only if it's the cause | STEP-17, STEP-11 | No new rows in `booking_transitions` from System; cron log shows no runs |
| RB-03 | Disable the live webhook endpoint in the provider dashboard — **only if** no Deposit authorisations are in flight (see Data); otherwise leave it so authorisations are voided/captured correctly | STEP-14 | Endpoint disabled in the dashboard |
| RB-04 | Redeploy `<previous version>` with `<deploy command>`; if the VM itself is broken, revert to the STEP-08 snapshot | STEP-10 | Previous version live; SMK-01 passes |
| RB-05 | Only if no Booking data has been written (before STEP-15/16): `<migration tool> migrate down` to the previous version | STEP-09 | Migration version = previous; new tables gone; existing tables' row counts unchanged |
| RB-06 | **Last resort, data loss:** restore the prod database from the STEP-08 backup. Loses every write to the whole EventSpace database since the backup, not just Booking data. Needs the decision owner and product owner | STEP-09 onwards | Restored DB version and row counts match the backup |

- **Data considerations (what can't be rolled back):**
  - **Money:** Deposits captured and refunds issued at the payment provider stay. After RB-01, Finance reconciles the provider's records against `deposits` (Q-18).
  - **Emails** already sent (Provisional, Confirmed, Waitlist offers) can't be recalled. Operations contacts affected Organisers (§8).
  - **Sweeper transitions** (Expired, In Progress, Completed, Waitlist offers, Invoices) already applied stay.
  - **Frozen holds:** with the flag off, Provisional holds stop expiring and Organisers can't pay. If a pending Deposit authorisation arrives while webhooks are 404, the provider retries; behaviour when the flag is off is not designed (Q-13). Operations needs the list of open Provisional Bookings and Waitlist offers at rollback time to handle them manually.
  - **Imported spreadsheet Bookings** (STEP-15) stay in the database; the spreadsheets must stay the record of truth until re-enable is decided.
  - The schema is additive, so leaving it in place after RB-01/RB-04 is safe (SDD §9).

## 7. Monitoring and Hypercare

- **Duration:** from STEP-16 until `<n>` days after the last Venue wave (Q-11); recommended at least 7 days, so at least one full 72-hour hold cycle and a Booking reaching Completed/Invoice are observed.
- **What to watch** (monitoring stack TBD, Q-09):
  - `sweeper.oldest_overdue_seconds` (alert > 180 s) — continuous.
  - `outbox.failed_count`, `refund.failed_count`, `invoice.pdf_failed_count` (alert > 0) — continuous.
  - Daily double-booking invariant query (alert ≠ 0).
  - `held_dates.conflict_count` — daily trend; spikes mean contention, not a fault.
  - Payment provider dashboard: failed webhook deliveries, disputes, captures vs `deposits` with status `Paid` — daily, Finance.
  - App and PostgreSQL VM CPU, memory, disk (INF-04 growth from Invoice PDFs) and backup job success — daily.
  - Email bounce / delivery failures for `EMAIL_FROM_ADDRESS` — daily.
  - First Booking to reach In Progress and Completed: check exactly one Invoice PDF is generated and downloadable (AC-07.1, AC-07.2); first Waitlist offer lapse (AC-12.3).
- **Who:** `<on-call engineer>` for alerts; Operations for Organiser and Venue Manager feedback; Finance for payment reconciliation (Q-10).

## 8. Communication

Notification list and channels are not stated in any input (Q-10); fill in before CAB.

| When | Who to notify | Channel | Message |
|---|---|---|---|
| CAB submission / approval | CAB, Infrastructure, Network, DB admin | `<CAB tool>` | Change request §10 |
| T-2 working days | Operations (Venue Partnerships), Finance, EventSpace engineering, service desk | `<channel>` | Window, what changes, that Booking is not visible until pilot enablement |
| STEP-07 | Same + on-call | `<channel>` | Deployment starting |
| Go/no-go 3 decision | Decision owner, Operations, Finance | `<channel>` | Go / no-go for live enablement |
| STEP-16 done | Pilot Venue Managers | `<email / channel>` | Booking management is live for your Venue; how to report issues |
| STEP-19 | Everyone above; CAB ticket | `<channel>`, `<CAB tool>` | Complete / rolled back, with smoke results |
| On rollback | Everyone above + affected Organisers (via Operations) | `<channel>`, email | What was rolled back, what happens to open Bookings and payments |

## 9. Assumptions and Open Questions

| ID | Assumption / question | Affects | Recommendation |
|---|---|---|---|
| A-01 | Inputs used: SDD-VEN-112 v0.1, EST-VEN-112 v0.1, BRD-VEN-112 v0.1 only. No backlog (no `STORY-`/`INFRA` IDs or release wave), test plan, test cases, readiness report or codebase/deploy config | Scope row, SMK traceability, commands | Re-generate after those exist |
| A-02 | v1.0.0 contains all of SDD-VEN-112 (EST §4 scope) | Scope, smoke checks | Confirm in the backlog's release wave |
| A-03 | Prod topology per EST A-06 (one app VM running API, worker and cron; one PostgreSQL VM) behind the existing load balancer | STEP-01, STEP-10, STEP-11 | Q-01 |
| A-04 | Stripe is the payment provider and Deposits are online (SDD ADR-04, A-04) | STEP-14, SMK-07 to SMK-09 | SDD Q-04 |
| A-05 | The rollout and rollback in SDD §9 are followed as designed; this runbook doesn't redesign them. Gaps are raised as Q-13, Q-14, Q-16 | §4, §6 | — |
| A-06 | Times are Europe/London (Venue time zone default, SDD A-17) | Window | Q-04 |
| Q-01 | Does EventSpace already run in prod on the VMware cluster, and will Booking deploy onto those VMs and that database or onto new ones? What are the VM names / hostnames and the public base URL? How many app VMs are behind the LB? (EST Q-05) | STEP-01, STEP-02, STEP-10 | **STEP-01 Blocked** until answered |
| Q-02 | How do deploys happen today (CI/CD pipeline, config management, manual)? What is the artefact, the deploy and migration commands, and where are secrets/env vars stored? | STEP-06, STEP-09 to STEP-11, RB-04, RB-05 | Fill the placeholders from the existing EventSpace deploy procedure |
| Q-03 | Who is the deploy owner, DB admin, network contact and rollback decision owner, and who has access to vCenter, the VMs, PostgreSQL, the LB and the payment provider account? | All steps, §6 | Name them before CAB |
| Q-04 | What is the change window (date, time, freeze rules) and is a maintenance page needed? | Target, §10 | Off-peak weekday window; no downtime expected (additive schema, dark deploy) |
| Q-05 | What backup tool protects prod PostgreSQL (INF-05), what's the restore time, and has a restore been tested? | STEP-08, RB-06 | Take a fresh full backup in-window and confirm a test restore beforehand |
| Q-06 | Can the payment provider reach `/api/webhooks/payments` through the existing LB and firewall, and can the app reach the provider outbound? Is the network change already raised? (EST Q-09) | STEP-02, STEP-14, SMK-07 | **STEP-02, STEP-14 Blocked**. Expose only the webhook path, signature-verified |
| Q-07 | How is email sent from on-prem, and who manages SPF/DKIM? (EST Q-10) | STEP-04, SMK-10 | **STEP-04 Blocked**. Use the existing service |
| Q-08 | Is there private S3-compatible object storage on-prem for Invoice PDFs? (EST Q-08) | STEP-03 | **STEP-03 Blocked**. If none, ADR-05 must change before release |
| Q-09 | Which monitoring/alerting stack covers the on-prem VMs? (EST Q-11) | STEP-05, §7 | **STEP-05 Blocked**. Use the existing one |
| Q-10 | Who must be notified (Operations, Finance, service desk, pilot Venue Managers) and through which channels? Which Venues are the pilot and the later waves? | §8, STEP-13, STEP-18 | Pilot one Venue first |
| Q-11 | Rollback thresholds for error rate and latency, how long staging soak and pilot run must last, and the hypercare length | §6, §7, CHK-06, STEP-18 | Error rate / latency vs current EventSpace baseline; 7-day hypercare |
| Q-12 | CAB details: change type (normal/standard), ticket ID format, approvers, lead time, required attachments | CHK-01, §10 | Normal change, High risk (see §10) |
| Q-13 | **Design gap (not redesigned here):** SDD §9 uses one global `BOOKING_FEATURE_ENABLED` flag but also says "enable per Venue" and "enable the sweeper last"; its rollback says the sweeper stops "via the same flag". How are per-Venue enablement and separate sweeper enablement done, and how do webhooks and open holds behave when the flag is off? | STEP-11, STEP-16 to STEP-18, RB-01, RB-03 | **STEP-16 Blocked**. Raise with the tech lead / SDD owner; candidate: per-Venue setting + separate cron control |
| Q-14 | **Design gap:** SDD §9 step 2 has admins set up Venues while the flag is off, but the flag makes UI and API return 404. How do admins reach the set-up screens dark? | STEP-13 | **STEP-13 Blocked**. Raise with the SDD owner |
| Q-15 | Will in-flight spreadsheet Bookings be imported before go-live, in what format, and who resolves conflicts? (SDD Q-16, EST Q-15) | STEP-15 | **STEP-15 Blocked**; skip if not importing |
| Q-16 | Where is the "payment provider test-mode dry run" (SDD §9 step 4) done: staging only, or prod with test keys before switching to live keys? | STEP-16 | Do it in staging (CHK-05); in prod use one real Deposit then full refund (SMK-07, SMK-08) |
| Q-17 | Is an internal test Organiser account and a real small Deposit (then refunded) in prod acceptable to Finance? | SMK-04 to SMK-10 | Yes, with Finance aware |
| Q-18 | What is Finance's process for reconciling captured Deposits and failed refunds after a rollback? (SDD Q-19) | §6 Data, §7 | Manual refund recorded against the Deposit |

## 10. Change Request

| Field | Value |
|---|---|
| Change ID | `<change-id>` (Q-12) |
| Change summary | Release EventSpace v1.0.0 Venue Booking Management (VEN-112) to prod on the on-prem VMware cluster: additive PostgreSQL schema, new application module deployed dark, outbox worker and 1-minute scheduled job, payment provider webhook route through the existing load balancer and firewall, email sender SPF/DKIM, private object storage bucket; then enablement for a pilot Venue and later Venues |
| Change type | Normal (not standard: new integrations, schema and network changes) — confirm (Q-12) |
| Risk | **High**, because: real payments are captured and refunded once enabled (irreversible); it needs a new inbound internet path to on-prem for webhooks; the design and requirements are still v0.1 drafts with key decisions open (SDD Q-03, Q-04); no readiness report or test evidence exists yet; scheduled transitions change Booking state automatically. Mitigated by a dark deploy, additive schema, a verified backup, three go/no-go points, pilot-Venue enablement and a flag-based rollback |
| Impact | **Users:** none until STEP-16; then pilot Venue Managers and Organisers use the new Booking screens. **Services:** EventSpace prod application (new module; shared release), prod PostgreSQL (new tables / columns), load balancer and firewall (new webhook route, outbound to provider), email sender domain DNS, object storage, monitoring. **Downtime:** none expected (additive schema; rolling or single-VM deploy — if there's only one app VM, a short restart blip of `<n>` seconds, Q-01) |
| Implementation plan | §4 STEP-01 to STEP-19 (STEP-01 to STEP-06 before the window) |
| Rollback | §6: flag off (RB-01) and sweeper off (RB-02) within minutes, keeping data; previous build or VM snapshot (RB-04); down migration only before real data (RB-05); full DB restore only as a last resort with data loss (RB-06). Payments captured, refunds and emails sent can't be rolled back; Finance and Operations handle them manually |
| Testing evidence | To attach: RELEASE-READINESS-v1.0.0 (not yet produced), staging E2E results for US-01 to US-13 (EST WI-49), staging sweeper verification and rollback rehearsal (EST WI-54), migration test on prod-like data (CHK-07), network test (CHK-08) |
| Window | `<date, start–end, Europe/London>` (Q-04); about 3 h, plus per-Venue enablement afterwards |
| Pre-requisites / dependencies | Network change (Q-06), object storage (Q-08), email/DNS (Q-07), monitoring (Q-09), CAB approval, SDD/BRD sign-off (CHK-02) |
| Implementer | `<deploy owner>` (Q-03) |
| Approvers | `<CAB chair>`, `<Infrastructure / network approver>`, Tech lead `<name>`, Product owner — Operations (Venue Partnerships) `<name>` (Q-12) |
| Communication | §8 |
