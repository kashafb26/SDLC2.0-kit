# Test Cases: Venue Booking Management — Booking Lifecycle and Business Rules

## 1. Document Control
| Field | Value |
|---|---|
| Document ID | TEST-CASES-VEN-112 |
| Version / Status | 0.1 · Draft — pending QA review |
| Date | 2026-10-20 |
| Scope | Booking lifecycle (TR-01 to TR-11, all 8 states) and business rules RULE-01 to RULE-16, with the ACs that trace to them (US-02 to US-12, plus AC-01.2 and AC-01.3 for RULE-14), the SDD error cases of the APIs that carry those transitions, and the NFRs that constrain them (NFR-01 to NFR-04). Out of scope: Venue/Space setup (AC-01.1), the calendar (US-13), notifications other than the Waitlist offer (FR-40, FR-41), leaving the Waitlist (FR-38), NFR-06 to NFR-09. |
| Traces to | BRD-VEN-112 v0.1 (Draft) · SDD-VEN-112 v0.1 (Draft) · no TEST-PLAN (see A-01) · no BACKLOG |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-20 | Claude (generated) | Initial draft. Non-interactive run: clarifying questions couldn't be asked, so they're recorded in §8 and the assumptions used meanwhile in §7. Cases that depend on them are marked `per A-xx` or `Blocked (Q-xx)`. |

**Approvals**

| Name | Role | Decision | Date |
|---|---|---|---|
| TBD | QA lead | Pending | |
| TBD | Operations (Venue Partnerships), BRD owner | Pending | |

## 2. Summary
- Cases: 118 (E2E 3, API 106, Component 0, Unit 8, Manual 1)
- By type: Positive 11 · Negative 30 · Boundary 28 · State 23 · Decision 21 · NFR 5
- Priority: P1 53 · P2 49 · P3 16 · Automation candidates: 116
- Blocked: TC-031, TC-032, TC-033, TC-113 (Q-01: RULE-03 can't be reached while Provisional holds are exclusive)
- Expected results that rest on an assumption are marked `Expected: per A-xx` (cases using A-03 to A-12 and A-14).
- No test plan was supplied, so depth and priority follow MoSCoW (every in-scope FR is Must, except FR-33 and FR-42, which are Should) and the risk of each rule: money (RULE-02, RULE-04, RULE-05), double-booking (FR-13, NFR-01) and the time-based transitions get the full technique set (A-01).

## 3. Test Conditions
| # | Condition | Source (AC / RULE / TR / NFR / API error) | Technique | Cases |
|---|---|---|---|---|
| C-01 | Valid Enquiry for consecutive dates creates Enquiry with total = day rate × dates | AC-02.1, TR-01, RULE-09, FR-09 | AC-based | TC-001 |
| C-02 | Number of dates: 1 date (minimum) valid | RULE-09 | Boundary | TC-002 |
| C-03 | Date range invalid: last < first; non-consecutive list; two Spaces | AC-02.2, RULE-09 | Equivalence partitioning | TC-003, TC-004, TC-005 |
| C-04 | First date today (valid) / yesterday (invalid) | TR-01 guard, API-04 `INVALID_DATE_RANGE` | Boundary | TC-006, TC-007 |
| C-05 | Attendees vs capacity 100: 99 / 100 / 101; 120 in UI; 0 | AC-02.3, RULE-08 | Boundary, partitioning | TC-008, TC-009, TC-010, TC-011, TC-012 |
| C-06 | Enquiry holds no dates | AC-02.4, RULE-13 | AC-based | TC-013 |
| C-07 | Enquiry for currently held dates is allowed | API-04, SDD A-15 | Decision | TC-014 |
| C-08 | Inactive Space rejected | API-04 `404` | SDD error | TC-015 |
| C-09 | Accept Enquiry → Provisional, dates held, 72h expiry, Deposit Due | AC-03.1, TR-02, RULE-01, RULE-13 | State transition | TC-016 |
| C-10 | Any assigned Venue Manager can act; unassigned can't | AC-01.2, AC-03.5, RULE-14 | AC-based | TC-017, TC-018 |
| C-11 | Accept blocked by dates held by Provisional (full overlap) / Confirmed (partial overlap) / Waitlist offer | AC-03.4, FR-13, `DATES_UNAVAILABLE` | Partitioning | TC-019, TC-020, TC-114 |
| C-12 | Accept blocked by capacity reduced after Enquiry | AC-03.3, RULE-08 | AC-based | TC-021 |
| C-13 | Accept from a state other than Enquiry | TR-02, `INVALID_TRANSITION` | State (invalid) | TC-022 |
| C-14 | Concurrent accepts hold a Space-date once | NFR-01 | NFR | TC-023 |
| C-15 | Same Organiser's second overlapping Provisional under exclusive holds | RULE-03 vs FR-13 | Decision | TC-024 |
| C-16 | Stale version | API-06 `STALE_BOOKING` | SDD error | TC-025 |
| C-17 | RULE-03 guard: count 1 → allow; count 2 → block | RULE-03 | Boundary | TC-026, TC-027 |
| C-18 | RULE-07 override: active → allow; revoked → block; other Venue → block | RULE-07 | Decision table | TC-028, TC-029, TC-030 |
| C-19 | RULE-03 / RULE-07 end to end through the API | AC-03.2, AC-04.1, AC-04.3 | AC-based | TC-031, TC-032, TC-033 (Blocked) |
| C-20 | Override grant recorded; unassigned VM can't grant; duplicate rejected | AC-04.2, RULE-07, API-11 errors | AC-based, SDD error | TC-034, TC-035, TC-036 |
| C-21 | Deposit = 25% of total; half-up rounding | AC-05.1, RULE-02, NFR-03 | AC-based, boundary | TC-037, TC-038 |
| C-22 | Deposit paid within hold → Confirmed | AC-05.2, TR-03, RULE-10 | State transition | TC-039 |
| C-23 | 72h payment boundary: 71:59:59 / 72:00:00 / 72:00:01 | RULE-01 | Boundary | TC-040, TC-041, TC-042 |
| C-24 | No Deposit for Enquiry, Expired, Cancelled | AC-05.3, RULE-10, FR-18 | State (invalid) | TC-043, TC-044 |
| C-25 | Checkout after expiry but before sweeper | API-07 `HOLD_EXPIRED` | SDD error | TC-045 |
| C-26 | Capture failure; duplicate webhook; bad signature | API-08 | Error guessing / SDD | TC-046, TC-047, TC-048 |
| C-27 | Unpaid hold expires at 72h and releases dates | AC-06.1, TR-09, FR-30 | State transition | TC-049 |
| C-28 | Expiry sweeper boundary: −1s / on / +1s | RULE-01, API-16 | Boundary | TC-050, TC-051, TC-049 |
| C-29 | Sweeper catch-up within 5 min, no duplicates | NFR-02 | NFR | TC-052 |
| C-30 | In-flight capture beats expiry | RULE-01, NFR-01 | Error guessing | TC-053 |
| C-31 | 72h hold across DST | NFR-04 | NFR | TC-054 |
| C-32 | Confirmed → In Progress at end of first date; not before; No-Show skipped | AC-07.1, TR-04 | State, boundary | TC-055, TC-056, TC-057 |
| C-33 | In Progress → Completed + one PDF Invoice; not before last date ends | AC-07.2, TR-05, RULE-11 | State, boundary | TC-058, TC-059 |
| C-34 | No second Invoice; no Xero | AC-07.3, AC-07.4, RULE-11 | AC-based | TC-060, TC-061 |
| C-35 | One-day Booking: TR-04 and TR-05 at the same midnight | TR-04, TR-05 | State | TC-062 |
| C-36 | Invoice content; PDF pending | FR-23, API-15 `INVOICE_PENDING` | AC-based, SDD error | TC-063, TC-064 |
| C-37 | Mark No-Show on first date; consequences | AC-08.1, TR-10, RULE-16 | State, decision | TC-065, TC-066 |
| C-38 | No-Show by Organiser / unassigned VM rejected | AC-08.2, RULE-14, RULE-16 | Partitioning | TC-067, TC-068 |
| C-39 | No-Show from Enquiry / Provisional rejected | AC-08.3 | State (invalid) | TC-069 |
| C-40 | No-Show timing: day before (too early) / after TR-04 | RULE-16, API-10 `TOO_EARLY` | Boundary | TC-070, TC-071 |
| C-41 | Cancel from Enquiry by Organiser / by VM | AC-09.1, AC-10.2, TR-06 | State | TC-072, TC-073 |
| C-42 | Cancel from Provisional by Organiser / by VM, dates released | AC-09.2, AC-10.2, TR-07 | State | TC-074, TC-075 |
| C-43 | Organiser refund tiers: 45 / 20 / 10 days | AC-09.3, AC-09.4, AC-09.5, RULE-04 | Decision table | TC-076, TC-077, TC-078 |
| C-44 | Tier boundary at 30: 31 / 30 / 29 days | AC-09.6, RULE-04 | Boundary | TC-079, TC-080, TC-081 |
| C-45 | Tier boundary at 14: 15 / 14 / 13 days | AC-09.6, RULE-04 | Boundary | TC-082, TC-083, TC-084 |
| C-46 | Deposit < £50 floor; 50% rounding; Venue-local day count | RULE-04, NFR-03, NFR-04 | Boundary, NFR | TC-085, TC-086, TC-087 |
| C-47 | VM cancellation refunds full Deposit (inside and outside 14 days) | AC-10.1, RULE-05 | Decision table | TC-088, TC-089 |
| C-48 | Cancellation details recorded; quote shown before confirming | AC-10.3, FR-29, API-09 | AC-based | TC-090, TC-091 |
| C-49 | Refund issued and tracked; refund failure | FR-31, API-17 | Positive, error guessing | TC-092, TC-093 |
| C-50 | Cancel rejected from In Progress / Completed / Expired / No-Show / Cancelled | AC-09.7, RULE-12 | State (invalid) | TC-094, TC-095 |
| C-51 | Cancel rejected for another Organiser / unassigned VM | RULE-12, RULE-14 | Partitioning | TC-096, TC-097 |
| C-52 | Join Waitlist: all held / none held / some held / Enquiry only / duplicate | AC-11.1, AC-11.2, RULE-15 | Partitioning | TC-098, TC-099, TC-100, TC-101, TC-102 |
| C-53 | Release by cancellation / expiry offers first Entry (FCFS) | AC-12.1, AC-06.2, RULE-06 | Decision | TC-103, TC-104 |
| C-54 | Accept offer → Provisional with new 72h hold | AC-12.2, TR-11 | State transition | TC-105 |
| C-55 | Offer acceptance boundary: 23h / 24:00:00 / 24:00:01 | RULE-06 | Boundary | TC-105, TC-106, TC-107 |
| C-56 | Offer lapses / declined → next Entry; none left → dates available | AC-12.3, FR-37 | State | TC-108, TC-109, TC-110 |
| C-57 | Partial match not offered; passed-on Entry not re-offered; offer holds dates | RULE-06, FR-34 | Decision | TC-111, TC-115, TC-114 |
| C-58 | Offer acceptance blocked by capacity / Provisional limit | AC-12.4, RULE-08, RULE-03 | AC-based | TC-112, TC-113 (Blocked) |
| C-59 | Only TR-01 to TR-11 allowed; terminal states final | BR-03, RULE-10, RULE-12 | State (exhaustive) | TC-116 |
| C-60 | Transition audit history | FR-42 | Positive | TC-117 |
| C-61 | Unassigned VM can't view a Booking | AC-01.3, RULE-14 | AC-based | TC-118 |

## 4. Test Cases

Common setup for every case: test data sets TD-01 to TD-04 (§6) are loaded. The test clock is set as stated in each case (A-02). "Today" means the Venue-local date of the test clock. Error codes are asserted exactly as the SDD defines them; user-facing message wording isn't asserted (A-13, Q-03).

### 4.1 Booking creation: TR-01 (RULE-08, RULE-09, RULE-13)

### TC-001: Organiser creates an Enquiry for 3 consecutive dates with total booking value £3,000
- **Traces:** AC-02.1, TR-01, RULE-09, FR-05, FR-09, API-04
- **Level:** API
- **Type:** Positive
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as Organiser O1. Test clock 2027-03-01 10:00 Europe/London. Main Hall (capacity 100, day rate £1,000.00) is active and has no held dates.
- **Test data:** TD-01 Main Hall; TD-02 O1 (olivia.organiser@example.com); `{spaceId: <Main Hall>, firstDate: "2027-04-15", lastDate: "2027-04-17", attendees: 80}`

**Steps**
1. POST /api/bookings with the request body above.
2. GET /api/bookings/{id} for the returned id.

**Expected result**
- Step 1 returns 201 with `state: "Enquiry"`, `numberOfDates: 3`, `attendees: 80`, `dayRatePence: 100000`, `totalValuePence: 300000`.
- Step 2 shows the same Booking owned by O1 for Main Hall, 2027-04-15 to 2027-04-17, state "Enquiry".
- One `booking_transitions` row exists for the Booking: `TR-01`, from_state null, to_state Enquiry, actor O1.

### TC-002: Enquiry for a single date (first date equals last date) is accepted
- **Traces:** RULE-09, TR-01, FR-05, API-04
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1. Test clock 2027-03-01 10:00 Europe/London.
- **Test data:** `{spaceId: <Main Hall>, firstDate: "2027-04-15", lastDate: "2027-04-15", attendees: 50}`

**Steps**
1. POST /api/bookings with the body above.

**Expected result**
- 201 with `state: "Enquiry"`, `numberOfDates: 1`, `totalValuePence: 100000`.

### TC-003: Enquiry with last date before first date is rejected
- **Traces:** AC-02.2, RULE-09, FR-06, API-04
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1. Test clock 2027-03-01 10:00 Europe/London.
- **Test data:** `{spaceId: <Main Hall>, firstDate: "2027-04-17", lastDate: "2027-04-15", attendees: 50}`

**Steps**
1. POST /api/bookings with the body above.
2. GET /api/bookings?role=organiser.

**Expected result**
- Step 1 returns 422 with `error.code = "INVALID_DATE_RANGE"`; message wording per Q-03.
- Step 2 shows no new Booking for O1.

### TC-004: Enquiry with non-consecutive dates is rejected
- **Traces:** AC-02.2, RULE-09, FR-06, API-04
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1. Test clock 2027-03-01 10:00 Europe/London.
- **Test data:** body with a date list that has a gap: `{spaceId: <Main Hall>, dates: ["2027-04-15", "2027-04-17"], attendees: 50}` (no firstDate/lastDate)

**Steps**
1. POST /api/bookings with the body above.
2. GET /api/bookings?role=organiser.

**Expected result**
- Step 1 returns 422 (schema error: the API accepts only `{spaceId, firstDate, lastDate, attendees}`, SDD §7.3 RULE-09); error code and message wording per Q-03.
- Step 2 shows no new Booking for O1; in particular no Booking for 2027-04-15 to 2027-04-17 was created from the list.

### TC-005: Enquiry covering two Spaces is rejected
- **Traces:** AC-02.2, RULE-09, FR-06, API-04
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1. Test clock 2027-03-01 10:00 Europe/London.
- **Test data:** `{spaceIds: [<Main Hall>, <Terrace>], firstDate: "2027-04-15", lastDate: "2027-04-15", attendees: 30}`

**Steps**
1. POST /api/bookings with the body above.
2. GET /api/bookings?role=organiser.

**Expected result**
- Step 1 returns 422 (schema error: exactly one `spaceId` is accepted); error code and message wording per Q-03.
- Step 2 shows no new Booking for either Space.

### TC-006: Enquiry whose first date is today is accepted
- **Traces:** TR-01, FR-05, API-04
- **Level:** API
- **Type:** Boundary
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1. Test clock 2027-03-01 10:00 Europe/London.
- **Test data:** `{spaceId: <Main Hall>, firstDate: "2027-03-01", lastDate: "2027-03-01", attendees: 20}`

**Steps**
1. POST /api/bookings with the body above.

**Expected result**
- 201 with `state: "Enquiry"` (SDD TR-01 guard `first_date ≥ venue_local_today`).

### TC-007: Enquiry whose first date is yesterday is rejected
- **Traces:** TR-01, FR-05, API-04
- **Level:** API
- **Type:** Boundary
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1. Test clock 2027-03-01 10:00 Europe/London.
- **Test data:** `{spaceId: <Main Hall>, firstDate: "2027-02-28", lastDate: "2027-03-01", attendees: 20}`

**Steps**
1. POST /api/bookings with the body above.

**Expected result**
- 422 with `error.code = "INVALID_DATE_RANGE"`; no Booking created.

### TC-008: Enquiry with attendees one below Space capacity (99 of 100) is accepted
- **Traces:** RULE-08, TR-01, FR-07, API-04
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1. Main Hall capacity is 100.
- **Test data:** `{spaceId: <Main Hall>, firstDate: "2027-04-15", lastDate: "2027-04-15", attendees: 99}`

**Steps**
1. POST /api/bookings with the body above.

**Expected result**
- 201 with `state: "Enquiry"` and `attendees: 99`.

### TC-009: Enquiry with attendees equal to Space capacity (100 of 100) is accepted
- **Traces:** RULE-08, TR-01, FR-07, API-04
- **Level:** API
- **Type:** Boundary
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1. Main Hall capacity is 100.
- **Test data:** `{spaceId: <Main Hall>, firstDate: "2027-04-15", lastDate: "2027-04-15", attendees: 100}`

**Steps**
1. POST /api/bookings with the body above.

**Expected result**
- 201 with `state: "Enquiry"` and `attendees: 100` ("must not exceed" capacity, RULE-08).

### TC-010: Enquiry with attendees one above Space capacity (101 of 100) is rejected
- **Traces:** AC-02.3, RULE-08, TR-01, FR-07, API-04
- **Level:** API
- **Type:** Boundary
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1. Main Hall capacity is 100.
- **Test data:** `{spaceId: <Main Hall>, firstDate: "2027-04-15", lastDate: "2027-04-15", attendees: 101}`

**Steps**
1. POST /api/bookings with the body above.
2. GET /api/bookings?role=organiser.

**Expected result**
- Step 1 returns 422 with `error.code = "CAPACITY_EXCEEDED"`.
- Step 2 shows no new Booking.

### TC-011: Organiser sees a capacity error in the booking form for 120 attendees on a 100-capacity Space
- **Traces:** AC-02.3, RULE-08, FR-07, API-04
- **Level:** E2E
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in to the web UI as O1. Main Hall capacity is 100.
- **Test data:** Main Hall, 2027-04-15 to 2027-04-15, attendees 120

**Steps**
1. Open the Main Hall Space page and choose 2027-04-15 as a one-date range.
2. Enter 120 attendees and select "Request booking".

**Expected result**
- The form isn't submitted as a Booking: an inline error is shown on the attendees field (wording per Q-03), linked to the field.
- My Bookings shows no new Booking.

### TC-012: Enquiry with 0 attendees is rejected
- **Traces:** RULE-08, TR-01, API-04
- **Level:** API
- **Type:** Negative
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1.
- **Test data:** `{spaceId: <Main Hall>, firstDate: "2027-04-15", lastDate: "2027-04-15", attendees: 0}`

**Steps**
1. POST /api/bookings with the body above.

**Expected result**
- 422 (request schema requires `attendees: int > 0`, SDD API-04); error code per Q-03. No Booking created.

### TC-013: An Enquiry doesn't make its dates unavailable to other Organisers
- **Traces:** AC-02.4, RULE-13, FR-08, TR-01, API-03
- **Level:** API
- **Type:** Positive
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has an Enquiry for Main Hall 2027-04-15 to 2027-04-16 (created via API-04). No other Booking or Waitlist offer holds those dates.
- **Test data:** O1 Enquiry (TD-04 seed `ENQ-MH-0415`); O2 (peter.planner@example.com)

**Steps**
1. Signed in as O2, GET /api/spaces/{Main Hall}/availability?from=2027-04-15&to=2027-04-16.
2. Query `held_dates` for Main Hall on 2027-04-15 and 2027-04-16.

**Expected result**
- Step 1 returns `available: true` for both dates and exposes no details of O1's Booking.
- Step 2 returns no rows.

### TC-014: An Enquiry can be created for dates that are already held by another Booking
- **Traces:** TR-01, RULE-13, FR-08, API-04
- **Level:** API
- **Type:** Decision
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O2 has a Provisional Booking holding Main Hall on 2027-04-15 to 2027-04-16. Signed in as O1.
- **Test data:** TD-04 seed `PROV-MH-0415-O2`; `{spaceId: <Main Hall>, firstDate: "2027-04-15", lastDate: "2027-04-16", attendees: 40}`

**Steps**
1. POST /api/bookings with the body above.

**Expected result**
- Expected: per A-10.
- 201 with `state: "Enquiry"` and `datesCurrentlyAvailable: false`.
- O2's Provisional Booking and its `held_dates` rows are unchanged.

### TC-015: Enquiry for an inactive Space is rejected
- **Traces:** TR-01, FR-05, API-04
- **Level:** API
- **Type:** Negative
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as O1. Archive Room has `active = false`.
- **Test data:** `{spaceId: <Archive Room>, firstDate: "2027-04-15", lastDate: "2027-04-15", attendees: 5}`

**Steps**
1. POST /api/bookings with the body above.

**Expected result**
- 404 (Space not found or inactive, SDD API-04); no Booking created.

### 4.2 Accepting an Enquiry: TR-02 (RULE-01, RULE-08, RULE-13, RULE-14, NFR-01)

### TC-016: Venue Manager accepts an Enquiry; dates are held and a 72-hour hold expiry is recorded
- **Traces:** AC-03.1, TR-02, RULE-13, RULE-01, RULE-02, FR-10, FR-13, FR-14, API-06
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has an Enquiry for Main Hall 2027-04-15 to 2027-04-16, 60 attendees. No holds on those dates. Signed in as VM-A (assigned to Test Venue Alpha). Test clock 2027-03-01T10:00:00Z.
- **Test data:** TD-04 seed `ENQ-MH-0415`; VM-A (vm.alpha.one@example.com)

**Steps**
1. POST /api/bookings/{id}/accept with the Booking's current `version`.
2. Query `held_dates` for Main Hall on 2027-04-15 and 2027-04-16.
3. Signed in as O1, GET /api/bookings/{id}.

**Expected result**
- Step 1 returns 200 with `state: "Provisional"`, `holdExpiresAt: "2027-03-04T10:00:00Z"` (72 hours after acceptance) and `deposit.amountPence: 50000`.
- Step 2 returns 2 rows, both with `booking_id` = this Booking.
- Step 3 shows state "Provisional", `holdExpiresAt` 2027-03-04T10:00:00Z, Deposit status `Due`.
- A `booking_transitions` row `TR-02` Enquiry → Provisional with actor VM-A exists.

### TC-017: A second Venue Manager assigned to the same Venue can also accept its Enquiries
- **Traces:** AC-01.2, RULE-14, TR-02, FR-02, FR-03, API-06
- **Level:** API
- **Type:** Positive
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** VM-A and VM-B are both assigned to Test Venue Alpha. O1 has an Enquiry for Terrace 2027-05-10 with free dates. Signed in as VM-B.
- **Test data:** TD-04 seed `ENQ-TER-0510`; VM-B (vm.alpha.two@example.com)

**Steps**
1. GET /api/bookings?role=venue-manager&venueId=<Test Venue Alpha>.
2. POST /api/bookings/{id}/accept.

**Expected result**
- Step 1 lists the Terrace Enquiry.
- Step 2 returns 200 with `state: "Provisional"`; the transition actor is VM-B.

### TC-018: Venue Manager not assigned to the Venue can't accept its Enquiry
- **Traces:** AC-03.5, RULE-14, TR-02, FR-03, API-06
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has an Enquiry for Main Hall (Test Venue Alpha). Signed in as VM-C, who is assigned only to Test Venue Beta.
- **Test data:** TD-04 seed `ENQ-MH-0415`; VM-C (vm.beta@example.com)

**Steps**
1. POST /api/bookings/{id}/accept.
2. GET the Booking as O1 and query `held_dates` for its dates.

**Expected result**
- Step 1 returns 403 `FORBIDDEN`.
- The Booking is still "Enquiry" and no `held_dates` rows exist for it.

### TC-019: Accepting an Enquiry whose dates are held by another Organiser's Provisional Booking is blocked
- **Traces:** AC-03.4, TR-02, FR-13, BR-02, API-06
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O2 has a Provisional Booking holding Main Hall 2027-04-15 to 2027-04-16. O1 has an Enquiry for the same Space and dates. Signed in as VM-A.
- **Test data:** TD-04 seeds `PROV-MH-0415-O2`, `ENQ-MH-0415`

**Steps**
1. POST /api/bookings/{O1 Enquiry id}/accept.

**Expected result**
- Expected: per A-03.
- 409 with `error.code = "DATES_UNAVAILABLE"`.
- O1's Booking stays "Enquiry"; the `held_dates` rows still belong to O2's Booking.

### TC-020: Accepting an Enquiry that overlaps a Confirmed Booking by one date is blocked
- **Traces:** AC-03.4, TR-02, FR-13, BR-02, API-06
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O2 has a Confirmed Booking for Main Hall 2027-04-16 to 2027-04-17. O1 has an Enquiry for Main Hall 2027-04-15 to 2027-04-16 (overlap on 2027-04-16 only). Signed in as VM-A.
- **Test data:** TD-04 seeds `CONF-MH-0416-O2`, `ENQ-MH-0415`

**Steps**
1. POST /api/bookings/{O1 Enquiry id}/accept.
2. Query `held_dates` for Main Hall on 2027-04-15.

**Expected result**
- Step 1 returns 409 `DATES_UNAVAILABLE`.
- Step 2 returns no row (the non-overlapping date isn't held either: the whole transition rolled back).
- O1's Booking stays "Enquiry".

### TC-021: Accepting an Enquiry is blocked when Space capacity was reduced below its attendees
- **Traces:** AC-03.3, RULE-08, TR-02, FR-07, API-06
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has an Enquiry for Terrace with 40 attendees, created when Terrace capacity was 40. An administrator then changes Terrace capacity to 30. Signed in as VM-A.
- **Test data:** TD-04 seed `ENQ-TER-0510` (40 attendees); admin (admin.ops@example.com) PATCH Terrace `{capacity: 30}`

**Steps**
1. POST /api/bookings/{id}/accept.

**Expected result**
- 422 with `error.code = "CAPACITY_EXCEEDED"`.
- The Booking stays "Enquiry"; no `held_dates` rows are created.

### TC-022: Accepting a Booking that isn't in Enquiry is rejected
- **Traces:** TR-02, BR-03, API-06
- **Level:** API
- **Type:** State
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has a Provisional Booking (already accepted) and a Cancelled Booking for Main Hall. Signed in as VM-A.
- **Test data:** TD-04 seeds `PROV-MH-0501-O1`, `CANC-MH-0601-O1`

**Steps**
1. POST /api/bookings/{Provisional id}/accept.
2. POST /api/bookings/{Cancelled id}/accept.

**Expected result**
- Both return 409 with `error.code = "INVALID_TRANSITION"`.
- Neither Booking's state, `hold_expires_at` or `held_dates` changes.

### TC-023: Two concurrent acceptances of overlapping Enquiries hold the dates only once
- **Traces:** NFR-01, TR-02, FR-13, BR-02, API-06
- **Level:** API
- **Type:** NFR
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 and O2 each have an Enquiry for Main Hall 2027-06-01 to 2027-06-02. No holds on those dates.
- **Test data:** TD-04 seeds `ENQ-MH-0601-O1`, `ENQ-MH-0601-O2`; VM-A and VM-B sessions

**Steps**
1. Send POST /accept for O1's Enquiry (as VM-A) and for O2's Enquiry (as VM-B) in parallel, 20 times with fresh seeds each round.
2. After each round, count `held_dates` rows for Main Hall on 2027-06-01 and 2027-06-02 and the Bookings in Provisional.

**Expected result**
- In every round exactly one request returns 200 and the other returns 409 `DATES_UNAVAILABLE`.
- In every round there are exactly 2 `held_dates` rows, both for the Booking that got 200, and exactly one of the two Bookings is Provisional.

### TC-024: The same Organiser's second overlapping Enquiry can't become Provisional while the first holds the dates
- **Traces:** TR-02, FR-13, RULE-03, API-06
- **Level:** API
- **Type:** Decision
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has a Provisional Booking for Main Hall on 2027-04-15 and a second Enquiry for Main Hall on 2027-04-15. Signed in as VM-A.
- **Test data:** TD-04 seeds `PROV-MH-0415-O1`, `ENQ-MH-0415-O1-B`

**Steps**
1. POST /api/bookings/{second Enquiry id}/accept.

**Expected result**
- Expected: per A-03.
- 409 `DATES_UNAVAILABLE` (not `PROVISIONAL_LIMIT_REACHED`): under exclusive holds O1 can't reach 2 Provisional Bookings for one Space and date (see Q-01).

### TC-025: Accepting with a stale Booking version is rejected
- **Traces:** TR-02, NFR-01, API-06
- **Level:** API
- **Type:** Negative
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has an Enquiry for Terrace at `version` 3. Signed in as VM-A.
- **Test data:** TD-04 seed `ENQ-TER-0510`; body `{version: 2}`

**Steps**
1. POST /api/bookings/{id}/accept with `{version: 2}`.

**Expected result**
- 409 with `error.code = "STALE_BOOKING"`; the Booking stays "Enquiry".

### 4.3 Provisional limit and override (RULE-03, RULE-07)

### TC-026: RULE-03 guard allows an Organiser's second Provisional Booking for the same Space and date
- **Traces:** RULE-03, FR-11, TR-02, TR-11
- **Level:** Unit
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** COMP-04 RULE-03 guard under unit test with a stubbed repository (the precondition can't be built through the API under exclusive holds, Q-01).
- **Test data:** Organiser O1, Space Main Hall, date 2027-04-15; stubbed count of O1's Provisional Bookings covering that date = 1; no active override

**Steps**
1. Evaluate the RULE-03 guard for a transition into Provisional for O1, Main Hall, 2027-04-15.

**Expected result**
- The guard passes (count 1 is below the limit of 2, SDD §7.3 RULE-03).

### TC-027: RULE-03 guard blocks an Organiser's third Provisional Booking for the same Space and date
- **Traces:** RULE-03, FR-11, TR-02, TR-11
- **Level:** Unit
- **Type:** Boundary
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-026.
- **Test data:** Stubbed count = 2 for 2027-04-15; no active override

**Steps**
1. Evaluate the RULE-03 guard for O1, Main Hall, 2027-04-15.

**Expected result**
- The guard fails with `PROVISIONAL_LIMIT_REACHED` (mapped to HTTP 422).

### TC-028: RULE-03 guard allows a third Provisional Booking when the Organiser has an active override
- **Traces:** RULE-07, RULE-03, FR-12, TR-02
- **Level:** Unit
- **Type:** Decision
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-026.
- **Test data:** Stubbed count = 2; active `provisional_limit_overrides` row for (O1, Test Venue Alpha), revoked_at null

**Steps**
1. Evaluate the RULE-03 guard for O1, Main Hall (Test Venue Alpha), 2027-04-15.

**Expected result**
- The guard passes, and the transition details record that the override was used.

### TC-029: A revoked override no longer lifts the Provisional limit
- **Traces:** RULE-07, RULE-03, FR-12
- **Level:** Unit
- **Type:** Decision
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-026.
- **Test data:** Stubbed count = 2; override row for (O1, Test Venue Alpha) with revoked_at = 2027-02-20T09:00:00Z

**Steps**
1. Evaluate the RULE-03 guard for O1, Main Hall, 2027-04-15.

**Expected result**
- The guard fails with `PROVISIONAL_LIMIT_REACHED`.

### TC-030: An override granted for another Venue doesn't lift the limit at this Venue
- **Traces:** RULE-07, RULE-03, FR-12
- **Level:** Unit
- **Type:** Decision
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-026.
- **Test data:** Stubbed count = 2; active override for (O1, Test Venue Beta) only

**Steps**
1. Evaluate the RULE-03 guard for O1, Main Hall (Test Venue Alpha), 2027-04-15.

**Expected result**
- Expected: per A-12.
- The guard fails with `PROVISIONAL_LIMIT_REACHED`.

### TC-031: Venue Manager can't accept an Organiser's third Provisional Booking for the same Space and date
- **Traces:** AC-03.2, RULE-03, FR-11, TR-02, API-06
- **Level:** API
- **Type:** Decision
- **Priority:** P1
- **Automate:** Yes
- **Status:** Blocked (Q-01)
- **Preconditions:** O1 has 2 Provisional Bookings for Main Hall covering 2027-04-15 and a third Enquiry for Main Hall on 2027-04-15; no override. (Can't be set up while holds are exclusive: the second Provisional would already fail with `DATES_UNAVAILABLE`.)
- **Test data:** O1; Main Hall; 2027-04-15

**Steps**
1. Signed in as VM-A, POST /api/bookings/{third Enquiry id}/accept.

**Expected result**
- 422 with `error.code = "PROVISIONAL_LIMIT_REACHED"`; message cites the limit (wording per Q-03).
- The third Booking stays "Enquiry".

### TC-032: With an override, an Organiser's third Provisional Booking for the same Space and date is allowed
- **Traces:** AC-04.1, RULE-07, RULE-03, FR-11, FR-12, TR-02, API-06
- **Level:** API
- **Type:** Decision
- **Priority:** P1
- **Automate:** Yes
- **Status:** Blocked (Q-01)
- **Preconditions:** As TC-031, plus an active override for O1 at Test Venue Alpha granted by VM-A.
- **Test data:** O1; Main Hall; 2027-04-15

**Steps**
1. Signed in as VM-A, POST /api/bookings/{third Enquiry id}/accept.

**Expected result**
- 200 with `state: "Provisional"`; the `TR-02` transition details record that the override was used.

### TC-033: Without an override, another Organiser's third Provisional Booking is still blocked
- **Traces:** AC-04.3, RULE-03, RULE-07, FR-11, TR-02, API-06
- **Level:** API
- **Type:** Decision
- **Priority:** P2
- **Automate:** Yes
- **Status:** Blocked (Q-01)
- **Preconditions:** O1 has an active override at Test Venue Alpha. O2 has no override, 2 Provisional Bookings for Main Hall covering 2027-04-15, and a third Enquiry for that date.
- **Test data:** O2 (peter.planner@example.com); Main Hall; 2027-04-15

**Steps**
1. Signed in as VM-A, POST /api/bookings/{O2 third Enquiry id}/accept.

**Expected result**
- 422 `PROVISIONAL_LIMIT_REACHED`; O2's Booking stays "Enquiry".

### TC-034: Granting an override records the granting Venue Manager, the Organiser and the time
- **Traces:** AC-04.2, RULE-07, FR-12, API-11
- **Level:** API
- **Type:** Positive
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has no override at Test Venue Alpha. Signed in as VM-A. Test clock 2027-03-01T10:00:00Z.
- **Test data:** `POST /api/venues/<Test Venue Alpha>/provisional-limit-overrides {organiserId: <O1>}`

**Steps**
1. Send the POST above.
2. GET /api/venues/<Test Venue Alpha>/provisional-limit-overrides.
3. Query `audit_events` for event_type `OverrideGranted`.

**Expected result**
- Step 1 returns `{organiserId: <O1>, venueId: <Test Venue Alpha>, grantedBy: <VM-A>, grantedAt: "2027-03-01T10:00:00Z"}`.
- Step 2 lists the override with the same values.
- Step 3 returns one row with actor VM-A, subject O1 and Test Venue Alpha.

### TC-035: Venue Manager not assigned to the Venue can't grant an override there
- **Traces:** RULE-07, RULE-14, FR-12, API-11
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Signed in as VM-C (assigned only to Test Venue Beta).
- **Test data:** `POST /api/venues/<Test Venue Alpha>/provisional-limit-overrides {organiserId: <O1>}`

**Steps**
1. Send the POST above.

**Expected result**
- 403; no override row is created for (O1, Test Venue Alpha).

### TC-036: Granting a second active override for the same Organiser and Venue is rejected
- **Traces:** RULE-07, FR-12, API-11
- **Level:** API
- **Type:** Negative
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 already has an active override at Test Venue Alpha. Signed in as VM-B.
- **Test data:** `POST /api/venues/<Test Venue Alpha>/provisional-limit-overrides {organiserId: <O1>}`

**Steps**
1. Send the POST above.

**Expected result**
- 409 with `error.code = "OVERRIDE_EXISTS"`; still exactly one active override for (O1, Test Venue Alpha).

### 4.4 Deposit and confirmation: TR-03 (RULE-01, RULE-02, RULE-10)

### TC-037: Deposit for a 2-date Booking at £1,000 a day is £500
- **Traces:** AC-05.1, RULE-02, FR-16, FR-09, TR-02, API-05
- **Level:** API
- **Type:** Positive
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has a Provisional Booking for Main Hall (day rate £1,000.00) 2027-04-15 to 2027-04-16.
- **Test data:** TD-04 seed `PROV-MH-0415-O1`

**Steps**
1. Signed in as O1, GET /api/bookings/{id}.
2. Open the Booking detail screen in the web UI.

**Expected result**
- Step 1: `totalValuePence: 200000`, `deposit.amountPence: 50000`, `deposit.status: "Due"`.
- Step 2 shows the Deposit as "£500.00".

### TC-038: Deposit calculation rounds a fractional penny half-up
- **Traces:** RULE-02, NFR-03, FR-16
- **Level:** Unit
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** COMP-06 `depositFor(totalPence)` under unit test.
- **Test data:** total 33333p (25% = 8333.25p); total 33334p (25% = 8333.50p); total 200000p

**Steps**
1. Call `depositFor(33333)`.
2. Call `depositFor(33334)`.
3. Call `depositFor(200000)`.

**Expected result**
- Step 1 returns 8333 (rounded down from .25).
- Step 2 returns 8334 (.50 rounded half-up, SDD ADR-10).
- Step 3 returns 50000 (no rounding needed).

### TC-039: Organiser pays the Deposit 70 hours into the hold and the Booking is Confirmed
- **Traces:** AC-05.2, TR-03, RULE-01, RULE-10, FR-17, API-07, API-08
- **Level:** E2E
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has a Provisional Booking for Main Hall with `hold_expires_at` 2027-03-04T10:00:00Z. Test clock 2027-03-04T08:00:00Z (70 hours in). Payment provider in test mode.
- **Test data:** TD-04 seed `PROV-MH-0415-O1`; TD-03 success test card

**Steps**
1. Signed in as O1, open the Booking and select "Pay Deposit".
2. Complete the provider's hosted checkout with the success test card.
3. Wait for the webhook to be processed, then reload the Booking.

**Expected result**
- The checkout shows £500.00.
- The Booking shows state "Confirmed"; API-05 returns `deposit.status: "Paid"`, a non-null `paid_at` and a `payment_reference`.
- A `booking_transitions` row `TR-03` Provisional → Confirmed exists; the provider shows the payment captured once.

### TC-040: Deposit authorised one second before the hold expires confirms the Booking
- **Traces:** RULE-01, TR-03, FR-17, API-08
- **Level:** API
- **Type:** Boundary
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Provisional Booking has `hold_expires_at` 2027-03-04T10:00:00Z. Test clock 2027-03-04T09:59:59Z.
- **Test data:** TD-03 signed test webhook "payment authorised" for the Booking's Deposit

**Steps**
1. Deliver the signed "payment authorised" webhook to POST /api/webhooks/payments.

**Expected result**
- 200; the payment is captured; the Booking is "Confirmed" and the Deposit `Paid`.

### TC-041: Deposit authorised exactly at the hold expiry time confirms the Booking
- **Traces:** RULE-01, TR-03, FR-17, API-08
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-040, test clock 2027-03-04T10:00:00Z (exactly 72 hours). The sweeper hasn't run.
- **Test data:** As TC-040

**Steps**
1. Deliver the signed "payment authorised" webhook.

**Expected result**
- Expected: per A-04.
- 200; the payment is captured; the Booking is "Confirmed" (guard `now ≤ hold_expires_at`).

### TC-042: Deposit authorised one second after the hold expired is voided and doesn't confirm the Booking
- **Traces:** RULE-01, TR-03, TR-09, FR-18, API-08
- **Level:** API
- **Type:** Boundary
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-040, test clock 2027-03-04T10:00:01Z. The sweeper hasn't run yet, so the Booking is still Provisional.
- **Test data:** As TC-040

**Steps**
1. Deliver the signed "payment authorised" webhook.
2. Run the sweeper (API-16) at 2027-03-04T10:00:30Z.

**Expected result**
- Expected: per A-04.
- Step 1 returns 200; the authorisation is voided (no capture at the provider); the Deposit stays `Due`; the Booking isn't Confirmed.
- After step 2 the Booking is "Expired".

### TC-043: Deposit authorised for an Expired Booking is voided and the Booking stays Expired
- **Traces:** AC-05.3, RULE-01, RULE-10, FR-18, TR-03, API-08
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Booking is Expired (hold lapsed and sweeper ran). An authorisation from a checkout opened earlier arrives late.
- **Test data:** TD-04 seed `EXP-MH-0415-O1`; signed "payment authorised" webhook

**Steps**
1. Deliver the webhook.

**Expected result**
- 200; the authorisation is voided; no money is captured; the Booking stays "Expired" and the Deposit stays `Due`.
- No `TR-03` row is written.

### TC-044: Starting a Deposit checkout is rejected for a Booking in Enquiry, Expired or Cancelled
- **Traces:** AC-05.3, RULE-10, RULE-01, FR-18, API-07
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 owns three Bookings: one in Enquiry, one Expired, one Cancelled (from Provisional).
- **Test data:** TD-04 seeds `ENQ-MH-0415`, `EXP-MH-0415-O1`, `CANC-MH-0601-O1`

**Steps**
1. Signed in as O1, POST /api/bookings/{id}/deposit/checkout for each of the three Bookings.

**Expected result**
- Each returns 409 with `error.code = "INVALID_TRANSITION"`; no checkout session is created at the provider; all three states are unchanged.

### TC-045: Starting a Deposit checkout after the hold expired but before the sweeper ran is rejected
- **Traces:** RULE-01, FR-18, API-07
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Provisional Booking has `hold_expires_at` 2027-03-04T10:00:00Z. Test clock 2027-03-04T10:02:00Z; the sweeper hasn't run.
- **Test data:** TD-04 seed `PROV-MH-0415-O1`

**Steps**
1. POST /api/bookings/{id}/deposit/checkout.

**Expected result**
- 409 with `error.code = "HOLD_EXPIRED"`; no checkout session is created.

### TC-046: A failed capture leaves the Booking Provisional so the Organiser can retry
- **Traces:** TR-03, RULE-10, FR-17, API-08
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Provisional Booking, 10 hours into its hold. The provider test double is set to fail the capture call.
- **Test data:** TD-03 capture-failure scenario

**Steps**
1. Deliver the signed "payment authorised" webhook.
2. GET the Booking as O1.

**Expected result**
- The Booking stays "Provisional", Deposit `Due`, `hold_expires_at` unchanged; no `TR-03` row.
- `allowedActions` still includes paying the Deposit.

### TC-047: A duplicate payment webhook doesn't capture or transition twice
- **Traces:** TR-03, NFR-02, API-08
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Provisional Booking within its hold.
- **Test data:** One signed "payment authorised" event with `provider_event_id` evt_test_0001, delivered twice

**Steps**
1. Deliver the event.
2. Deliver the same event again.

**Expected result**
- Both deliveries return 200.
- The provider records exactly one capture; there's exactly one `TR-03` row and one `BookingConfirmed` outbox event.

### TC-048: A payment webhook with an invalid signature is rejected
- **Traces:** TR-03, RULE-10, API-08
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Provisional Booking within its hold.
- **Test data:** "payment authorised" payload signed with a wrong secret

**Steps**
1. Deliver the webhook.

**Expected result**
- 400; the Booking stays "Provisional"; no capture call is made.

### 4.5 Hold expiry: TR-09 (RULE-01, NFR-02, NFR-04)

### TC-049: Unpaid Provisional Booking expires after 72 hours and its dates are released
- **Traces:** AC-06.1, TR-09, RULE-01, FR-15, FR-30, API-16
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Provisional Booking for Main Hall 2027-04-15 to 2027-04-16, `hold_expires_at` 2027-03-04T10:00:00Z, Deposit `Due`. No Waitlist Entries for those dates.
- **Test data:** TD-04 seed `PROV-MH-0415-O1`

**Steps**
1. Run the sweeper with now = 2027-03-04T10:00:01Z.
2. GET the Booking as O1.
3. GET /api/spaces/{Main Hall}/availability?from=2027-04-15&to=2027-04-16.

**Expected result**
- Step 2 shows state "Expired".
- No `held_dates` rows remain for the Booking; step 3 shows both dates `available: true`.
- A `TR-09` row with `actor_type: System` exists, and a `BookingExpired` outbox event.

### TC-050: Sweeper one second before the hold expiry leaves the Booking Provisional
- **Traces:** RULE-01, TR-09, FR-15, API-16
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-049.
- **Test data:** As TC-049

**Steps**
1. Run the sweeper with now = 2027-03-04T09:59:59Z.

**Expected result**
- The Booking stays "Provisional"; its `held_dates` rows remain.

### TC-051: Sweeper exactly at the hold expiry time leaves the Booking Provisional
- **Traces:** RULE-01, TR-09, FR-15, API-16
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-049.
- **Test data:** As TC-049

**Steps**
1. Run the sweeper with now = 2027-03-04T10:00:00Z.
2. Run the sweeper with now = 2027-03-04T10:01:00Z.

**Expected result**
- Expected: per A-04.
- After step 1 the Booking is still "Provisional" (expiry when `hold_expires_at < now`).
- After step 2 it's "Expired".

### TC-052: A missed sweeper run is caught up, within 5 minutes, without duplicate transitions
- **Traces:** NFR-02, TR-09, FR-15, API-16
- **Level:** API
- **Type:** NFR
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Provisional Booking with `hold_expires_at` 2027-03-04T10:00:00Z. The sweeper didn't run between 09:59 and 10:03 (simulated outage).
- **Test data:** As TC-049

**Steps**
1. Run the sweeper with now = 2027-03-04T10:03:00Z.
2. Run it again with now = 2027-03-04T10:04:00Z.
3. Read the metric `sweeper.oldest_overdue_seconds` before step 1.

**Expected result**
- Expected: per A-14.
- After step 1 the Booking is "Expired" (3 minutes after the due time, within the 5-minute tolerance).
- After step 2 there's still exactly one `TR-09` row and one `BookingExpired` outbox event.
- The metric reads about 180 seconds before step 1.

### TC-053: A capture in progress when the hold expires wins over the sweeper
- **Traces:** RULE-01, TR-03, TR-09, NFR-01, API-08, API-16
- **Level:** API
- **Type:** NFR
- **Priority:** P2
- **Automate:** No (needs controlled lock interleaving between the webhook handler and the sweeper; run as a scripted integration check)
- **Status:** Ready
- **Preconditions:** O1's Provisional Booking with `hold_expires_at` 2027-03-04T10:00:00Z. Provider test double delays capture by 5 seconds.
- **Test data:** Signed "payment authorised" webhook delivered at 2027-03-04T09:59:58Z

**Steps**
1. Deliver the webhook (the handler locks the Booking and starts the capture).
2. While the capture is pending, run the sweeper with now = 2027-03-04T10:00:01Z.
3. After the capture completes, run the sweeper again with now = 2027-03-04T10:01:00Z.

**Expected result**
- The sweeper skips the locked Booking in step 2.
- After step 3 the Booking is "Confirmed" with Deposit `Paid`; no `TR-09` row exists.

### TC-054: The 72-hour hold is an absolute duration across the clocks-forward change
- **Traces:** RULE-01, NFR-04, FR-14, TR-09
- **Level:** API
- **Type:** NFR
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Test Venue Alpha uses Europe/London. Test clock 2027-03-26T12:00:00Z (12:00 GMT). O1 has an Enquiry for Terrace.
- **Test data:** TD-04 seed `ENQ-TER-0510`; UK clocks go forward on 2027-03-28

**Steps**
1. As VM-A, accept the Enquiry at 2027-03-26T12:00:00Z.
2. Run the sweeper at 2027-03-29T11:59:59Z, then at 2027-03-29T12:00:01Z.

**Expected result**
- Step 1: `holdExpiresAt: "2027-03-29T12:00:00Z"` (13:00 BST local, 72 elapsed hours).
- After the first sweeper run the Booking is "Provisional"; after the second it's "Expired".

### 4.6 Event progression and Invoice: TR-04, TR-05 (RULE-11)

The seed `CONF-MH-0415-O1` used below is a Confirmed Booking for Main Hall, 2027-04-15 to 2027-04-16, total £2,000.00, Deposit £500.00 `Paid`. Test Venue Alpha is on BST at that time, so `first_date_end_at` = 2027-04-16 00:00 BST = 2027-04-15T23:00:00Z and `last_date_end_at` = 2027-04-17 00:00 BST = 2027-04-16T23:00:00Z.

### TC-055: Confirmed Booking moves to In Progress at the end of its first booked date
- **Traces:** AC-07.1, TR-04, FR-19, API-16
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-0415-O1`, not marked No-Show.
- **Test data:** TD-04 seed `CONF-MH-0415-O1`

**Steps**
1. Run the sweeper with now = 2027-04-15T23:00:30Z.
2. GET the Booking as O1.

**Expected result**
- Expected: per A-06.
- State "In Progress"; a `TR-04` row with `actor_type: System`.

### TC-056: Confirmed Booking stays Confirmed during its first booked date
- **Traces:** TR-04, TR-10, FR-19, API-16
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-0415-O1`.
- **Test data:** As TC-055

**Steps**
1. Run the sweeper with now = 2027-04-15T22:59:00Z (23:59 BST on the first date).

**Expected result**
- Expected: per A-06.
- The Booking is still "Confirmed".

### TC-057: A No-Show Booking isn't moved to In Progress
- **Traces:** TR-04, TR-10, FR-19, API-16
- **Level:** API
- **Type:** State
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-0415-O1` marked No-Show by VM-A at 2027-04-15T14:00:00Z.
- **Test data:** As TC-055

**Steps**
1. Run the sweeper with now = 2027-04-15T23:00:30Z, then with now = 2027-04-16T23:00:30Z.

**Expected result**
- The Booking stays "No-Show"; no `TR-04` or `TR-05` row and no Invoice is created.

### TC-058: In Progress Booking completes after its last date with exactly one PDF Invoice
- **Traces:** AC-07.2, TR-05, RULE-11, FR-22, FR-23, API-15, API-16
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-0415-O1` moved to In Progress (TC-055).
- **Test data:** As TC-055

**Steps**
1. Run the sweeper with now = 2027-04-16T23:00:30Z.
2. Let the outbox worker process `RenderInvoicePdf`.
3. As O1, GET /api/bookings/{id}/invoice; repeat as VM-A.

**Expected result**
- The Booking is "Completed"; a `TR-05` row exists.
- Exactly one `invoices` row for the Booking, `pdf_status: Generated`.
- Step 3 returns 302 to a signed URL for both O1 and VM-A; the downloaded file is a PDF.

### TC-059: In Progress Booking stays In Progress during its last booked date
- **Traces:** TR-05, FR-22, API-16
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-0415-O1` in In Progress.
- **Test data:** As TC-055

**Steps**
1. Run the sweeper with now = 2027-04-16T22:59:00Z (23:59 BST on the last date).

**Expected result**
- The Booking is still "In Progress"; no Invoice exists.

### TC-060: Running the completion job again doesn't create a second Invoice
- **Traces:** AC-07.3, RULE-11, TR-05, NFR-02, API-16, API-17
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** The Booking from TC-058 is Completed with one Invoice, `pdf_status: Generated`.
- **Test data:** As TC-058

**Steps**
1. Run the sweeper again with now = 2027-04-16T23:05:00Z.
2. Re-deliver the `RenderInvoicePdf` outbox event to the worker.

**Expected result**
- Still exactly one `invoices` row and one `TR-05` row; the invoice number is unchanged.
- The PDF isn't re-rendered (render skipped because `pdf_status = Generated`).

### TC-061: Generating an Invoice sends nothing to Xero or any accounting system
- **Traces:** AC-07.4, RULE-11, FR-24
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Outbound HTTP from the test environment is recorded (proxy or network stub). Booking in In Progress as in TC-058.
- **Test data:** As TC-058

**Steps**
1. Complete the Booking and render its Invoice as in TC-058 steps 1 and 2.
2. Inspect the recorded outbound requests and the outbox events created.

**Expected result**
- No request to any Xero or accounting host was made; the only outbound calls are to object storage (and email, if notifications run).
- The outbox events created are `RenderInvoicePdf` and `BookingCompleted` only.

### TC-062: A one-day Booking moves to In Progress and Completed at the same midnight with one Invoice
- **Traces:** TR-04, TR-05, RULE-11, FR-19, FR-22, API-16
- **Level:** API
- **Type:** State
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Confirmed Booking for Terrace on 2027-05-10 only (`first_date_end_at` = `last_date_end_at` = 2027-05-10T23:00:00Z).
- **Test data:** TD-04 seed `CONF-TER-0510-O1`

**Steps**
1. Run the sweeper with now = 2027-05-10T23:00:30Z.

**Expected result**
- Expected: per A-06.
- The Booking is "Completed"; one `TR-04` row and one `TR-05` row exist, in that order; exactly one Invoice exists.

### TC-063: Invoice shows the total booking value, the Deposit paid and the balance due
- **Traces:** RULE-11, FR-23, TR-05
- **Level:** Manual
- **Type:** Positive
- **Priority:** P2
- **Automate:** No (visual check of the PDF layout and content)
- **Status:** Ready
- **Preconditions:** The Booking from TC-058 is Completed with its PDF generated.
- **Test data:** As TC-058

**Steps**
1. As O1, download the Invoice PDF.
2. Read the amounts and the invoice number.

**Expected result**
- Expected: per A-09.
- Total booking value £2,000.00, Deposit paid £500.00, balance due £1,500.00, in GBP.
- The invoice number has the format `INV-` followed by 6 digits.

### TC-064: Invoice download while the PDF is still rendering returns "pending"
- **Traces:** RULE-11, FR-23, API-15
- **Level:** API
- **Type:** Negative
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** The Booking from TC-058 step 1 is Completed, and the outbox worker is paused so `pdf_status` is `Pending`.
- **Test data:** As TC-058

**Steps**
1. As O1, GET /api/bookings/{id}/invoice.

**Expected result**
- 409 with `error.code = "INVOICE_PENDING"`.

### 4.7 No-Show: TR-10 (RULE-14, RULE-16)

### TC-065: Venue Manager marks No-Show on the first booked date
- **Traces:** AC-08.1, TR-10, RULE-16, FR-20, API-10
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-0415-O1`. Test clock 2027-04-15T14:00:00Z (15:00 BST on the first date). Signed in as VM-A.
- **Test data:** As TC-055

**Steps**
1. POST /api/bookings/{id}/no-show with the current `version`.

**Expected result**
- Expected: per A-06.
- 200; the Booking is "No-Show"; `no_show_marked_by` = VM-A and `no_show_marked_at` = 2027-04-15T14:00:00Z; a `TR-10` row exists.

### TC-066: A No-Show keeps the Deposit, produces no Invoice and doesn't release the dates
- **Traces:** TR-10, RULE-16, RULE-06, RULE-11, FR-20
- **Level:** API
- **Type:** Decision
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-065, plus O2 has a Waitlist Entry for Main Hall 2027-04-15 to 2027-04-16.
- **Test data:** As TC-065; TD-04 seed `WL-MH-0415-O2`

**Steps**
1. Mark No-Show as in TC-065.
2. Run the sweeper with now = 2027-04-16T23:00:30Z.
3. Read the Deposit, `invoices`, `held_dates` and O2's Waitlist Entry.

**Expected result**
- Expected: per A-07.
- Deposit `Paid`, `refund_status: NotDue`, no refund requested from the provider.
- No `invoices` row for the Booking.
- The `held_dates` rows for 2027-04-15 and 2027-04-16 still belong to the Booking; O2's Entry stays `Waiting`.

### TC-067: Organiser can't mark their own Booking as No-Show
- **Traces:** AC-08.2, RULE-16, FR-21, API-10
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-065, signed in as O1.
- **Test data:** As TC-065

**Steps**
1. POST /api/bookings/{id}/no-show.

**Expected result**
- 403; the Booking stays "Confirmed".

### TC-068: Venue Manager not assigned to the Venue can't mark No-Show
- **Traces:** AC-08.2, RULE-14, RULE-16, FR-21, API-10
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-065, signed in as VM-C (Test Venue Beta only).
- **Test data:** As TC-065

**Steps**
1. POST /api/bookings/{id}/no-show.

**Expected result**
- 403 `FORBIDDEN`; the Booking stays "Confirmed".

### TC-069: No-Show can't be marked on a Booking in Enquiry or Provisional
- **Traces:** AC-08.3, RULE-16, FR-21, TR-10, API-10
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has an Enquiry and a Provisional Booking for Main Hall whose first date is today. Signed in as VM-A.
- **Test data:** TD-04 seeds `ENQ-MH-TODAY`, `PROV-MH-TODAY` (first date = test-clock date)

**Steps**
1. POST /api/bookings/{Enquiry id}/no-show.
2. POST /api/bookings/{Provisional id}/no-show.

**Expected result**
- Both return 409 `INVALID_TRANSITION`; both states are unchanged.

### TC-070: No-Show can't be marked before the first booked date
- **Traces:** RULE-16, TR-10, FR-21, API-10
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-0415-O1`. Test clock 2027-04-14T22:30:00Z (23:30 BST on the day before the first date). Signed in as VM-A.
- **Test data:** As TC-055

**Steps**
1. POST /api/bookings/{id}/no-show.

**Expected result**
- 422 with `error.code = "TOO_EARLY"`; the Booking stays "Confirmed".

### TC-071: No-Show can't be marked once the Booking has moved to In Progress
- **Traces:** RULE-16, TR-10, TR-04, FR-21, API-10
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-0415-O1` moved to In Progress by the sweeper at 2027-04-15T23:00:30Z. Test clock 2027-04-16T09:00:00Z. Signed in as VM-A.
- **Test data:** As TC-055

**Steps**
1. POST /api/bookings/{id}/no-show.

**Expected result**
- Expected: per A-06.
- 409 `INVALID_TRANSITION`; the Booking stays "In Progress".

### 4.8 Cancellation and refunds: TR-06, TR-07, TR-08 (RULE-04, RULE-05, RULE-12, RULE-14)

Unless a case says otherwise: test clock 2027-03-01T10:00:00Z (10:00 GMT, Venue-local date 2027-03-01). Seed `CONF-MH-D+N` is a Confirmed Booking owned by O1 for Main Hall, 2 dates starting N calendar days after 2027-03-01, total £2,000.00, Deposit £500.00 `Paid`. Days before = first date − Venue-local cancellation date.

### TC-072: Organiser cancels an Enquiry, with no refund due
- **Traces:** AC-09.1, TR-06, RULE-12, FR-25, FR-29, API-09
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has an Enquiry for Main Hall. Signed in as O1.
- **Test data:** TD-04 seed `ENQ-MH-0415`

**Steps**
1. POST /api/bookings/{id}/cancel with the current `version`.

**Expected result**
- 200 with `state: "Cancelled"`, `cancellation: {party: "Organiser", fromState: "Enquiry", at: "2027-03-01T10:00:00Z"}`.
- No refund is requested from the provider; a `TR-06` row exists.

### TC-073: Venue Manager declines an Enquiry by cancelling it with a reason
- **Traces:** AC-10.2, TR-06, RULE-12, RULE-14, FR-25, API-09
- **Level:** API
- **Type:** State
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has an Enquiry for Main Hall. Signed in as VM-A.
- **Test data:** TD-04 seed `ENQ-MH-0415`; `{version, reason: "Space closed for refurbishment (test)"}`

**Steps**
1. POST /api/bookings/{id}/cancel with the body above.

**Expected result**
- Expected: per A-11.
- 200 with `state: "Cancelled"`, `cancellation.party: "VenueManager"`, `fromState: "Enquiry"`; `cancellation_reason` is stored.

### TC-074: Organiser cancels a Provisional Booking and its held dates are released
- **Traces:** AC-09.2, TR-07, RULE-12, RULE-06, FR-25, FR-30, API-09
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Provisional Booking for Main Hall 2027-04-15 to 2027-04-16, Deposit `Due`. No Waitlist Entries for those dates. Signed in as O1.
- **Test data:** TD-04 seed `PROV-MH-0415-O1`

**Steps**
1. POST /api/bookings/{id}/cancel.
2. GET /api/spaces/{Main Hall}/availability?from=2027-04-15&to=2027-04-16.

**Expected result**
- Step 1: 200, `state: "Cancelled"`, `fromState: "Provisional"`, `party: "Organiser"`; Deposit refund `NotDue` (nothing was paid); no provider refund call.
- No `held_dates` rows remain for the Booking; step 2 shows both dates available.

### TC-075: Venue Manager cancels a Provisional Booking
- **Traces:** AC-10.2, TR-07, RULE-12, RULE-14, FR-25, FR-30, API-09
- **Level:** API
- **Type:** State
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** As TC-074, signed in as VM-B.
- **Test data:** As TC-074

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- 200, `state: "Cancelled"`, `party: "VenueManager"`, `fromState: "Provisional"`; held dates released; refund `NotDue`.

### TC-076: Organiser cancels a Confirmed Booking 45 days before the first date and gets £450
- **Traces:** AC-09.3, TR-08, RULE-04, FR-27, API-09
- **Level:** API
- **Type:** Decision
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+45` (first date 2027-04-15). Signed in as O1.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- 200, `state: "Cancelled"`, `deposit.refundAmountPence: 45000` (£500 − £50 admin fee), `refundStatus: "Pending"`.

### TC-077: Organiser cancels a Confirmed Booking 20 days before the first date and gets £250
- **Traces:** AC-09.4, TR-08, RULE-04, FR-27, API-09
- **Level:** API
- **Type:** Decision
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+20` (first date 2027-03-21). Signed in as O1.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- 200, `state: "Cancelled"`, `refundAmountPence: 25000` (50%), `refundStatus: "Pending"`.

### TC-078: Organiser cancels a Confirmed Booking 10 days before the first date and gets no refund
- **Traces:** AC-09.5, TR-08, RULE-04, FR-27, API-09
- **Level:** API
- **Type:** Decision
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+10` (first date 2027-03-11). Signed in as O1.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- 200, `state: "Cancelled"`, `refundAmountPence: 0`, `refundStatus: "NotDue"`; no `IssueRefund` outbox event and no provider refund call.

### TC-079: Cancellation exactly 31 days before the first date is in the top tier (£450)
- **Traces:** RULE-04, FR-27, TR-08, API-09
- **Level:** API
- **Type:** Boundary
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+31` (first date 2027-04-01). Signed in as O1.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- Expected: per A-05.
- `refundAmountPence: 45000`.

### TC-080: Cancellation exactly 30 days before the first date is in the 50% tier (£250)
- **Traces:** AC-09.6, RULE-04, FR-27, TR-08, API-09
- **Level:** API
- **Type:** Boundary
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+30` (first date 2027-03-31). Signed in as O1.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- Expected: per A-05.
- `refundAmountPence: 25000`.

### TC-081: Cancellation 29 days before the first date is in the 50% tier (£250)
- **Traces:** RULE-04, FR-27, TR-08, API-09
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+29` (first date 2027-03-30). Signed in as O1.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- `refundAmountPence: 25000`.

### TC-082: Cancellation 15 days before the first date is in the 50% tier (£250)
- **Traces:** RULE-04, FR-27, TR-08, API-09
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+15` (first date 2027-03-16). Signed in as O1.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- `refundAmountPence: 25000`.

### TC-083: Cancellation exactly 14 days before the first date is in the 50% tier (£250)
- **Traces:** AC-09.6, RULE-04, FR-27, TR-08, API-09
- **Level:** API
- **Type:** Boundary
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+14` (first date 2027-03-15). Signed in as O1.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- Expected: per A-05.
- `refundAmountPence: 25000`.

### TC-084: Cancellation 13 days before the first date gets no refund
- **Traces:** RULE-04, FR-27, TR-08, API-09
- **Level:** API
- **Type:** Boundary
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+13` (first date 2027-03-14). Signed in as O1.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- Expected: per A-05.
- `refundAmountPence: 0`, `refundStatus: "NotDue"`.

### TC-085: Top-tier refund for a Deposit under £50 is £0, not negative
- **Traces:** RULE-04, FR-27, NFR-03, TR-08
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has a Confirmed Booking for Meeting Room (day rate £100.00) on 2027-04-15, one date, Deposit £25.00 `Paid`. Test clock 2027-03-01T10:00:00Z (45 days before). Signed in as O1.
- **Test data:** TD-04 seed `CONF-MR-0415-O1`

**Steps**
1. GET /api/bookings/{id}/cancellation-quote.
2. POST /api/bookings/{id}/cancel.

**Expected result**
- Expected: per A-05.
- Step 1 returns `refundPence: 0`; step 2 sets `refundAmountPence: 0` (`max(0, 2500 − 5000)`), `refundStatus: "NotDue"`.

### TC-086: 50%-tier refund of an odd-penny Deposit rounds half-up
- **Traces:** RULE-04, NFR-03, FR-27
- **Level:** Unit
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** COMP-06 `refundFor(deposit, party, firstDate, cancelDate)` under unit test.
- **Test data:** deposit 8333p; party Organiser; first date 2027-03-21; cancel date 2027-03-01 (20 days)

**Steps**
1. Call `refundFor(8333, Organiser, 2027-03-21, 2027-03-01)`.

**Expected result**
- Expected: per A-05.
- Returns 4167 (4166.5p rounded half-up).

### TC-087: Refund day count uses the Venue's local date, not the UTC date
- **Traces:** NFR-04, RULE-04, FR-27, API-09
- **Level:** API
- **Type:** NFR
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has a Confirmed Booking for Main Hall with first date 2027-07-31, Deposit £500.00 `Paid`. Test clock 2027-06-30T23:30:00Z (00:30 BST on 2027-07-01 in Europe/London). Signed in as O1.
- **Test data:** TD-04 seed `CONF-MH-0731-O1`

**Steps**
1. GET /api/bookings/{id}/cancellation-quote.
2. POST /api/bookings/{id}/cancel.

**Expected result**
- Expected: per A-05.
- Step 1 returns `daysBefore: 30`, the 50% tier and `refundPence: 25000` (counting from the UTC date would give 31 days and £450).
- Step 2 sets `refundAmountPence: 25000`.

### TC-088: Venue Manager cancels a Confirmed Booking 5 days before the first date and the full Deposit is refunded
- **Traces:** AC-10.1, TR-08, RULE-05, FR-28, API-09
- **Level:** API
- **Type:** Decision
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+5` (first date 2027-03-06). Signed in as VM-A.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- 200, `state: "Cancelled"`, `party: "VenueManager"`, `refundAmountPence: 50000`, `refundStatus: "Pending"`.

### TC-089: Venue Manager cancelling 45 days before the first date refunds the full Deposit, with no admin fee
- **Traces:** RULE-05, RULE-04, FR-28, TR-08, API-09
- **Level:** API
- **Type:** Decision
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+45`. Signed in as VM-A.
- **Test data:** Deposit £500.00

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- `refundAmountPence: 50000` (RULE-05 "always in full"; the Organiser tiers don't apply).

### TC-090: A cancellation records the cancelling party, time, previous state and refund amount
- **Traces:** AC-10.3, FR-29, TR-08, RULE-04, RULE-05, FR-42, API-05
- **Level:** API
- **Type:** Positive
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+20` cancelled by O1 at 2027-03-01T10:00:00Z (as TC-077).
- **Test data:** As TC-077

**Steps**
1. As VM-A, GET /api/bookings/{id}.
2. Query the `booking_transitions` row for the cancellation.

**Expected result**
- Step 1 returns `cancellation: {party: "Organiser", at: "2027-03-01T10:00:00Z", fromState: "Confirmed"}` and `deposit.refundAmountPence: 25000`.
- Step 2: `transition_id: "TR-08"`, from Confirmed to Cancelled, `actor_type: User`, actor O1, details include refund 25000.

### TC-091: Organiser sees the refund quote before confirming the cancellation, and the refund matches it
- **Traces:** RULE-04, FR-27, TR-08, API-09
- **Level:** E2E
- **Type:** Positive
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+20`. Signed in to the web UI as O1.
- **Test data:** As TC-077

**Steps**
1. Open the Booking detail and select "Cancel".
2. Read the confirmation dialog, then confirm.

**Expected result**
- Before confirming, the dialog shows a refund of £250.00 for 20 days before the first date (tier wording per Q-03), and the Booking is still Confirmed.
- After confirming, the Booking shows "Cancelled" with refund £250.00.

### TC-092: The calculated refund is issued through the payment provider and marked Succeeded
- **Traces:** FR-31, RULE-04, TR-08, API-08, API-17
- **Level:** API
- **Type:** Positive
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** The Booking from TC-077 is Cancelled with `refundStatus: Pending`. Provider in test mode.
- **Test data:** As TC-077

**Steps**
1. Let the outbox worker process `IssueRefund`.
2. Deliver the provider's signed "refund succeeded" webhook.

**Expected result**
- The provider receives one refund of £250.00 against the Deposit's payment reference, with the Deposit id as idempotency key.
- After step 2 the Deposit has `refundStatus: "Succeeded"` and `refunded_at` set.

### TC-093: A refund the provider keeps rejecting ends in Failed and raises an alert
- **Traces:** FR-31, TR-08, API-17
- **Level:** API
- **Type:** Negative
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** The Booking from TC-077 is Cancelled with `refundStatus: Pending`. The provider test double rejects every refund call.
- **Test data:** As TC-077

**Steps**
1. Process the `IssueRefund` event through all retries (1m, 5m, 30m, 2h), advancing the test clock.

**Expected result**
- After the last retry the Deposit has `refundStatus: "Failed"` and the metric `refund.failed_count` increases by 1. The Booking stays "Cancelled". (The operations follow-up is open, Q-10.)

### TC-094: A Booking in In Progress can't be cancelled
- **Traces:** AC-09.7, RULE-12, FR-26, API-09
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-0415-O1` in In Progress (test clock 2027-04-16T09:00:00Z).
- **Test data:** O1 and VM-A sessions

**Steps**
1. As O1, POST /api/bookings/{id}/cancel.
2. As VM-A, POST /api/bookings/{id}/cancel.

**Expected result**
- Both return 409 `INVALID_TRANSITION`; the Booking stays "In Progress"; no refund is calculated.

### TC-095: Bookings in Completed, Expired, No-Show or Cancelled can't be cancelled
- **Traces:** AC-09.7, RULE-12, FR-26, API-09
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 owns one Booking in each of Completed, Expired, No-Show and Cancelled. Signed in as O1.
- **Test data:** TD-04 seeds `COMP-MH-O1`, `EXP-MH-0415-O1`, `NOSHOW-MH-O1`, `CANC-MH-0601-O1`

**Steps**
1. POST /api/bookings/{id}/cancel for each of the four Bookings.

**Expected result**
- Each returns 409 `INVALID_TRANSITION`; all four states, Deposits and refund amounts are unchanged.

### TC-096: An Organiser can't cancel another Organiser's Booking
- **Traces:** RULE-12, FR-25, NFR-05, API-09
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+45` owned by O1. Signed in as O2.
- **Test data:** O2 (peter.planner@example.com)

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- 403; the Booking stays "Confirmed".

### TC-097: Venue Manager not assigned to the Venue can't cancel its Booking
- **Traces:** RULE-14, RULE-12, FR-25, API-09
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+45`. Signed in as VM-C.
- **Test data:** VM-C (vm.beta@example.com)

**Steps**
1. POST /api/bookings/{id}/cancel.

**Expected result**
- 403 `FORBIDDEN`; the Booking stays "Confirmed".

### 4.9 Waitlist and released dates: RULE-15, RULE-06, TR-11

Unless a case says otherwise: Waitlist Entry E1 (O2, joined 2027-02-10T09:00:00Z) and E2 (O3, joined 2027-02-11T09:00:00Z) are `Waiting` for Main Hall 2027-04-15 to 2027-04-16 (seed `WL-MH-0415-E1E2`), and O1 holds those dates with seed `CONF-MH-0415-O1`. The release happens at test clock 2027-03-10T09:00:00Z, so an offer issued then expires at 2027-03-11T09:00:00Z.

### TC-098: Organiser joins the Waitlist for dates held by another Booking
- **Traces:** AC-11.1, RULE-15, FR-32, API-12
- **Level:** API
- **Type:** Positive
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Confirmed Booking holds Main Hall 2027-04-15 to 2027-04-16. Signed in as O2. Test clock 2027-02-10T09:00:00Z.
- **Test data:** `POST /api/waitlist-entries {spaceId: <Main Hall>, firstDate: "2027-04-15", lastDate: "2027-04-16"}`

**Steps**
1. GET availability for Main Hall 2027-04-15 to 2027-04-16.
2. Send the POST above.

**Expected result**
- Step 1 shows both dates `available: false`.
- Step 2 returns 201 with `offerStatus: "Waiting"`, `joinedAt: "2027-02-10T09:00:00Z"`, `offerExpiresAt: null`.

### TC-099: Organiser can't join the Waitlist for dates that are available
- **Traces:** AC-11.2, RULE-15, FR-33, API-12
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** No Booking or offer holds Main Hall on 2027-05-20. Signed in as O2.
- **Test data:** `{spaceId: <Main Hall>, firstDate: "2027-05-20", lastDate: "2027-05-20"}`

**Steps**
1. POST /api/waitlist-entries with the body above.

**Expected result**
- 409 with `error.code = "SPACE_AVAILABLE"` and a hint to create a Booking instead (wording per Q-03); no Waitlist Entry created.

### TC-100: Organiser can join the Waitlist when only some of the requested dates are held
- **Traces:** RULE-15, FR-32, API-12
- **Level:** API
- **Type:** Decision
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 holds Main Hall on 2027-04-15 to 2027-04-16; 2027-04-17 is free. Signed in as O2.
- **Test data:** `{spaceId: <Main Hall>, firstDate: "2027-04-16", lastDate: "2027-04-17"}`

**Steps**
1. POST /api/waitlist-entries with the body above.

**Expected result**
- 201 with `offerStatus: "Waiting"` (join is rejected only when no requested date is held, SDD §7.3 RULE-15).

### TC-101: Dates covered only by an Enquiry are available, so joining the Waitlist is rejected
- **Traces:** RULE-15, RULE-13, FR-33, API-12
- **Level:** API
- **Type:** Negative
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has only an Enquiry (no hold) for Main Hall 2027-04-15 to 2027-04-16. Signed in as O2.
- **Test data:** TD-04 seed `ENQ-MH-0415`; `{spaceId: <Main Hall>, firstDate: "2027-04-15", lastDate: "2027-04-16"}`

**Steps**
1. POST /api/waitlist-entries with the body above.

**Expected result**
- 409 `SPACE_AVAILABLE`.

### TC-102: Organiser can't join the same Waitlist twice
- **Traces:** RULE-15, FR-32, API-12
- **Level:** API
- **Type:** Negative
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O2 already has a `Waiting` Entry for Main Hall 2027-04-15 to 2027-04-16. Signed in as O2.
- **Test data:** Same body as TC-098

**Steps**
1. Send the POST from TC-098 again.

**Expected result**
- 409 with `error.code = "ALREADY_ON_WAITLIST"`; O2 still has one active Entry.

### TC-103: When a Confirmed Booking is cancelled, the earliest Waitlist Entry is offered the dates for 24 hours
- **Traces:** AC-12.1, RULE-06, TR-08, FR-34, FR-35, API-09
- **Level:** API
- **Type:** Decision
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seeds `CONF-MH-0415-O1` and `WL-MH-0415-E1E2`. Test clock 2027-03-10T09:00:00Z. Signed in as O1.
- **Test data:** E1 = O2 (peter.planner@example.com), E2 = O3 (erin.events@example.com)

**Steps**
1. POST /api/bookings/{O1 Booking id}/cancel.
2. GET /api/waitlist-entries?mine as O2, then as O3.
3. Query `held_dates` for Main Hall 2027-04-15 and 2027-04-16, and the outbox.

**Expected result**
- Expected: per A-08.
- E1: `offerStatus: "Offered"`, `offerExpiresAt: "2027-03-11T09:00:00Z"`. E2: still `Waiting`.
- Both `held_dates` rows now have `waitlist_entry_id` = E1 (no `booking_id`).
- One `WaitlistOfferIssued` outbox event addressed to O2, with the 2027-03-11T09:00:00Z deadline.

### TC-104: When a Provisional Booking expires, the earliest Waitlist Entry is offered the dates
- **Traces:** AC-06.2, AC-12.1, RULE-06, TR-09, FR-34, API-16
- **Level:** API
- **Type:** Decision
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1 has a Provisional Booking for Main Hall 2027-04-15 to 2027-04-16 with `hold_expires_at` 2027-03-10T08:59:00Z; seed `WL-MH-0415-E1E2`.
- **Test data:** As TC-103

**Steps**
1. Run the sweeper with now = 2027-03-10T09:00:00Z.

**Expected result**
- O1's Booking is "Expired".
- E1 is `Offered` with `offerExpiresAt: "2027-03-11T09:00:00Z"`; E2 is `Waiting`; the dates are held for E1.

### TC-105: Offered Organiser accepts within 24 hours and gets a Provisional Booking with a 72-hour hold
- **Traces:** AC-12.2, TR-11, RULE-06, RULE-01, RULE-08, FR-36, API-13
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** E1 offered as in TC-103. Test clock 2027-03-11T08:00:00Z (23 hours in). Signed in as O2.
- **Test data:** `POST /api/waitlist-entries/{E1}/accept {attendees: 70}`

**Steps**
1. Send the POST above.
2. GET /api/waitlist-entries?mine as O3.

**Expected result**
- Expected: per A-08.
- Step 1 returns 201 with a Booking for O2: `state: "Provisional"`, Main Hall 2027-04-15 to 2027-04-16, `holdExpiresAt: "2027-03-14T08:00:00Z"`, `deposit.amountPence: 50000`.
- The `held_dates` rows now belong to the new Booking; E1 is `Accepted` and linked to the Booking; a `TR-11` row exists.
- Step 2: E2 is still `Waiting` and has no offer.

### TC-106: Accepting the offer exactly at its 24-hour deadline succeeds
- **Traces:** RULE-06, TR-11, FR-36, API-13
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** E1 offered as in TC-103. Test clock 2027-03-11T09:00:00Z. The sweeper hasn't run.
- **Test data:** `{attendees: 70}`

**Steps**
1. POST /api/waitlist-entries/{E1}/accept.

**Expected result**
- Expected: per A-08.
- 201 with a Provisional Booking for O2 (guard `now ≤ offer_expires_at`).

### TC-107: Accepting the offer one second after its deadline is rejected
- **Traces:** RULE-06, TR-11, FR-36, API-13
- **Level:** API
- **Type:** Boundary
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** E1 offered as in TC-103. Test clock 2027-03-11T09:00:01Z. The sweeper hasn't run.
- **Test data:** `{attendees: 70}`

**Steps**
1. POST /api/waitlist-entries/{E1}/accept.

**Expected result**
- 409 with `error.code = "OFFER_NOT_ACTIVE"`; no Booking is created for O2.

### TC-108: An offer not accepted within 24 hours passes to the next Waitlist Entry
- **Traces:** AC-12.3, RULE-06, FR-37, API-16
- **Level:** API
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** E1 offered as in TC-103, not answered.
- **Test data:** As TC-103

**Steps**
1. Run the sweeper with now = 2027-03-11T09:01:00Z.

**Expected result**
- E1 is `PassedOn` with `resolved_at` set.
- E2 is `Offered` with `offerExpiresAt: "2027-03-12T09:01:00Z"`; the `held_dates` rows now have `waitlist_entry_id` = E2; a `WaitlistOfferIssued` event is addressed to O3.

### TC-109: Declining an offer passes it to the next Waitlist Entry straight away
- **Traces:** RULE-06, FR-37, API-13
- **Level:** API
- **Type:** State
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** E1 offered as in TC-103. Test clock 2027-03-10T12:00:00Z. Signed in as O2.
- **Test data:** `POST /api/waitlist-entries/{E1}/decline`

**Steps**
1. Send the POST above.

**Expected result**
- 204; E1 is `PassedOn`; E2 is `Offered` with `offerExpiresAt: "2027-03-11T12:00:00Z"`.

### TC-110: When the last Waitlist Entry passes on its offer, the dates become available
- **Traces:** RULE-06, FR-37, FR-30, API-16
- **Level:** API
- **Type:** State
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** E2 holds the offer (after TC-108) and there are no other Waiting Entries.
- **Test data:** As TC-108

**Steps**
1. Run the sweeper with now = 2027-03-12T09:02:00Z.
2. GET availability for Main Hall 2027-04-15 to 2027-04-16.

**Expected result**
- E2 is `PassedOn`; no `held_dates` rows remain for those dates; step 2 shows both dates available.

### TC-111: A Waitlist Entry isn't offered dates that only partly cover its request
- **Traces:** RULE-06, FR-34, TR-08
- **Level:** API
- **Type:** Decision
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** O1's Confirmed Booking holds Main Hall 2027-04-15 to 2027-04-16; O2's Confirmed Booking holds 2027-04-17. O3 has a Waiting Entry for 2027-04-15 to 2027-04-17. Test clock 2027-03-10T09:00:00Z.
- **Test data:** TD-04 seeds `CONF-MH-0415-O1`, `CONF-MH-0417-O2`, `WL-MH-0415-0417-O3`

**Steps**
1. As O1, cancel O1's Booking.

**Expected result**
- Expected: per A-08.
- O3's Entry stays `Waiting` (2027-04-17 is still held); 2027-04-15 and 2027-04-16 become available.

### TC-112: Accepting an offer with attendees above capacity is rejected but the offer stays open
- **Traces:** AC-12.4, RULE-08, TR-11, FR-36, API-13
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** E1 offered as in TC-103. Test clock 2027-03-10T10:00:00Z. Signed in as O2. Main Hall capacity 100.
- **Test data:** First `{attendees: 101}`, then `{attendees: 100}`

**Steps**
1. POST /api/waitlist-entries/{E1}/accept with 101 attendees.
2. POST again with 100 attendees.

**Expected result**
- Expected: per A-08.
- Step 1 returns 422 `CAPACITY_EXCEEDED`; E1 stays `Offered` with the same `offerExpiresAt`; E2 isn't offered.
- Step 2 returns 201 with a Provisional Booking for 100 attendees.

### TC-113: Accepting an offer that would breach the Provisional limit is blocked and the offer passes on
- **Traces:** AC-12.4, RULE-03, RULE-07, TR-11, FR-36, API-13
- **Level:** API
- **Type:** Decision
- **Priority:** P2
- **Automate:** Yes
- **Status:** Blocked (Q-01)
- **Preconditions:** E1 offered; O2 already has 2 Provisional Bookings for Main Hall covering 2027-04-15 and no override. (Can't be set up while holds are exclusive.)
- **Test data:** `{attendees: 70}`

**Steps**
1. As O2, POST /api/waitlist-entries/{E1}/accept.

**Expected result**
- 422 `PROVISIONAL_LIMIT_REACHED`; E1 becomes `PassedOn` and E2 is `Offered` (per A-08).

### TC-114: Dates under an outstanding Waitlist offer can't be held by another Enquiry
- **Traces:** RULE-06, TR-02, FR-13, API-06
- **Level:** API
- **Type:** Decision
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** E1 offered as in TC-103. O3 has an Enquiry for Main Hall 2027-04-15. Signed in as VM-A.
- **Test data:** TD-04 seed `ENQ-MH-0415-O3`

**Steps**
1. POST /api/bookings/{O3 Enquiry id}/accept.

**Expected result**
- Expected: per A-08.
- 409 `DATES_UNAVAILABLE`; E1's offer and holds are unchanged.

### TC-115: A Waitlist Entry whose offer was passed on isn't offered the dates again
- **Traces:** RULE-06, FR-34, FR-37
- **Level:** API
- **Type:** Decision
- **Priority:** P3
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** E1 `PassedOn` after TC-108; E2 accepted its offer and got a Provisional Booking, which O3 then cancels at 2027-03-12T10:00:00Z.
- **Test data:** As TC-108

**Steps**
1. As O3, cancel the Booking created from E2's offer.

**Expected result**
- Expected: per A-08.
- E1 stays `PassedOn` and gets no new offer; with no other Waiting Entries, the dates become available.

### 4.10 Lifecycle integrity and access (BR-03, RULE-10, RULE-12, RULE-14, FR-42)

### TC-116: The state machine allows only TR-01 to TR-11 and rejects every other state and command pair
- **Traces:** BR-03, TR-01, TR-02, TR-03, TR-04, TR-05, TR-06, TR-07, TR-08, TR-09, TR-10, TR-11, RULE-10, RULE-12, RULE-16, FR-26
- **Level:** Unit
- **Type:** State
- **Priority:** P1
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** COMP-04 transition table under unit test.
- **Test data:** All 8 states (Enquiry, Provisional, Confirmed, In Progress, Completed, Cancelled, Expired, No-Show) × commands (accept, confirm/capture, start, complete, cancel, expire, mark No-Show)

**Steps**
1. For every (state, command) pair, ask the state machine whether the transition is allowed.

**Expected result**
- Allowed only: Enquiry+accept → Provisional; Provisional+capture → Confirmed; Provisional+expire → Expired; Confirmed+start → In Progress; In Progress+complete → Completed; Enquiry/Provisional/Confirmed+cancel → Cancelled; Confirmed+mark No-Show → No-Show.
- Every other pair returns `INVALID_TRANSITION`; in particular nothing leaves Completed, Cancelled, Expired or No-Show, and the only route into Confirmed is capture (RULE-10).

### TC-117: Every Booking transition writes an audit row with from-state, to-state, actor and time
- **Traces:** FR-42, BR-03, TR-01, TR-02, TR-03, TR-04, TR-05, TR-08
- **Level:** API
- **Type:** Positive
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** A fresh Booking taken through TR-01 → TR-02 → TR-03 → TR-04 → TR-05 using the test clock, plus a second taken through TR-01 → TR-02 → TR-03 → TR-08.
- **Test data:** O1, VM-A, Main Hall

**Steps**
1. Read `booking_transitions` for both Bookings, ordered by `occurred_at`.

**Expected result**
- One row per transition, in order, each with the right `transition_id`, from_state, to_state and `occurred_at` equal to the test-clock time of the action.
- User transitions record `actor_type: User` and the user id (O1 or VM-A); TR-04 and TR-05 record `actor_type: System`.

### TC-118: Venue Manager can't view a Booking for a Venue they aren't assigned to
- **Traces:** AC-01.3, RULE-14, FR-03, NFR-05, API-05
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes
- **Status:** Ready
- **Preconditions:** Seed `CONF-MH-D+45` at Test Venue Alpha. Signed in as VM-C (Test Venue Beta only).
- **Test data:** VM-C (vm.beta@example.com)

**Steps**
1. GET /api/bookings/{id}.
2. GET /api/bookings?role=venue-manager.

**Expected result**
- Step 1 returns 403.
- Step 2 doesn't include the Booking.

## 5. Coverage Matrix

### 5.1 Acceptance criteria
| Requirement | Cases | Gap / note |
|---|---|---|
| AC-01.2 | TC-017 | RULE-14 only; the rest of US-01 is out of scope |
| AC-01.3 | TC-118 (view), TC-018, TC-068, TC-097 (act) | |
| AC-02.1 | TC-001 | |
| AC-02.2 | TC-003, TC-004, TC-005 | "Explanation" wording per Q-03 |
| AC-02.3 | TC-010 (API), TC-011 (UI, 120 attendees) | |
| AC-02.4 | TC-013 | |
| AC-03.1 | TC-016 | |
| AC-03.2 | TC-031 (Blocked Q-01); guard logic at unit level TC-027 | Precondition unreachable under exclusive holds |
| AC-03.3 | TC-021 | |
| AC-03.4 | TC-019, TC-020 | |
| AC-03.5 | TC-018 | |
| AC-04.1 | TC-032 (Blocked Q-01); unit TC-028 | |
| AC-04.2 | TC-034 | |
| AC-04.3 | TC-033 (Blocked Q-01); unit TC-027, TC-029 | |
| AC-05.1 | TC-037, TC-038 | |
| AC-05.2 | TC-039 | |
| AC-05.3 | TC-043, TC-044, TC-116 (no route into Confirmed except capture) | |
| AC-06.1 | TC-049 | |
| AC-06.2 | TC-104 | |
| AC-07.1 | TC-055 | Timing per A-06 |
| AC-07.2 | TC-058 | |
| AC-07.3 | TC-060 | |
| AC-07.4 | TC-061 | |
| AC-08.1 | TC-065 | |
| AC-08.2 | TC-067, TC-068 | |
| AC-08.3 | TC-069 | |
| AC-09.1 | TC-072 | |
| AC-09.2 | TC-074 | |
| AC-09.3 | TC-076 | |
| AC-09.4 | TC-077 | |
| AC-09.5 | TC-078 | |
| AC-09.6 | TC-080 (30 days), TC-083 (14 days) | Per A-05 |
| AC-09.7 | TC-094, TC-095 | |
| AC-10.1 | TC-088 | |
| AC-10.2 | TC-073, TC-075 | |
| AC-10.3 | TC-090 | |
| AC-11.1 | TC-098 | |
| AC-11.2 | TC-099 | |
| AC-12.1 | TC-103 (cancellation), TC-104 (expiry) | |
| AC-12.2 | TC-105 | |
| AC-12.3 | TC-108 | |
| AC-12.4 | TC-112 (capacity), TC-113 (limit, Blocked Q-01) | |
| AC-01.1, AC-13.1, AC-13.2 | none | Out of scope (setup and calendar) |

### 5.2 Business rules
| Requirement | Cases | Gap / note |
|---|---|---|
| RULE-01 | TC-016, TC-039, TC-040, TC-041, TC-042, TC-043, TC-045, TC-049, TC-050, TC-051, TC-053, TC-054 | Boundaries 71:59:59 / 72:00:00 / 72:00:01 for payment and −1s / on / +1s for expiry |
| RULE-02 | TC-037, TC-038, TC-016 | |
| RULE-03 | TC-026, TC-027 (unit), TC-024; TC-031, TC-033, TC-113 Blocked (Q-01) | Only testable at unit level until Q-01 is answered |
| RULE-04 | TC-076 to TC-087, TC-091 | Boundaries 29/30/31 and 13/14/15 days; £0 floor; rounding; time zone |
| RULE-05 | TC-088, TC-089 | |
| RULE-06 | TC-074, TC-103, TC-104, TC-105, TC-106, TC-107, TC-108, TC-109, TC-110, TC-111, TC-114, TC-115, TC-066 | |
| RULE-07 | TC-028, TC-029, TC-030 (unit), TC-034, TC-035, TC-036; TC-032 Blocked (Q-01) | |
| RULE-08 | TC-008 to TC-012, TC-021, TC-112 | Checked at TR-01, TR-02, TR-11 |
| RULE-09 | TC-001 to TC-005 | |
| RULE-10 | TC-039, TC-043, TC-044, TC-046, TC-116 | |
| RULE-11 | TC-058, TC-060, TC-061, TC-062, TC-063, TC-064 | |
| RULE-12 | TC-072 to TC-075, TC-094 to TC-097, TC-116 | |
| RULE-13 | TC-013, TC-014, TC-016, TC-101 | |
| RULE-14 | TC-017, TC-018, TC-035, TC-068, TC-097, TC-118 | |
| RULE-15 | TC-098 to TC-102 | |
| RULE-16 | TC-065, TC-067, TC-069, TC-070, TC-071 | |

### 5.3 Transitions
| Requirement | Cases | Gap / note |
|---|---|---|
| TR-01 (none → Enquiry) | TC-001 (valid); TC-003 to TC-015 (guards) | |
| TR-02 (Enquiry → Provisional) | TC-016, TC-017 (valid); TC-022 (invalid: from Provisional and Cancelled), TC-018 to TC-021 (guards) | |
| TR-03 (Provisional → Confirmed) | TC-039, TC-040, TC-041 (valid); TC-043, TC-044 (invalid: Enquiry, Expired, Cancelled → Confirmed), TC-042 | |
| TR-04 (Confirmed → In Progress) | TC-055 (valid); TC-056 (too early); TC-057 (No-Show not progressed) | |
| TR-05 (In Progress → Completed) | TC-058, TC-062 (valid); TC-059 (too early) | |
| TR-06 (Enquiry → Cancelled) | TC-072, TC-073 | |
| TR-07 (Provisional → Cancelled) | TC-074, TC-075 | |
| TR-08 (Confirmed → Cancelled) | TC-076 to TC-091; TC-094 (invalid: In Progress → Cancelled) | |
| TR-09 (Provisional → Expired) | TC-049 (valid); TC-050, TC-051 (not yet); TC-053 (capture wins) | |
| TR-10 (Confirmed → No-Show) | TC-065 (valid); TC-069 (invalid: Enquiry, Provisional), TC-071 (invalid: In Progress), TC-070 (too early) | |
| TR-11 (Waitlist offer → Provisional) | TC-105, TC-106 (valid); TC-107 (lapsed), TC-112 (capacity) | TC-113 Blocked (Q-01) |
| Terminal states (Completed, Cancelled, Expired, No-Show) | TC-095, TC-116 | |

### 5.4 NFRs and SDD error cases
| Requirement | Cases | Gap / note |
|---|---|---|
| NFR-01 | TC-023, TC-053 | |
| NFR-02 | TC-052, TC-047, TC-060 | 5-minute tolerance per A-14 |
| NFR-03 | TC-038, TC-085, TC-086 | |
| NFR-04 | TC-054, TC-087 | |
| NFR-05 | TC-096, TC-118 (partial) | Full security coverage is outside this scope |
| `INVALID_DATE_RANGE` | TC-003, TC-007 | |
| `CAPACITY_EXCEEDED` | TC-010, TC-021, TC-112 | |
| `DATES_UNAVAILABLE` | TC-019, TC-020, TC-023, TC-024, TC-114 | |
| `PROVISIONAL_LIMIT_REACHED` | TC-027; TC-031, TC-033, TC-113 Blocked | |
| `INVALID_TRANSITION` | TC-022, TC-044, TC-069, TC-071, TC-094, TC-095, TC-116 | |
| `STALE_BOOKING` | TC-025 | |
| `HOLD_EXPIRED` | TC-045 | |
| `TOO_EARLY` | TC-070 | |
| `OVERRIDE_EXISTS` | TC-036 | |
| `SPACE_AVAILABLE`, `ALREADY_ON_WAITLIST` | TC-099, TC-101, TC-102 | |
| `OFFER_NOT_ACTIVE` | TC-107 | |
| `INVOICE_PENDING` | TC-064 | |
| `403 FORBIDDEN` | TC-018, TC-035, TC-067, TC-068, TC-096, TC-097, TC-118 | |
| API-08 webhook `400` | TC-048 | |
| API-07 `502 PAYMENT_PROVIDER_UNAVAILABLE` | none | Provider resilience, not a lifecycle rule; for the integration test set |

**Checks done:** every in-scope AC, RULE and TR has at least one case (RULE-03 and AC-03.2, AC-04.1, AC-04.3 only at unit level until Q-01 is answered). Each boundary has its below, on and above case: capacity 99/100/101; hold 71:59:59, 72:00:00, 72:00:01; refund days 29/30/31 and 13/14/15; offer 23h, 24:00:00, 24:00:01; first and last date end. No expected result says "works correctly" or similar: each one is a status code, error code, state, amount or stored value from the BRD/SDD, or is marked `per A-xx`. No partition is covered twice at the same level. All data is synthetic.

## 6. Test Data Sets
| Set | Contents (all synthetic) |
|---|---|
| TD-01 Venues and Spaces | **Test Venue Alpha** (time zone Europe/London): Main Hall (capacity 100, day rate £1,000.00), Terrace (capacity 40, £333.33), Meeting Room (capacity 10, £100.00), Archive Room (capacity 20, £200.00, `active = false`). **Test Venue Beta** (Europe/London): Studio B (capacity 50, £400.00). |
| TD-02 Users | Organisers: O1 Olivia Testcase `olivia.organiser@example.com`; O2 Peter Placeholder `peter.planner@example.com`; O3 Erin Example `erin.events@example.com`. Venue Managers: VM-A `vm.alpha.one@example.com` and VM-B `vm.alpha.two@example.com` (both assigned to Test Venue Alpha); VM-C `vm.beta@example.com` (assigned only to Test Venue Beta). Administrator `admin.ops@example.com`. Phone numbers, if needed: UK drama range 07700 900000 to 07700 900999. |
| TD-03 Clock and payments | Controllable test clock (UTC and Venue-local), sweeper invoked on demand via API-16 `runDueTransitions(now)` (A-02). Payment provider in test mode with its documented success card, a capture-failure scenario and a refund-failure scenario; webhooks signed with the test webhook secret (A-15). |
| TD-04 Seeded Bookings | Built through the API with the test clock (or a seed script that goes through COMP-04): `ENQ-MH-0415` (O1, Main Hall 2027-04-15 to 04-16, 60 attendees, Enquiry); `ENQ-TER-0510` (O1, Terrace 2027-05-10, 40 attendees); `PROV-MH-0415-O1` / `PROV-MH-0415-O2` (Provisional, accepted 2027-03-01T10:00:00Z); `CONF-MH-0415-O1` (Confirmed, Deposit £500 Paid); `CONF-MH-D+N` (Confirmed, 2 dates starting N days after 2027-03-01); `CONF-MR-0415-O1` (Meeting Room, Deposit £25); `EXP-…`, `CANC-…`, `COMP-…`, `NOSHOW-…` terminal-state Bookings; `WL-MH-0415-E1E2` (E1 = O2 joined 2027-02-10T09:00:00Z, E2 = O3 joined 2027-02-11T09:00:00Z). Each seed is named in the case that uses it. |

## 7. Assumptions
These replace answers to the questions in §8, which couldn't be asked (non-interactive run). "BRD A-xx" and "SDD A-xx" are the source documents' own assumptions.

| ID | Assumption | Affects cases |
|---|---|---|
| A-01 | No test plan exists. Depth and priority use MoSCoW plus rule risk: P1 for Must transitions, money rules and double-booking; P2 for secondary Must paths and Should items; P3 for edge and support cases. Levels are chosen here (mostly API, because the SDD's API is the contract). | All |
| A-02 | The test environment has a controllable clock, can run the sweeper (API-16) on demand with a given `now`, can seed Bookings in any state through COMP-04, and records outbound HTTP. | All time-based cases; TC-061 |
| A-03 | Provisional holds are exclusive per Space and date (BRD A-01, SDD A-03, ADR-02): a date held by a Provisional, Confirmed or In Progress Booking or a Waitlist offer can't be held by another. | TC-019, TC-024, and the reason for Blocked TC-031 to TC-033, TC-113 |
| A-04 | The 72-hour hold is inclusive at its end: a Deposit authorised at exactly `hold_expires_at` is captured; the sweeper expires the Booking only when `now > hold_expires_at` (SDD §7.3 RULE-01, API-16). | TC-041, TC-042, TC-051 |
| A-05 | Refund tiers count Venue-local calendar days from the cancellation date to the first date: 31 or more → Deposit − £50 with a £0 floor; 14 to 30 inclusive → 50%, rounded half-up to the penny; 13 or fewer → £0 (BRD A-04, SDD A-11, ADR-10). | TC-079, TC-080, TC-083, TC-084, TC-085, TC-086, TC-087 |
| A-06 | TR-04 runs at Venue-local midnight at the end of the first date; No-Show can be marked from the start of the first date until then, and is rejected once the Booking is In Progress (BRD A-02, SDD ADR-08). | TC-055, TC-056, TC-062, TC-065, TC-071 |
| A-07 | On No-Show the Deposit is retained, no Invoice is generated, and the dates aren't released to the Waitlist (BRD A-17, SDD A-13). | TC-066 |
| A-08 | Waitlist: only Entries whose whole date range is released are offered; an outstanding offer holds the dates for 24 hours; acceptance is allowed while `now ≤ offer_expires_at`; attendees are given at acceptance; a capacity error can be retried within the window; a RULE-03 block passes the offer on; a passed-on Entry isn't re-offered (BRD A-05, A-08; SDD A-07 to A-10, ADR-09). | TC-103, TC-105, TC-106, TC-111, TC-112, TC-113, TC-114, TC-115 |
| A-09 | The Invoice shows the total booking value, the Deposit paid and the balance due, numbered `INV-` plus 6 digits (BRD A-09, SDD A-12, Q-10). | TC-063 |
| A-10 | An Enquiry can be created for dates that are currently held (SDD A-15). | TC-014 |
| A-11 | A Venue Manager declines an Enquiry by cancelling it with a reason (BRD A-03, SDD A-18). | TC-073 |
| A-12 | A RULE-07 override applies per Organiser per Venue, until revoked (SDD A-14). | TC-030 |
| A-13 | The SDD error codes (§7.4) are the asserted contract. User-facing message wording isn't asserted until it's specified (Q-03). | TC-003 to TC-005, TC-011, TC-012, TC-031, TC-091, TC-099 |
| A-14 | Time-based transitions must happen within 5 minutes of their due time (BRD A-13, NFR-02). | TC-052 |
| A-15 | Deposits and refunds go through an online payment provider with authorise-then-capture, available in test mode (BRD A-06, SDD ADR-04). | TC-039 to TC-048, TC-092, TC-093 |

## 8. Open Questions
| ID | Question | Recommendation | Blocks cases |
|---|---|---|---|
| Q-01 | RULE-03 allows up to 2 Provisional Bookings per Organiser for the same Space and date, but Provisional holds are exclusive (BRD Q-01, SDD Q-03), so a second Provisional for the same Space-date always fails with `DATES_UNAVAILABLE`. How should AC-03.2, AC-04.1, AC-04.3 and the RULE-03 branch of AC-12.4 be tested, and what is RULE-03 really meant to limit? | Resolve BRD Q-01 first. If holds stay exclusive, rewrite RULE-03 (for example, as a limit on overlapping Enquiries or on Provisional Bookings across dates), then rewrite these cases; until then keep the unit-level guard cases (TC-026 to TC-030). | TC-031, TC-032, TC-033, TC-113 |
| Q-02 | Is "within 72 hours" (and "24 hours to accept") inclusive at exactly the deadline? | Inclusive, as the SDD designs it (A-04, A-08). | None (per A-04, A-08) |
| Q-03 | What exact wording should users see for rejections (non-consecutive dates, capacity, Provisional limit, Space available, refund tier)? The BRD says "with an explanation" / "a message citing the limit" but gives no text. | Product/UX supply a message table keyed by SDD error code; add wording checks to TC-003, TC-011, TC-031, TC-091, TC-099 then. | None (per A-13) |
| Q-04 | Confirm refund tier counting: calendar days in Venue time; 30 and 14 both in the 50% tier; £0 floor; half-up rounding (BRD Q-04, SDD Q-09). | As A-05. | None (per A-05) |
| Q-05 | When exactly can No-Show be marked, and what happens to the Deposit, Invoice and dates (BRD Q-02, Q-09)? | As A-06 and A-07. | None (per A-06, A-07) |
| Q-06 | Waitlist details: partial matches, whether an offer holds the dates, where attendees come from, re-offering (BRD Q-05, SDD Q-06 to Q-08). | As A-08. | None (per A-08) |
| Q-07 | Will the test environment provide a controllable clock, an on-demand sweeper trigger, payment provider test mode, seeded accounts, and outbound-call recording? Which data sets and accounts already exist? | Provide all of them; the time-based cases can't be run reliably without a controllable clock. | None (per A-02, A-15) |
| Q-08 | What should the Invoice contain (BRD Q-08, SDD Q-10)? | As A-09. | None (per A-09) |
| Q-09 | Will there be a test plan with risk areas, levels, environments and priorities? | Produce one; then re-check the priorities and levels here. | None (per A-01) |
| Q-10 | What's the operations process when a provider refund fails after retries (SDD Q-19)? | Alert Finance; record a manual refund against the Deposit; add a case once defined. | None (TC-093 covers only the `Failed` status) |
